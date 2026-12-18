"""KNOW-004C local handoff checks. Reuse 004A/B validators; no real loader, artifact or custody checks."""
import copy
import json
import re
import unittest
from test_offline_acceptance_design import (
    DESIGN, READINESS, MANIFEST, LINEAGE, REVIEW, PACKAGE, INPUT, SEED, ROOT,
    validate_inventory, verify_prior, read_json, blob, shape, message, need,
    unique_strings, texts, TARGETS, GATES, VECTORS,
)

REGISTER=ROOT/"audit/wam-know-004c/blocker-register.json"
BASELINE={"commit":"20a2142769c7218e78af7b8c2a9f841c53881d16","design_blob":"81b174b28a2a5ad4b5997ae886f02cda043bb97b","readiness_blob":"82fb0b6492a0eaee692b510b31adeb5162a8a205","manifest_blob":"d8e61b373dbed0d81b868fb6b09b61f54ae2212e","lineage_blob":"e436d41cd9b8480c335984c4a6e5478480374756"}
OWNERS={"Knowledge","Execution","Research","Regia"}
PACKAGES={"AB%02d"%i for i in range(1,16)}
CHECKPOINTS={"D%02d"%i for i in range(1,8)}
PHASES={"inference":"selected_inference","evaluation":"selected_evaluation","training_lineage":"deferred_training_lineage","conditional":"unselected_conditional"}
COS="wam:cosmos-policy"
PAR="wam:parvulus"
ROUTING={
 "L01":{"AB01","AB02","AB03"},"L02":{"AB05"},"L03":{"AB06"},"L04":{"AB06"},
 "L05":{"AB07"},"L06":{"AB08"},"L07":{"AB09"},"L08":{"AB09"},
 "L09":{"AB13"},"L10":{"AB10"},"L11":{"AB11"},"L12":{"AB04"}
}
OPTIONAL={"AB12","AB13","AB14"}
DISPOSITIONS={"selected_scope","scope_specific","selected_evaluation_only","unselected_conditional","deferred_training_lineage","central_only"}

