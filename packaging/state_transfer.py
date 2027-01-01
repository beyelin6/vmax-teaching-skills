"""Local/portable transfer adapters. Drive I/O is supplied by the operator."""
from copy import deepcopy
import json
import hashlib
from jsonschema import ValidationError
from pathlib import Path
import zipfile

from jsonschema import Draft202012Validator

_schema = Draft202012Validator(json.loads((Path(__file__).resolve().parents[1] /
    "schemas/portable-checkpoint.schema.json").read_bytes()))


class PortableValidator:
    """JSON Schema plus cross-field equality (not expressible in Draft 2020-12)."""
    def validate(self, state):
        _schema.validate(state)
        b = state.get("storage_binding", {})
        if b.get("backend") == "GOOGLE_DRIVE":
            terminal = b["sync_status"] in ("COMMITTED", "VERIFIED")
            if (not state["revision"].strip() or b["revision"] != state["revision"] or
                    b["previous_revision"] != state["previous_revision"] or
                    (terminal and (b["sync_status"] != state["status"] or
                                   b["base_remote_revision"] != state["revision"] or b["pending_events"])) or
                    (not terminal and state["status"] in ("COMMITTED", "VERIFIED"))):
                raise ValidationError("Inconsistent Drive revision or terminal binding")

    def is_valid(self, state):
        try:
            self.validate(state)
        except ValidationError:
            return False
        return True


schema = PortableValidator()


class Local:
    def write(self, path, state):
        schema.validate(state)
        with path.open("x", encoding="utf8") as file:
            json.dump(state, file, ensure_ascii=False)

    def read(self, path):
        state = json.loads(path.read_bytes())
        schema.validate(state)
        return state


class Handoff:
    def write(self, path, state):
        schema.validate(state)
        with zipfile.ZipFile(path, "x") as archive:
            archive.writestr("checkpoint.json", json.dumps(state, sort_keys=True).encode())

    def read(self, path):
        with zipfile.ZipFile(path) as archive:
            if archive.namelist() != ["checkpoint.json"]:
                raise ValueError("Unexpected checkpoint contents")
            state = json.loads(archive.read("checkpoint.json"))
        schema.validate(state)
        return state


def digest(payload):
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(raw.encode()).hexdigest()


def synchronize(state, backend, *, authorized=False):
    """CAS stores COMMITTED. VERIFIED is a local receipt over an exact readback."""
    schema.validate(state)
    snapshot = deepcopy(state)
    b = snapshot.get("storage_binding", {})
    if b.get("backend") != "GOOGLE_DRIVE":
        raise ValueError("Drive binding required")
    ref, base = b["authority_ref"], b["base_remote_revision"]
    revision = snapshot["revision"]
    for field in ("readback_evidence", "authority_payload", "transfer_receipt"):
        snapshot.pop(field, None)
    retry = snapshot.pop("uncertain_write", None)
    payload = deepcopy(snapshot)
    payload["status"] = "COMMITTED"
    payload["storage_binding"].update(sync_status="COMMITTED", base_remote_revision=revision,
                                      pending_events=[])
    # Retain submitted events under the same operation across retries.
    if b["pending_events"]:
        payload["committed_events"] = deepcopy(b["pending_events"])
    schema.validate(payload)
    expected = digest(payload)
    operation = dict(authority_ref=ref, base=base, revision=revision, sha256=expected)

    def finish(status, uncertain=False):
        snapshot["status"] = b["sync_status"] = status
        if uncertain:
            snapshot["uncertain_write"] = operation
        return snapshot

    def verified():
        result = deepcopy(payload)
        result["status"] = result["storage_binding"]["sync_status"] = "VERIFIED"
        result["authority_payload"] = deepcopy(payload)
        result["transfer_receipt"] = dict(authority_ref=ref, revision=revision, sha256=expected)
        result["readback_evidence"] = ref + "@" + revision + "#" + expected
        schema.validate(result)
        return result

    if retry is not None and retry != operation:
        snapshot["uncertain_write"] = retry
        return finish("CONFLICT")
    attempted = retry is not None
    try:
        if not authorized or not backend.can_write(ref):
            return finish("PENDING_SYNC", attempted)
        current = backend.read(ref)
        if digest(current) == expected:
            return verified()
        if (current.get("revision") != base or base == revision or base != snapshot["previous_revision"] or
                current.get("lesson_id", snapshot["lesson_id"]) != snapshot["lesson_id"] or
                current.get("storage_binding", {}).get("authority_ref", ref) != ref):
            return finish("CONFLICT")
        attempted = True
        if not backend.compare_and_write(ref, base, deepcopy(payload)):
            return finish("CONFLICT")
        current = backend.read(ref)
        if digest(current) == expected:
            return verified()
        if current.get("revision") == base:
            return finish("PENDING_SYNC", True)
        return finish("CONFLICT")
    except OSError:
        return finish("PENDING_SYNC", attempted)
