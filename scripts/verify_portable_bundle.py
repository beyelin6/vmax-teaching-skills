"""Verify bundle bytes and internal module references; no network or dependencies."""
import os
import argparse
import hashlib
import json
import re
from pathlib import Path


# Gemini Apps: https://support.google.com/gemini/answer/18977944
TARGET_PROFILES = {
    "claude": {"max_files": 200, "build_budget": 190, "compact_markdown": True},
    "chatgpt": {"max_files": None, "build_budget": None, "compact_markdown": False},
    "antigravity": {"max_files": None, "build_budget": None, "compact_markdown": False},
    "gemini": {"max_files": 100, "build_budget": 90, "compact_markdown": True},
    "codex": {"max_files": None, "build_budget": None, "compact_markdown": False},
}


def verify_gemini(root, files, version):
    # Conservative subset of the supported plain-text formats used by this project.
    if any(Path(n).suffix not in {".md", ".py", ".txt", ".json", ".yaml", ".yml"} for n in files):
        raise ValueError("Unsupported Gemini file type")
    if sum(p.stat().st_size for p in root.rglob("*") if p.is_file()) >= 100_000_000:
        raise ValueError("Gemini upload exceeds size budget")
    entry = root / "SKILL.md"
    if entry.stat().st_size >= 10_000_000:
        raise ValueError("Gemini SKILL.md exceeds size budget")
    header = re.fullmatch(
        r"---\nname: ([a-z0-9]+(?:-[a-z0-9]+)*)\ndescription: ([^\n]+)\n---\n(.+)",
        entry.read_text(encoding="utf-8"), re.S)
    if (not header or len(header[1]) > 64 or not header[2].strip() or len(header[2]) > 1024
            or not header[3].strip() or ": " in header[2]):
        raise ValueError("Invalid Gemini entry or frontmatter")
    if (root / "VERSION.txt").read_text().strip() != version:
        raise ValueError("Gemini version mismatch")


LOCK = "63dd89aa04922367517fd62c3bbd14d17cfa8585b2f38a431243107e1f3b6e50"
WORKFLOW = "core/governance/social-studies-workflow.md"
REQUIRED = ["VERSION","V-MAX_MANIFEST.md","V-MAX_BOOTSTRAP.md",
            "core/governance/shared-platform-loading-policy.md",
            "core/governance/portable-runtime-policy.md",WORKFLOW,
            "skills/vmax-social-teaching/SKILL.md","skills/vmax-social-slides/SKILL.md",
            "skills/vmax-social-teaching/references/inquiry.md",
            "skills/vmax-social-teaching/scripts/create_kahoot_xlsx.py"]


def require(ok,message):
    if not ok:
        raise ValueError(message)


def safe(name):
    return isinstance(name,str) and not re.search(r"[:\\#\x00-\x1f]",name) and not set(name.split("/")) & {"",".",".."}


def unique(items):
    result=dict(items)
    require(len(items)==len(result),"Duplicate JSON key")
    return result


def digest(data):
    return hashlib.sha256(data).hexdigest()


def index_hash(index):
    return digest(json.dumps(index,sort_keys=True,separators=(",",":")).encode())


