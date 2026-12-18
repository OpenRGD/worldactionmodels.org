"""Local documentary requirements acceptance. No remote artifact access."""
import copy
import json
import unittest
from manifest_requirements import *

class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.raw=MANIFEST.read_bytes()
        self.d=json.loads(self.raw)
        self.args=[LINEAGE.read_bytes(),REVIEW.read_bytes(),PACKAGE.read_bytes(),INPUT.read_bytes(),SEED.read_bytes()]
    def report(self,d=None):
        return verify(self.raw if d is None else json.dumps(d).encode(),*self.args)
    def plan(self,d,i=0): return d["plans"][i]
    def source(self,d,id,i=0): return next(s for s in self.plan(d,i)["sources"] if s["id"]==id)
    def item(self,d,id,i=0): return next(s for s in self.plan(d,i)["items"] if s["component"]==id)
    def result(self,id,i=0): return next(s for s in self.report()["plans"][i]["requirements"] if s["component"]==id)
    def reject(self,fn,code):
        d=copy.deepcopy(self.d)
        fn(d)
        with self.assertRaisesRegex(ValueError,"^"+code+"$"): self.report(d)
    def test_counts_hold(self):
        r=self.report()
        self.assertEqual(r,self.report())
        self.assertEqual(r["counts"],{"plans":2,"components":16,"supplements":2,"sources":28,"selected_file_refs":28,"unbound_pointer_observations":1,"ready":0,"admitted":0,"pinned_declared_hashes":2})
        self.assertFalse(r["external_artifact_bytes_verified"])
        self.assertFalse(r["actual_custody_established"])
        self.assertFalse(r["acquisition_authorized"])
        self.assertFalse(r["execution_authority"])
    def test_lineage_pin(self):
        with self.assertRaisesRegex(ValueError,"LINEAGE_DRIFT"):
            verify(self.raw,self.args[0]+b" ",*self.args[1:])
    def test_main_pointer_not_exact_pin(self):
        p=self.report()["plans"][0]
        self.assertIsNone(self.result("libero")["files"][0]["candidate_expected_sha256"])
        x=p["unbound_pointer_observations"][0]
        self.assertIsNotNone(x["declared_sha256"])
        self.assertIsNone(x["candidate_expected_sha256"])
        self.assertIsNone(x["observed_sha256"])
    def test_exact_pointers_not_verified(self):
        for f in (self.result("libero-t5")["files"][0],self.result("t5",1)["files"][0]):
            self.assertIsNotNone(f["candidate_expected_sha256"])
            self.assertIsNone(f["observed_sha256"])
            self.assertIsNone(f["exact_byte_length"])
            self.assertFalse(f["bytes_verified"])
    def test_pickle_gates(self):
        for c in ("libero","libero-t5"):
            self.assertEqual(self.result(c)["files"][0]["format_gate"],"unsafe_serialization_review_required")
    def test_git_blob_not_binary(self):
        f=self.result("code")["files"][0]
        self.assertIsNone(f["candidate_expected_sha256"])
        self.assertIsNone(f["observed_sha256"])
    def test_extra_dependency_and_conditional(self):
        self.assertEqual(self.result("base-visual-tokenizer")["phase"],"inference")
        self.assertEqual(self.result("t5-cache-miss-path")["phase"],"conditional")
        self.assertEqual(self.result("base-visual-tokenizer")["unresolved_count"],1)
    def test_parvulus_index_only(self):
        f=self.result("action-only",1)["files"][0]
        self.assertEqual(f["observation"],"hf_indexed")
        self.assertIsNone(f["revision"])
        self.assertIsNone(f["candidate_expected_sha256"])
    def test_no_promotion(self):
        self.reject(lambda d:self.plan(d).update(decision="READY"),"PLAN_SHAPE")
    def test_no_custody_flag_in_input(self):
        self.reject(lambda d:self.plan(d).update(actual_custody_established=True),"PLAN_SHAPE")
    def test_exact_coverage(self):
        self.reject(lambda d:self.plan(d)["items"].pop(),"COMPONENT_COVERAGE")
    def test_wrong_phase(self):
        self.reject(lambda d:self.item(d,"libero-train").update(phase="inference"),"COMPONENT_COVERAGE")
    def test_no_main_pointer_selection(self):
        self.reject(lambda d:self.item(d,"libero")["files"][0].update(source="checkpoint-main-pointer"),"MUTABLE_POINTER_NOT_PIN")
    def test_no_missing_unbound_observation(self):
        self.reject(lambda d:self.plan(d).update(unbound_observations=[]),"UNBOUND_COVERAGE")
    def test_no_invented_tree_digest(self):
        self.reject(lambda d:self.source(d,"libero-tree")["files"][0].update(sha256="a"*64),"UNVERIFIED_DIGEST")
    def test_xet_not_sha(self):
        self.reject(lambda d:self.source(d,"cache-pointer")["files"][0].update(sha256=self.source(d,"cache-pointer")["files"][0]["xet_hash"]),"POINTER_DIGEST")
    def test_wrong_pinned_url(self):
        self.reject(lambda d:self.source(d,"cache-pointer").update(url=self.source(d,"cache-pointer")["url"].replace(self.source(d,"cache-pointer")["revision"],"main")),"SOURCE_URL_BINDING")
    def test_no_invented_exact_size(self):
        self.reject(lambda d:self.source(d,"libero-tree")["files"][0].update(exact_byte_length=1234),"FILE_SHAPE")
    def test_no_path_traversal(self):
        self.reject(lambda d:self.source(d,"libero-tree")["files"][0].update(path="../escape"),"FILE_SHAPE")
    def test_no_extra_source_file_selection(self):
        self.reject(lambda d:self.item(d,"libero")["files"][0].update(path="other.pt"),"FILE_NOT_IN_SOURCE")
    def test_no_gated_invented_listing(self):
        self.reject(lambda d:self.source(d,"base-gate")["files"].append(dict(path="tokenizer/tokenizer.pth",size_label=None,sha256=None,xet_hash=None,git_blob=None)),"NO_INVENTED_LISTING")
    def test_no_index_revision_promotion(self):
        self.reject(lambda d:self.source(d,"parvulus-index",1).update(revision="a"*40),"SOURCE_REVISION")
    def test_no_alias_substitution(self):
        self.reject(lambda d:self.item(d,"action-only",1)["files"][0].update(path="model.safetensors"),"EXCLUDED_FILE_SELECTED")
    def test_no_auxiliary_substitution(self):
        self.reject(lambda d:self.item(d,"action-only",1)["files"][0].update(path="parvulus_auxiliary.safetensors"),"EXCLUDED_FILE_SELECTED")
    def test_no_t5_bin_substitution(self):
        self.reject(lambda d:self.item(d,"t5",1)["files"][0].update(source="t5-tree",path="pytorch_model.bin"),"EXCLUDED_FILE_SELECTED")
    def test_no_cross_license(self):
        self.reject(lambda d:self.plan(d)["rights_notes"][0].update(scope=self.source(d,"base-gate")["repository"]),"RIGHTS_SCOPE")
    def test_no_conditional_activation(self):
        self.reject(lambda d:self.plan(d)["supplements"][1].update(phase="inference"),"SUPPLEMENT_SCOPE")
    def test_no_omit_vae(self):
        self.reject(lambda d:self.plan(d)["supplements"].pop(0),"SUPPLEMENT_SCOPE")
    def test_site_boundary(self):
        self.assertFalse(any(f.name=="manifest-requirements.json" for f in (ROOT/"dist").rglob("*")))
        self.assertEqual(json.loads((ROOT/"dist/registry.json").read_bytes()),json.loads(SEED.read_bytes()))

if __name__=="__main__":
    unittest.main(verbosity=2)
