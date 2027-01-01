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
from verify_portable_bundle import (Receipt, trusted_receipt, verify, safe, index_hash, REQUIRED, WORKFLOW, LOCK)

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


def ref_for(subject,receipt,*,target=None):
    if subject=="chinese":
        return "main"
    require(subject=="social","SUBJECT_REQUIRED")
    return trusted_receipt(receipt,target)["pair"]["teaching"]["commit"]


def paths_for(target):
    return [*REQUIRED, f"adapters/{target}.md"]


def remote_read(subject,receipt,paths,fetch,*,target=None):
    ref=ref_for(subject,receipt,target=target)
    require(subject=="social","Social source reader only")
    source=receipt["source"]
    names=list(paths)
    require(set(paths_for(target))<=set(names) and all(safe(n) and n in source for n in names),
            "Incomplete or unsafe source request")
    loaded=[]
    for n in names:
        raw=fetch(ref,n)
        require(sha(raw)==source[n],"Source mismatch: "+n)
        loaded.append((n,source[n]))
    return loaded


def load(subject,state,task,mode,target,receipt=None,fetch=None,archive=None,images=False):
    """One dispatch path for new work, transitions and reloads. No approval mutation."""
    previous=state.get("subject")
    subject=subject or previous
    require(subject and (not previous or previous==subject),"BLOCKED: subject conflict")
    if task in ("確認","confirm"):
        return dict(status="CONTEXT_REQUIRED",approval_granted=False)
    if subject=="natural":
        return dict(status="OUT_OF_SCOPE")
    if subject=="chinese":
        return dict(status="CHINESE_POLICY",ref="main" if mode=="REMOTE" else None)
    ref=ref_for(subject,receipt,target=target)
    require(state.get("receipt_sha256",receipt.sha256)==receipt.sha256,
            "BLOCKED: prior State needs separate compatibility approval")
    names=paths_for(target)
    trace=dict(subject=subject,mode=mode,target=target,task=task,ref=ref,
               pair=receipt["pair"],receipt_sha256=receipt.sha256,approval_granted=False)
    render = task in ("image", "repair")
    trace.update(image_capability=images is True, render_verified=False)
    if mode=="REMOTE":
        # The pinned inventory is a conservative closure, including referenced assets.
        if render and images is True:
            names = sorted(receipt["source"])
            require("skills/vmax-image-renderer/SKILL.md" in names, "BLOCKED: missing renderer")
        try:
            loaded=remote_read(subject,receipt,names,fetch,target=target)
        except (OSError,ValueError,KeyError,TypeError) as exc:
            raise ValueError("BLOCKED: "+str(exc)) from exc
        trace.update(loaded_paths=dict(loaded),status="SOURCE_VERIFIED",scope="bootstrap")
    elif mode=="BUNDLED":
        with tempfile.TemporaryDirectory() as tmp:
            root,m=unpack(archive,target,receipt,Path(tmp))
            loaded={}
            for n in names:
                dest=m["mapping"][n]
                body=(root/dest.partition("#")[0]).read_bytes()
                require(body,"Missing content "+dest)
                loaded[n]=dest
            trace.update(loaded_paths=loaded,status="OFFLINE_VERIFIED",scope="bundle")
    else:
        raise ValueError("REPOSITORY requires strict CLI")
    if render and images is True:
        trace.update(next="RENDER_READY", scope="render_dependencies")
    elif render:
        trace.update(next="IMAGE_HANDOFF_READY",render_verified=False)
    return trace


def candidate(lock_path,os_root):
    lock = trusted_file(lock_path,LOCK)
    pair = dict(repo_version=lock["teaching_repo_version"],manifest_version=lock["manifest_version"],
                social_version=lock["social_version"],workflow_sha256=lock["canonical_workflow"]["sha256_lf"])
    for key,folder in (("teaching",ROOT),("os",os_root)):
        pin = os.environ.get("VMAX_SOCIAL_"+key.upper()+"_SHA","")
        require(re.fullmatch("[a-f0-9]{40}",pin) and git(folder,"rev-parse","HEAD").decode().strip()==pin,
                "Untrusted checkout: "+key)
        require(not git(folder,"status","--porcelain"),"Dirty checkout: "+key)
        require(git(folder,"rev-parse","HEAD^{tree}").decode().strip()==os.getenv("VMAX_SOCIAL_"+key.upper()+"_TREE"),"Wrong tree")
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
    trusted_receipt(receipt,target)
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
            # The builder only creates provisional artifacts. No release verification here.
            print(target,label,len(info["files"])+1,sha(archive.read_bytes()),flush=True)
    require(receipt["pair"]==candidate(lock,os_root)["pair"],"Checkout changed")
    path = dest/"release-receipt.json"
    dump(path,receipt)
    print("STRUCTURE_ONLY; review externally",sha(path.read_bytes()),"source index",index_hash(receipt["source"]))


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action",required=True)
    pub = sub.add_parser("build")
    for arg in ("output","baseline","os-root"):
        pub.add_argument("--"+arg,type=Path,required=True)
    test = sub.add_parser("verify")
    test.add_argument("receipt",type=Path)
    test.add_argument("--sha256",required=True)
    test.add_argument("--target",choices=TARGETS,required=True)
    args = parser.parse_args()
    if args.action=="build":
        release(args.output,args.baseline,args.os_root)
    else:
        target=args.target
        trusted=Receipt(args.receipt,args.sha256,target)
        folder=args.receipt.parent/target
        record=trusted["bundles"][target]
        trusted_file(folder/"bundle-manifest.json",record["manifest_sha256"])
        require(sha((folder/record["entry"]).read_bytes())==record["entry_sha256"],"Launcher mismatch")
        with tempfile.TemporaryDirectory() as tmp:
            unpack(folder/record["archive"],target,trusted,Path(tmp))
        print(target,"OFFLINE_VERIFIED")
