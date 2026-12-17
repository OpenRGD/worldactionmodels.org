"""Run current audit tests with an isolated historical registry renderer.

The current site must never ship registry.json. The ten unchanged audit
modules require that file. Keep their positive seed checks, the immutable
SYNC-01A.1 replay and current public validation as distinct obligations.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from test_historical_acceptance import ROOT, PINS, blob, need

SUITES = (
    "candidate_audit", "identity_lab", "candidate_review", "lineage_review",
    "manifest_requirements", "acquisition_readiness", "offline_acceptance_design",
    "acquisition_blocker_handoff", "immutable_source_delta", "distribution_correspondence",
)
MODULES = (
    "audit_candidates", "identity_lab", "candidate_review", "lineage_review",
    "manifest_requirements", "acquisition_readiness",
)
RECORDS = (
    "001/candidates", "001b/catalog.synthetic", "001b/identity-input", "003a/review",
    "003b/lineage", "003c/manifest-requirements", "004a/readiness-review",
    "004b/acceptance-design", "004c/blocker-register", "005a/metadata-delta",
    "005b/distribution-correspondence",
)


def public_state():
    root = ROOT / "dist"
    need(root.is_dir() and not root.is_symlink(), "Build the current public site first")
    files = {}
    for path in root.rglob("*"):
        need(not path.is_symlink(), "Unexpected public symlink")
        if path.is_file():
            files[path.relative_to(root).as_posix()] = blob(path)
    need("index.html" in files and "registry.json" not in files, "Public registry boundary")
    return files


def main():
    before = public_state()
    env = dict(os.environ)
    for k in ("VERCEL_ENV", "VERCEL_GIT_COMMIT_REF", "WAM_INDEXNOW_KEY", "PYTHONPATH"):
        env.pop(k, None)
    env.update(GIT_NO_LAZY_FETCH="1", GIT_NO_REPLACE_OBJECTS="1",
               GIT_ALLOW_PROTOCOL="", GIT_TERMINAL_PROMPT="0", PYTHONDONTWRITEBYTECODE="1")
    need(blob(ROOT / PINS) == "80f844833da91c7907dc22c961c130a5f27828db", "Historical manifest drift")
    manifest = json.loads((ROOT / PINS).read_bytes())
    need(blob(ROOT / "registry.json") == manifest["registry_seed_blob"], "Current seed drift")
    with tempfile.TemporaryDirectory(prefix="wam-audit-") as tmp:
        work = Path(tmp)
        # Only the two renderer inputs come from retained Git objects.
        for name in ("build.mjs", "site.mjs"):
            oid = manifest["source_files"][name]["git_blob"]
            raw = subprocess.run(["git", "cat-file", "blob", oid], cwd=ROOT, env=env,
                                 check=True, stdout=subprocess.PIPE, timeout=15).stdout
            (work / name).write_bytes(raw)
            need(blob(work / name) == oid, "Historical renderer drift")
        inputs = ["registry.json"]
        inputs += ["scripts/" + m + ".py" for m in MODULES]
        inputs += ["scripts/test_" + t + ".py" for t in SUITES]
        inputs += ["audit/wam-know-" + f + ".json" for f in RECORDS]
        for name in inputs:
            source = ROOT / name
            need(source.resolve(strict=True) == source and source.is_file(), "Unsafe audit source")
            path = work / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(source.read_bytes())
        subprocess.run(["node", "build.mjs"], cwd=work, env=env, check=True, timeout=30)
        need(len(list((work / "dist").rglob("index.html"))) == 13, "Audit build drift")
        for suite in SUITES:
            print("Current audit:", suite, flush=True)
            subprocess.run([sys.executable, "-B", "-X", "utf8", "scripts/test_" + suite + ".py"],
                           cwd=work, env=env, check=True, timeout=60)
    need(before == public_state(), "Current public dist changed during audit")
    print("PASS ten current registry suites, disposable renderer, public output unchanged")


if __name__ == "__main__":
    main()
