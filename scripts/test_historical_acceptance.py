"""Replay the immutable SYNC-01A.1 checkpoint in a disposable local tree.

No checkout mutation, network, CI dispatch, or publication. The archived
historical dist is never the current public dist. Missing Git objects fail.
"""
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
HISTORICAL = "6f471ea218b3f20298a243af0fa631409c6828a7"
PINS = "docs/sync/WAM-SYNC-01A.1-pins.json"
ACCEPTANCE = "scripts/sync_01a1_acceptance.py"

def need(condition, reason):
    if not condition:
        raise AssertionError(reason)

def blob(path):
    data = path.read_bytes()
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()

def extract(raw, target):
    seen = set()
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as archive:
        for member in archive:
            path = PurePosixPath(member.name)
            need(not path.is_absolute() and ".." not in path.parts
                 and path.parts and member.name not in seen
                 and (member.isfile() or member.isdir()), "Unsafe historical archive member")
            seen.add(member.name)
            dest = target.joinpath(*path.parts)
            if member.isdir():
                dest.mkdir(parents=True, exist_ok=True)
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                with archive.extractfile(member) as source, dest.open("xb") as out:
                    out.write(source.read())

def main():
    env = dict(os.environ)
    for name in ("VERCEL_ENV", "VERCEL_GIT_COMMIT_REF", "WAM_INDEXNOW_KEY"):
        env.pop(name, None)
    env.update(GIT_NO_LAZY_FETCH="1", GIT_NO_REPLACE_OBJECTS="1",
               GIT_ALLOW_PROTOCOL="", GIT_TERMINAL_PROMPT="0")
    archive = subprocess.run(
        ["git", "archive", "--format=tar", HISTORICAL],
        cwd=ROOT, env=env, check=True, stdout=subprocess.PIPE, timeout=30
    ).stdout
    with tempfile.TemporaryDirectory(prefix="wam-sync-01a1-") as directory:
        tree = Path(directory)
        extract(archive, tree)
        need(blob(tree / PINS) == "80f844833da91c7907dc22c961c130a5f27828db", "Historical manifest drift")
        need(blob(tree / ACCEPTANCE) == "93ed20cc4172b1f8f30bdcbf27f6b4f89a38d720", "Historical acceptance drift")
        manifest = json.loads((tree / PINS).read_bytes())
        need(len(manifest["source_files"]) == 37, "Historical pin count")
        need(len(manifest["frozen_modelref_paths"]) == 6, "Frozen ModelRef count")
        for path, pin in manifest["source_files"].items():
            need(blob(tree / path) == pin["git_blob"], "Historical source drift: " + path)
        # Exact historical package test entrypoint, then original acceptance.
        subprocess.run(["node", "scripts/test.mjs"], cwd=tree, env=env, check=True, timeout=120)
        subprocess.run([sys.executable, "-X", "utf8", ACCEPTANCE], cwd=tree, env=env, check=True, timeout=120)
    print("PASS historical replay in disposable context; not current public compatibility")

if __name__ == "__main__":
    main()
