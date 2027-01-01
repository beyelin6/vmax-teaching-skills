"""Local/portable transfer adapters. Drive I/O is supplied by the operator."""
from copy import deepcopy
import json
from pathlib import Path
import zipfile

from jsonschema import Draft202012Validator

schema = Draft202012Validator(json.loads((Path(__file__).resolve().parents[1] /
    "schemas/portable-checkpoint.schema.json").read_bytes()))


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


def synchronize(state, backend, *, authorized=False):
    schema.validate(state)
    snapshot = deepcopy(state)
    binding = snapshot["storage_binding"]
    ref = binding["authority_ref"]
    base = binding["base_remote_revision"]
    if binding["backend"] != "GOOGLE_DRIVE" or not ref or not base or binding["revision"] != snapshot["revision"]:
        raise ValueError("Missing or inconsistent Drive binding")
    def finish(status):
        binding["sync_status"] = snapshot["status"] = status
        return snapshot
    try:
        if not authorized or not backend.can_write(ref):
            return finish("PENDING_SYNC")
        if backend.read(ref)["revision"] != base:
            return finish("CONFLICT")
        if not backend.compare_and_write(ref, base, deepcopy(snapshot)):
            return finish("CONFLICT")
        if backend.read(ref) != snapshot:
            return finish("CONFLICT")
    except OSError:
        return finish("PENDING_SYNC")
    binding["base_remote_revision"] = snapshot["revision"]
    snapshot["readback_evidence"] = ref + "@" + snapshot["revision"]
    return finish("VERIFIED")
