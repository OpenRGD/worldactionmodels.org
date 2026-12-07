"""Documentary acceptance only: no external files accessed or deserialized."""
import copy
import json
import unittest
from acquisition_readiness import *

class ReadinessTests(unittest.TestCase):
    def setUp(self):
        self.raw=READINESS.read_bytes()
        self.d=json.loads(self.raw)
        self.args=[MANIFEST.read_bytes(),LINEAGE.read_bytes(),REVIEW.read_bytes(),PACKAGE.read_bytes(),INPUT.read_bytes(),SEED.read_bytes()]
    def report(self,d=None): return verify(self.raw if d is None else json.dumps(d).encode(),*self.args)
    def plan(self,d,i=0): return d["plans"][i]
    def comp(self,d,id,i=0): return next(c for c in self.plan(d,i)["components"] if c["component"]==id)
    def right(self,d,id,i=0): return next(c for c in self.plan(d,i)["rights"] if c["id"]==id)
    def file(self,d,source,i=0): return next(f for f in self.plan(d,i)["file_reviews"] if f["source"]==source)
    def reject(self,fn,code):
        d=copy.deepcopy(self.d);fn(d)
        with self.assertRaisesRegex(ValueError,"^"+code+"$"): self.report(d)
    def test_counts_hold(self):
        r=self.report()
        self.assertEqual(r,self.report())
        self.assertEqual(r["counts"],{"plans":2,"phase_components":18,"file_refs":28,"git_exact_metadata_lengths":16,"pinned_publisher_sha256":2,"unbound_pointer_refreshes":1,"unknown_integer_lengths":12,"new_observations":35,"rights_scopes":11,"conditional_alternatives":1,"acquisition_ready":0,"admitted":0})
        for k in ("actual_acquisition_authority","artifact_bytes_verified","publication_authority","execution_authority"): self.assertIs(r[k],False)
        self.assertTrue(all(not p["acquisition_ready"] and not p["actual_custody_established"] and not p["loader_approved"] and not p["rights_clearance"] for p in r["plans"]))
    def test_prior_pin(self):
        with self.assertRaisesRegex(ValueError,"MANIFEST_DRIFT"):
            verify(self.raw,self.args[0]+b" ",*self.args[1:])
    def test_two_publisher_pins_only(self):
        fs=[f for p in self.report()["plans"] for f in p["file_reviews"]]
        self.assertEqual(sum(f["publisher_sha256_candidate"] is not None for f in fs),2)
        self.assertTrue(all(f["independently_approved_expected_sha256"] is None and f["observed_sha256"] is None and not f["bytes_verified"] for f in fs))
    def test_main_pointer_not_promoted(self):
        p=self.report()["plans"][0]
        self.assertIsNone(next(f for f in p["file_reviews"] if f["component"]=="libero")["publisher_sha256_candidate"])
        self.assertEqual(len(p["unbound_pointer_observations"]),1)
    def test_exact_git_sizes_not_weight_sizes(self):
        fs=[f for p in self.report()["plans"] for f in p["file_reviews"]]
        self.assertTrue(all(f["exact_length_metadata"] is None for f in fs if f["source_confidence"]!="git_text"))
        scale=next(f for f in fs if f["source"]=="scale-code")
        self.assertEqual(scale["exact_length_metadata"],395)
        self.assertIsNone(scale["observed_sha256"])
    def test_cache_alternative(self):
        p=self.report()["plans"][1]
        a=p["conditional_alternatives"][0]
        self.assertEqual(a["byte_length"],180598)
        self.assertEqual(a["selection"],"unselected")
        self.assertIsNone(a["expected_sha256"])
        self.assertTrue(any(c["component"]=="t5" and c["phase"]=="inference" for c in p["phase_requirements"]))
    def test_no_promotion(self):
        self.reject(lambda d:self.plan(d).update(decision="READY"),"PLAN_SHAPE")
    def test_no_approved_hash_input(self):
        self.reject(lambda d:self.file(d,"cache-pointer").update(independently_approved_expected_sha256="a"*64),"FILE_REVIEW_SHAPE")
    def test_no_invented_hf_size(self):
        self.reject(lambda d:self.file(d,"cache-pointer").update(exact_length_metadata=42000000),"FILE_REVIEW_SHAPE")
    def test_missing_file(self):
        self.reject(lambda d:self.plan(d)["file_reviews"].pop(),"FILE_COVERAGE")
    def test_wrong_ref(self):
        self.reject(lambda d:self.file(d,"libero-tree").update(path="other.pt"),"FILE_COVERAGE")
    def test_wrong_git_blob(self):
        self.reject(lambda d:next(x for x in self.plan(d)["git_tree"]["files"] if x["path"]=="uv.lock").update(git_blob="a"*40),"TREE_FILE_PIN")
    def test_invalid_integer_size(self):
        self.reject(lambda d:self.plan(d)["git_tree"]["files"][0].update(byte_length="395"),"TREE_FILE")
    def test_wrong_tree_revision(self):
        self.reject(lambda d:self.plan(d)["git_tree"].update(revision="a"*40),"TREE_SOURCE")
    def test_cross_scope_license(self):
        self.reject(lambda d:self.file(d,"cache-pointer").update(rights="cosmos-base"),"CROSS_SCOPE_RIGHTS")
    def test_code_license_not_policy(self):
        self.reject(lambda d:self.file(d,"cache-pointer").update(rights="cosmos-code"),"CROSS_SCOPE_RIGHTS")
    def test_approval_denied(self):
        self.reject(lambda d:self.right(d,"cosmos-policy").update(decision="approved"),"RIGHTS_SHAPE")
    def test_noncommercial_not_overridden(self):
        self.reject(lambda d:self.right(d,"cosmos-policy").update(label="Apache-2.0"),"RIGHTS_NO_UPGRADE")
    def test_index_not_pinned(self):
        self.reject(lambda d:self.right(d,"par-weights",1).update(revision="a"*40),"RIGHTS_EVIDENCE")
    def test_unavailable_not_license_source(self):
        self.reject(lambda d:self.right(d,"cosmos-policy").update(evidence=["checkpoint-page-failed","linked-nscl-text"]),"RIGHTS_EVIDENCE")
    def test_pointer_drift_not_repin(self):
        self.reject(lambda d:self.plan(d)["pointer_refresh"][0].update(sha256="a"*64),"POINTER_DRIFT_REVIEW_REQUIRED")
    def test_mutable_pointer_scope(self):
        self.reject(lambda d:self.plan(d)["pointer_refresh"][1].update(evidence="cache-refresh"),"POINTER_SCOPE")
    def test_pointer_coverage(self):
        self.reject(lambda d:self.plan(d)["pointer_refresh"].pop(),"POINTER_COVERAGE")
    def test_phase_coverage(self):
        self.reject(lambda d:self.plan(d)["components"].pop(),"PHASE_COVERAGE")
    def test_training_not_inference(self):
        self.reject(lambda d:self.comp(d,"libero-train").update(phase="inference"),"PHASE_COVERAGE")
    def test_conditional_not_activated(self):
        self.reject(lambda d:self.comp(d,"t5-cache-miss-path").update(loader="runtime_unresolved"),"PHASE_LOADER")
    def test_unsafe_loader_not_cleared(self):
        self.reject(lambda d:self.comp(d,"libero-t5").update(loader="bounded_data_validation_required"),"UNSAFE_LOADER_NOT_CLEARED")
    def test_projection_cache_not_selected(self):
        self.reject(lambda d:self.plan(d,1)["alternatives"][0].update(selection="selected"),"ALTERNATIVE_BOUNDARY")
    def test_projection_cache_not_mutated(self):
        self.reject(lambda d:self.plan(d,1)["alternatives"][0].update(git_blob="a"*40),"ALTERNATIVE_PIN")
    def test_no_remove_t5(self):
        self.reject(lambda d:self.plan(d,1)["components"].remove(self.comp(d,"t5",1)),"PHASE_COVERAGE")
    def test_public_boundary(self):
        self.assertFalse(any(f.name=="readiness-review.json" for f in (ROOT/"dist").rglob("*")))
        self.assertEqual(json.loads((ROOT/"dist/registry.json").read_bytes()),json.loads(SEED.read_bytes()))

if __name__=="__main__":
    unittest.main(verbosity=2)
