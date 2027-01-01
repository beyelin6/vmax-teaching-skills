"""Offline packaging and checkpoint contracts; does not simulate an LLM or platform UI."""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_portable_bundle import build, rewrite, source_inventory
from verify_portable_bundle import verify


class PortableBundleTests(unittest.TestCase):
    def test_targets_have_one_entry_and_required_quality_docs(self):
        with tempfile.TemporaryDirectory() as tmp:
            for target in ("claude", "chatgpt", "antigravity", "codex", "gemini"):
                with self.subTest(target=target):
                    root, archive = build(tmp, target)
                    manifest = verify(root)
                    for skill, filename in (
                        ("director-designer", "director-and-shot-map-spec.md"),
                        ("character-group-visual-comparison", "page-type-and-layout-rules.md"),
                        ("prestudy-worksheet", "layout-and-field-spec.md"),
                    ):
                        module = root / "skills" / skill / "MODULE.md"
                        ref = f"references/{filename}"
                        if target == "gemini":
                            key = f"skills/{skill}/{ref}"
                            ref = manifest["relocated_references"][key]["destination"]
                        else:
                            self.assertTrue((module.parent / ref).is_file(), ref)
                        self.assertIn(f"`{ref}`", module.read_text(encoding="utf-8"))
                    self.assertEqual(manifest["target"], target)
                    self.check_poetry_routes(root, manifest)
                    self.check_zhuyin_routes(root)
                    self.assertTrue(archive.is_file())
                    self.assertTrue((root / "docs/V-MAX_Quality_Standard.md").is_file())
                    self.assertTrue((root / "docs/TEACHING_DNA.md").is_file())
                    self.assertTrue((root / "libraries").is_dir())
                    self.assertTrue((root / f"adapters/{target}.md").is_file())
                    self.assertEqual(len(list(root.rglob("SKILL.md"))), 1)
                    self.assertIn("skills/prestudy-worksheet/MODULE.md", (root / "SKILL.md").read_text(encoding="utf-8"))
                    # Extract elsewhere and run there: no repo-relative working directory.
                    unpack = Path(tmp) / "unpacked" / target
                    with zipfile.ZipFile(archive) as bundle:
                        bundle.extractall(unpack)
                    extracted = unpack if target == "gemini" else unpack / "vmax-chinese-teaching"
                    subprocess.run([sys.executable, str(extracted / "scripts/verify_portable_bundle.py"), str(extracted)], cwd=unpack, check=True, capture_output=True)
                    with self.assertRaises(FileExistsError):
                        build(tmp, target)

    def check_zhuyin_routes(self, root):
        policy = "core/ui/text-ui-system-2.md"
        text = (root / policy).read_text(encoding="utf-8")
        self.assertNotIn("直接生成課文、注音、生字", text)
        for rule in ("形近字比較頁", "多音字教學頁", "生字教學頁", "形近字、多音字強制直式注音",
                     "最後一個符號的右上方", "整組正上方", "不標整段"):
            self.assertIn(rule, text)
        for name in ("character-group-visual-comparison", "presentation-engine",
                     "traditional-chinese-font-safety", "vmax-image-renderer", "vqs-quality-validator"):
            module = (root / "skills" / name / "MODULE.md").read_text(encoding="utf-8")
            self.assertIn(policy, module)
            self.assertIn("形近字、多音字強制直式注音，生字教學頁優先直式注音", module)

    def check_poetry_routes(self, root, manifest):
        policy = "core/pedagogy/genre-comprehension-illustration-policy.md"
        relocated = manifest["relocated_references"]
        ref = relocated.get(policy, {}).get("destination", policy)
        contents = (root / ref.split("#")[0]).read_text(encoding="utf-8")
        for name, heading in (
            ("chinese-lesson-knowledge-builder", "讀詩與提取骨架"),
            ("teaching-strategy-builder", "仿作層次與多主題遷移"),
            ("language-application-builder", "仿作層次與多主題遷移"),
            ("postlesson-short-writing-worksheet", "年級校準與寫作支持"),
            ("postlesson-short-writing-presentation", "年級校準與寫作支持"),
            ("presentation-engine", "詩意插圖"),
            ("vqs-quality-validator", "詩歌品質檢查"),
        ):
            module = (root / "skills" / name / "MODULE.md").read_text(encoding="utf-8")
            self.assertIn("### " + heading, contents)
            self.assertTrue(any(ref in line and heading in line for line in module.splitlines()), name)

    def test_archive_without_git_matches_checkout_payload(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "extracted"
            source.mkdir()
            names, _, _, _ = source_inventory(ROOT)
            for name in names + ["packaging/portable-entry.md"]:
                dest = source / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / name, dest)
            (source / ".env").write_text("secret")
            (source / "notes.txt").write_text("private")
            cache = source / "scripts/__pycache__"
            cache.mkdir()
            (cache / "junk.pyc").write_bytes(b"cache")
            before, _ = build(Path(tmp) / "git-output", "claude")
            after, _ = build(Path(tmp) / "archive-output", "claude", source)
            left, right = verify(before), verify(after)
            self.assertEqual(right["source_commit"], "unknown")
            self.assertIsNone(right["source_dirty"])
            self.assertEqual(right["source_kind"], "archive")
            self.assertEqual(left["files"], right["files"])
            self.assertFalse((after / "docs/visual-validation").exists())
            self.assertFalse(list((after / "tests").glob("*.py")))
            # Claude bundle compacts tests/*.md into one reference file; the
            # regression cases stay available as anchored sections.
            relocated = right["relocated_references"]["tests/workflow-hold-regression-cases.md"]
            self.assertEqual(relocated["destination"],
                             "tests/BUNDLE_REFERENCE.md#ref-workflow-hold-regression-cases")
            self.assertTrue((after / "tests/BUNDLE_REFERENCE.md").is_file())

    def test_claude_budget_and_lossless_reference_relocation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, archive = build(tmp, "claude")
            info = verify(root)
            with zipfile.ZipFile(archive) as z:
                self.assertLessEqual(len(z.infolist()), 190)
                self.assertTrue(all(not item.is_dir() for item in z.infolist()))
            names, _, _, _ = source_inventory(ROOT)
            modules = {n: n[:-8] + "MODULE.md" for n in names if n.endswith("/SKILL.md")}
            relocated = {n: v["destination"] for n, v in info["relocated_references"].items()}
            # Every retained source exists intact after the documented path transformations.
            for name in names:
                if name.endswith("/agents/openai.yaml") or name.endswith(".ps1"):
                    self.assertIn(name, info["excluded_files"])
                    continue
                data = (ROOT / name).read_bytes()
                if Path(name).suffix in {".md", ".py", ".json", ".yaml", ".yml", ".txt", ".ps1"}:
                    text = rewrite(data.decode("utf-8"), modules)
                    if name.endswith(".md"):
                        text = rewrite(text, relocated)
                    data = text.replace("\r\n", "\n").encode("utf-8")
                if name in relocated:
                    self.assertEqual(hashlib.sha256(data).hexdigest(), info["relocated_references"][name]["content_sha256"])
                else:
                    self.assertEqual(data, (root / modules.get(name, name)).read_bytes(), name)
            # Budget cannot be disabled by modifying the bundle's declared profile.
            info["target_profile"]["build_budget"] = None
            (root / "bundle-manifest.json").write_text(json.dumps(info), encoding="utf-8")
            for index in range(201):
                (root / f"extra-{index}.txt").write_text("extra")
            with self.assertRaisesRegex(ValueError, "file budget exceeded"):
                verify(root)

    def test_non_compact_targets_keep_supported_source_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            names, _, _, _ = source_inventory(ROOT)
            for target in ("chatgpt", "antigravity", "codex"):
                root, _ = build(tmp, target)
                info = verify(root)
                self.assertEqual(info["relocated_references"], {})
                self.assertEqual(info["excluded_files"], [])
                expected = {n[:-8] + "MODULE.md" if n.endswith("/SKILL.md") else n for n in names}
                self.assertEqual(set(info["files"]), expected | {"SKILL.md"})

    def test_gemini_upload_and_module_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, archive = build(tmp, "gemini")
            manifest = verify(root)
            with zipfile.ZipFile(archive) as z:
                self.assertLessEqual(len(z.infolist()), 90)
                self.assertEqual([n for n in z.namelist() if n.endswith("SKILL.md")], ["SKILL.md"])
                self.assertEqual(set(z.namelist()), set(manifest["files"]) | {"bundle-manifest.json"})
                self.assertIsNone(z.testzip())
            self.assertIn("adapters/gemini.md", (root / "SKILL.md").read_text(encoding="utf-8"))
            self.assertFalse(list(root.rglob("bootstrap_fonts.py")))
            self.assertIn("{VERSION}", (root / "V-MAX_BOOTSTRAP.md").read_text(encoding="utf-8"))
            refs = manifest["relocated_references"]
            for name in source_inventory(ROOT)[0]:
                if name.startswith("skills/") and name.endswith("/SKILL.md"):
                    self.assertTrue((root / (name[:-8] + "MODULE.md")).is_file(), name)
                elif name.endswith(".md"):
                    self.assertTrue(name in refs or (root / name).is_file(), name)
            for name in ("README.md", "migrations/README.md"):
                self.assertTrue((root / "core/schemas/vmax" / name).is_file())
            for i in range(91 - len(z.infolist())):
                (root / f"extra-{i}.txt").write_text("extra")
            with self.assertRaisesRegex(ValueError, "file budget exceeded"):
                verify(root)

    def test_tampered_source_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, _ = build(tmp, "claude")
            (root / "VERSION").write_text("0.0.0")
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                verify(root)

    def test_remote_urls_are_not_relocated(self):
        path = "skills/example/SKILL.md"
        text = f"`{path}` https://github.com/example/repo/blob/main/{path}"
        result = rewrite(text, {path: "skills/example/MODULE.md"})
        self.assertIn("`skills/example/MODULE.md`", result)
        self.assertIn("/main/skills/example/SKILL.md", result)


