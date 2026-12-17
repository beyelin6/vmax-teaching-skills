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
            qa_digest = page.get("qa_asset_sha256")
            needs_binding = bool(attempts) or "qa_asset_sha256" in page
            if (needs_binding and (not isinstance(qa_digest, str) or not isinstance(digest, str)
                                   or qa_digest.lower() != digest.lower())):
                queue = "recover"
            elif (page.get("issue") or not all(isinstance(page.get(k), str) and page[k].strip() for k in ("asset_ref", "qa_ref"))
                    or not isinstance(digest, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", digest)):
                queue = "recover"
            else:
                hashes.setdefault(digest.lower(), []).append(pid)
                queue = "verified"
        elif state == "NEEDS_REPAIR":
            issue = page.get("issue")
            queue = "repair" if isinstance(issue, str) and issue.strip() and issue in attempts and attempts[issue] < 3 else "blocked"
        elif any(page.get(k) for k in ("asset_ref", "asset_sha256", "qa_ref", "qa_asset_sha256", "repair_attempts", "issue")):
            queue = "recover"
        else:
            queue = "pending"
        queues[queue].append(pid)

    duplicates = [ids for ids in hashes.values() if len(ids) > 1]
    order_ok = snapshot.get("export_page_ids") == ledger
    return dict(queues, duplicate_assets=duplicates, export_order_ok=order_ok,
                ledger_complete=order_ok and not duplicates and queues["verified"] == ledger)


def check_full_course(snapshot, *, archive=False):
    report = audit_run(snapshot)
    if snapshot["continuous_run"]["authorized_page_ids"] != snapshot["page_ids"]:
        raise ValueError("FULL_COURSE_SCOPE_REQUIRED")
    if not archive:
        return report
    if not report["ledger_complete"]:
        raise ValueError("INCOMPLETE_COURSE")
    auth = snapshot["archive_authorization"]
    delivery = snapshot["delivery"]
    if auth["status"] != "ACTIVE" or delivery["status"] != "ACTIVE":
        raise ValueError("ARCHIVE_AUTHORIZATION_REQUIRED")
    for key in ("event_ref", "lesson_id", "folder_id"):
        if not isinstance(auth[key], str) or not auth[key].strip() or delivery[key] != auth[key]:
            raise ValueError(f"ARCHIVE_SCOPE_MISMATCH: {key}")
    for key in ("page_detail_revision", "page_detail_sha256", "page_ids"):
        if auth[key] != snapshot[key] or delivery[key] != snapshot[key]:
            raise ValueError(f"ARCHIVE_SCOPE_MISMATCH: {key}")
    outputs = auth["outputs"]
    if (not isinstance(outputs, list) or not outputs or outputs != delivery["outputs"]
            or not all(isinstance(item, str) and item.strip() for item in outputs)):
        raise ValueError("ARCHIVE_OUTPUT_MISMATCH")
    pages = snapshot["continuous_run"]["pages"]
    if (delivery["qa_status"] != "PASS" or not isinstance(delivery["qa_ref"], str)
            or not delivery["qa_ref"].strip()
            or not re.fullmatch(r"[0-9a-fA-F]{64}", delivery["manifest_sha256"])
            or delivery["manifest_sha256"] != delivery["qa_manifest_sha256"]
            or delivery["qa_page_hashes"] != {k: v["asset_sha256"] for k, v in pages.items()}):
        raise ValueError("FINAL_QA_MISMATCH")
    report["archive_preflight"] = "PASS"
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--full-course", type=Path, help="check full authorized ledger without batch cap")
    mode.add_argument("--archive-check", type=Path, help="check final QA and upload scope, without uploading")
    mode.add_argument("--audit-run", type=Path, help="read-only continuous run snapshot JSON")
    mode.add_argument("--count", type=int, help="number of pages in this batch")
    parser.add_argument("--batch-type", choices=("standard", "tail", "correction", "teacher-request"), default="standard")
    parser.add_argument("--reason", default="", help="required for non-standard batches and saved with Runtime")
    args = parser.parse_args()
    source = args.audit_run or args.full_course or args.archive_check
    if source:
        try:
            data = json.loads(source.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys)
            report = (audit_run(data) if args.audit_run else
                      check_full_course(data, archive=bool(args.archive_check)))
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            print(f"RUN_INVALID: {exc}", file=sys.stderr)
            return 1
        print(json.dumps(report, ensure_ascii=False))
        return 0 if args.full_course or report["ledger_complete"] else 2
    try:
        validate_batch_size(args.count, args.batch_type, args.reason)
    except ValueError as exc:
        print(f"BATCH_SIZE_INVALID: {exc}", file=sys.stderr)
        return 1
    print(f"BATCH_SIZE_PASS: count={args.count}; type={args.batch_type}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