class Receipt:
    """An immutable snapshot checked against independent operator pins before use."""
    __slots__ = ("_data","target","sha256")

    def __init__(self,path,expected,target):
        require(target in TARGET_PROFILES and re.fullmatch("[0-9a-f]{64}",expected or ""),"Missing target or digest")
        data=Path(path).read_bytes()
        require(digest(data)==expected,"External receipt digest mismatch")
        r=json.loads(data,object_pairs_hook=unique)
        pair=r["pair"]
        for key in ("os","teaching"):
            for field,suffix in (("commit","SHA"),("tree","TREE")):
                pin=os.getenv("VMAX_SOCIAL_"+key.upper()+"_"+suffix,"")
                require(re.fullmatch("[a-f0-9]{40}",pin) and pair[key][field]==pin,"Untrusted "+key+" "+field)
        require(r["baseline_sha256"]==LOCK and pair["repo_version"]=="0.5.16" and
                pair["manifest_version"]=="3.10.25" and pair["social_version"]=="2027.3.1" and
                pair["workflow_sha256"]=="220d9d144fd86d87c4eb7cc3a414033a294a62af5811f28cd6eaa0d499c1e0c9","Invalid versions")
        src=r["source"]
        require(index_hash(src)==os.getenv("VMAX_SOCIAL_SOURCE_SHA256") and
                all(safe(n) and re.fullmatch("[a-f0-9]{64}",h) for n,h in src.items()),"Source inventory mismatch")
        require(r["required"]==REQUIRED and set(REQUIRED)<=src.keys() and
                src[WORKFLOW]==pair["workflow_sha256"] and set(r["bundles"])==set(TARGET_PROFILES),"Missing canonical sources")
        for t,rec in r["bundles"].items():
            launcher=("chatgpt-work/vmax-teaching-skills/SKILL.md" if t=="chatgpt" else
                      f"launchers/vmax-teaching-skills-{t}/SKILL.md")
            require(rec["launcher"]==launcher and rec["entry_sha256"]==src[launcher] and
                    f"adapters/{t}.md" in src and safe(rec["archive"]) and "/" not in rec["archive"] and
                    rec["entry"]=="REMOTE/"+launcher.split("/")[1]+"/SKILL.md" and
                    rec["archive"]==f"{t}-SOCIAL-2027.3.1-0.5.16-candidate.zip" and
                    all(re.fullmatch("[a-f0-9]{64}",rec[k]) for k in ("zip_sha256","manifest_sha256")),"Invalid target "+t)
        for k,v in (("_data",data),("target",target),("sha256",expected)):
            object.__setattr__(self,k,v)

    def __setattr__(self,k,v):
        raise AttributeError("Immutable receipt")

    def __getitem__(self,k):
        return json.loads(self._data)[k]


def trusted_receipt(obj,target):
    require(type(obj) is Receipt and obj.target==target,"Validated release receipt and explicit target required")
    return obj


def verify(root, *, trusted=None, target=None):
    trusted_receipt(trusted,target)
    root=Path(root).resolve()
    path=root/"bundle-manifest.json"
    require(not path.is_symlink() and digest(path.read_bytes())==trusted["bundles"][target]["manifest_sha256"],
            "Untrusted bundle-manifest.json; affected mapping includes skills/vmax-social-teaching/MODULE.md and social slides")
    info=structure_only(root)
    pair=trusted["pair"]
    require(info.get("pair")==pair and info["target"]==target and info["source_dirty"] is False
            and info["source_commit"]==pair["teaching"]["commit"] and info["version"]==pair["repo_version"]
            and info["subjects"]==["chinese","social"],"Candidate version mismatch")
    src=trusted["source"]
    mapping=info["mapping"]
    require(set(mapping)==set(src)-set(info["excluded_files"]) and
            info["canonical_sha256"]=={k:src[k] for k in mapping},"Incomplete source mapping")
    require(set(REQUIRED+[f"adapters/{target}.md"])<=mapping.keys(),"Required mapping missing")
    for name,dest in mapping.items():
        file,anchor,section=dest.partition("#")
        require(safe(file) and file in info["files"] and
                (not anchor or info["relocated_references"][name]["destination"]==dest),"Bad mapping "+name)
        if name.startswith("skills/vmax-social-") and name.endswith("/SKILL.md"):
            require("version: "+pair["social_version"] in (root/file).read_text(encoding="utf8").splitlines(),name)
    info["verification_scope"]="OFFLINE_VERIFIED"
    return info


