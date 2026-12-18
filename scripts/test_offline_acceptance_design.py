"""KNOW-004B: validate a local DESIGN inventory, never run a proposed loader vector."""
import copy
import hashlib
import json
import re
import unittest
from acquisition_readiness import (
    READINESS, MANIFEST, LINEAGE, REVIEW, PACKAGE, INPUT, SEED, ROOT,
    verify as verify_prior, read_json, blob, https, shape, message, valid_key,
    path_ok, repository_ok,
)

DESIGN=ROOT/"audit/wam-know-004b/acceptance-design.json"
BASELINE={"commit":"0f94a7b23152ee685d9dd1172eb8d86a5fe81177","readiness_blob":"82fb0b6492a0eaee692b510b31adeb5162a8a205"}
HEX40=re.compile(r"[0-9a-f]{40}\Z")
TARGETS={("wam:cosmos-policy","libero-predict2"),("wam:parvulus","action-only-libero")}
GATES={"L%02d"%i for i in range(1,13)}
VECTORS={"V%02d"%i for i in range(1,37)}
OUTCOMES={"fixture_only_candidate","deny_before_access","deny_before_load","deny_before_allocation","deny_before_inference","operational_unavailable","hold_unresolved","equivalence_not_established"}
SOURCE_PINS={
 "wam:cosmos-policy":{
  "config-router":("cosmos_policy/config/config.py","5c4844ae0592ed2b05e616a2a478a93c437d3f50"),
  "config-v2":("cosmos_policy/config/config_v2.py","28ed9fa46a64c12f6493b342cdf296ab1599fcf2"),
  "platform-constants":("cosmos_policy/constants.py","5aa60db1cca6817870dbd52f2bb496d4c6ba18c0"),
  "image-preprocessing":("cosmos_policy/experiments/robot/libero/libero_utils.py","9d7dd6a6a4b2d66e77f5e546f5541441a28d30ba"),
 },
 "wam:parvulus":{"model-definition":("src/models/parvulus.py","093e79157df0eae3b16a340d63f06e5bf2207aa1")}
}
SOURCE_REPOS={
 "wam:cosmos-policy":("https://github.com/NVlabs/cosmos-policy","18a2accadf4e7a3531e56754102af5a24d2316da"),
 "wam:parvulus":("https://github.com/aasivas/Parvulus","f4aaecaf34d9da395494d40ffce9439f3cff8124")
}
CONFIG_IDS={
 "wam:cosmos-policy":{"router-and-overrides","release-and-tokenizer","tensor-and-sampling","camera-and-scale","text-cache","rng-and-initial-states","planning-and-state","runtime-and-rights"},
 "wam:parvulus":{"release-and-loader","architecture-and-noise","wrapper-and-device","camera-and-scale","t5-and-projection","projected-cache","state-reset-and-kv","runtime-and-evaluator"}
}
AUTHORITY={"acquisition":False,"custody":False,"loader_approved":False,"execution":False,"publication":False}

def need(ok,reason):
    if not ok: raise ValueError(reason)
def texts(v,limit=32):
    return type(v) is list and 0<len(v)<=limit and all(message(x) for x in v)
def unique_strings(v,allowed,limit=32):
    return texts(v,limit) and len(v)==len(set(v)) and set(v)<=allowed

