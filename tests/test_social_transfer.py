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
