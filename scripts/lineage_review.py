"""Documentary-only, phase-aware local dependency closure; no downloads or execution."""
import hashlib
import json
import re
from urllib.parse import urlsplit
from candidate_review import REVIEW, PACKAGE, INPUT, SEED, ROOT, verify as verify_prior, read_json, blob, https, message, valid_key, shape

LINEAGE=ROOT/"audit/wam-know-003b/lineage.json"
BASELINE={"commit":"41938ef7eb78b0396f56fa7fd488887c254b2980","review_blob":"774431b489c5862e10c6e7349aec5e4e1d4643df"}
PHASES=("inference","evaluation","training_lineage","conditional")
ROLES={"code","checkpoint","predictor","action_decoder","backbone","encoder","component","normalization","configuration","runtime","evaluation_environment","evaluation_data","training_data","guardrail","remote_service"}
KINDS={"method_documentary","policy_simulation","world_prediction","hosted_documentary","posttraining_documentary","physical_documentary"}
RELATIONS={"inference":{"requires","conditioned_action_path"},"training_lineage":{"requires","derived_from"},"evaluation":{"requires"},"conditional":{"planning_pair","requires"}}
OBS={"git_text","primary_metadata","indexed_extract","not_retrieved"}
HEX=re.compile(r"[0-9a-f]{40}\Z")
GATES=("ARTIFACT_VERSION_AND_BYTES_UNVERIFIED","DEPENDENCY_CLOSURE_UNVERIFIED","LICENSE_AND_ACCESS_REVIEW_REQUIRED","EFFECTIVE_CONFIGURATION_UNVERIFIED","ENVIRONMENT_AND_EVALUATOR_UNVERIFIED","INDEPENDENT_EVIDENCE_REQUIRED","CANONICAL_OWNER_ADMISSION_REQUIRED")

def need(ok,code):
    if not ok: raise ValueError(code)

