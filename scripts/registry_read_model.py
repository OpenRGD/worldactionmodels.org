"""Local read projection over reviewed registry sources, not a catalog or API.

No network, database, writes, credentials, actual artifact access or publication.
Only fixed reviewed public repository inputs; no arbitrary export ingestion.
"""
import json
import sys
from pathlib import Path
from candidate_review import blob, read_json
from lineage_review import validate as lineage_report
from acquisition_readiness import verify as readiness_report

ROOT = Path(__file__).resolve().parents[1]
# Provenance of this local view, NOT new shared contract pins or expected artifact hashes.
INPUTS = {
    "seed": ("registry.json", "eed4fb698fe8c9783580b9427bc683f169d4dfd8"),
    "audit": ("audit/wam-know-001/candidates.json", "2ba58d84cac0e82f84306198e96a76f0ec947983"),
    "identity": ("audit/wam-know-001b/identity-input.json", "e2e2751571925f6e019862faa5780b2528789793"),
    "review": ("audit/wam-know-003a/review.json", "774431b489c5862e10c6e7349aec5e4e1d4643df"),
    "lineage": ("audit/wam-know-003b/lineage.json", "e436d41cd9b8480c335984c4a6e5478480374756"),
    "manifest": ("audit/wam-know-003c/manifest-requirements.json", "d8e61b373dbed0d81b868fb6b09b61f54ae2212e"),
    "readiness": ("audit/wam-know-004a/readiness-review.json", "82fb0b6492a0eaee692b510b31adeb5162a8a205"),
    "delta": ("audit/wam-know-005a/metadata-delta.json", "dd9401f75579252d22e4e588d81c1e44084c88a2"),
    "correspondence": ("audit/wam-know-005b/distribution-correspondence.json", "b8ebf7f178eec6a94c69322a533cc1774b0d7818"),
    "fixtures": ("contracts/revision-proof-vectors.json", "cc3529870cc17cf70293706b34ab8e9c295cf277"),
}
PHASES = ("inference", "evaluation", "training_lineage", "conditional")
BASE = "25c29757901b62c238f2ddbd513edbcf30a0fca1"
SYNC = "03fa799860913c8ef772e92e17dbbb47d0f482fd"

def require(ok, code):
    if not ok:
        raise ValueError(code)

def inputs():
    return {k: (ROOT / p).read_bytes() for k, (p, _) in INPUTS.items()}

def select(row, keys):
    """Explicit UI field allowlist, not a redacted revision proof."""
    return {k: row[k] for k in keys}