def validate_register(raw,design_raw,readiness_raw,manifest_raw,lineage_raw,parent,design_counts):
    # This is only referential validation of the local review documents, not a new verification service.
    need(all(blob(b)==BASELINE[k] for b,k in (
        (design_raw,"design_blob"),(readiness_raw,"readiness_blob"),
        (manifest_raw,"manifest_blob"),(lineage_raw,"lineage_blob"))),"PARENT_PIN")
    need(parent["counts"]["admitted"]==0 and parent["counts"]["acquisition_ready"]==0 and design_counts["executed_vectors"]==0 and design_counts["approved_loaders"]==0,"PRIOR_HOLD")
    d=read_json(raw)
    design=read_json(design_raw)
    ready=read_json(readiness_raw)
    line=read_json(lineage_raw)
    need(shape(d,"format mode baseline review_date cycle scope phase_disposition work_packages gate_routes profiles checkpoints") and d["format"]=="wam-knowledge-blocker-handoff-local-v1" and d["mode"]=="documentary-handoff-only" and d["baseline"]==BASELINE and d["review_date"]=="2026-12-04","REGISTER_BOUNDARY")
    need(d["cycle"]=={"checkpoint":"WAM-SYNC-02","local_increment":3,"limit":3,"continuation":"STOP_PENDING_REGIA","shared_contract_impact":"NONE"},"STOP_BOUNDARY")
    families=line["families"]
    historical={(f["candidate_id"],p["id"]) for f in families for p in f["profiles"]}
    need(len(families)==7 and len(historical)==15 and all(p["decision"]=="HOLD" for f in families for p in f["profiles"]),"HISTORICAL_HOLD")
    need(d["scope"]=={"family_count":7,"historical_profile_count":15,"detailed_profiles":2,"other_profiles":"carry_forward_HOLD_no_new_review","authority_from_register":False},"SCOPE_BOUNDARY")
    need(d["phase_disposition"]==PHASES,"PHASE_BOUNDARY")
    wp={}
    need(type(d["work_packages"]) is list and len(d["work_packages"])==len(PACKAGES),"PACKAGE_COVERAGE")
    for w in d["work_packages"]:
        need(shape(w,"id title lead reviewers scope disposition blocker closure stop status decision_ref") and w["id"] in PACKAGES and w["id"] not in wp and w["lead"] in OWNERS and unique_strings(w["reviewers"],OWNERS) and w["lead"] not in w["reviewers"] and unique_strings(w["scope"],{COS,PAR},2) and w["disposition"] in DISPOSITIONS and all(message(w[k]) for k in ("title","blocker","stop")) and texts(w["closure"]) and w["status"]=="OPEN" and w["decision_ref"] is None,"PACKAGE_OPEN")
        wp[w["id"]]=w
    need(set(wp)==PACKAGES,"PACKAGE_COVERAGE")
    need(wp["AB01"]["scope"]==[COS] and wp["AB02"]["scope"]==[PAR] and wp["AB12"]["scope"]==[COS] and wp["AB13"]["scope"]==[PAR],"PACKAGE_SCOPE")
    need(all(set(w["scope"])=={COS,PAR} for i,w in wp.items() if i not in {"AB01","AB02","AB12","AB13"}),"PACKAGE_SCOPE")
    need(wp["AB12"]["disposition"]==wp["AB13"]["disposition"]=="unselected_conditional" and wp["AB14"]["disposition"]=="deferred_training_lineage" and wp["AB15"]["disposition"]=="central_only" and wp["AB11"]["disposition"]=="selected_evaluation_only","PACKAGE_DISPOSITION")
    need(all(wp[k]["lead"]=="Regia" for k in ("AB03","AB04","AB15")) and wp["AB11"]["lead"]==wp["AB13"]["lead"]==wp["AB14"]["lead"]=="Research" and all(wp[k]["lead"]=="Execution" for k in ("AB06","AB09","AB10")),"OWNER_BOUNDARY")
    routes={}
    need(type(d["gate_routes"]) is list and len(d["gate_routes"])==len(GATES),"GATE_COVERAGE")
    for g in d["gate_routes"]:
        need(shape(g,"gate packages") and g["gate"] in GATES and g["gate"] not in routes and unique_strings(g["packages"],PACKAGES),"GATE_COVERAGE")
        need(set(g["packages"])==ROUTING[g["gate"]],"GATE_ROUTE")
        routes[g["gate"]]=set(g["packages"])
    need(set(routes)==GATES,"GATE_COVERAGE")
    ds={(p["candidate_id"],p["profile_id"]):p for p in design["plans"]}
    rs={(p["candidate_id"],p["profile_id"]):p for p in ready["plans"]}
    parent_by={(p["candidate_id"],p["profile_id"]):p for p in parent["plans"]}
    need(set(ds)==set(rs)==set(parent_by)==TARGETS and TARGETS<=historical,"TARGETS")
    need(type(d["profiles"]) is list and len(d["profiles"])==2,"TARGETS")
    seen=set()
    counts={"packages":len(wp),"selected_profiles":0,"config_groups":0,"phase_components":0,"files":0,"rights_scopes":0,"gates":len(routes),"vectors":0,"checkpoints":0,"other_profiles":len(historical-TARGETS),"executed_vectors":0,"approved_acquisitions":0,"approved_loaders":0}
    summaries=[]
    referenced=set()
    for p in d["profiles"]:
        need(shape(p,"candidate_id profile_id decision source_package rights_package config_routes conditional_routes alternative_routes training_package central_package") and p["decision"]=="HOLD","PROFILE_HOLD")
        key=(p["candidate_id"],p["profile_id"])
        need(key in TARGETS and key not in seen,"TARGETS")
        seen.add(key)
        mid=key[0]
        need(p["source_package"]==("AB01" if mid==COS else "AB02") and p["rights_package"]=="AB03" and p["training_package"]=="AB14" and p["central_package"]=="AB15","PROFILE_ROUTE")
        actual=ds[key]
        previous=rs[key]
        expected_configs={c["id"] for c in actual["configuration"]}
        config_ids=set()
        need(type(p["config_routes"]) is list and len(p["config_routes"])==len(expected_configs),"CONFIG_COVERAGE")
        for c in p["config_routes"]:
            need(shape(c,"config packages") and c["config"] in expected_configs and c["config"] not in config_ids and unique_strings(c["packages"],PACKAGES) and all(mid in wp[x]["scope"] for x in c["packages"]),"CONFIG_ROUTE")
            if c["config"]=="projected-cache":
                need(c["packages"]==["AB13"],"ALTERNATIVE_BOUNDARY")
            else:
                need(not OPTIONAL.intersection(c["packages"]),"ALTERNATIVE_BOUNDARY")
            config_ids.add(c["config"])
            referenced.update(c["packages"])
        need(config_ids==expected_configs,"CONFIG_COVERAGE")
        phases={(c["phase"],c["component"]):c for c in actual["coverage"]}
        need(set(phases)=={(c["phase"],c["component"]) for c in previous["components"]},"PHASE_COVERAGE")
        conditional={c for phase,c in phases if phase=="conditional"}
        need(type(p["conditional_routes"]) is list and len(p["conditional_routes"])==len(conditional),"CONDITIONAL_COVERAGE")
        got=set()
        for c in p["conditional_routes"]:
            need(shape(c,"component package selection") and c["component"] in conditional and c["component"] not in got and c["package"]=="AB12" and mid==COS and c["selection"]=="unselected","CONDITIONAL_HOLD")
            got.add(c["component"])
            referenced.add(c["package"])
        need(got==conditional,"CONDITIONAL_COVERAGE")
        need(type(p["alternative_routes"]) is list and len(p["alternative_routes"])==len(actual["alternatives"]),"ALTERNATIVE_COVERAGE")
        for a,b in zip(p["alternative_routes"],actual["alternatives"]):
            need(shape(a,"id package selection") and a["id"]==b["id"]=="projected-embedding-cache" and a["package"]=="AB13" and a["selection"]==b["selection"]=="unselected" and mid==PAR and ("inference","t5") in phases,"ALTERNATIVE_HOLD")
            referenced.add(a["package"])
        # Derive the phase routing from exact prior gate references, not a copied artifact catalog.
        derived={}
        for (phase,c),item in phases.items():
            pk={x for g in item["gates"] for x in routes[g] if mid in wp[x]["scope"]}
            need(bool(pk),"PHASE_ROUTE")
            if phase=="conditional": pk.add("AB12")
            elif phase=="training_lineage": pk.add("AB14")
            else: need(not pk&OPTIONAL,"OPTIONAL_BASE_GATE")
            derived[(phase,c)]=pk
            referenced.update(pk)
        # Each inherited file retains its exact source/path and pending rights in 004A;
        # every file is routed to its profile source package and scoped rights package.
        fs=parent_by[key]["file_reviews"]
        need({(f["source"],f["path"]) for f in fs}=={(f["source"],f["path"]) for f in previous["file_reviews"]},"FILE_COVERAGE")
        need(all(f["independently_approved_expected_sha256"] is None and f["observed_sha256"] is None and f["rights_review"]=="pending" and f["acquisition_ready"] is False for f in fs),"FILE_HOLD")
        rs_ids={x["id"] for x in previous["rights"]}
        need(all(r["decision"]=="pending" for r in previous["rights"]) and all(f["rights_scope"] in rs_ids for f in fs),"RIGHTS_HOLD")
        need({r for c in previous["components"] for r in c["rights"]}==rs_ids,"RIGHTS_COVERAGE")
        referenced.update((p["source_package"],p["rights_package"],p["training_package"],p["central_package"]))
        counts["selected_profiles"]+=1
        counts["config_groups"]+=len(config_ids)
        counts["phase_components"]+=len(derived)
        counts["files"]+=len(fs)
        counts["rights_scopes"]+=len(rs_ids)
        summaries.append({"candidate":mid,"profile":key[1],"files":len(fs),
            "integer_lengths":sum(f["exact_length_metadata"] is not None for f in fs),
            "publisher_pins":sum(f["publisher_sha256_candidate"] is not None for f in fs),
            "pending_rights":len(rs_ids),"phase_components":len(derived)})
    need(seen==TARGETS and referenced==PACKAGES,"ROUTE_COVERAGE")
    ids=set()
    for v in design["vectors"]:
        need(v["status"]=="NOT_RUN" and v["id"] in VECTORS and v["id"] not in ids,"VECTOR_HOLD")
        ids.add(v["id"])
        for mid in v["scope"]:
            pk={x for x in routes[v["gate"]] if mid in wp[x]["scope"]}
            need(bool(pk) and (v["gate"]=="L09" or not pk&OPTIONAL),"VECTOR_ROUTE")
    need(ids==VECTORS,"VECTOR_COVERAGE")
    counts["vectors"]=len(ids)
    # Check separate authorization sequence. D06/D07 are independent proposal lanes,
    # never prerequisites of base inference; no authority or state machine is implemented.
    required_deps={"D01":set(),"D02":{"D01"},"D03":{"D02"},"D04":{"D03"},"D05":{"D04"},"D06":{"D01"},"D07":{"D01"}}
    required_pk={
        "D01":{"AB15"},"D02":{"AB01","AB02","AB03","AB04","AB06","AB10"},
        "D03":{"AB03","AB04","AB05","AB06","AB07","AB08","AB10"},
        "D04":{"AB05","AB06","AB07","AB08","AB09","AB10"},
        "D05":{"AB09","AB10","AB11","AB15"},"D06":{"AB12","AB13"},"D07":{"AB14"}
    }
    cp=set()
    need(type(d["checkpoints"]) is list and len(d["checkpoints"])==len(CHECKPOINTS),"DECISION_COVERAGE")
    for c in d["checkpoints"]:
        need(shape(c,"id title requires packages entry exit owner status authorization_ref") and c["id"] in CHECKPOINTS and c["id"] not in cp and c["owner"]=="Regia" and c["status"]=="PENDING" and c["authorization_ref"] is None and all(message(c[k]) for k in ("title","entry","exit")),"DECISION_PENDING")
        need(type(c["requires"]) is list and all(type(x) is str and x in cp for x in c["requires"]) and len(c["requires"])==len(set(c["requires"])) and set(c["requires"])==required_deps[c["id"]],"DECISION_ORDER")
        need(unique_strings(c["packages"],PACKAGES) and set(c["packages"])==required_pk[c["id"]],"DECISION_SCOPE")
        cp.add(c["id"])
    need(cp==CHECKPOINTS,"DECISION_COVERAGE")
    counts["checkpoints"]=len(cp)
    return counts,sorted(summaries,key=lambda s:s["candidate"])

class HandoffTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=REGISTER.read_bytes()
        cls.d=DESIGN.read_bytes()
        cls.r=READINESS.read_bytes()
        cls.m=MANIFEST.read_bytes()
        cls.l=LINEAGE.read_bytes()
        cls.parent=verify_prior(cls.r,cls.m,cls.l,REVIEW.read_bytes(),PACKAGE.read_bytes(),INPUT.read_bytes(),SEED.read_bytes())
        cls.design_counts=validate_inventory(cls.d,cls.r,cls.m,cls.parent)
    def setUp(self):
        self.data=json.loads(self.raw)
    def report(self,data=None):
        return validate_register(self.raw if data is None else json.dumps(data).encode(),self.d,self.r,self.m,self.l,self.parent,self.design_counts)
    def reject(self,fn,reason):
        d=copy.deepcopy(self.data);fn(d)
        with self.assertRaisesRegex(ValueError,"^"+reason+"$"): self.report(d)
    def work(self,d,id): return next(w for w in d["work_packages"] if w["id"]==id)
    def checkpoint(self,d,id): return next(c for c in d["checkpoints"] if c["id"]==id)
    def test_inventory(self):
        counts,profiles=self.report()
        self.assertEqual(counts,{"packages":15,"selected_profiles":2,"config_groups":16,"phase_components":18,"files":28,"rights_scopes":11,"gates":12,"vectors":36,"checkpoints":7,"other_profiles":13,"executed_vectors":0,"approved_acquisitions":0,"approved_loaders":0})
        self.assertEqual(self.report(),self.report())
        self.assertEqual(profiles,[
          {"candidate":"wam:cosmos-policy","profile":"libero-predict2","files":14,"integer_lengths":10,"publisher_pins":1,"pending_rights":6,"phase_components":10},
          {"candidate":"wam:parvulus","profile":"action-only-libero","files":14,"integer_lengths":6,"publisher_pins":1,"pending_rights":5,"phase_components":8}
        ])
        print("PASS KNOW-004C handoff inventory: "+json.dumps(counts,sort_keys=True))
    def test_parent_pin(self):
        with self.assertRaisesRegex(ValueError,"PARENT_PIN"):
            validate_register(self.raw,self.d+b" ",self.r,self.m,self.l,self.parent,self.design_counts)
    def test_stop_boundary(self):
        self.reject(lambda d:d["cycle"].update(continuation="PROCEED"),"STOP_BOUNDARY")
    def test_no_scope_upgrade(self):
        self.reject(lambda d:d["scope"].update(authority_from_register=True),"SCOPE_BOUNDARY")
    def test_keep_other_profiles_hold(self):
        self.reject(lambda d:d["scope"].update(other_profiles="READY"),"SCOPE_BOUNDARY")
    def test_no_training_promotion(self):
        self.reject(lambda d:d["phase_disposition"].update(training_lineage="selected_inference"),"PHASE_BOUNDARY")
    def test_open_package(self):
        self.reject(lambda d:self.work(d,"AB01").update(status="CLOSED"),"PACKAGE_OPEN")
    def test_no_decision_ref(self):
        self.reject(lambda d:self.work(d,"AB03").update(decision_ref="self-approved"),"PACKAGE_OPEN")
    def test_missing_work(self):
        self.reject(lambda d:d["work_packages"].pop(),"PACKAGE_COVERAGE")
    def test_custody_owner(self):
        def fn(d):
            w=self.work(d,"AB04");w.update(lead="Execution",reviewers=["Regia","Knowledge","Research"])
        self.reject(fn,"OWNER_BOUNDARY")
    def test_source_scope(self):
        self.reject(lambda d:self.work(d,"AB01").update(scope=["wam:parvulus"]),"PACKAGE_SCOPE")
    def test_alternative_disposition(self):
        self.reject(lambda d:self.work(d,"AB13").update(disposition="selected_scope"),"PACKAGE_DISPOSITION")
    def test_gate_route(self):
        self.reject(lambda d:d["gate_routes"][0].update(packages=["AB03"]),"GATE_ROUTE")
    def test_no_profile_promotion(self):
        self.reject(lambda d:d["profiles"][0].update(decision="READY"),"PROFILE_HOLD")
    def test_no_cross_source(self):
        self.reject(lambda d:d["profiles"][0].update(source_package="AB02"),"PROFILE_ROUTE")
    def test_missing_config(self):
        self.reject(lambda d:d["profiles"][0]["config_routes"].pop(),"CONFIG_COVERAGE")
    def test_no_alternative_activation(self):
        self.reject(lambda d:d["profiles"][1]["alternative_routes"][0].update(selection="selected"),"ALTERNATIVE_HOLD")
    def test_no_conditional_activation(self):
        self.reject(lambda d:d["profiles"][0]["conditional_routes"][0].update(selection="selected"),"CONDITIONAL_HOLD")
    def test_optional_not_base(self):
        self.reject(lambda d:d["profiles"][1]["config_routes"][0]["packages"].append("AB13"),"ALTERNATIVE_BOUNDARY")
    def test_no_premature_authorization(self):
        self.reject(lambda d:self.checkpoint(d,"D02").update(status="APPROVED"),"DECISION_PENDING")
    def test_no_skip_custody(self):
        self.reject(lambda d:self.checkpoint(d,"D02")["packages"].remove("AB04"),"DECISION_SCOPE")
    def test_no_skip_acquisition_decision(self):
        self.reject(lambda d:self.checkpoint(d,"D03").update(requires=["D01"]),"DECISION_ORDER")
    def test_no_optional_dependency_for_base(self):
        self.reject(lambda d:self.checkpoint(d,"D04")["packages"].append("AB13"),"DECISION_SCOPE")
    def test_no_cycle_or_forward_decision(self):
        self.reject(lambda d:self.checkpoint(d,"D02").update(requires=["D03"]),"DECISION_ORDER")
    def test_public_boundary(self):
        self.assertFalse(any(f.name=="blocker-register.json" for f in (ROOT/"dist").rglob("*")))
        self.assertEqual(json.loads((ROOT/"dist/registry.json").read_bytes()),json.loads(SEED.read_bytes()))

if __name__=="__main__":
    unittest.main(verbosity=2)
