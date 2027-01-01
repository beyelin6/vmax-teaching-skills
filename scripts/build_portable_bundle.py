"""Build single-entry V-MAX bundles from a Git checkout or extracted source archive; never install automatically."""
import argparse
import hashlib
import json
import re
import subprocess
import zipfile
from pathlib import Path

from verify_portable_bundle import verify, TARGET_PROFILES

ROOT = Path(__file__).resolve().parents[1]
TARGETS = tuple(TARGET_PROFILES)
TEXT_EXT = {".md", ".py", ".json", ".yaml", ".yml", ".txt", ".ps1"}


def rewrite(text, modules):
    # Published URLs still point to the repository; only local paths are relocated.
    parts = re.split(r"(https?://[^\s<>`\"')]+)", text)
    for index in range(0, len(parts), 2):
        for old, new in modules.items():
            parts[index] = parts[index].replace(old, new)
    return "".join(parts)


# Include only published runtime trees; never sweep arbitrary local files into a zip.
RUNTIME_DIRS = {"adapters", "chatgpt-work", "core", "docs", "launchers", "runtime", "schemas", "scripts", "skills", "resources", "assets", "libraries", "tests"}
ROOT_FILES = {"AGENTS.md", "README.md", "VERSION", "V-MAX_BOOTSTRAP.md", "V-MAX_MANIFEST.md"}


def included(name):
    p = Path(name)
    if any(part.startswith(".") or part == "__pycache__" for part in p.parts):
        return False
    if p.suffix in {".pyc", ".pyo"} or name.startswith("docs/visual-validation/"):
        return False
    if p.parts[0] == "tests" and p.suffix != ".md":
        return False
    return name in ROOT_FILES or (len(p.parts) > 1 and p.parts[0] in RUNTIME_DIRS)


def source_inventory(source):
    # A ZIP extracted inside another checkout must not inherit that parent's Git metadata.
    if (source / ".git").exists():
        names = subprocess.check_output(["git", "ls-files", "-z"], cwd=source).decode().split("\0")
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=source, text=True).strip()
        dirty = bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=source))
        kind = "git"
    else:
        names = []
        def walk(folder):
            for path in sorted(folder.iterdir()):
                if path.name.startswith(".") or path.name == "__pycache__":
                    continue
                if path.is_symlink():
                    raise ValueError(f"Unsafe source: {path}")
                if path.is_dir():
                    if folder != source or path.name in RUNTIME_DIRS:
                        walk(path)
                elif path.is_file():
                    names.append(path.relative_to(source).as_posix())
        walk(source)
        commit, dirty, kind = "unknown", None, "archive"
    return sorted(n for n in names if n and included(n)), commit, dirty, kind


GEMINI_KEEP = {"core/schemas/vmax/README.md", "core/schemas/vmax/migrations/README.md",
               "V-MAX_MANIFEST.md", "V-MAX_BOOTSTRAP.md", "adapters/gemini.md",
               "docs/V-MAX_Quality_Standard.md", "docs/TEACHING_DNA.md",
               "core/ui/text-ui-system-2.md", "runtime/lesson-state.md"}
GEMINI_SKIP = {"scripts/build_portable_bundle.py", "scripts/validate_repository.py",
               "skills/traditional-chinese-font-safety/scripts/bootstrap_fonts.py",
               # Writing pipeline scripts need a local environment (browser/Pillow);
               # the skill's Gemini single-file fallback covers this target.
               "skills/writing-and-slides-architect/scripts/lint_pack.py",
               "skills/writing-and-slides-architect/scripts/render_worksheet.py",
               "skills/writing-and-slides-architect/scripts/package_outputs.py",
               "skills/writing-and-slides-architect/scripts/export_editable_deck.py"}


