"""Synthetic fixed golden vectors generated independently with Node SHA-256."""
import copy
import json
import unittest
from pathlib import Path
from revision_content_proof import *
from model_ref_resolver import snapshot_digest

HERE=Path(__file__).resolve().parent
VECTORS=json.loads((HERE/"revision-proof-vectors.json").read_text(encoding="utf-8"))
CASES=VECTORS["cases"]
def raw(x):
    return json.dumps(x,ensure_ascii=False,separators=(",",":")).encode("utf-8")

def original(i=0,required=None):
    c=CASES[i]
    return verify(raw(c["expected_ref"]),c["expected_export_sha256"],raw(c["bundle"]),required)

def changed(i=0):
    return copy.deepcopy(CASES[i])

def reseal(c):
    # For adversarial testing ONLY: recalculate every attacker-controlled commitment.
    b=c["bundle"]
    for a in b["assertions"]:
        a["artifact_ref"]=assertion_digest(a)
    b["assertions"].sort(key=lambda a:a["artifact_ref"])
    r=b["revision"]
    r["artifact_refs"]=[a["artifact_ref"] for a in b["assertions"]]
    r["revision_digest"]=revision_digest(r)
    for m in b["snapshot"]["members"]:
        if m["model_id"]==r["model_id"]:
            m["revision"]=r["revision"]
            m["revision_digest"]=r["revision_digest"]
    b["snapshot"]["registry_revision"]=snapshot_digest(b["snapshot"]["members"])