def fixture_views(data):
    # Reuse the exact owner verifier and synthetic-only disclosure candidate.
    # This function is called only after independent golden source blob checking.
    sys.path.insert(0, str(ROOT / "contracts"))
    from revision_content_proof import verify, raw_digest
    from disclosure_boundary import assess_fixture, POLICY_PROFILE, CONTENT_PROFILE, PURPOSE, CHANNEL
    # Match the existing golden conformance serialization, including UTF-8.
    def raw(x):
        return json.dumps(x, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")
    require(data["synthetic"] is True, "FIXTURE_ONLY")
    cases = data["cases"]
    policy = {
        "profile": POLICY_PROFILE, "content_profile": CONTENT_PROFILE,
        "record_class": "synthetic-fixture", "recipient": "owner-fixture-lab",
        "purpose": PURPOSE, "channel": CHANNEL,
        "cases": sorted([
            {"case_id": c["name"], "expected_ref": c["expected_ref"],
             "export_sha256": c["expected_export_sha256"],
             "revision_digest": c["bundle"]["revision"]["revision_digest"]}
            for c in cases], key=lambda x: x["case_id"])
    }
    policy_raw = raw(policy)
    policy_pin = raw_digest(policy_raw)
    out = []
    for c in cases:
        bundle = raw(c["bundle"])
        receipt = assess_fixture(policy_pin, policy_raw, c["name"], "owner-fixture-lab",
                                 PURPOSE, CHANNEL, bundle)
        proof = verify(raw(c["expected_ref"]), c["expected_export_sha256"], bundle)
        require(receipt["content_membership_verified"] and proof["sealed_assertion_membership_verified"]
                and not receipt["publication_authority"] and not receipt["disclosure_authorized"]
                and not proof["execution_authority"], "FIXTURE_AUTHORITY_BOUNDARY")
        resolved = proof["resolved_model"]
        out.append({
            "case": c["name"], "model_id": resolved["model_id"],
            "model_revision": resolved["model_revision"], "registry_revision": resolved["registry_revision"],
            "revision_digest": resolved["revision_digest"], "export_sha256": receipt["export_sha256"],
            "assertion_count": receipt["assertion_count"], "membership": True,
            "predecessor_history_verified": proof["predecessor_history_verified"],
            "current_eligibility_verified": proof["current_eligibility_verified"],
            "synthetic": True,
        })
    return out

def project(raw):
    require(set(raw) == set(INPUTS), "VIEW_INPUT_SET")
    for k, (_, pin) in INPUTS.items():
        require(type(raw[k]) is bytes and blob(raw[k]) == pin, "REVIEW_INPUT_DRIFT")
    # Existing validators remain responsible for source/phase/HOLD semantics.
    lr = lineage_report(raw["lineage"], raw["review"], raw["audit"], raw["identity"], raw["seed"])
    rr = readiness_report(raw["readiness"], raw["manifest"], raw["lineage"], raw["review"],
                          raw["audit"], raw["identity"], raw["seed"])
    require(lr["counts"]["ready"] == lr["counts"]["admitted"] == 0
            and rr["counts"]["acquisition_ready"] == rr["counts"]["admitted"] == 0,
            "HOLD_BOUNDARY")
    d = {k: read_json(v) for k, v in raw.items()}
    review = {x["candidate_id"]: x for x in d["review"]["rows"]}
    lineage = {x["candidate_id"]: x for x in d["lineage"]["families"]}
    reports = {x["candidate_id"]: x for x in lr["families"]}
    plans = {(x["candidate_id"], x["profile_id"]): x for x in d["manifest"]["plans"]}
    rights = {(x["candidate_id"], x["profile_id"]): x for x in d["readiness"]["plans"]}
    details = {(x["candidate_id"], x["profile_id"]): x for x in rr["plans"]}
    pointers = {(x["candidate_id"], x["profile_id"], x["source"], x["path"]): x
                for x in d["delta"]["pointer_findings"]}

    models = []
    for m in d["seed"]["models"]:  # one identity source; never add a model from a fixture
        mid = m["id"]
        rv, ln, rp = review[mid], lineage[mid], reports[mid]
        require(rv["decision"] == rp["decision"] == "HOLD", "CANDIDATE_HOLD")
        comp = {x["id"]: x for x in ln["components"]}
        profile_defs = {x["id"]: x for x in ln["profiles"]}
        profiles = []
        for pr in rp["profiles"]:
            pid = pr["profile_id"]
            definition = profile_defs[pid]
            key = (mid, pid)
            detailed = key in details
            phase_rows = {phase: [] for phase in PHASES}
            file_views = []
            rights_views = []
            if detailed:
                plan, ready, report = plans[key], rights[key], details[key]
                for item in plan["items"] + plan["supplements"]:
                    c = comp.get(item["component"])
                    phase_rows[item["phase"]].append({
                        "id": item["component"], "role": c["role"] if c else "supplement",
                        "slot": c["slot"] if c else None,
                        "file_refs": len(item["files"]),
                        "gaps": [x["reason"] for x in item["unresolved"]],
                        "rights": next(x["rights"] for x in ready["components"]
                                       if x["phase"] == item["phase"] and x["component"] == item["component"]),
                    })
                for f in report["file_reviews"]:
                    v = select(f, ("phase", "component", "source", "repository", "revision", "path",
                                   "source_confidence", "publisher_size_label", "exact_length_metadata",
                                   "size_basis", "publisher_sha256_candidate", "rights_scope",
                                   "rights_review", "loader_gate"))
                    # Exact 005A/005B overlays: keep origin declarations separate from
                    # 004A's selected hash or an independently accepted expectation.
                    v["lf_declaration"] = None
                    x = pointers.get((mid, pid, f["source"], f["path"]))
                    if x:
                        v["lf_declaration"] = {
                            "origin_revision": x["origin"]["revision"],
                            "length": x["origin"]["declared_byte_length"],
                            "sha256": x["origin"]["declared_sha256"],
                            "basis": x["selection"]["basis"],
                        }
                        if x["id"] == "cosmos-checkpoint":
                            v["lf_declaration"]["basis"] = d["correspondence"]["cosmos"]["confidence"]
                    v["bytes_verified"] = False
                    v["expected_pin_approved"] = False
                    file_views.append(v)
                rights_views = [select(x, ("id", "label", "basis", "revision", "decision"))
                                for x in ready["rights"]]
                alternatives = [select(x, ("id", "phase", "selection")) for x in ready["alternatives"]]
            else:
                gaps = {(x["phase"], x["component_id"]): x["issues"] for x in pr["component_gaps"]}
                for phase in PHASES:
                    for cid in pr["closure"][phase]:
                        c = comp[cid]
                        phase_rows[phase].append({"id": cid, "role": c["role"], "slot": c["slot"],
                                                  "file_refs": None, "gaps": gaps[(phase, cid)], "rights": []})
                alternatives = []
            active = {x["id"] for rows in phase_rows.values() for x in rows}
            edges = [select(e, ("from", "to", "phase", "relation")) for e in ln["edges"]
                     if e["from"] in active and e["to"] in {x["id"] for x in phase_rows[e["phase"]]}]
            profiles.append({"id": pid, "kind": pr["kind"], "decision": pr["decision"],
                             "coverage": "file_requirements" if detailed else "lineage_only",
                             "note": definition["note"], "phases": phase_rows, "edges": edges,
                             "files": file_views, "rights": rights_views, "alternatives": alternatives})
        cards = select(m, ("id", "slug", "name", "year", "scope", "coupling", "substrate", "inference",
                           "summary", "sources"))
        cards.update({
            "decision": "HOLD", "admitted_revision": None, "canonical_model_ref": None,
            "paper": select(rv["paper"], ("arxiv", "observed_version", "observation")),
            "profiles": profiles,
            "slots": [{"kind": a["kind"], "key": a["key"], "baseline_slot": a["baseline_slot"],
                       "observation": a["observation"],
                       "license_label": a["license"]["label"] if a["license"] else None,
                       "license_basis": a["license"]["basis"] if a["license"] else None}
                      for a in rv["artifact_reviews"]],
            # Authored public documentary notes only. No raw export, private import,
            # source UUID or raw assertion preimages.
            "evidence": [
                dict(select(x, ("id", "kind", "revision", "observation", "note")), stage="003A")
                for x in rv["sources"]
            ] + [
                {"id": x["id"], "kind": "lineage_source", "revision": x["revision"],
                 "observation": x["kind"], "note": x["note"], "stage": "003B"}
                for x in ln["sources"]
            ],
        })
        models.append(cards)
    fixtures = fixture_views(d["fixtures"])
    counts = {
        "models": len(models), "profiles": sum(len(m["profiles"]) for m in models),
        "detailed_profiles": sum(p["coverage"] == "file_requirements" for m in models for p in m["profiles"]),
        "documentary_files": sum(len(p["files"]) for m in models for p in m["profiles"]),
        "rights_scopes": sum(len(p["rights"]) for m in models for p in m["profiles"]),
        "admitted_revisions": 0, "verified_artifact_bytes": 0, "synthetic_cases": len(fixtures),
    }
    require(counts == {"models": 7, "profiles": 15, "detailed_profiles": 2, "documentary_files": 28,
                       "rights_scopes": 11, "admitted_revisions": 0, "verified_artifact_bytes": 0,
                       "synthetic_cases": 3}, "VIEW_COVERAGE")
    return {"base": BASE, "central_checkpoint": SYNC, "review_date": d["readiness"]["review_date"],
            "models": models, "fixtures": fixtures, "counts": counts,
            "authority": {"publication": False, "acquisition": False, "execution": False}}

if __name__ == "__main__":
    try:
        # Transient view state only, passed to the renderer. Never stored in dist.
        print(json.dumps(project(inputs()), ensure_ascii=False))
    except Exception:
        print("Registry preview refused: reviewed inputs or projection invalid", file=sys.stderr)
        sys.exit(1)