class PortableCheckpointTests(unittest.TestCase):
    def test_verified_requires_readback_and_approvals_require_revision(self):
        schema = json.loads((ROOT / "schemas/portable-checkpoint.schema.json").read_text())
        validator = Draft202012Validator(schema)
        payload = dict(lesson_id="test-lesson", revision="r2", previous_revision="r1", backend="LOCAL",
                       status="EXPORTED_UNACKNOWLEDGED", state={"current_stage": "VP3_PAGE_PLAN_REVIEW", "next_allowed_stage": []},
                       approval_scope=[], artifacts=[])
        self.assertTrue(validator.is_valid(payload))
        payload["status"] = "VERIFIED"
        self.assertFalse(validator.is_valid(payload))
        payload["readback_evidence"] = "readback:test-r2"
        self.assertTrue(validator.is_valid(payload))
        payload["approval_scope"] = [{"artifact_ref": "plan-v1", "teacher_event_ref": "event-1"}]
        self.assertFalse(validator.is_valid(payload))
        payload["approval_scope"][0]["revision"] = "v1"
        self.assertTrue(validator.is_valid(payload))
        payload["state"]["next_allowed_stage"] = ["VP4_CHARACTER_REVIEW", "VP5_BATCH_REVIEW"]
        self.assertFalse(validator.is_valid(payload))


if __name__ == "__main__":
    unittest.main()