class ProofTests(unittest.TestCase):
    def fail_code(self,code,fn):
        with self.assertRaises(ProofError) as cm:
            fn()
        self.assertEqual(cm.exception.code,code)
    def mutate(self,code,fn,i=0):
        c=changed(i)
        fn(c["bundle"])
        b=raw(c["bundle"])
        # Deliberately use an updated envelope hash to isolate semantic verification.
        self.fail_code(code,lambda:verify(raw(c["expected_ref"]),raw_digest(b),b))
    def test_fixed_vectors(self):
        for i,c in enumerate(CASES):
            with self.subTest(case=c["name"]):
                self.assertEqual(raw_digest(raw(c["bundle"])),c["expected_export_sha256"])
                result=original(i)
                self.assertEqual(result["resolved_model"]["revision_digest"],c["bundle"]["revision"]["revision_digest"])
                self.assertEqual(len(result["artifact_assertions"]),len(c["bundle"]["assertions"]))
                self.assertTrue(result["sealed_assertion_membership_verified"])
    def test_independent_frame_vector(self):
        self.assertEqual(framed_sha256(VECTORS["frame"]["fields"]),VECTORS["frame"]["expected"])
        self.assertNotEqual(framed_sha256([None]),framed_sha256([""]))
        self.assertNotEqual(framed_sha256(["é"]),framed_sha256(["e\u0301"]))
        self.assertNotEqual(framed_sha256(["a","bc"]),framed_sha256(["ab","c"]))
    def test_selected_exact_assertion(self):
        a=next(x for x in CASES[0]["bundle"]["assertions"] if x["artifact_kind"]=="code")
        out=original(required=a["artifact_ref"])
        self.assertEqual(out["requested_assertion"]["declared_sha256"],a["declared_sha256"])
        self.assertNotEqual(a["artifact_ref"],a["declared_sha256"])
    def test_binary_digest_not_membership_key(self):
        a=next(x for x in CASES[0]["bundle"]["assertions"] if x["artifact_kind"]=="code")
        self.fail_code("ARTIFACT_NOT_IN_REVISION",lambda:original(required=a["declared_sha256"]))
    def test_unknown_digest_and_license(self):
        a=next(x for x in original()["artifact_assertions"] if x["artifact_kind"]=="weights")
        self.assertIsNone(a["declared_sha256"])
        self.assertIsNone(a["license_declaration"])
    def test_empty_manifest(self):
        self.assertEqual(original(2)["artifact_assertions"],[])
        self.fail_code("ARTIFACT_NOT_IN_REVISION",lambda:original(2,"sha256:"+"a"*64))
    def test_historical_and_successor(self):
        first=original(0)
        second=original(1)
        self.assertEqual(first["resolved_model"]["model_revision"],1)
        self.assertEqual(second["resolved_model"]["model_revision"],2)
        self.assertNotEqual(first["resolved_model"]["revision_digest"],second["resolved_model"]["revision_digest"])
        old=next(x["artifact_ref"] for x in first["artifact_assertions"] if x["artifact_kind"]=="code")
        self.fail_code("ARTIFACT_NOT_IN_REVISION",lambda:original(1,old))
        for kind in ("weights","dataset"):
            self.assertEqual(next(x for x in first["artifact_assertions"] if x["artifact_kind"]==kind),next(x for x in second["artifact_assertions"] if x["artifact_kind"]==kind))
    def test_historical_status_is_not_committed(self):
        # Synthetic external event; not evidence of an actual withdrawal.
        before=original(0)
        lifecycle={"revision_digest":before["resolved_model"]["revision_digest"],"status":"withdrawn","synthetic":True}
        self.assertEqual(lifecycle["status"],"withdrawn")
        self.assertEqual(original(0),before)
        self.assertFalse(before["current_eligibility_verified"])
    def test_all_authority_false(self):
        o=original()
        for k in ("predecessor_history_verified","trust_anchor_authenticated","owner_approval_verified","source_authenticity_verified","source_bytes_verified","artifact_bytes_verified","license_clearance_verified","artifact_access_verified","current_eligibility_verified","execution_authority","publication_authority","import_authority"):
            self.assertIs(o[k],False,k)
    def test_expected_pin_required(self):
        self.fail_code("EXPECTED_EXPORT_PIN_INVALID",lambda:verify(raw(CASES[0]["expected_ref"]),None,raw(CASES[0]["bundle"])))
    def test_exact_export_bytes(self):
        c=CASES[0]
        self.fail_code("EXPORT_DIGEST_MISMATCH",lambda:verify(raw(c["expected_ref"]),c["expected_export_sha256"],raw(c["bundle"])+b"\n"))
    def test_revision_text_mutation(self):
        self.mutate("REVISION_DIGEST_MISMATCH",lambda b:b["revision"].update(architecture_summary="altered"))
    def test_no_unicode_normalization(self):
        self.mutate("REVISION_DIGEST_MISMATCH",lambda b:b["revision"].update(architecture_summary="Synthetic architecture: cafe\u0301"))
    def test_revision_wrong_model(self):
        self.mutate("REVISION_REFERENCE_MISMATCH",lambda b:b["revision"].update(model_id="wam:fixture-other"))
    def test_revision_wrong_number(self):
        self.mutate("REVISION_REFERENCE_MISMATCH",lambda b:b["revision"].update(revision=2,predecessor_revision=1,predecessor_digest="sha256:"+"f"*64))
    def test_assertion_altered(self):
        self.mutate("ASSERTION_DIGEST_MISMATCH",lambda b:b["assertions"][0].update(assertion_basis="altered"))
    def test_declared_binary_altered(self):
        self.mutate("ASSERTION_DIGEST_MISMATCH",lambda b:b["assertions"][0].update(declared_sha256="sha256:"+"a"*64))
    def test_cross_model_assertion(self):
        self.mutate("ASSERTION_MODEL_MISMATCH",lambda b:b["assertions"][0].update(model_id="wam:fixture-other"))
    def test_missing_assertion(self):
        self.mutate("ASSERTION_SET_MISMATCH",lambda b:b["assertions"].pop())
    def test_extra_assertion(self):
        def fn(b):
            a=copy.deepcopy(b["assertions"][0])
            a["artifact_key"]="extra"
            a["artifact_ref"]=assertion_digest(a)
            b["assertions"].append(a)
            b["assertions"].sort(key=lambda x:x["artifact_ref"])
        self.mutate("ASSERTION_SET_MISMATCH",fn)
    def test_duplicate_slot(self):
        def fn(b):
            a=copy.deepcopy(b["assertions"][0])
            a["assertion_basis"]="different declaration for same slot"
            a["artifact_ref"]=assertion_digest(a)
            b["assertions"].append(a)
            b["assertions"].sort(key=lambda x:x["artifact_ref"])
        self.mutate("ASSERTION_SLOT_CONFLICT",fn)
    def test_unsorted_assertions(self):
        self.mutate("ASSERTION_SET_INVALID",lambda b:b["assertions"].reverse())
    def test_unsorted_refs(self):
        self.mutate("REVISION_INVALID",lambda b:b["revision"]["artifact_refs"].reverse())
    def test_duplicate_ref(self):
        self.mutate("REVISION_INVALID",lambda b:b["revision"]["artifact_refs"].append(b["revision"]["artifact_refs"][0]))
    def test_predecessor_invalid(self):
        self.mutate("REVISION_INVALID",lambda b:b["revision"].update(predecessor_revision=2),1)
    def test_no_extra_revision_fields(self):
        self.mutate("REVISION_INVALID",lambda b:b["revision"].update(recorded_at="2026-01-01"))
    def test_no_status_in_export(self):
        self.mutate("EXPORT_INVALID",lambda b:b.update(current_eligibility=True))
    def test_no_partial_license(self):
        self.mutate("ASSERTION_INVALID",lambda b:b["assertions"][0].update(license_statement="MIT"))
    def test_no_real_locator(self):
        self.mutate("ASSERTION_INVALID",lambda b:b["assertions"][0].update(source_uri="https://github.com/example/example"))
    def test_no_query_locator(self):
        self.mutate("ASSERTION_INVALID",lambda b:b["assertions"][0].update(source_uri="https://example.invalid/fixture?secret=1"))
    def test_no_surrogate(self):
        c=changed()
        c["bundle"]["revision"]["architecture_summary"]="\ud800"
        b=json_bytes(c["bundle"])
        self.fail_code("REVISION_INVALID",lambda:verify(raw(c["expected_ref"]),raw_digest(b),b))
    def test_no_nul(self):
        self.mutate("REVISION_INVALID",lambda b:b["revision"].update(architecture_summary="a\x00b"))
    def test_no_boolean_revision(self):
        self.mutate("REVISION_INVALID",lambda b:b["revision"].update(revision=True))
    def test_no_duplicate_json_keys(self):
        c=CASES[0]
        b=raw(c["bundle"]).replace(b'"profile":',b'"profile":"forged","profile":',1)
        self.fail_code("EXPORT_INVALID",lambda:verify(raw(c["expected_ref"]),raw_digest(b),b))
    def test_no_float_json(self):
        c=CASES[0]
        b=raw(c["bundle"]).replace(b'"revision":1',b'"revision":1.0',1)
        self.fail_code("EXPORT_INVALID",lambda:verify(raw(c["expected_ref"]),raw_digest(b),b))
    def test_no_invalid_utf8(self):
        c=CASES[0]
        b=b"\xff"+raw(c["bundle"])
        self.fail_code("EXPORT_INVALID",lambda:verify(raw(c["expected_ref"]),raw_digest(b),b))
    def test_bounded_export(self):
        c=CASES[0]
        b=b" "*(MAX_EXPORT_BYTES+1)
        self.fail_code("EXPORT_INVALID",lambda:verify(raw(c["expected_ref"]),raw_digest(b),b))
    def test_git_ref_fails_closed(self):
        c=changed()
        c["expected_ref"]["registry_revision"]="git:"+"a"*40
        self.fail_code("GIT_BINDING_REQUIRED",lambda:verify(raw(c["expected_ref"]),c["expected_export_sha256"],raw(c["bundle"])))
    def test_canonical_url_mismatch(self):
        c=changed()
        c["expected_ref"]["canonical_url"]="https://example.invalid/"
        self.fail_code("MODELREF_INVALID",lambda:verify(raw(c["expected_ref"]),c["expected_export_sha256"],raw(c["bundle"])))
    def test_wrong_expected_snapshot(self):
        c=CASES[1]
        self.fail_code("SNAPSHOT_REFERENCE_MISMATCH",lambda:verify(raw(CASES[0]["expected_ref"]),c["expected_export_sha256"],raw(c["bundle"])))
    def test_coordinated_reseal_fails_independent_snapshot_pin(self):
        c=changed()
        c["bundle"]["assertions"][0]["assertion_basis"]="attacker replacement"
        reseal(c)
        b=raw(c["bundle"])
        self.fail_code("SNAPSHOT_REFERENCE_MISMATCH",lambda:verify(raw(c["expected_ref"]),raw_digest(b),b))
    def test_attacker_controls_both_pins_no_authority(self):
        c=changed()
        c["bundle"]["assertions"][0]["assertion_basis"]="attacker replacement"
        reseal(c)
        c["expected_ref"]["registry_revision"]=c["bundle"]["snapshot"]["registry_revision"]
        b=raw(c["bundle"])
        o=verify(raw(c["expected_ref"]),raw_digest(b),b)
        self.assertTrue(o["sealed_assertion_membership_verified"])
        self.assertFalse(o["trust_anchor_authenticated"])
        self.assertFalse(o["owner_approval_verified"])
    def test_real_model_rejected_even_with_matching_snapshot(self):
        c=changed()
        b=c["bundle"]
        m=b["snapshot"]["members"][1]
        m["model_id"]="wam:real-model"
        b["snapshot"]["registry_revision"]=snapshot_digest(b["snapshot"]["members"])
        c["expected_ref"]["registry_revision"]=b["snapshot"]["registry_revision"]
        self.fail_code("SYNTHETIC_MODEL_REQUIRED",lambda:verify(raw(c["expected_ref"]),raw_digest(raw(b)),raw(b)))
    def test_long_integer_lexeme(self):
        c=CASES[0]
        b=raw(c["bundle"]).replace(b'"revision":1',b'"revision":'+b'9'*12000,1)
        self.fail_code("EXPORT_INVALID",lambda:verify(raw(c["expected_ref"]),raw_digest(b),b))
    def test_malformed_snapshot_object(self):
        self.mutate("SNAPSHOT_INVALID",lambda b:b.update(snapshot=[]))
    def test_snapshot_member_limit(self):
        self.mutate("SNAPSHOT_INVALID",lambda b:b["snapshot"].update(members=[b["snapshot"]["members"][0]]*4097))
    def test_snapshot_member_shape(self):
        self.mutate("SNAPSHOT_INVALID",lambda b:b["snapshot"]["members"][0].update(revision_digest={"untrusted":"nested"}))
    def test_snapshot_member_tamper(self):
        self.mutate("SNAPSHOT_DIGEST_MISMATCH",lambda b:b["snapshot"]["members"][0].update(revision_digest="sha256:"+"d"*64))
    def test_recomputed_revision_not_in_snapshot(self):
        def fn(b):
            b["revision"]["source_locator"]="new location"
            b["revision"]["revision_digest"]=revision_digest(b["revision"])
        self.mutate("REVISION_REFERENCE_MISMATCH",fn)
    def test_source_revision_is_committed(self):
        self.mutate("ASSERTION_DIGEST_MISMATCH",lambda b:b["assertions"][0].update(source_revision="git:"+"a"*40))
    def test_configuration_slot(self):
        c=changed()
        b=c["bundle"]
        a=copy.deepcopy(b["assertions"][0])
        a.update(artifact_kind="configuration",artifact_key="runtime-config",catalog_dataset_id=None)
        b["assertions"].append(a)
        reseal(c)
        c["expected_ref"]["registry_revision"]=b["snapshot"]["registry_revision"]
        result=verify(raw(c["expected_ref"]),raw_digest(raw(b)),raw(b),next(x["artifact_ref"] for x in b["assertions"] if x["artifact_kind"]=="configuration"))
        self.assertEqual(result["requested_assertion"]["artifact_kind"],"configuration")
        self.assertFalse(result["execution_authority"])
    def test_maximum_assertion_set(self):
        c=changed()
        b=c["bundle"]
        a=b["assertions"][0]
        b["assertions"]=[dict(a,artifact_key="slot-"+str(i)) for i in range(MAX_ARTIFACTS)]
        reseal(c)
        c["expected_ref"]["registry_revision"]=b["snapshot"]["registry_revision"]
        o=verify(raw(c["expected_ref"]),raw_digest(raw(b)),raw(b))
        self.assertEqual(len(o["artifact_assertions"]),MAX_ARTIFACTS)
    def test_assertion_set_over_limit(self):
        self.mutate("ASSERTION_SET_INVALID",lambda b:b.update(assertions=[b["assertions"][0]]*(MAX_ARTIFACTS+1)))
    def test_revision_ref_set_over_limit(self):
        self.mutate("REVISION_INVALID",lambda b:b["revision"].update(artifact_refs=["sha256:"+format(i,"064x") for i in range(MAX_ARTIFACTS+1)]))
    def test_empty_manifest_with_extra(self):
        c=changed(2)
        b=c["bundle"]
        a=copy.deepcopy(CASES[0]["bundle"]["assertions"][0])
        a["model_id"]=b["revision"]["model_id"]
        a["artifact_ref"]=assertion_digest(a)
        b["assertions"]=[a]
        self.fail_code("ASSERTION_SET_MISMATCH",lambda:verify(raw(c["expected_ref"]),raw_digest(raw(b)),raw(b)))
    def test_no_audit_vectors_in_dist(self):
        dist=HERE.parent/"dist"
        self.assertTrue(dist.is_dir())
        self.assertFalse(any(f.name in {"revision-proof-vectors.json","revision_content_proof.py","revision-proof-golden.mjs"} for f in dist.rglob("*")))

if __name__=="__main__":
    unittest.main(verbosity=2)
