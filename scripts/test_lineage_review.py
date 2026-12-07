"""Local graph tests; source truth and runtime compatibility are not tested."""
import copy
import json
import unittest
from lineage_review import *

class LineageTests(unittest.TestCase):
    def setUp(self):
        self.raw=LINEAGE.read_bytes()
        self.review=REVIEW.read_bytes()
        self.audit=PACKAGE.read_bytes()
        self.identity=INPUT.read_bytes()
        self.seed=SEED.read_bytes()
        self.d=json.loads(self.raw)
    def report(self,d=None):
        return validate(self.raw if d is None else json.dumps(d).encode(),self.review,self.audit,self.identity,self.seed)
    def family(self,d,id):
        return next(f for f in d["families"] if f["candidate_id"]=="wam:"+id)
    def component(self,d,id,c):
        return next(x for x in self.family(d,id)["components"] if x["id"]==c)
    def profile(self,d,id,p):
        return next(x for x in self.family(d,id)["profiles"] if x["id"]==p)
    def result(self,id,p):
        return next(x for x in next(f for f in self.report()["families"] if f["candidate_id"]=="wam:"+id)["profiles"] if x["profile_id"]==p)
    def reject(self,fn,code):
        d=copy.deepcopy(self.d)
        fn(d)
        with self.assertRaisesRegex(ValueError,"^"+code+"$"): self.report(d)
    def test_exact_counts_and_no_authority(self):
        a=self.report()
        self.assertEqual(a,self.report())
        self.assertEqual(a["counts"],{"families":7,"profiles":15,"components":91,"edges":30,"new_sources":31,"ready":0,"admitted":0})
        self.assertFalse(a["execution_authority"])
        self.assertFalse(a["real_artifact_bytes_verified"])
        self.assertTrue(all(not p["ready"] and p["decision"]=="HOLD" for f in a["families"] for p in f["profiles"]))
    def test_review_pin(self):
        with self.assertRaisesRegex(ValueError,"REVIEW_DRIFT"):
            validate(self.raw,self.review+b" ",self.audit,self.identity,self.seed)
    def test_vpp_transitive_closure(self):
        p=self.result("vpp","calvin-assembly")
        self.assertTrue({"calvin-action","calvin-video","clip"}<=set(p["closure"]["inference"]))
        self.assertNotIn("general-video",p["closure"]["inference"])
        self.assertNotIn("train",p["closure"]["inference"])
    def test_training_lineage_not_runtime(self):
        p=self.result("dreamzero","droid-local")
        self.assertTrue({"wan","umt5","droid-data"}<=set(p["closure"]["training_lineage"]))
        self.assertNotIn("wan",p["closure"]["inference"])
    def test_hosted_separate(self):
        self.assertEqual(self.result("dreamzero","droid-hosted")["closure"]["inference"],["hosted-service"])
    def test_cosmos_profile_scoped(self):
        p=self.result("cosmos-policy","libero-predict2")
        self.assertTrue({"libero-stats","libero-t5","libero-runtime"}<=set(p["closure"]["inference"]))
        self.assertNotIn("robocasa-runtime",p["closure"]["inference"])
        self.assertNotIn("libero-train",p["closure"]["inference"])
    def test_mimic_default_guardrails(self):
        for name in ("bridge-pretrained","bridge-finetuned","libero-spatial-full"):
            self.assertTrue({"cosmos-guardrail","llama-guard"}<=set(self.result("mimic-video",name)["closure"]["inference"]))
    def test_dreamdojo_world_model_scope(self):
        self.assertEqual(self.result("dreamdojo","gr1-world-prediction")["kind"],"world_prediction")
        self.assertIn("pretrain-2b",self.result("dreamdojo","gr1-world-prediction")["closure"]["training_lineage"])
    def test_parvulus_default_not_auxiliary(self):
        p=self.result("parvulus","action-only-libero")
        self.assertTrue({"t5","scale"}<=set(p["closure"]["inference"]))
        self.assertFalse({"full","auxiliary"}&set(p["closure"]["inference"]))
    def test_unipi_related_code_not_included(self):
        f=next(f for f in self.report()["families"] if f["candidate_id"]=="wam:unipi")
        self.assertIn("code:related-video-training",f["unselected_review_slots"])
    def test_no_promotion(self):
        self.reject(lambda d:self.profile(d,"vpp","calvin-assembly").update(decision="READY"),"PROFILE_SHAPE")
    def test_no_new_identity(self):
        self.reject(lambda d:self.profile(d,"vpp","calvin-assembly").update(model_id="wam:new"),"PROFILE_SHAPE")
    def test_no_unrelated_target(self):
        self.reject(lambda d:self.profile(d,"vpp","calvin-assembly").update(target_node="vpp2"),"PROFILE_TARGET")
    def test_no_cross_family_slot(self):
        self.reject(lambda d:self.component(d,"vpp","calvin-video").update(slot="weights:droid"),"SLOT_REFERENCE")
    def test_no_related_only_slot(self):
        self.reject(lambda d:self.component(d,"unipi","original-code").update(slot="code:related-video-training"),"RELATED_ONLY_NOT_DEPENDENCY")
    def test_no_cycle(self):
        def fn(d):
            self.family(d,"vpp")["edges"].append({"from":"clip","to":"calvin-action","phase":"inference","relation":"requires","evidence":["review:readme"]})
        self.reject(fn,"DEPENDENCY_CYCLE")
    def test_training_data_not_inference(self):
        def fn(d):
            self.family(d,"vpp")["edges"].append({"from":"calvin-action","to":"train","phase":"inference","relation":"requires","evidence":["review:readme"]})
        self.reject(fn,"PHASE_ROLE")
    def test_cross_family_edge(self):
        self.reject(lambda d:self.family(d,"vpp")["edges"][0].update(to="droid"),"EDGE_BOUNDARY")
    def test_missing_runtime(self):
        self.reject(lambda d:self.profile(d,"vpp","calvin-assembly")["requirements"]["inference"].remove("runtime"),"CORE_REQUIREMENTS")
    def test_no_evaluation_context(self):
        self.reject(lambda d:self.profile(d,"vpp","calvin-assembly")["requirements"].update(evaluation=[]),"EVALUATION_REQUIREMENTS")
    def test_no_world_as_policy(self):
        self.reject(lambda d:self.profile(d,"dreamdojo","gr1-world-prediction").update(kind="policy_simulation"),"WORLD_MODEL_NOT_POLICY")
    def test_no_remote_substitution(self):
        self.reject(lambda d:self.profile(d,"dreamzero","droid-local")["requirements"]["inference"].append("hosted-service"),"HOSTED_NOT_LOCAL")
    def test_no_cross_license(self):
        def fn(d):
            a=self.component(d,"dreamzero","wan")
            a["evidence"].append("new:umt5-card")
            a["license"]["source"]="new:umt5-card"
        self.reject(fn,"LICENSE_SCOPE")
    def test_no_source_revision_without_text(self):
        self.reject(lambda d:self.component(d,"vpp","clip").update(requested_revision="git:"+"a"*40),"DECLARED_REVISION")
    def test_indexed_card_not_license(self):
        def fn(d):
            c=self.component(d,"parvulus","t5")
            c["evidence"].append("new:card-index")
            c["license"]={"label":"Apache-2.0","source":"new:card-index"}
        self.reject(fn,"LICENSE_SCOPE")
    def test_no_byte_digest(self):
        self.reject(lambda d:self.component(d,"parvulus","t5").update(binary_sha256="sha256:"+"a"*64),"COMPONENT_SHAPE")
    def test_prediction_config_distinct(self):
        p=self.result("vpp","general-prediction")
        self.assertIn("prediction-config",p["closure"]["inference"])
        self.assertNotIn("config",p["closure"]["inference"])
    def test_missing_default_guardrail_denied(self):
        self.reject(lambda d:self.profile(d,"mimic-video","bridge-pretrained")["requirements"]["inference"].remove("llama-guard"),"DEFAULT_GUARDRAILS_REQUIRED")
    def test_wrong_variant_runtime_denied(self):
        self.reject(lambda d:self.profile(d,"cosmos-policy","libero-predict2")["requirements"]["inference"].append("robocasa-runtime"),"VARIANT_DEPENDENCY")
    def test_general_checkpoint_not_calvin(self):
        self.reject(lambda d:self.profile(d,"vpp","calvin-assembly")["requirements"]["inference"].append("general-video"),"VARIANT_DEPENDENCY")
    def test_conditional_planner_derived_without_activation(self):
        d=copy.deepcopy(self.d)
        self.profile(d,"cosmos-policy","aloha-planning")["requirements"]["conditional"]=[]
        f=next(x for x in self.report(d)["families"] if x["candidate_id"]=="wam:cosmos-policy")
        p=next(x for x in f["profiles"] if x["profile_id"]=="aloha-planning")
        self.assertIn("planner",p["closure"]["conditional"])
        self.assertNotIn("planner",p["closure"]["inference"])
        self.assertFalse(p["execution_authority"])
    def test_component_gaps_derived(self):
        p=self.result("parvulus","action-only-libero")
        g=next(x for x in p["component_gaps"] if x["component_id"]=="t5")
        self.assertIn("PUBLISHER_REQUESTED_REVISION_NOT_RETRIEVED",g["issues"])
        self.assertIn("RIGHTS_NOT_REVIEWED",g["issues"])
        u=self.result("unipi","original-method")
        self.assertIn("PUBLISHER_REPORTS_UNAVAILABLE",next(x for x in u["component_gaps"] if x["component_id"]=="original-code")["issues"])
    def test_public_boundary(self):
        self.assertFalse(any(f.name=="lineage.json" for f in (ROOT/"dist").rglob("*")))
        self.assertEqual(json.loads((ROOT/"dist/registry.json").read_bytes()),json.loads(self.seed))

if __name__=="__main__":
    unittest.main(verbosity=2)
