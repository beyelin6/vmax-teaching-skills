#!/usr/bin/env python3
"""Validate repository structure without third-party dependencies."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ERRORS: list[str] = []


def fail(message: str) -> None:
    ERRORS.append(message)


def validate_versions() -> None:
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    codex_manifest = ROOT / ".codex-plugin/plugin.json"
    plugin = json.loads(codex_manifest.read_text(encoding="utf-8"))
    if plugin.get("version") != version:
        fail(f"VERSION {version!r} != plugin version {plugin.get('version')!r}")


def validate_vmax_schemas() -> None:
    schema_root = ROOT / "core/schemas/vmax"
    required = (
        "source-master.schema.json",
        "source-ingestion-record.schema.json",
        "candidate-inventory.schema.json",
        "approved-teaching-selection.schema.json",
        "learning-module-profile.schema.json",
        "teaching-strategy-profile.schema.json",
        "role-selection-profile.schema.json",
        "style-selection-profile.schema.json",
        "hold-event.schema.json",
        "revision-event.schema.json",
        "status-transition.schema.json",
        "slide-script.schema.json",
        "render-request.schema.json",
        "output-manifest.schema.json",
    )
    required_supporting_files = (
        "README.md",
        "package-manifest.yaml",
        "examples/hold-event.example.json",
        "examples/slide-script.example.json",
        "examples/source-ingestion-record.example.json",
        "examples/candidate-inventory.example.json",
        "examples/approved-teaching-selection.example.json",
        "examples/learning-module-profile.example.json",
        "examples/teaching-strategy-profile.example.json",
        "examples/role-selection-profile.example.json",
        "examples/style-selection-profile.example.json",
        "examples/status-transition.example.json",
        "examples/output-manifest.example.json",
        "migrations/README.md",
    )
    for filename in required_supporting_files:
        if not (schema_root / filename).is_file():
            fail(f"missing V-MAX schema package file: {schema_root / filename}")
    for filename in required:
        path = schema_root / filename
        if not path.is_file():
            fail(f"missing V-MAX schema: {path.relative_to(ROOT)}")
            continue
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            fail(f"invalid JSON schema {path.relative_to(ROOT)}: {exc}")
            continue
        if payload.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
            fail(f"schema is not Draft 2020-12: {path.relative_to(ROOT)}")
        if not isinstance(payload.get("title"), str) or not payload["title"].startswith("V-MAX"):
            fail(f"schema title missing V-MAX prefix: {path.relative_to(ROOT)}")
        object_type = payload.get("properties", {}).get("object_type", {}).get("const")
        if filename == "render-request.schema.json":
            if payload.get("$ref") != "slide-script.schema.json#/$defs/renderRequest":
                fail("render-request schema must reference the shared Slide Script contract")
        elif not isinstance(object_type, str):
            fail(f"schema missing object_type const: {path.relative_to(ROOT)}")


def validate_skills() -> None:
    skills_root = ROOT / "skills"
    for child in sorted(skills_root.iterdir()):
        if not child.is_dir():
            continue
        files = [p for p in child.rglob("*") if p.is_file()]
        if files and not (child / "SKILL.md").is_file():
            fail(f"orphan skill directory without SKILL.md: {child.relative_to(ROOT)}")

    names: dict[str, Path] = {}
    for skill_file in sorted(ROOT.rglob("SKILL.md")):
        text = skill_file.read_text(encoding="utf-8")
        for ref in re.findall(r"`(references/[^`#\s]+\.md)(?:#[^`]*)?`", text):
            target = (skill_file.parent / ref).resolve()
            if not target.is_relative_to(skill_file.parent.resolve()) or not target.is_file():
                fail(f"invalid local reference in {skill_file.relative_to(ROOT)}: {ref}")
        if not text.startswith("---\n"):
            fail(f"missing YAML front matter: {skill_file.relative_to(ROOT)}")
            continue
        match = re.search(r"(?m)^name:\s*([^\n]+)$", text[:2000])
        description = re.search(r"(?m)^description:\s*([^\n]+)$", text[:4000])
        if not match or not description:
            fail(f"missing name/description: {skill_file.relative_to(ROOT)}")
            continue
        name = match.group(1).strip().strip('"\'')
        if skill_file.parent.parent == skills_root and name != skill_file.parent.name:
            fail(f"skill name {name!r} != directory {skill_file.parent.name!r}: {skill_file.relative_to(ROOT)}")
        if name in names:
            fail(f"duplicate skill name {name}: {names[name].relative_to(ROOT)} and {skill_file.relative_to(ROOT)}")
        names[name] = skill_file


def validate_manifest_paths() -> None:
    text = (ROOT / "V-MAX_MANIFEST.md").read_text(encoding="utf-8")
    keys = (
        "path|contract|report_schema|lesson_master_index_schema|lkb_patch_schema|"
        "task_requirement_registry|regression|request_schema|runtime_contract|bootstrap"
    )
    pattern = re.compile(rf"(?m)^\s*(?:{keys}):\s*([^\r\n]+)$")
    for raw in pattern.findall(text):
        value = raw.strip().strip('"\'')
        if value.startswith(("http://", "https://")):
            continue
        if not (ROOT / value).exists():
            fail(f"manifest path does not exist: {value}")
    for value in re.findall(r"\bpath:\s*([^,}\n]+)", text):
        value = value.strip().strip('\"\'')
        if not (ROOT / value).is_file():
            fail(f"manifest path does not exist: {value}")


def validate_manifest_module_versions() -> None:
    text = (ROOT / "V-MAX_MANIFEST.md").read_text(encoding="utf-8")
    entries = re.findall(
        r"(?m)^([a-z0-9_]+):\s*\n\s+path:\s*([^\n]+)\n\s+current_version:\s*([^\n]+)",
        text,
    )
    entries += re.findall(
        r"(?m)^([a-z0-9_]+):\s*\{\s*path:\s*([^,}]+),\s*current_version:\s*([^,}]+)\s*\}",
        text,
    )
    if not entries:
        fail("manifest contains no versioned module entries")
    for module, raw_path, expected in entries:
        path = ROOT / raw_path.strip().strip('\"\'')
        if not path.is_file():
            fail(f"manifest module file missing: {raw_path.strip()}")
            continue
        content = path.read_text(encoding="utf-8")
        found = re.search(r"(?m)^(?:版本[：:]\s*|Version:\s*|# .*?\s+v?)(\d+(?:\.\d+)+)\s*$", content)
        if not found:
            fail(f"manifest module has no declared version: {raw_path.strip()}")
        elif found.group(1) != expected.strip().strip('\"\''):
            fail(
                f"manifest version mismatch for {module}: "
                f"{expected.strip()} != {found.group(1)} in {path.relative_to(ROOT)}"
            )
    heading = re.search(r"(?m)^# V-MAX Manifest (\S+)", text)
    field = re.search(r"(?m)^vmax_manifest_version:\s*(\S+)", text)
    if not heading or not field or heading.group(1) != field.group(1):
        fail("manifest heading and vmax_manifest_version must match")


def validate_drive_id_locations() -> None:
    allowed = {
        Path("V-MAX_MANIFEST.md"),
        Path("runtime/lesson-state.md"),
        Path("skills/google-drive-lesson-archive/SKILL.md"),
    }
    # Split literals so the validator does not itself become a fourth ID store.
    ids = (
        "1AOjYwALGVNWu99b" + "-SnjBUSALEDrlReMt",
        "1q4vgqiRFbrvcMeZ7B102rY_" + "kZVF7Z4LcqR8iL8vPKmQ",
        "1d1vCEw-BzFiR_DyGYDM1f3" + "aovrKODIaA",
    )
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts or "__pycache__" in path.parts:
            continue
        relative = path.relative_to(ROOT)
        if relative in allowed:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if any(value in text for value in ids):
            fail(f"fixed Drive ID outside governance allowlist: {relative}")


def validate_removed_skill_names() -> None:
    forbidden = ("vmax-chinese-preview-worksheet", "vmax-chinese-short-writing-worksheet")
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts or path.suffix.lower() not in {".md", ".yaml", ".json"}:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for name in forbidden:
            if name in text:
                fail(f"legacy skill reference {name!r}: {path.relative_to(ROOT)}")


def validate_repository_hygiene() -> None:
    forbidden_paths = (
        Path("runtime/lessons"),
        Path("lessons"),
        Path("docs/legacy"),
    )
    for relative in forbidden_paths:
        if (ROOT / relative).exists():
            fail(f"runtime or legacy content must not be packaged: {relative}")

    forbidden_names = {
        "scenario-wrapper-migration-audit.md",
        "legacy-visual-metaphors.md",
        "legacy-art-styles.md",
    }
    for path in ROOT.rglob("*"):
        if path.is_file() and path.name in forbidden_names:
            fail(f"legacy audit/resource must not be packaged: {path.relative_to(ROOT)}")


def validate_front_door() -> None:
    launcher = ROOT / "chatgpt-work/vmax-teaching-skills/SKILL.md"
    if not launcher.is_file():
        fail("missing standalone ChatGPT Work launcher")
    elif "不要將 GitHub repository 中 `skills/` 下的其他模組逐一轉存" not in launcher.read_text(encoding="utf-8"):
        fail("ChatGPT Work launcher does not prohibit batch skill installation")

    front_door = ROOT / "skills/vmax-teaching-skills/SKILL.md"
    if not front_door.is_file():
        fail("missing canonical V-MAX front-door skill")
        return
    text = front_door.read_text(encoding="utf-8")
    required = (
        "V-MAX LOAD",
        "teacher-review-view-contract.md",
        "vmax-golden-path-executor",
        "LOAD_RECEIPT_MISSING",
    )
    for marker in required:
        if marker not in text:
            fail(f"front-door skill missing guard: {marker}")

    orchestrator = (ROOT / "skills/vmax-course-orchestrator/SKILL.md").read_text(encoding="utf-8")
    if "V-MAX_FRONT_DOOR_REQUIRED" not in orchestrator:
        fail("course orchestrator can bypass canonical front door")

def main() -> int:
    validate_versions()
    validate_vmax_schemas()
    validate_skills()
    validate_manifest_paths()
    validate_manifest_module_versions()
    validate_drive_id_locations()
    validate_removed_skill_names()
    validate_repository_hygiene()
    validate_front_door()
    if ERRORS:
        for error in ERRORS:
            print(f"ERROR: {error}")
        return 1
    print("Repository validation passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