def validate_inventory(raw,readiness_raw,manifest_raw,parent):
    need(blob(readiness_raw)==BASELINE["readiness_blob"],"READINESS_DRIFT")
    need(parent["counts"]["plans"]==2 and parent["counts"]["admitted"]==0 and parent["counts"]["acquisition_ready"]==0,"PRIOR_HOLD")
    old={(p["candidate_id"],p["profile_id"]):p for p in read_json(readiness_raw)["plans"]}
    previous={(p["candidate_id"],p["profile_id"]):p for p in read_json(manifest_raw)["plans"]}
    need(set(old)==set(previous)==TARGETS,"PRIOR_TARGETS")
    d=read_json(raw)
    need(shape(d,"format mode baseline review_date plans gates vectors comparison authority technical_references") and d["format"]=="wam-knowledge-offline-loader-acceptance-design-local-v1" and d["mode"]=="design-only" and d["baseline"]==BASELINE and d["review_date"]=="2026-12-04","DESIGN_BOUNDARY")
    need(shape(d["authority"],"acquisition custody loader_approved execution publication") and all(v is False for v in d["authority"].values()),"NO_AUTHORITY")
    need(type(d["gates"]) is list and len(d["gates"])==len(GATES),"GATE_COVERAGE")
    gate_ids=set()
    for g in d["gates"]:
        need(shape(g,"id title review_owner criterion status") and type(g["id"]) is str and g["id"] in GATES and g["id"] not in gate_ids and g["status"]=="NOT_RUN" and all(message(g[k]) for k in ("title","review_owner","criterion")),"GATE_NOT_RUN")
        gate_ids.add(g["id"])
    need(gate_ids==GATES,"GATE_COVERAGE")
    need(type(d["plans"]) is list and len(d["plans"])==2,"PLAN_COVERAGE")
    counts={"plans":0,"config_groups":0,"phase_components":0,"new_git_sources":0,"gates":len(gate_ids),"vectors":0,"alternatives":0,"executed_vectors":0,"approved_loaders":0}
    seen=set()
    covered_gates=set()
    for p in d["plans"]:
        need(shape(p,"candidate_id profile_id decision sources configuration coverage alternatives notes") and p["decision"]=="HOLD" and message(p["notes"]),"PLAN_HOLD")
        key=(p["candidate_id"],p["profile_id"])
        need(key in TARGETS and key not in seen,"PLAN_COVERAGE")
        seen.add(key)
        o=old[key]
        mid=key[0]
        prior_refs={"review:"+s["id"] for s in o["observations"]}|{"manifest:"+s["id"] for s in previous[key]["sources"]}
        need(type(p["sources"]) is list and len(p["sources"])==len(SOURCE_PINS[mid]),"SOURCE_COVERAGE")
        new={}
        for s in p["sources"]:
            need(shape(s,"id repository revision path git_blob url note") and valid_key(s["id"]) and s["id"] not in new and message(s["note"]),"SOURCE_SHAPE")
            need((s["repository"],s["revision"])==SOURCE_REPOS[mid] and repository_ok(s["repository"]) and path_ok(s["path"]) and type(s["git_blob"]) is str and HEX40.fullmatch(s["git_blob"]) and s["url"]==s["repository"]+"/blob/"+s["revision"]+"/"+s["path"],"SOURCE_PIN")
            need(s["id"] in SOURCE_PINS[mid] and (s["path"],s["git_blob"])==SOURCE_PINS[mid][s["id"]],"SOURCE_PIN")
            new[s["id"]]=s
        need(set(new)==set(SOURCE_PINS[mid]),"SOURCE_COVERAGE")
        allowed=prior_refs|{"new:"+s for s in new}
        need(type(p["configuration"]) is list and len(p["configuration"])==len(CONFIG_IDS[mid]),"CONFIG_COVERAGE")
        configs=set()
        for c in p["configuration"]:
            need(shape(c,"id evidence declared required selected_expected observed_effective status") and valid_key(c["id"]) and c["id"] in CONFIG_IDS[mid] and c["id"] not in configs and message(c["declared"]) and message(c["required"]),"CONFIG_SHAPE")
            need(unique_strings(c["evidence"],allowed),"EVIDENCE_REF")
            need(c["status"]=="HOLD" and c["selected_expected"] is None and c["observed_effective"] is None,"CONFIG_NOT_RESOLVED")
            configs.add(c["id"])
        need(configs==CONFIG_IDS[mid],"CONFIG_COVERAGE")
        required={(c["phase"],c["component"]) for c in o["components"]}
        pairs=set()
        need(type(p["coverage"]) is list and len(p["coverage"])==len(required),"PHASE_COVERAGE")
        for c in p["coverage"]:
            need(shape(c,"phase component gates status") and c["status"]=="HOLD","COMPONENT_HOLD")
            k=(c["phase"],c["component"])
            need(k in required and k not in pairs and unique_strings(c["gates"],GATES),"PHASE_COVERAGE")
            pairs.add(k)
            covered_gates.update(c["gates"])
            need("L01" in c["gates"],"RIGHTS_GATE_MISSING")
            if c["phase"]=="training_lineage":
                need(set(c["gates"])=={"L01","L11","L12"},"LINEAGE_PHASE")
            if c["phase"]=="conditional":
                need(c["component"]=="t5-cache-miss-path" and set(c["gates"])=={"L01","L03","L06","L12"},"CONDITIONAL_PHASE")
        need(pairs==required,"PHASE_COVERAGE")
        need(type(p["alternatives"]) is list and len(p["alternatives"])==len(o["alternatives"]),"ALTERNATIVE_COVERAGE")
        for a,b in zip(p["alternatives"],o["alternatives"]):
            need(shape(a,"id prior_selection phase selection gates status") and a["id"]==b["id"]=="projected-embedding-cache" and a["phase"]==b["phase"]=="conditional" and a["prior_selection"]==b["selection"]==a["selection"]=="unselected" and a["status"]=="HOLD","ALTERNATIVE_HOLD")
            need(unique_strings(a["gates"],GATES) and set(a["gates"])=={"L01","L04","L05","L06","L08","L09","L10","L12"},"ALTERNATIVE_GATES")
            need(("inference","t5") in pairs,"T5_DEPENDENCY_REQUIRED")
            covered_gates.update(a["gates"])
        counts["plans"]+=1;counts["config_groups"]+=len(configs);counts["phase_components"]+=len(pairs);counts["new_git_sources"]+=len(new);counts["alternatives"]+=len(p["alternatives"])
    need(seen==TARGETS and covered_gates==GATES,"GATE_COVERAGE")
    need(type(d["vectors"]) is list and len(d["vectors"])==len(VECTORS),"VECTOR_COVERAGE")
    vector_ids=set()
    vector_gates=set()
    for v in d["vectors"]:
        need(shape(v,"id gate scope stage scenario expected status") and type(v["id"]) is str and v["id"] in VECTORS and v["id"] not in vector_ids and v["gate"] in GATES and v["status"]=="NOT_RUN" and message(v["scenario"]) and v["expected"] in OUTCOMES and v["stage"] in {"synthetic_design","authorized_artifact_future"} and unique_strings(v["scope"],{k[0] for k in TARGETS},2),"VECTOR_NOT_RUN")
        if v["stage"]=="authorized_artifact_future":
            need(v["expected"]!="fixture_only_candidate","REAL_STAGE_NOT_AUTHORIZED")
        if v["gate"]=="L09": need(v["scope"]==["wam:parvulus"],"CACHE_COMPARISON_SCOPE")
        vector_ids.add(v["id"]);vector_gates.add(v["gate"])
    need(vector_ids==VECTORS and vector_gates==GATES,"VECTOR_COVERAGE")
    counts["vectors"]=len(vector_ids)
    c=d["comparison"]
    need(shape(c,"candidate_id profile_id alternative_id selection status reference candidate denominator vector_checks action_checks resource_checks tolerances protocol_approved real_evidence_generated") and (c["candidate_id"],c["profile_id"],c["alternative_id"])==("wam:parvulus","action-only-libero","projected-embedding-cache") and c["selection"]=="unselected" and c["status"]=="NOT_RUN" and c["protocol_approved"] is False and c["real_evidence_generated"] is False,"COMPARISON_HOLD")
    need(all(message(c[k]) for k in ("reference","candidate","denominator")) and all(texts(c[k]) for k in ("vector_checks","action_checks","resource_checks")),"COMPARISON_DESIGN")
    need(shape(c["tolerances"],"vector_max_abs vector_max_rel relative_floor action_per_axis_margin scientific_equivalence_margin") and all(v is None for v in c["tolerances"].values()),"TOLERANCES_NOT_ADOPTED")
    refs=d["technical_references"]
    need(type(refs) is list and len(refs)==3 and all(shape(x,"url note") and https(x["url"]) and message(x["note"]) for x in refs),"REFERENCE_BOUNDARY")
    return counts

class DesignTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=DESIGN.read_bytes()
        cls.r=READINESS.read_bytes()
        cls.m=MANIFEST.read_bytes()
        cls.parent=verify_prior(cls.r,cls.m,LINEAGE.read_bytes(),REVIEW.read_bytes(),PACKAGE.read_bytes(),INPUT.read_bytes(),SEED.read_bytes())
    def setUp(self):
        self.d=json.loads(self.raw)
    def report(self,d=None):
        return validate_inventory(self.raw if d is None else json.dumps(d).encode(),self.r,self.m,self.parent)
    def reject(self,fn,reason):
        d=copy.deepcopy(self.d);fn(d)
        with self.assertRaisesRegex(ValueError,"^"+reason+"$"): self.report(d)
    def test_inventory(self):
        self.assertEqual(self.report(),{"plans":2,"config_groups":16,"phase_components":18,"new_git_sources":5,"gates":12,"vectors":36,"alternatives":1,"executed_vectors":0,"approved_loaders":0})
        self.assertEqual(self.report(),self.report())
    def test_prior_pin(self):
        with self.assertRaisesRegex(ValueError,"READINESS_DRIFT"):
            validate_inventory(self.raw,self.r+b" ",self.m,self.parent)
    def test_no_authority(self):
        self.reject(lambda d:d["authority"].update(loader_approved=True),"NO_AUTHORITY")
    def test_no_plan_promotion(self):
        self.reject(lambda d:d["plans"][0].update(decision="READY"),"PLAN_HOLD")
    def test_wrong_profile(self):
        self.reject(lambda d:d["plans"][0].update(profile_id="aloha-planning"),"PLAN_COVERAGE")
    def test_no_source_drift(self):
        self.reject(lambda d:d["plans"][0]["sources"][0].update(git_blob="a"*40),"SOURCE_PIN")
    def test_source_revision_scope(self):
        self.reject(lambda d:d["plans"][0]["sources"][0].update(revision="a"*40),"SOURCE_PIN")
    def test_no_fake_source(self):
        self.reject(lambda d:d["plans"][0]["configuration"][0]["evidence"].append("new:unknown"),"EVIDENCE_REF")
    def test_no_expected_config(self):
        self.reject(lambda d:d["plans"][0]["configuration"][0].update(selected_expected={"seed":195}),"CONFIG_NOT_RESOLVED")
    def test_no_effective_config(self):
        self.reject(lambda d:d["plans"][1]["configuration"][0].update(observed_effective={"device":"cpu"}),"CONFIG_NOT_RESOLVED")
    def test_missing_config(self):
        self.reject(lambda d:d["plans"][0]["configuration"].pop(),"CONFIG_COVERAGE")
    def test_no_drop_component(self):
        self.reject(lambda d:d["plans"][0]["coverage"].pop(),"PHASE_COVERAGE")
    def test_no_phase_promotion(self):
        self.reject(lambda d:next(c for c in d["plans"][0]["coverage"] if c["phase"]=="training_lineage").update(phase="inference"),"PHASE_COVERAGE")
    def test_rights_gate(self):
        self.reject(lambda d:d["plans"][0]["coverage"][0]["gates"].remove("L01"),"RIGHTS_GATE_MISSING")
    def test_no_cache_activation(self):
        self.reject(lambda d:d["plans"][1]["alternatives"][0].update(selection="selected"),"ALTERNATIVE_HOLD")
    def test_no_drop_t5(self):
        self.reject(lambda d:d["plans"][1].update(coverage=[c for c in d["plans"][1]["coverage"] if c["component"]!="t5"]),"PHASE_COVERAGE")
    def test_no_executed_gate(self):
        self.reject(lambda d:d["gates"][0].update(status="PASS"),"GATE_NOT_RUN")
    def test_no_executed_vector(self):
        self.reject(lambda d:d["vectors"][0].update(status="PASS"),"VECTOR_NOT_RUN")
    def test_no_real_fixture_approval(self):
        self.reject(lambda d:d["vectors"][0].update(stage="authorized_artifact_future"),"REAL_STAGE_NOT_AUTHORIZED")
    def test_missing_vector(self):
        self.reject(lambda d:d["vectors"].pop(),"VECTOR_COVERAGE")
    def test_no_cache_scope_change(self):
        self.reject(lambda d:next(v for v in d["vectors"] if v["gate"]=="L09").update(scope=["wam:cosmos-policy"]),"CACHE_COMPARISON_SCOPE")
    def test_no_tolerance_adoption(self):
        self.reject(lambda d:d["comparison"]["tolerances"].update(vector_max_abs=0.01),"TOLERANCES_NOT_ADOPTED")
    def test_no_protocol_approval(self):
        self.reject(lambda d:d["comparison"].update(protocol_approved=True),"COMPARISON_HOLD")
    def test_public_boundary(self):
        self.assertFalse(any(f.name=="acceptance-design.json" for f in (ROOT/"dist").rglob("*")))
        self.assertEqual(json.loads((ROOT/"dist/registry.json").read_bytes()),json.loads(SEED.read_bytes()))

if __name__=="__main__":
    unittest.main(verbosity=2)
