"""Read-only WAM knowledge candidate dry-run. No network, DB client or writes."""
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "audit/wam-know-001/candidates.json"
SEED = ROOT / "registry.json"
SEED_COMMIT = "12510298aefac7010b3e4c40802d481c12f15fad"
SEED_BLOB = "eed4fb698fe8c9783580b9427bc683f169d4dfd8"
TAXONOMY = "wam-knowledge-taxonomy-draft-1"
KINDS = {"code", "weights", "dataset", "configuration"}
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")

def need(condition, reason):
    if not condition:
        raise ValueError(reason)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def canonical(value):
    # Local package serialization only; never a registry, revision or artifact digest.
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")

def read_json(raw):
    def pairs(items):
        result = {}
        for k, v in items:
            need(k not in result, "duplicate JSON key")
            result[k] = v
        return result
    need(len(raw) <= 1024 * 1024, "package too large")
    def invalid(value):
        raise ValueError("nonfinite JSON value")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=invalid)

def https(value):
    if not isinstance(value, str) or any(c.isspace() for c in value):
        return False
    parsed = urlsplit(value)
    return parsed.scheme == "https" and bool(parsed.hostname) and parsed.username is None and parsed.password is None

def build(raw, seed_raw):
    blob = hashlib.sha1(b"blob " + str(len(seed_raw)).encode("ascii") + b"\x00" + seed_raw).hexdigest()
    need(blob == SEED_BLOB, "seed drift: stop and review")
    seed = read_json(seed_raw)
    package = read_json(raw)
    need(package["format"] == "wam-knowledge-candidate-audit-v1" and package["mode"] == "dry-run", "invalid mode")
    need(package["seed"] == {"commit": SEED_COMMIT, "git_blob": SEED_BLOB, "path": "registry.json"}, "seed binding mismatch")
    expected = {m["id"]: m["slug"] for m in seed["models"]}
    seen = set()
    rows = []
    for row in package["rows"]:
        p = row["payload"]
        r = row["resolution"]
        mid = row["source_row_id"]
        need(mid in expected and mid not in seen and mid == p["id"] and p["slug"] == expected[mid] and SLUG.fullmatch(p["slug"]), "identity mismatch or duplicate")
        seen.add(mid)
        need(p["source_registry_revision"] == "git:" + SEED_COMMIT, "wrong seed revision")
        need(p["admission_status"] == "candidate_only" and r["status"] == "unresolved", "no promotion allowed")
        need(all(r[k] is None for k in ("catalog_project_id", "catalog_paper_id", "match_method")), "no invented canonical match")
        need(r["family_member_key"] is None or SLUG.fullmatch(r["family_member_key"]), "bad proposed member key")
        need(r["member_key_status"] == ("unknown" if r["family_member_key"] is None else "proposed_not_reviewed"), "member not approved")
        need(re.fullmatch(r"arXiv:\d{4}\.\d{5}", p["primary_pid"]) and p["primary_url"] == "https://arxiv.org/abs/" + p["primary_pid"][6:], "bad persistent source")
        need(p["source_revision"] is None and all(https(s) for s in p["sources"]), "source pin not established or malformed")
        need(p["taxonomy"]["revision"] == TAXONOMY and p["taxonomy"]["basis"] == "curator_inferred_from_publisher_sources", "taxonomy not reviewed")
        need(p["taxonomy"]["scope"] in {"core","enabling-world-model","boundary-candidate","out-of-scope","unknown"}, "unknown scope")
        need(p["affiliation"]["review"] == "not_independently_reviewed" and p["affiliation"]["relationship"] in {"external_work","affiliated","unknown"}, "affiliation claim")
        need(p["comparability"] == {"status":"not_established","independent_execution":False,"conditions":None}, "no comparable evidence")
        slots = set()
        kinds = set()
        for a in p["artifacts"]:
            slot = (a["kind"], a["key"])
            need(slot not in slots and a["kind"] in KINDS and SLUG.fullmatch(a["key"]), "invalid or duplicate artifact slot")
            slots.add(slot)
            kinds.add(a["kind"])
            need(a["availability"] in {"unknown","reported_available","reported_unavailable","restricted"}, "invalid availability")
            need(a["observation"] in {"not_checked","metadata_page_read","license_text_read","source_report_only"}, "no binary access claim")
            need(a["locator"] is None or https(a["locator"]), "bad locator")
            need(a["availability"] != "reported_available" or a["locator"], "available without locator")
            need(a["source"] is None or https(a["source"]), "bad artifact source")
            need(a["license_declaration"] is None and a["license_source"] is None or isinstance(a["license_declaration"], str) and bool(a["license_declaration"]) and https(a["license_source"]), "license without source")
            need(a["origin_revision"] is None or re.fullmatch(r"git:[0-9a-f]{40}", a["origin_revision"]), "origin revision not pinned")
            if a["observation"] == "license_text_read":
                need(a["kind"] == "code" and a["origin_revision"] and a["license_declaration"] and re.fullmatch(r"[0-9a-f]{40}", a.get("license_git_blob", "")), "unpinned text observation")
                need(a["origin_revision"][4:] in a["license_source"], "license pin mismatch")
            need(a["declared_binary_sha256"] is None and a["observed_binary_sha256"] is None and a["license_clearance"] == "not_reviewed", "no byte digest or rights clearance")
        need(kinds == KINDS and bool(p["conflicts"]), "incomplete audit or conflicts missing")
        payload = dict(p)
        payload["family_member_key"] = r["family_member_key"]
        rows.append({"source_row_id": mid, "research_id": mid, "local_row_sha256": sha(canonical(payload)), "payload": payload, "resolution": r, "decision": "HOLD", "blockers": ["CATALOG_RESOLUTION_REQUIRED","MEMBER_IDENTITY_REVIEW_REQUIRED","SOURCE_REVISION_AND_EVIDENCE_RETENTION_REQUIRED","AUTHENTICATED_OWNER_REVIEW_REQUIRED"]})
    need(seen == set(expected), "missing seed candidate")
    rows.sort(key=lambda row: row["source_row_id"])
    return {"format":"wam-candidate-dry-run-v1","mode":"dry-run","target_site_code":"worldactionmodels","dataset_name":"wam_registry_candidates","source_registry_revision":"git:"+SEED_COMMIT,"local_package_sha256":sha(raw),"local_dataset_sha256":sha(canonical(rows)),"hash_scope":"Local dry-run bytes only, not staging importer receipts or ModelRef pins","rows":rows,"counts":{"candidates":len(rows),"unresolved":len(rows),"admitted":0,"promoted":0,"live_writes":0}}

if __name__ == "__main__":
    print(json.dumps(build(PACKAGE.read_bytes(), SEED.read_bytes()), indent=2, ensure_ascii=False))
