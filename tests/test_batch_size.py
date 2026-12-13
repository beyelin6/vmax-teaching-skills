from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "skills/vmax-image-renderer/scripts/validate_batch_size.py"
SPEC = importlib.util.spec_from_file_location("validate_batch_size", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class BatchSizeTests(unittest.TestCase):
    def test_standard_batch_accepts_four_through_eight(self) -> None:
        for count in (4, 5, 6, 7, 8):
            with self.subTest(count=count):
                MODULE.validate_batch_size(count)

    def test_standard_batch_rejects_fewer_than_four(self) -> None:
        with self.assertRaisesRegex(ValueError, "STANDARD_BATCH_MIN_4"):
            MODULE.validate_batch_size(3)

    def test_no_batch_may_exceed_eight(self) -> None:
        with self.assertRaisesRegex(ValueError, "BATCH_SIZE_EXCEEDS_MAX_8"):
            MODULE.validate_batch_size(9, "tail", "remaining")

    def test_exception_batch_can_be_smaller_with_reason(self) -> None:
        for batch_type in ("tail", "correction", "teacher-request"):
            with self.subTest(batch_type=batch_type):
                MODULE.validate_batch_size(1, batch_type, "documented reason")

    def test_exception_batch_requires_reason(self) -> None:
        with self.assertRaisesRegex(ValueError, "BATCH_EXCEPTION_REASON_REQUIRED"):
            MODULE.validate_batch_size(2, "correction")


class ContinuousRunTests(unittest.TestCase):
    def setUp(self):
        ids = [f"P{i}" for i in range(1, 41)]
        self.pages = {pid: dict(status="QA_VERIFIED", asset_ref=pid + ".png",
                                asset_sha256=f"{i:064x}", qa_ref="qa/" + pid)
                      for i, pid in enumerate(ids, start=1)}
        master = dict(teacher_event_ref="event1", page_detail_revision="r1", page_detail_sha256="a"*64)
        self.run = dict(master, status="ACTIVE", authorized_page_ids=ids.copy(), pages=self.pages)
        self.data = dict(master, page_ids=ids, continuous_run=self.run, export_page_ids=ids.copy())

    def test_recover_before_repeating_and_isolate_failures(self):
        self.pages["P3"] = dict(status="NOT_STARTED", in_flight_ref="job3")
        self.pages["P4"] = dict(status="NEEDS_REPAIR", issue="text", repair_attempts={"text": 3})
        self.pages["P5"] = dict(status="NEEDS_REPAIR", issue="layout", repair_attempts={"layout": 2})
        self.pages["P6"] = dict(status="NOT_STARTED")
        self.pages["P7"]["blocked_reason"] = "shared defect"
        del self.pages["P8"]["qa_ref"]
        self.pages["P9"]["issue"] = "unresolved"
        result = MODULE.audit_run(self.data)
        self.assertEqual(result["recover"], ["P3", "P8", "P9"])
        self.assertEqual(result["blocked"], ["P4", "P7"])
        self.assertEqual(result["repair"], ["P5"])
        self.assertEqual(result["pending"], ["P6"])
        self.assertEqual(len(result["verified"]), 33)
        self.assertFalse(result["ledger_complete"])

    def test_ledger_requires_exact_export_and_distinct_assets(self):
        self.assertTrue(MODULE.audit_run(self.data)["ledger_complete"])
        for order in ([], self.data["page_ids"][:-1], self.data["page_ids"][::-1], ["P1"]*40):
            self.assertFalse(MODULE.audit_run(dict(self.data, export_page_ids=order))["ledger_complete"])
        self.pages["P40"]["asset_sha256"] = self.pages["P1"]["asset_sha256"]
        result = MODULE.audit_run(self.data)
        self.assertEqual(result["duplicate_assets"], [["P1", "P40"]])
        self.assertFalse(result["ledger_complete"])

    def test_full_course_unlimited_only_with_complete_scope(self):
        self.pages["P1"] = dict(status="NOT_STARTED")
        self.assertEqual(MODULE.check_full_course(self.data)["pending"], ["P1"])
        self.run["authorized_page_ids"].pop()
        del self.pages["P40"]
        with self.assertRaisesRegex(ValueError, "FULL_COURSE_SCOPE_REQUIRED"):
            MODULE.check_full_course(self.data)

    def test_archive_requires_separate_authorization_and_current_qa(self):
        auth = dict(status="ACTIVE", event_ref="upload1", lesson_id="L1", folder_id="folder",
                    outputs=["PNG"], page_ids=self.data["page_ids"].copy(),
                    page_detail_revision="r1", page_detail_sha256="a"*64)
        delivery = dict(auth, qa_status="PASS", qa_ref="final", manifest_sha256="b"*64,
                        qa_manifest_sha256="b"*64,
                        qa_page_hashes={k: v["asset_sha256"] for k, v in self.pages.items()})
        data = dict(self.data, archive_authorization=auth, delivery=delivery)
        self.assertEqual(MODULE.check_full_course(data, archive=True)["archive_preflight"], "PASS")
        for change in (dict(folder_id="other"), dict(status="REVOKED"), dict(event_ref="other"),
                       dict(lesson_id="other"), dict(outputs=["PDF"]), dict(qa_status="PENDING"),
                       dict(manifest_sha256="c"*64), dict(qa_page_hashes={})):
            with self.subTest(change=change), self.assertRaises(ValueError):
                MODULE.check_full_course(dict(data, delivery=dict(delivery, **change)), archive=True)
        with self.assertRaises(KeyError):
            MODULE.check_full_course(self.data, archive=True)
        self.pages["P40"]["status"] = "NOT_STARTED"
        with self.assertRaisesRegex(ValueError, "INCOMPLETE_COURSE"):
            MODULE.check_full_course(data, archive=True)

    def test_revoked_or_stale_cannot_resume(self):
        for change in (dict(status="REVOKED"), dict(status="COMPLETE"), dict(teacher_event_ref="other"),
                       dict(page_detail_revision="r2"), dict(page_detail_sha256="b"*64)):
            with self.assertRaises(ValueError):
                MODULE.audit_run(dict(self.data, continuous_run=dict(self.run, **change)))

    def test_scope_is_never_inferred_from_missing_pages(self):
        del self.pages["P40"]
        with self.assertRaises(ValueError):
            MODULE.audit_run(self.data)
        self.run["authorized_page_ids"].pop()
        result = MODULE.audit_run(self.data)
        self.assertEqual(result["outside_scope"], ["P40"])
        self.assertFalse(result["ledger_complete"])
        with self.assertRaises(ValueError):
            MODULE.unique_keys([("P1", {}), ("P1", {})])


if __name__ == "__main__":
    unittest.main()
