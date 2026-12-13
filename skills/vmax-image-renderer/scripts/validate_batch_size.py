"""Validate batch sizes or reconcile an authorized image run against its page ledger."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


EXCEPTION_TYPES = {"tail", "correction", "teacher-request"}


def validate_batch_size(count: int, batch_type: str = "standard", reason: str = "") -> None:
    if batch_type not in EXCEPTION_TYPES | {"standard"}:
        raise ValueError("BATCH_TYPE_INVALID")
    if count > 8:
        raise ValueError("BATCH_SIZE_EXCEEDS_MAX_8")
    if count < 1:
        raise ValueError("BATCH_SIZE_MUST_BE_POSITIVE")
    if batch_type == "standard" and count < 4:
        raise ValueError("STANDARD_BATCH_MIN_4; use tail/correction/teacher-request with a reason")
    if batch_type in EXCEPTION_TYPES and not reason.strip():
        raise ValueError("BATCH_EXCEPTION_REASON_REQUIRED")


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"DUPLICATE_KEY: {key}")
        result[key] = value
    return result


def audit_run(snapshot):
    """Reconcile a read-only checkpoint against the approved ledger, not live assets."""
    run = snapshot["continuous_run"]
    ledger = snapshot["page_ids"]
    scope = run["authorized_page_ids"]
    pages = run["pages"]
    if run["status"] != "ACTIVE" or not isinstance(run.get("teacher_event_ref"), str) or not run["teacher_event_ref"].strip():
        raise ValueError("ACTIVE_AUTHORIZATION_REQUIRED")
    for key in ("teacher_event_ref", "page_detail_revision", "page_detail_sha256"):
        if not snapshot[key] or snapshot[key] != run[key]:
            raise ValueError(f"STALE_AUTHORIZATION: {key}")
    if not re.fullmatch(r"[0-9a-fA-F]{64}", run["page_detail_sha256"]):
        raise ValueError("INVALID_MASTER_HASH")
    for ids in (ledger, scope):
        if (not isinstance(ids, list) or not ids or
                not all(isinstance(i, str) and i.strip() for i in ids) or len(set(ids)) != len(ids)):
            raise ValueError("INVALID_PAGE_IDS")
    if not set(scope) <= set(ledger) or not isinstance(pages, dict) or set(pages) != set(scope):
        raise ValueError("PAGE_SCOPE_MISMATCH")

    queues = {key: [] for key in ("verified", "recover", "repair", "pending", "blocked", "outside_scope")}
    hashes = {}
    for pid in ledger:
        if pid not in pages:
            queues["outside_scope"].append(pid)
            continue
        page = pages[pid]
        state = page["status"]
        attempts = page.get("repair_attempts", {})
        if not isinstance(attempts, dict) or any(type(n) is not int or n < 0 for n in attempts.values()):
            raise ValueError(f"INVALID_ATTEMPTS: {pid}")
        if state not in ("QA_VERIFIED", "NEEDS_REPAIR", "NOT_STARTED"):
            raise ValueError(f"INVALID_STATE: {pid}")
        if page.get("blocked_reason"):
            queue = "blocked"
        elif page.get("in_flight_ref"):
            queue = "recover"
        elif state == "QA_VERIFIED":
            digest = page.get("asset_sha256") or ""
            if (page.get("issue") or not all(isinstance(page.get(k), str) and page[k].strip() for k in ("asset_ref", "qa_ref"))
                    or not re.fullmatch(r"[0-9a-fA-F]{64}", digest)):
                queue = "recover"
            else:
                hashes.setdefault(digest.lower(), []).append(pid)
                queue = "verified"
        elif state == "NEEDS_REPAIR":
            issue = page.get("issue")
            queue = "repair" if issue and issue in attempts and attempts[issue] < 3 else "blocked"
        elif any(page.get(k) for k in ("asset_ref", "asset_sha256", "qa_ref", "repair_attempts", "issue")):
            queue = "recover"
        else:
            queue = "pending"
        queues[queue].append(pid)

    duplicates = [ids for ids in hashes.values() if len(ids) > 1]
    order_ok = snapshot.get("export_page_ids") == ledger
    return dict(queues, duplicate_assets=duplicates, export_order_ok=order_ok,
                ledger_complete=order_ok and not duplicates and queues["verified"] == ledger)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--audit-run", type=Path, help="read-only continuous run snapshot JSON")
    mode.add_argument("--count", type=int, help="number of pages in this batch")
    parser.add_argument("--batch-type", choices=("standard", "tail", "correction", "teacher-request"), default="standard")
    parser.add_argument("--reason", default="", help="required for non-standard batches and saved with Runtime")
    args = parser.parse_args()
    if args.audit_run:
        try:
            data = json.loads(args.audit_run.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys)
            report = audit_run(data)
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            print(f"RUN_INVALID: {exc}", file=sys.stderr)
            return 1
        print(json.dumps(report, ensure_ascii=False))
        return 0 if report["ledger_complete"] else 2
    try:
        validate_batch_size(args.count, args.batch_type, args.reason)
    except ValueError as exc:
        print(f"BATCH_SIZE_INVALID: {exc}", file=sys.stderr)
        return 1
    print(f"BATCH_SIZE_PASS: count={args.count}; type={args.batch_type}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
