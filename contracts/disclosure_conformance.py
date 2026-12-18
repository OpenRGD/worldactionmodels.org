"""Public synthetic fixture tests; no private data and no export transport."""
import copy
import json
import unittest
from pathlib import Path
from disclosure_boundary import *

ROOT=Path(__file__).resolve().parent
CASES=json.loads((ROOT/"revision-proof-vectors.json").read_text(encoding="utf-8"))["cases"]

def raw(x):
    return json.dumps(x,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode("utf-8")

def policy():
    # Build policy from the independently pinned public golden vectors, never the received export.
    return {"profile":POLICY_PROFILE,"content_profile":CONTENT_PROFILE,"record_class":"synthetic-fixture",
        "recipient":"owner-fixture-lab","purpose":PURPOSE,"channel":CHANNEL,
        "cases":sorted([{"case_id":c["name"],"expected_ref":c["expected_ref"],
        "export_sha256":c["expected_export_sha256"],"revision_digest":c["bundle"]["revision"]["revision_digest"]}
        for c in CASES],key=lambda x:x["case_id"])}

class DisclosureTests(unittest.TestCase):
    def setUp(self):
        self.p=policy()
        self.praw=raw(self.p)
        self.pin=raw_digest(self.praw)
        self.c=copy.deepcopy(CASES[0])
        self.export=raw(self.c["bundle"])
    def assess(self,**kwargs):
        args=dict(expected_policy_sha256=self.pin,policy_json=self.praw,selected_case=self.c["name"],
            recipient="owner-fixture-lab",purpose=PURPOSE,channel=CHANNEL,export_json=self.export)
        args.update(kwargs)
        return assess_fixture(**args)
    def denied(self,code,**kw):
        with self.assertRaises(DisclosureError) as cm:
            self.assess(**kw)
        self.assertEqual(cm.exception.code,code)
    def policy_denied(self,code,mutate):
        p=copy.deepcopy(self.p)
        mutate(p)
        b=raw(p)
        self.denied(code,policy_json=b,expected_policy_sha256=raw_digest(b))
    def test_all_golden_cases(self):
        for c in CASES:
            out=self.assess(selected_case=c["name"],export_json=raw(c["bundle"]))
            self.assertTrue(out["fixture_policy_match"])
            self.assertTrue(out["content_membership_verified"])
            self.assertEqual(out["assertion_count"],len(c["bundle"]["assertions"]))
            self.assertEqual(out["export_sha256"],c["expected_export_sha256"])
    def test_no_authority_even_if_caller_controls_policy(self):
        out=self.assess()
        for k in ("trust_anchor_authenticated","owner_approval_verified","disclosure_authorized","redistribution_authorized",
                  "publication_authority","source_authenticity_verified","artifact_bytes_verified","license_clearance_verified",
                  "current_eligibility_verified","execution_authority","import_authority"):
            self.assertIs(out[k],False,k)
    def test_receipt_has_no_source_content(self):
        out=self.assess()
        self.assertNotIn("assertions",out)
        self.assertNotIn("revision",out)
        self.assertNotIn("snapshot",out)
        self.assertNotIn("example.invalid",json.dumps(out))
    def test_wrong_recipient(self):
        self.denied("DISCLOSURE_SCOPE_DENIED",recipient="private-parity-lab")
    def test_wrong_purpose(self):
        self.denied("DISCLOSURE_SCOPE_DENIED",purpose="train")
    def test_public_channel(self):
        self.denied("DISCLOSURE_SCOPE_DENIED",channel="public-web")
    def test_unknown_case(self):
        self.denied("DISCLOSURE_CASE_DENIED",selected_case="unknown")
    def test_wrong_case_bytes(self):
        self.denied("DISCLOSURE_EXPORT_PIN_MISMATCH",export_json=raw(CASES[1]["bundle"]))
    def test_missing_policy_pin(self):
        self.denied("POLICY_PIN_REQUIRED",expected_policy_sha256=None)
    def test_changed_policy_bytes(self):
        self.denied("POLICY_PIN_MISMATCH",policy_json=self.praw+b"\n")
    def test_relabel_policy_does_not_override_expected_pin(self):
        self.p["recipient"]="private-parity-lab"
        self.denied("POLICY_PIN_MISMATCH",policy_json=raw(self.p),recipient="private-parity-lab")
    def test_duplicate_case(self):
        self.policy_denied("POLICY_INVALID",lambda p:p["cases"].insert(0,p["cases"][0]))
    def test_alias_for_same_bytes(self):
        def mutate(p):
            x=copy.deepcopy(p["cases"][0])
            x["case_id"]="aaa"
            p["cases"].insert(0,x)
        self.policy_denied("POLICY_INVALID",mutate)
    def test_unsorted_cases(self):
        self.policy_denied("POLICY_INVALID",lambda p:p["cases"].reverse())
    def test_real_model_ref(self):
        def mutate(p):
            p["cases"][0]["expected_ref"].update(model_id="wam:real",canonical_url="https://worldactionmodels.org/models/real/")
        self.policy_denied("POLICY_INVALID",mutate)
    def test_real_record_class(self):
        self.policy_denied("POLICY_INVALID",lambda p:p.update(record_class="actual"))
    def test_extra_policy_field(self):
        self.policy_denied("POLICY_INVALID",lambda p:p.update(reviewer="invented"))
    def test_duplicate_policy_key(self):
        b=self.praw.replace(b'"profile":',b'"profile":"fake","profile":',1)
        self.denied("POLICY_INVALID",policy_json=b,expected_policy_sha256=raw_digest(b))
    def test_policy_size_bound(self):
        b=b" "*(MAX_POLICY_BYTES+1)
        self.denied("POLICY_INVALID",policy_json=b,expected_policy_sha256=raw_digest(b))
    def test_no_redaction_under_same_commitment(self):
        self.c["bundle"]["revision"]["architecture_summary"]="redacted"
        self.denied("DISCLOSURE_EXPORT_PIN_MISMATCH",export_json=raw(self.c["bundle"]))
    def test_fixture_label_does_not_allow_private_text(self):
        self.c["bundle"]["revision"]["architecture_summary"]="unapproved text inside fixture-shaped payload"
        self.denied("DISCLOSURE_EXPORT_PIN_MISMATCH",export_json=raw(self.c["bundle"]))
    def test_policy_repin_alone_cannot_bypass_content_proof(self):
        b=copy.deepcopy(self.c["bundle"])
        b["revision"]["source_locator"]="altered source"
        x=raw(b)
        for e in self.p["cases"]:
            if e["case_id"]==self.c["name"]: e["export_sha256"]=raw_digest(x)
        pb=raw(self.p)
        self.denied("CONTENT_PROOF_REVISION_DIGEST_MISMATCH",policy_json=pb,expected_policy_sha256=raw_digest(pb),export_json=x)
    def test_revision_pin_separate(self):
        for e in self.p["cases"]:
            if e["case_id"]==self.c["name"]: e["revision_digest"]="sha256:"+"a"*64
        pb=raw(self.p)
        self.denied("DISCLOSURE_REVISION_MISMATCH",policy_json=pb,expected_policy_sha256=raw_digest(pb))
    def test_unknown_and_restricted_are_not_rights(self):
        c=next(x for x in CASES if x["name"]=="successor-revision-2")
        out=self.assess(selected_case=c["name"],export_json=raw(c["bundle"]))
        self.assertFalse(out["redistribution_authorized"])
        self.assertFalse(out["artifact_bytes_verified"])
    def test_no_disclosure_files_in_dist(self):
        dist=ROOT.parent/"dist"
        self.assertTrue(dist.is_dir())
        self.assertFalse(any(f.name in {"disclosure_boundary.py","disclosure_conformance.py","DISCLOSURE-BOUNDARY-v1.md"} for f in dist.rglob("*")))

if __name__=="__main__":
    unittest.main(verbosity=2)