def validate(raw,review_raw,audit_raw,identity_raw,seed_raw):
    need(blob(review_raw)==BASELINE["review_blob"],"REVIEW_DRIFT")
    prior=verify_prior(review_raw,audit_raw,identity_raw,seed_raw)
    need(prior["counts"]["candidates"]==7 and prior["counts"]["admitted"]==0,"PRIOR_ADMISSION")
    old={r["candidate_id"]:r for r in read_json(review_raw)["rows"]}
    ids={r["candidate_id"]:r for r in read_json(identity_raw)["families"]}
    d=read_json(raw)
    need(shape(d,"format mode review_date baseline families") and d["format"]=="wam-knowledge-lineage-review-v1" and d["mode"]=="documentary-only" and d["review_date"]=="2026-12-03" and d["baseline"]==BASELINE,"BOUNDARY")
    need(type(d["families"]) is list and len(d["families"])==7,"COVERAGE")
    seen=set()
    results=[]
    counts={"families":0,"profiles":0,"components":0,"edges":0,"new_sources":0,"ready":0,"admitted":0}
    for f in d["families"]:
        need(shape(f,"candidate_id sources components edges profiles"),"FAMILY_SHAPE")
        mid=f["candidate_id"]
        need(type(mid) is str and mid in old and mid not in seen,"FAMILY_ID")
        seen.add(mid)
        previous=old[mid]
        sources={"review:"+s["id"]:s for s in previous["sources"]}
        slots={a["kind"]+":"+a["key"]:a for a in previous["artifact_reviews"]}
        nodes={n["key"]:n for n in ids[mid]["nodes"]}
        need(type(f["sources"]) is list and len(f["sources"])<=48,"SOURCE_COUNT")
        for s in f["sources"]:
            need(shape(s,"id kind url revision git_blob note") and valid_key(s["id"]) and "new:"+s["id"] not in sources and s["kind"] in OBS and https(s["url"]) and message(s["note"]),"SOURCE_SHAPE")
            if s["kind"]=="git_text":
                need(type(s["revision"]) is str and s["revision"].startswith("git:") and HEX.fullmatch(s["revision"][4:]) and type(s["git_blob"]) is str and HEX.fullmatch(s["git_blob"]) and urlsplit(s["url"]).hostname=="github.com" and "/blob/"+s["revision"][4:]+"/" in s["url"],"GIT_TEXT_PIN")
            else:
                need(s["revision"] is None and s["git_blob"] is None,"UNVERIFIED_SOURCE_PIN")
            sources["new:"+s["id"]]=s
        def evidence(e):
            need(type(e) is list and 0<len(e)<=16 and all(type(x) is str and x in sources for x in e) and len(set(e))==len(e),"EVIDENCE_REF")
            return [sources[x] for x in e]
        comps={}
        used_slots=set()
        need(type(f["components"]) is list and 0<len(f["components"])<=64,"COMPONENT_COUNT")
        for c in f["components"]:
            need(shape(c,"id role slot evidence note locator selector requested_revision license") and valid_key(c["id"]) and c["id"] not in comps and c["role"] in ROLES and message(c["note"]),"COMPONENT_SHAPE")
            ev=evidence(c["evidence"])
            if c["slot"] is not None:
                need(type(c["slot"]) is str and c["slot"] in slots and c["slot"] not in used_slots and c["locator"] is None and c["license"] is None and c["requested_revision"] is None,"SLOT_REFERENCE")
                used_slots.add(c["slot"])
                k=slots[c["slot"]]["kind"]
                allowed={"code":{"code"},"weights":{"checkpoint","predictor","backbone","encoder","action_decoder","component"},"dataset":{"training_data","evaluation_data"},"configuration":{"configuration","normalization","runtime"}}
                need(c["role"] in allowed[k],"SLOT_KIND")
                need(slots[c["slot"]]["observation"]!="related_only","RELATED_ONLY_NOT_DEPENDENCY")
            need(c["locator"] is None or https(c["locator"]),"LOCATOR")
            need(c["selector"] is None or type(c["selector"]) is str and 0<len(c["selector"])<=240 and not any(ord(ch)<32 for ch in c["selector"]),"SELECTOR")
            if c["requested_revision"] is not None:
                need(c["slot"] is None and c["locator"] is not None and type(c["requested_revision"]) is str and c["requested_revision"].startswith("git:") and HEX.fullmatch(c["requested_revision"][4:]) and any(s["kind"]=="git_text" and s["revision"] is not None for s in ev),"DECLARED_REVISION")
            if c["license"] is not None:
                l=c["license"]
                need(c["slot"] is None and shape(l,"label source") and message(l["label"]) and type(l["source"]) is str and l["source"] in c["evidence"],"LICENSE_SOURCE")
                s=sources[l["source"]]
                need(l["source"].startswith("new:") and s["kind"]=="primary_metadata" and s["url"]==c["locator"],"LICENSE_SCOPE")
            comps[c["id"]]=c
        edges={}
        need(type(f["edges"]) is list and len(f["edges"])<=128,"EDGE_COUNT")
        for e in f["edges"]:
            need(shape(e,"from to phase relation evidence") and type(e["from"]) is str and type(e["to"]) is str and e["from"] in comps and e["to"] in comps and e["from"]!=e["to"] and e["phase"] in PHASES and e["relation"] in RELATIONS[e["phase"]],"EDGE_BOUNDARY")
            evidence(e["evidence"])
            k=(e["from"],e["to"],e["phase"])
            need(k not in edges,"DUPLICATE_EDGE")
            need(e["phase"]!="inference" or comps[e["to"]]["role"] not in {"training_data","evaluation_data","evaluation_environment","remote_service"},"PHASE_ROLE")
            edges[k]=e
        def walk(roots,phase):
            found=set()
            active=set()
            def visit(x):
                need(x not in active,"DEPENDENCY_CYCLE")
                if x in found: return
                active.add(x)
                for (u,v,p) in edges:
                    if u==x and p==phase: visit(v)
                active.remove(x)
                found.add(x)
            for x in roots: visit(x)
            return sorted(found)
        for phase in PHASES: walk(comps,phase)
        need(type(f["profiles"]) is list and 0<len(f["profiles"])<=16,"PROFILE_COUNT")
        profile_ids=set()
        reports=[]
        selected=set()
        for pr in f["profiles"]:
            need(shape(pr,"id target_node kind requirements facts note decision") and valid_key(pr["id"]) and pr["id"] not in profile_ids and type(pr["target_node"]) is str and pr["target_node"] in nodes and pr["kind"] in KINDS and pr["decision"]=="HOLD" and message(pr["note"]),"PROFILE_SHAPE")
            profile_ids.add(pr["id"])
            need(nodes[pr["target_node"]]["kind"] not in {"related_work","unresolved_variant","evaluation_context"},"PROFILE_TARGET")
            need(not(mid=="wam:dreamdojo" and pr["kind"]=="policy_simulation"),"WORLD_MODEL_NOT_POLICY")
            need(not(mid=="wam:unipi" and pr["kind"]!="method_documentary"),"UNIPI_METHOD_ONLY")
            need(shape(pr["requirements"]," ".join(PHASES)),"REQUIREMENTS_SHAPE")
            phases={}
            for phase in PHASES:
                items=pr["requirements"][phase]
                need(type(items) is list and len(items)<=64 and all(type(x) is str and x in comps for x in items) and len(set(items))==len(items),"REQUIREMENT_REF")
                phases[phase]=walk(items,phase)
            # Derive training ancestry from selected runtime nodes, never the reverse.
            lineage=walk(phases["inference"]+phases["training_lineage"],"training_lineage")
            phases["training_lineage"]=sorted(set(lineage)-set(phases["inference"]))
            conditional=walk(phases["inference"]+phases["conditional"],"conditional")
            phases["conditional"]=sorted(set(conditional)-set(phases["inference"]))
            need(bool(phases["inference"]),"EMPTY_INFERENCE")
            runtime_roles={comps[x]["role"] for x in phases["inference"]}
            need(not runtime_roles & {"training_data","evaluation_data","evaluation_environment"},"PHASE_ROLE")
            if pr["kind"]=="hosted_documentary":
                need(runtime_roles=={"remote_service"},"HOSTED_NOT_LOCAL")
            else:
                need({"code","runtime","configuration"}<=runtime_roles and bool(runtime_roles&{"checkpoint","predictor","action_decoder","backbone"}),"CORE_REQUIREMENTS")
                need("remote_service" not in runtime_roles,"HOSTED_NOT_LOCAL")
            if pr["kind"] in {"policy_simulation","world_prediction"}:
                roles={comps[x]["role"] for x in phases["evaluation"]}
                need(bool(roles) and roles<={"evaluation_environment","evaluation_data"} and ("evaluation_environment" in roles or pr["kind"]=="world_prediction"),"EVALUATION_REQUIREMENTS")
            # Reviewed assembly-specific distinctions; fail closed on accidental substitutions.
            if mid=="wam:vpp" and pr["id"]=="calvin-assembly":
                need({"calvin-action","calvin-video","clip","config"}<=set(phases["inference"]) and not {"general-video","prediction-config"}&set(phases["inference"]),"VARIANT_DEPENDENCY")
            if mid=="wam:vpp" and pr["id"]=="general-prediction":
                need({"general-video","clip","prediction-config"}<=set(phases["inference"]) and not {"calvin-action","calvin-video","config"}&set(phases["inference"]),"VARIANT_DEPENDENCY")
            if mid=="wam:cosmos-policy" and pr["id"] in {"libero-predict2","robocasa-predict2"}:
                correct="libero" if pr["id"]=="libero-predict2" else "robocasa"
                wrong="robocasa" if correct=="libero" else "libero"
                need({correct,correct+"-config",correct+"-runtime"}<=set(phases["inference"]) and not any(x.startswith(wrong) for x in phases["inference"]),"VARIANT_DEPENDENCY")
            if mid=="wam:mimic-video":
                need({"cosmos-guardrail","llama-guard"}<=set(phases["inference"]),"DEFAULT_GUARDRAILS_REQUIRED")
                variants={"bridge-pretrained","bridge-finetuned","libero-selector"}
                need(len(variants&set(phases["inference"]))==1 and "collection" not in phases["inference"],"VARIANT_DEPENDENCY")
            if mid=="wam:parvulus" and pr["id"]=="action-only-libero":
                need({"action-only","t5","scale"}<=set(phases["inference"]) and not {"full","auxiliary"}&set(phases["inference"]),"VARIANT_DEPENDENCY")
            need(type(pr["facts"]) is list and 0<len(pr["facts"])<=16,"FACTS")
            fact_keys=set()
            for fact in pr["facts"]:
                need(shape(fact,"key value evidence") and type(fact["key"]) is str and re.fullmatch(r"[a-z0-9]+(?:_[a-z0-9]+)*",fact["key"]) and fact["key"] not in fact_keys and message(fact["value"]),"FACT_SHAPE")
                evidence(fact["evidence"])
                fact_keys.add(fact["key"])
            selected.update(x for values in phases.values() for x in values)
            # Local gap inventory derived from referenced observations, never a rights grant.
            gaps=[]
            for phase in PHASES:
                for component_id in phases[phase]:
                    c=comps[component_id]
                    slot=slots.get(c["slot"])
                    locator=slot["locator"] if slot is not None else c["locator"]
                    license_decl=slot["license"] if slot is not None else c["license"]
                    issues=["EXACT_ASSET_BYTES_UNVERIFIED","RIGHTS_NOT_REVIEWED"]
                    if locator is None: issues.append("EXACT_ASSET_LOCATOR_UNRESOLVED")
                    if license_decl is None: issues.append("LICENSE_DECLARATION_UNKNOWN")
                    if slot is not None and slot["observation"]=="reported_unavailable": issues.append("PUBLISHER_REPORTS_UNAVAILABLE")
                    if slot is not None and slot["observation"]=="unknown": issues.append("PRIOR_ARTIFACT_OBSERVATION_UNKNOWN")
                    if c["requested_revision"] is not None: issues.append("PUBLISHER_REQUESTED_REVISION_NOT_RETRIEVED")
                    if c["selector"] is not None: issues.append("SELECTOR_NOT_RESOLVED_FILE_MANIFEST")
                    gaps.append({"phase":phase,"component_id":component_id,"role":c["role"],"issues":issues})
            scoped={"hosted_documentary":"HOSTED_SERVICE_NOT_LOCAL_REPRODUCTION","method_documentary":"ORIGINAL_IMPLEMENTATION_INCOMPLETE","posttraining_documentary":"TRAINING_OR_ADAPTATION_NOT_EVALUATION","physical_documentary":"PHYSICAL_EXECUTION_OUT_OF_SCOPE","world_prediction":"WORLD_PREDICTION_NOT_POLICY_EVIDENCE"}
            blockers=list(GATES)+([scoped[pr["kind"]]] if pr["kind"] in scoped else [])
            reports.append({"profile_id":pr["id"],"target_node":pr["target_node"],"kind":pr["kind"],"closure":phases,"component_gaps":gaps,"decision":"HOLD","ready":False,"blockers":blockers,"execution_authority":False})
        referenced={comps[x]["slot"] for x in selected if comps[x]["slot"] is not None}
        results.append({"candidate_id":mid,"profiles":sorted(reports,key=lambda x:x["profile_id"]),"unselected_review_slots":sorted(set(slots)-referenced),"unselected_components":sorted(set(comps)-selected),"decision":"HOLD"})
        for key,value in (("families",1),("profiles",len(reports)),("components",len(comps)),("edges",len(edges)),("new_sources",len(f["sources"]))): counts[key]+=value
    need(seen==set(old),"COVERAGE")
    return {"profile":"wam-knowledge-lineage-local-report-v1","lineage_sha256":hashlib.sha256(raw).hexdigest(),"counts":counts,"families":sorted(results,key=lambda x:x["candidate_id"]),"real_artifact_bytes_verified":False,"live_writes":0,"publication_authority":False,"execution_authority":False}

if __name__=="__main__":
    print(json.dumps(validate(LINEAGE.read_bytes(),REVIEW.read_bytes(),PACKAGE.read_bytes(),INPUT.read_bytes(),SEED.read_bytes()),indent=2))
