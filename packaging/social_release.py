"""Offline candidate packaging. Trust is supplied outside the candidate archive."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"scripts"))
from build_portable_bundle import build, TARGETS, source_inventory
from verify_portable_bundle import verify

LOCK = "1782dca95f07b882eabc76e8c1822b6c01f2e4a96bde53109f800d42964e7d67"
WORKFLOW = "core/governance/social-studies-workflow.md"
REQUIRED = ["VERSION","V-MAX_MANIFEST.md","V-MAX_BOOTSTRAP.md",
            "core/governance/shared-platform-loading-policy.md",
            "core/governance/portable-runtime-policy.md",WORKFLOW,
            "skills/vmax-social-teaching/SKILL.md","skills/vmax-social-slides/SKILL.md",
            "skills/vmax-social-teaching/references/inquiry.md",
            "skills/vmax-social-teaching/scripts/create_kahoot_xlsx.py"]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def git(folder,*args):
    return subprocess.check_output(["git","-C",str(folder),*args])


def dump(path, value):
    path.write_bytes((json.dumps(value,indent=2,ensure_ascii=False,sort_keys=True)+"\n").encode())


def trusted_file(path,digest):
    data = path.read_bytes()
    require(sha(data)==digest, "External digest mismatch: "+path.name)
    return json.loads(data)


def ref_for(subject,receipt):
    if subject=="chinese":
        return "main"
    require(subject=="social","SUBJECT_REQUIRED")
    for key in ("os","teaching"):
        pin = receipt.get("pair",{}).get(key,{}).get("commit","")
        require(re.fullmatch("[a-f0-9]{40}",pin),"BOOTSTRAP_BLOCKED: "+key)
    return receipt["pair"]["teaching"]["commit"]


def remote_read(subject,receipt,paths,fetch):
    ref = ref_for(subject,receipt)
    for path in paths:
        raw = fetch(ref,path)
        if subject=="social":
            require(sha(raw)==receipt["source"][path],"Source mismatch: "+path)
        yield path,sha(raw)


def candidate(lock_path,os_root):
    lock = trusted_file(lock_path,LOCK)
    pair = dict(repo_version=lock["teaching_repo_version"],manifest_version=lock["manifest_version"],
                social_version=lock["social_version"],workflow_sha256=lock["canonical_workflow"]["sha256_lf"])
    for key,folder in (("teaching",ROOT),("os",os_root)):
        pin = os.environ.get("VMAX_SOCIAL_"+key.upper()+"_SHA","")
        require(re.fullmatch("[a-f0-9]{40}",pin) and git(folder,"rev-parse","HEAD").decode().strip()==pin,
                "Untrusted checkout: "+key)
        require(not git(folder,"status","--porcelain"),"Dirty checkout: "+key)
        old = lock[key]["commit"]
        require(git(folder,"rev-parse",old+"^{tree}").decode().strip()==lock[key]["tree"],"Baseline tree")
        git(folder,"merge-base","--is-ancestor",old,pin)
        pair[key]=dict(commit=pin,tree=git(folder,"rev-parse","HEAD^{tree}").decode().strip())
    require(pair["teaching"]["commit"] in (os_root/"routing.py").read_text(encoding="utf8"),"OS trial pin")
    names = source_inventory(ROOT)[0]+["packaging/portable-entry.md"]
    raw = subprocess.check_output(
        ["git","cat-file","--batch"],cwd=ROOT,input="".join("HEAD:"+n+"\n" for n in names).encode())
    index = {}
    pos = 0
    for name in names:
        end = raw.index(b"\n",pos)
        size = int(raw[pos:end].split()[2])
        blob = raw[end+1:end+1+size]
        pos = end+size+2
        path = ROOT/name
        require(not path.is_symlink() and path.resolve().is_relative_to(ROOT),"Unsafe source "+name)
        require(path.read_bytes().replace(b"\r\n",b"\n")==blob.replace(b"\r\n",b"\n"),"Changed "+name)
        index[name] = sha(blob)
    require(index[WORKFLOW]==pair["workflow_sha256"],"Changed workflow")
    require((ROOT/"VERSION").read_text().strip()==pair["repo_version"],"Version mismatch")
    require((ROOT/"V-MAX_MANIFEST.md").read_text(encoding="utf8").splitlines()[0]=="# V-MAX Manifest "+pair["manifest_version"],"Manifest mismatch")
    return dict(pair=pair,source=index,required=REQUIRED,bundles={},baseline_sha256=LOCK,
                capabilities={"question_bank":"optional openpyxl 3.1.x or JSON handoff","mv":"PENDING_SOURCE"})


def unpack(path,target,receipt,directory):
    record = receipt["bundles"][target]
    require(sha(path.read_bytes())==record["zip_sha256"],"ZIP digest mismatch: "+path.name)
    prefix = "" if target=="gemini" else "vmax-chinese-teaching/"
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        require(len(names)==len(set(n.casefold() for n in names)),"Duplicate member")
        for n in names:
            require(n.startswith(prefix) and not PurePosixPath(n).is_absolute() and
                    not set(n.split("/")) & {"",".",".."} and ":" not in n and chr(92) not in n,"Unsafe member "+n)
        archive.extractall(directory)
    root = directory/prefix
    return root,verify(root,trusted=receipt,target=target)


def release(dest,lock,os_root):
    dest = dest.resolve()
    require(not any(dest.is_relative_to(p) for p in (ROOT,os_root.resolve())),"Output inside source")
    receipt = candidate(lock,os_root)
    dest.mkdir(parents=True,exist_ok=False)
    for target in TARGETS:
        launcher = ("chatgpt-work/vmax-teaching-skills/SKILL.md" if target=="chatgpt" else
                    f"launchers/vmax-teaching-skills-{target}/SKILL.md")
        with tempfile.TemporaryDirectory(dir=dest) as temp:
            root,archive = build(temp,target,pair=receipt["pair"],canonical=receipt["source"])
            manifest = root/"bundle-manifest.json"
            info = json.loads(manifest.read_bytes())
            folder = dest/target
            folder.mkdir()
            label = f"{target}-SOCIAL-2027.3.1-{info['version']}-candidate.zip"
            shutil.copyfile(archive,folder/label)
            shutil.copyfile(manifest,folder/manifest.name)
            entry = folder/"REMOTE"/Path(launcher).parent.name/"SKILL.md"
            entry.parent.mkdir(parents=True)
            entry.write_bytes(git(ROOT,"show","HEAD:"+launcher))
            receipt["bundles"][target]=dict(archive=label,zip_sha256=sha(archive.read_bytes()),
                manifest_sha256=sha(manifest.read_bytes()),files=len(info["files"])+1,
                launcher=launcher,entry=entry.relative_to(folder).as_posix(),entry_sha256=sha(entry.read_bytes()))
            with tempfile.TemporaryDirectory() as check:
                unpack(folder/label,target,receipt,Path(check))
            print(target,label,len(info["files"])+1,sha(archive.read_bytes()),flush=True)
    require(receipt["pair"]==candidate(lock,os_root)["pair"],"Checkout changed")
    path = dest/"release-receipt.json"
    dump(path,receipt)
    print("Receipt SHA256",sha(path.read_bytes()))


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action",required=True)
    pub = sub.add_parser("build")
    for arg in ("output","baseline","os-root"):
        pub.add_argument("--"+arg,type=Path,required=True)
    test = sub.add_parser("verify")
    test.add_argument("receipt",type=Path)
    test.add_argument("--sha256",required=True)
    args = parser.parse_args()
    if args.action=="build":
        release(args.output,args.baseline,args.os_root)
    else:
        trusted = trusted_file(args.receipt,args.sha256)
        ref_for("social",trusted)
        for target in TARGETS:
            folder = args.receipt.parent/target
            record = trusted["bundles"][target]
            trusted_file(folder/"bundle-manifest.json",record["manifest_sha256"])
            require(sha((folder/record["entry"]).read_bytes())==record["entry_sha256"],"Launcher mismatch")
            with tempfile.TemporaryDirectory() as tmp:
                unpack(folder/record["archive"],target,trusted,Path(tmp))
            print(target,"OFFLINE_VERIFIED")
