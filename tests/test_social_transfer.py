import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"packaging"))
from state_transfer import Local, Handoff, synchronize


class Transfer(unittest.TestCase):
    def setUp(self):
        self.state=dict(lesson_id="fixture",revision="r2",previous_revision="r1",backend="HANDOFF",
            status="EXPORTED_UNACKNOWLEDGED",state=dict(current_stage="QA",next_allowed_stage=["QA"],
            knowledge_id=["K1"],locked_decisions={"role":"A","style":"S","representative":"P3"},
            repair_scope=["P3"]),approval_scope=[],artifacts=[],
            storage_binding=dict(backend="GOOGLE_DRIVE",authority_ref="mock-id",revision="r2",
            previous_revision="r1",base_remote_revision="r1",sync_status="PENDING_SYNC",pending_events=[]))

    def test_T41117(self):
        for mode,expected in (("denied","PENDING_SYNC"),("offline","PENDING_SYNC"),
                              ("stale","CONFLICT"),("allowed","VERIFIED")):
            with self.subTest(mode=mode):
                drive=Mock()
                db={"mock-id":{"revision":"other" if mode=="stale" else "r1"}}
                def put(ref,base,state):
                    if db[ref]["revision"]!=base:
                        return False
                    db[ref]=state
                    return True
                drive.read.side_effect=db.__getitem__
                drive.can_write.return_value=mode!="denied"
                drive.compare_and_write.side_effect=put
                if mode=="offline":
                    drive.read.side_effect=ConnectionError
                result=synchronize(self.state,drive,authorized=True)
                self.assertEqual(result["status"],expected)
                self.assertEqual(drive.compare_and_write.call_count,int(mode=="allowed"))
                self.assertEqual(result["storage_binding"]["authority_ref"],"mock-id")
                self.assertEqual(result["revision"],"r2")
                self.assertEqual(result["storage_binding"]["base_remote_revision"],"r2" if mode=="allowed" else "r1")
                print(json.dumps(dict(case=mode,calls=[c[0] for c in drive.mock_calls],result=result)))
                self.assertEqual(self.state["storage_binding"]["base_remote_revision"],"r1")

    def test_T41118(self):
        with tempfile.TemporaryDirectory() as d:
            snapshot=self.state
            for name,adapter in (("in",Local()),("transfer",Handoff()),("out",Local())):
                path=Path(d)/name
                adapter.write(path,snapshot)
                snapshot=adapter.read(path)
                self.assertEqual(snapshot,self.state)
                print(json.dumps(dict(adapter=type(adapter).__name__,state=snapshot)))

    def test_R107_R110_persistence_ack_and_conflict(self):
        from copy import deepcopy
        from state_transfer import digest
        for mode in ("normal", "ack", "read", "race", "corrupt", "stale_read"):
            db = {"revision": "r1"}
            drive = Mock()
            def put(ref, base, body):
                self.assertEqual(base, db["revision"])
                if mode == "race":
                    return False
                db.update(deepcopy(body))
                if mode == "ack":
                    raise ConnectionError
                return True

            def read(ref):
                if drive.read.call_count == 2:
                    if mode == "read":
                        raise ConnectionError
                    if mode == "corrupt":
                        return dict(db, approval_scope=[{}])
                    if mode == "stale_read":
                        return {"revision": "r1"}
                return deepcopy(db)

            drive.read.side_effect = read
            drive.compare_and_write.side_effect = put
            original = deepcopy(self.state)
            result = synchronize(self.state, drive, authorized=True)
            self.assertEqual(self.state, original)
            print(mode, json.dumps(result))
            if mode in ("race", "corrupt"):
                self.assertEqual(result["status"], "CONFLICT")
                continue
            if mode != "normal":
                self.assertEqual(result["status"], "PENDING_SYNC")
                self.assertEqual(result["uncertain_write"]["sha256"], digest(db))
                conflict = deepcopy(result)
                conflict["lesson_id"] = "different"
                self.assertEqual(synchronize(conflict, drive, authorized=True)["status"], "CONFLICT")
                result = synchronize(result, drive, authorized=True)
            self.assertEqual(result["status"], "VERIFIED")
            self.assertEqual(result["authority_payload"], db)
            self.assertEqual(result["transfer_receipt"]["sha256"], digest(db))
            self.assertEqual(db["storage_binding"]["base_remote_revision"], "r2")
            self.assertEqual(db["state"], original["state"])
            self.assertEqual(synchronize(result, drive, authorized=True), result)
            self.assertEqual(drive.compare_and_write.call_count, 1)
            print(mode, "persisted", json.dumps(db), "writes", drive.compare_and_write.call_count)

    def test_R111_binding(self):
        from state_transfer import schema
        from copy import deepcopy
        for key, value in (("authority_ref", None), ("authority_ref", " "), ("revision", "r3"),
                           ("base_remote_revision", None), ("previous_revision", "old"),
                           ("pending_events", [None]), ("pending_events", "invalid")):
            state = deepcopy(self.state)
            state["storage_binding"][key] = value
            self.assertFalse(schema.is_valid(state), key)
        state.pop("storage_binding")
        for backend in ("LOCAL", "HANDOFF", "GOOGLE_DRIVE"):
            state["backend"] = backend
            self.assertEqual(schema.is_valid(state), backend != "GOOGLE_DRIVE")