def gemini_groups(names):
    groups = {}
    for name in names:
        if name.endswith(".example.json"):
            # Schema examples are reference-only; compact them losslessly
            # into one anchored reference file to stay within file budget.
            folder = str(Path(name).parent).replace("\\", "/")
            groups.setdefault(folder + "/BUNDLE_REFERENCE.md", []).append(name)
            continue
        if not name.endswith(".md") or name in GEMINI_KEEP:
            continue
        if name.startswith("skills/") and name.endswith("/SKILL.md"):
            continue
        top, *parts = name.split("/")
        if top == "core" and parts[0] == "governance":
            top += "/" + parts[0]
        elif top not in {"core", "skills", "schemas", "libraries", "tests"}:
            top = "guides"
        groups.setdefault(top + "/BUNDLE_REFERENCE.md", []).append(name)
    return groups


def gemini_rewrite(text, name, paths):
    # Replace each original reference once, including module-local links.
    mapping = dict(paths)
    if name.startswith("skills/"):
        folder = "/".join(name.split("/")[:2]) + "/"
        mapping.update({key[len(folder):]: val for key, val in paths.items()
                        if key.startswith(folder) and not key.endswith("/SKILL.md")})
    pattern = r"https?://[^\s<>`\")']+|(?<![\w/{.-])(?:" + "|".join(map(re.escape, mapping)) + r")(?![\w./-])"
    return re.sub(pattern, lambda match: mapping.get(match[0], match[0]), text)


