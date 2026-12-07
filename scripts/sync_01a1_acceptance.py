"""SYNC-01A.1: verify reviewed source union and published output boundary.
Historical acceptance at this candidate checkpoint, not a production authority.
No network, secrets, or database access.
"""
from pathlib import Path
import hashlib
import json

root = Path(__file__).resolve().parents[1]
def need(condition, reason):
    if not condition:
        raise AssertionError(reason)
def blob(path):
    data = path.read_bytes()
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + bytes([0]) + data).hexdigest()

manifest = json.loads((root / "docs/sync/WAM-SYNC-01A.1-pins.json").read_bytes())
need(manifest["milestone"] == "WAM-SYNC-01A.1", "Wrong checkpoint")
need(len(manifest["source_files"]) == 37, "Incomplete source union")
need(len(manifest["left_delta"]) == 10 and len(manifest["right_delta"]) == 15
     and not (set(manifest["left_delta"]) & set(manifest["right_delta"])), "Branch delta mismatch")
for path, pin in manifest["source_files"].items():
    need(blob(root / path) == pin["git_blob"], "Source blob drift: " + path)
need(len(manifest["frozen_modelref_paths"]) == 6, "Missing frozen ModelRef file")
need(all(path in manifest["source_files"] for path in manifest["frozen_modelref_paths"]), "Missing pin")
need(blob(root / "registry.json") == manifest["registry_seed_blob"], "Registry seed drift")
# Both original entrypoints are byte pinned above; npm test must precede this step.
# Build output is exact whitelist; no labs/contracts/audit fixtures or additional files served.
policy = json.loads((root / "site-policy.json").read_bytes())
need(policy["indexing"] is False, "Indexing enabled")
dist = root / "dist"
expected = {r.lstrip("/") + "index.html" for r in policy["owned_routes"]} | {"styles.css", "robots.txt", "registry.json"}
actual = {p.relative_to(dist).as_posix() for p in dist.rglob("*") if p.is_file()}
need(actual == expected, "Unexpected public build files")
need(len(policy["owned_routes"]) == 13, "Route drift")
need(json.loads((dist / "registry.json").read_bytes()) == json.loads((root / "registry.json").read_bytes()), "Publication drift")
# Explicitly run the two documentary reports against the integrated tree.
import sys
sys.path.insert(0, str(root / "scripts"))
from audit_candidates import build, PACKAGE, SEED
from identity_lab import resolve, INPUT, FIXTURE
audit = build(PACKAGE.read_bytes(), SEED.read_bytes())
identity = resolve(INPUT.read_bytes(), FIXTURE.read_bytes(), PACKAGE.read_bytes(), SEED.read_bytes())
need(audit["counts"] == {"candidates":7,"unresolved":7,"admitted":0,"promoted":0,"live_writes":0}, "Audit admission drift")
need(identity["counts"] == {"candidates":7,"admitted":0,"canonical_writes":0,"live_writes":0}, "Identity admission drift")
need(all(row["decision"] == "HOLD" for report in (audit, identity) for row in report["rows"]), "Unexpected admission decision")
print("PASS SYNC-01A.1: 37 exact inherited file pins, six frozen ModelRef files, 7/7 HOLD, 13 routes and exact public file allowlist")
