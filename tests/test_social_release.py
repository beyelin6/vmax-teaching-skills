import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"packaging"))
from social_release import ref_for, remote_read, sha, trusted_file, REQUIRED, ROOT, TARGETS


class Trial(unittest.TestCase):
    def test_remote_pin_and_reload(self):
        payload=b"source"
        r={"pair":{"teaching":{"commit":"a"*40},"os":{"commit":"b"*40}},
           "source":{"file":sha(payload)}}
        calls=[]
        def fetch(ref,path):
            calls.append(ref)
            return payload
        for _ in range(2):
            list(remote_read("social",r,["file"],fetch))
        with self.assertRaises(ValueError):
            list(remote_read("social",r,["file"],lambda ref,path:b"modified"))
        r["pair"]["os"]["commit"]=""
        with self.assertRaises(ValueError):
            list(remote_read("social",r,["file"],fetch))
        self.assertEqual(calls,["a"*40]*2)
        self.assertEqual(ref_for("chinese",r),"main")
        with self.assertRaises(ValueError):
            ref_for("unknown",r)

    def test_receipt_requires_external_digest(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/"receipt.json"
            p.write_bytes(b"{}")
            self.assertEqual(trusted_file(p,sha(b"{}")),{})
            p.write_bytes(b'{"approved":true}')
            with self.assertRaises(ValueError):
                trusted_file(p,sha(b"{}"))

    def test_target_protocols(self):
        for path in REQUIRED:
            self.assertTrue((ROOT/path).is_file(),path)
        for target in TARGETS:
            path=("chatgpt-work/vmax-teaching-skills" if target=="chatgpt" else
                  f"launchers/vmax-teaching-skills-{target}")
            text=(ROOT/path/"SKILL.md").read_text(encoding="utf8")
            self.assertLess(text.index("subject=social"),text.index("commits/main"))
            self.assertIn("MANUAL_REFERENCE_CHECK",text)
            self.assertIn("NOT_RUN",(ROOT/"adapters"/(target+".md")).read_text(encoding="utf8"))