def build(output, target, source=ROOT):
    source, output = Path(source).resolve(), Path(output).resolve()
    if target not in TARGETS:
        raise ValueError("Unsupported target")
    if output == source or source in output.parents:
        raise ValueError("Build outside the source repository")
    names, commit, dirty, kind = source_inventory(source)
    profile = TARGET_PROFILES[target]
    excluded = [
        n for n in names
        if (profile["compact_markdown"] and n.endswith("/agents/openai.yaml"))
        or (target in {"gemini", "claude"} and Path(n).suffix == ".ps1")
        or (target == "gemini" and n in GEMINI_SKIP)
    ]
    names = [n for n in names if n not in excluded]
    groups = gemini_groups(names) if target == "gemini" else {}
    if target == "claude":
        for folder in ("schemas", "core/governance", "core/visual", "core/director", "core/pedagogy", "core/presentation", "core/character", "core/quality", "core/schemas/vmax/migrations", "tests"):
            members = [n for n in names if str(Path(n).parent).replace("\\", "/") == folder and n.endswith(".md")]
            if members:
                groups[folder + "/BUNDLE_REFERENCE.md"] = members
        # Other platforms' adapters are handoff reference only in this bundle;
        # keep adapters/claude.md at its own path.
        adapters = [n for n in names if str(Path(n).parent).replace("\\", "/") == "adapters"
                    and n.endswith(".md") and n != "adapters/claude.md"]
        if adapters:
            groups["adapters/BUNDLE_REFERENCE.md"] = adapters
    def anchor(name):
        if target == "gemini":
            return "ref-" + hashlib.sha256(name.encode()).hexdigest()[:16]
        return "ref-" + Path(name).stem

    relocated = {n: dest + "#" + anchor(n) for dest, members in groups.items() for n in members}
    root = output / target / "vmax-chinese-teaching"
    root.mkdir(parents=True, exist_ok=False)
    modules = {n: n[:-8] + "MODULE.md" for n in names if n.endswith("/SKILL.md")}
    destinations = dict(modules)
    if target == "gemini":
        destinations["VERSION"] = "VERSION.txt"
    sections = {}
    for name in names:
        path = source / name
        if path.is_symlink() or not path.resolve().is_relative_to(source):
            raise ValueError(f"Unsafe source: {name}")
        dest = root / destinations.get(name, name)
        dest.parent.mkdir(parents=True, exist_ok=True)
        content = path.read_bytes()
        if path.suffix in TEXT_EXT:
            text = content.decode("utf-8")
            if target == "gemini" and path.suffix == ".md":
                text = gemini_rewrite(text, name, {**destinations, **relocated})
                if name == "skills/traditional-chinese-font-safety/SKILL.md":
                    text = text.replace("先執行 `scripts/bootstrap_fonts.py`，只從官方白名單來源取得。",
                                        "本離線包不含連網下載腳本，請使用已提供的合規字型；缺少字型時依下列備援與阻擋規則處理。")
            else:
                text = rewrite(text, modules)
            if target == "claude" and path.suffix == ".md":
                text = rewrite(text, relocated)
            content = text.replace("\r\n", "\n").encode("utf-8")
        if name in relocated:
            sections[name] = content.decode("utf-8")
        else:
            dest.write_bytes(content)
    for destination, members in groups.items():
        parts = [f"# {target.title()} bundle reference\n\n只按目前任務讀取指定章節；不要整份預載。#ref-… 是章節定位，不是檔名的一部分。\n"]
        parts += [f"- [{Path(n).stem}](#{anchor(n)})" for n in members]
        for n in members:
            parts.append(f'\n<a id="{anchor(n)}"></a>\n<!-- BEGIN {n} -->\n' + sections[n] + f'\n<!-- END {n} -->\n')
        dest = root / destination
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes("\n".join(parts).encode("utf-8"))
    entry = (source / "packaging/portable-entry.md").read_text(encoding="utf-8").replace("{target}", target)
    if target == "gemini":
        entry = gemini_rewrite(entry, "", {**destinations, **relocated})
        entry += "\n## Gemini Skills 離線快照\n\n使用本包 VERSION.txt 與本機模組，忽略其他平台及遠端入口的安裝說明。BUNDLE_REFERENCE.md 後的 #ref-… 是章節定位，開啟檔案後搜尋對應錨點，按需讀取。原始路徑或相對連結無法直接開啟時，查 bundle-manifest.json 的 relocated_references；技能內相對路徑先補 skills/技能名稱/。不執行建包、同步或連網下載字型腳本。工具不可用時依能力限制交接，不假稱已驗證。\n"
    else:
        entry = rewrite(rewrite(entry, modules), relocated)
    if target == "claude":
        entry += "\n## Claude 上傳包範圍\n\n本包保留全部教學模組，包含四學、平板、決策與教學記憶；未停用任何教學功能。只移除 OpenAI 專用 agents/openai.yaml（不在 Claude 註冊 OpenAI 入口）與 PowerShell 同步腳本。schemas、tests、其他平台 adapter 與部分 core 純 Markdown 文件合併至各目錄 BUNDLE_REFERENCE.md；引用中的 #ref-… 指章節，讀取檔名時先去掉 # 後段，再搜尋對應錨點／標記，只讀該節。原始路徑對照與逐節 hash 見 bundle-manifest.json 的 relocated_references。JSON schema 與執行脚本不搬移。\n\n其他平台 adapter、launcher 僅作共用規則引用／交接參考，不是本包安裝入口，不切換本包 BUNDLED 快照。保留品質文件及被引用的回歸案例。Windows 同步工具不在本包內；需要外部平台能力時依實際工具交接，不假稱已執行。\n"
    (root / "SKILL.md").write_bytes(entry.encode("utf-8"))
    version = (root / destinations.get("VERSION", "VERSION")).read_text().strip()
    info = {
        "target_profile": profile,
        "excluded_files": excluded,
        "relocated_references": {n: {"destination": dest, "content_sha256": hashlib.sha256(sections[n].encode("utf-8")).hexdigest()} for n, dest in relocated.items()},
        "format_version": 1, "target": target, "version": version,
        "source_commit": commit,
        "source_dirty": dirty,
        "source_kind": kind,
        "verification_scope": "Packaged file integrity and module references, not live platform behavior",
        "files": {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in sorted(root.rglob("*")) if p.is_file()},
    }
    (root / "bundle-manifest.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    verify(root)
    archive = root.parent / f"vmax-chinese-teaching-{target}-{version}.zip"
    with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_DEFLATED) as bundle:
        for p in sorted(root.rglob("*")):
            if p.is_file():
                bundle.write(p, p.relative_to(root if target == "gemini" else root.parent).as_posix())
    return root, archive


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--target", choices=TARGETS + ("all",), default="all")
    args = parser.parse_args()
    for target in TARGETS if args.target == "all" else (args.target,):
        _, archive = build(args.output, target)
        print(archive)
