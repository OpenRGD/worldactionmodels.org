"""Documentary delta acceptance; not proof of external scientific facts."""
import copy
import json
import unittest
from candidate_review import *

class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.raw=REVIEW.read_bytes()
        self.a=PACKAGE.read_bytes()
        self.i=INPUT.read_bytes()
        self.s=SEED.read_bytes()
        self.d=json.loads(self.raw)
    def row(self,d,id):
        return next(r for r in d["rows"] if r["candidate_id"]=="wam:"+id)
    def art(self,d,id,kind,key):
        return next(a for a in self.row(d,id)["artifact_reviews"] if a["kind"]==kind and a["key"]==key)
    def report(self,d=None):
        return verify(self.raw if d is None else json.dumps(d).encode(),self.a,self.i,self.s)
    def reject(self,change,code):
        d=copy.deepcopy(self.d)
        change(d)
        with self.assertRaisesRegex(ValueError,"^"+code+"$"):
            self.report(d)
    def test_exact_baseline_and_counts(self):
        out=self.report()
        self.assertEqual(out,self.report())
        self.assertEqual(out["counts"],{"candidates":7,"nodes":50,"baseline_artifacts":36,"additional_artifacts":6,"sources":54,"papers_refreshed":6,"pinned_license_texts":6,"admitted":0})
        self.assertTrue(all(r["decision"]=="HOLD" for r in out["rows"]))
        self.assertFalse(out["publication_authority"])
    def test_baseline_drift(self):
        with self.assertRaisesRegex(ValueError,"BASELINE_DRIFT"):
            verify(self.raw,self.a+b" ",self.i,self.s)
    def test_no_promotion(self):
        self.reject(lambda d:self.row(d,"unipi").update(decision="ADMIT"),"NO_AUTHORITY")
    def test_no_canonical_uuid(self):
        self.reject(lambda d:self.row(d,"unipi").update(catalog_project_id="fixture"),"NO_AUTHORITY")
    def test_no_member_assignment(self):
        self.reject(lambda d:self.row(d,"vpp").update(approved_member_key="original-method"),"NO_AUTHORITY")
    def test_unknown_paper_not_promoted(self):
        self.reject(lambda d:self.row(d,"parvulus")["paper"].update(observed_version=1),"UNKNOWN_PAPER")
    def test_no_paper_id_substitution(self):
        self.reject(lambda d:self.row(d,"vpp")["paper"].update(arxiv="2610.10270"),"PAPER_ID")
    def test_missing_node(self):
        self.reject(lambda d:self.row(d,"vpp")["node_reviews"].pop(),"NODE_COVERAGE")
    def test_related_work_not_member(self):
        self.reject(lambda d:self.row(d,"unipi")["node_reviews"][1].update(decision="retain_candidate"),"NODE_BOUNDARY")
    def test_missing_artifact(self):
        self.reject(lambda d:self.row(d,"unipi")["artifact_reviews"].pop(),"ARTIFACT_COVERAGE")
    def test_duplicate_slot(self):
        self.reject(lambda d:self.row(d,"vpp")["artifact_reviews"].append(self.row(d,"vpp")["artifact_reviews"][0]),"ARTIFACT_DUPLICATE")
    def test_unrelated_new_slot(self):
        self.reject(lambda d:self.art(d,"vpp","weights","svd-robot").update(node_key="vpp2"),"NEW_ARTIFACT_NODE")
    def test_no_byte_hash(self):
        self.reject(lambda d:self.art(d,"vpp","weights","svd-robot").update(observed_binary_sha256="sha256:"+"a"*64),"NO_BYTE_OR_RIGHTS_CLAIM")
    def test_no_clearance(self):
        self.reject(lambda d:self.art(d,"dreamzero","weights","agibot").update(rights_clearance="cleared"),"NO_BYTE_OR_RIGHTS_CLAIM")
    def test_cross_checkpoint_license(self):
        def fn(d):
            a=self.art(d,"dreamzero","weights","droid")
            a["evidence"].append("agibot-card")
            a["license"]={"label":"Apache-2.0","basis":"mutable_card_declaration","source":"agibot-card"}
        self.reject(fn,"LICENSE_SCOPE")
    def test_code_license_not_weights(self):
        def fn(d):
            a=self.art(d,"dreamzero","weights","droid")
            a["evidence"].append("code-license")
            a["license"]={"label":"Apache-2.0","basis":"pinned_license_text","source":"code-license"}
        self.reject(fn,"LICENSE_SCOPE")
    def test_dataset_license_not_model(self):
        def fn(d):
            a=self.art(d,"dreamdojo","weights","collection")
            a["evidence"].append("gr1-data")
            a["license"]={"label":"CC-BY-NC-4.0","basis":"mutable_card_declaration","source":"gr1-data"}
        self.reject(fn,"LICENSE_SCOPE")
    def test_head_link_not_license_content(self):
        def fn(d):
            a=self.art(d,"dreamzero","weights","droid")
            a["license"]["source"]="droid-head"
        self.reject(fn,"LICENSE_SCOPE")
    def test_unavailable_card_not_current_license(self):
        def fn(d):
            a=self.art(d,"parvulus","weights","action-only")
            a["license"]={"label":"Apache-2.0","basis":"mutable_card_declaration","source":"card-unavailable"}
        self.reject(fn,"LICENSE_SCOPE")
    def test_missing_source(self):
        self.reject(lambda d:self.art(d,"dreamdojo","dataset","gr1-post-training")["evidence"].append("unknown"),"EVIDENCE_REF")
    def test_head_blob_not_retrieved(self):
        self.reject(lambda d:next(s for s in self.row(d,"dreamzero")["sources"] if s["id"]=="droid-head").update(git_blob="a"*40),"HEAD_NOT_CONTENT_PIN")
    def test_mutable_card_not_pinned(self):
        self.reject(lambda d:next(s for s in self.row(d,"dreamzero")["sources"] if s["id"]=="droid-card").update(revision="git:"+"a"*40),"UNVERIFIED_PIN")
    def test_extra_authority_field(self):
        self.reject(lambda d:self.row(d,"unipi").update(owner_approved=True),"ROW_SHAPE")
    def test_prior_source_must_be_in_baseline_graph(self):
        self.reject(lambda d:next(s for s in self.row(d,"vpp")["sources"] if s["id"]=="successor-prior").update(url="https://example.invalid/not-in-baseline"),"PRIOR_SOURCE_BOUNDARY")
    def test_unretrieved_card_not_observed_metadata(self):
        self.reject(lambda d:self.art(d,"parvulus","weights","full").update(observation="metadata_observed"),"OBSERVATION_EVIDENCE")
    def test_reported_component_not_observed_listing(self):
        self.reject(lambda d:self.art(d,"vpp","weights","svd-robot").update(observation="listing_observed"),"OBSERVATION_EVIDENCE")
    def test_public_boundary(self):
        self.assertFalse(any(f.name=="review.json" for f in (ROOT/"dist").rglob("*")))
        # Historical builder serializes JSON without final newline. Compare the
        # published value; the source seed byte pin is verified separately.
        self.assertEqual(json.loads((ROOT/"dist/registry.json").read_bytes()),json.loads(SEED.read_bytes()))

if __name__=="__main__":
    unittest.main(verbosity=2)