def structure_only(root):
    root = Path(root).resolve()
    require(not any(p.is_symlink() for p in root.rglob("*")),"Symlink disallowed")
    manifest = json.loads((root / "bundle-manifest.json").read_bytes(),object_pairs_hook=unique)
    files = manifest["files"]
    profile = TARGET_PROFILES[manifest["target"]]
    count = len([p for p in root.rglob("*") if p.is_file()])
    if profile["build_budget"] is not None and count > profile["build_budget"]:
        raise ValueError(f"Target file budget exceeded: {count} > {profile['build_budget']} (platform maximum {profile['max_files']})")
    for name, digest in files.items():
        require(safe(name),"Unsafe bundle path "+name)
        path = (root / name).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError(f"Missing or unsafe bundle file: {name}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Bundle hash mismatch: {name}")
    actual = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()
              and p != root/"bundle-manifest.json"}
    if actual != set(files):
        raise ValueError("Unlisted bundle files: "+str(actual ^ set(files)))
    if manifest["target"] == "gemini":
        verify_gemini(root, files, manifest["version"])
    for original, info in manifest.get("relocated_references", {}).items():
        filename, anchor = info["destination"].split("#", 1)
        path = (root / filename).resolve()
        if not path.is_relative_to(root) or filename not in files:
            raise ValueError("Unsafe relocated reference")
        text = path.read_text(encoding="utf-8")
        start, end = f"<!-- BEGIN {original} -->\n", f"\n<!-- END {original} -->"
        if text.count(start) != 1 or text.count(end) != 1 or f'id="{anchor}"' not in text:
            raise ValueError(f"Missing reference section: {original}")
        content = text.split(start, 1)[1].split(end, 1)[0]
        if hashlib.sha256(content.encode("utf-8")).hexdigest() != info["content_sha256"]:
            raise ValueError(f"Reference section hash mismatch: {original}")
    entries = list(root.rglob("SKILL.md"))
    if entries != [root / "SKILL.md"]:
        raise ValueError("Bundle must expose exactly one SKILL.md")
    entry = (root / "SKILL.md").read_text(encoding="utf-8")
    name = re.search(r"^name: (.+)$", entry, re.M).group(1)
    expected_name = "vmax-chinese-teaching" if manifest["target"] == "gemini" else root.name
    if expected_name != name:
        raise ValueError("Skill folder/name mismatch")
    for path in root.rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        for filename, anchor in re.findall(r"([\w/-]+/BUNDLE_REFERENCE\.md)#(ref-[\w-]+)", text):
            dest = root / filename.lstrip("/")
            if not dest.is_file() or f'id="{anchor}"' not in dest.read_text(encoding="utf-8"):
                raise ValueError(f"Missing reference anchor: {filename}#{anchor}")
        for ref in re.findall(r"(?:skills|chatgpt-work)/[\w-]+/MODULE\.md", text):
            if not (root / ref).is_file():
                raise ValueError(f"Missing module reference {ref} in {path.name}")
    manifest["verification_scope"]="STRUCTURE_ONLY"
    return manifest


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("root",type=Path)
    parser.add_argument("--structure-only",action="store_true")
    parser.add_argument("--receipt",type=Path)
    parser.add_argument("--sha256")
    parser.add_argument("--target",choices=TARGET_PROFILES)
    args=parser.parse_args()
    if args.receipt or args.sha256 or args.target:
        if args.structure_only or not all((args.receipt,args.sha256,args.target)):
            parser.error("Supply receipt, digest and target together")
        info=verify(args.root,trusted=Receipt(args.receipt,args.sha256,args.target),target=args.target)
    else:
        info=structure_only(args.root)
        if not args.structure_only and ("social" in info.get("subjects",[]) or info.get("pair") or
                any(args.root.rglob("vmax-social-*")) or "SOCIAL" in (args.root/"SKILL.md").read_text(encoding="utf8")):
            parser.error("STRUCTURE_ONLY: social modules require external receipt, digest and target")
    print(info["verification_scope"],info["target"],info["version"])
