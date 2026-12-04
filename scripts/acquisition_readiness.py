"""Additive local documentary readiness review; never fetches, loads or acquires artifacts."""
import hashlib
import json
import re
from urllib.parse import urlsplit
from manifest_requirements import MANIFEST, LINEAGE, REVIEW, PACKAGE, INPUT, SEED, ROOT, verify as verify_prior, read_json, blob, https, shape, message, valid_key, path_ok, repository_ok

READINESS=ROOT/"audit/wam-know-004a/readiness-review.json"
BASELINE={"commit":"4449381144a954e55a8ae5c6f2f30d7fe49538a7","manifest_blob":"d8e61b373dbed0d81b868fb6b09b61f54ae2212e"}
HEX40=re.compile(r"[0-9a-f]{40}\Z")
HEX64=re.compile(r"[0-9a-f]{64}\Z")
OBS={"git_text","pinned_card","pinned_listing","pinned_pointer","pinned_rendered_text","mutable_terms","mutable_card","mutable_pointer","standard_license_text","indexed_only","not_retrieved"}
RIGHTS={"pinned_license_text","pinned_card_linked_text","mutable_gated_terms","mutable_dataset_card","unknown","indexed_declaration","pinned_card_standard_text"}
LOADERS={"unsafe_pickle_or_partial_load","configuration_unresolved","bounded_data_validation_required","runtime_unresolved","evaluation_unresolved","lineage_only","conditional_not_selected","loader_selection_unresolved"}

def need(ok,code):
    if not ok: raise ValueError(code)
def match(p,x): return type(x) is str and p.fullmatch(x) is not None
def strings(items,max_count=16):
    return type(items) is list and 0<len(items)<=max_count and all(message(x) for x in items)
def verify(raw,manifest_raw,lineage_raw,review_raw,audit_raw,identity_raw,seed_raw):
    need(blob(manifest_raw)==BASELINE["manifest_blob"],"MANIFEST_DRIFT")
    parent=verify_prior(manifest_raw,lineage_raw,review_raw,audit_raw,identity_raw,seed_raw)
    need(parent["counts"]["plans"]==2 and parent["counts"]["ready"]==0 and parent["counts"]["admitted"]==0,"PRIOR_HOLD")
    old={(x["candidate_id"],x["profile_id"]):x for x in read_json(manifest_raw)["plans"]}
    prior_reports={(x["candidate_id"],x["profile_id"]):x for x in parent["plans"]}
    d=read_json(raw)
    need(shape(d,"format mode review_date baseline plans") and d["format"]=="wam-knowledge-acquisition-readiness-local-v1" and d["mode"]=="documentary-only" and d["review_date"]=="2026-12-04" and d["baseline"]==BASELINE,"BOUNDARY")
    need(type(d["plans"]) is list and len(d["plans"])==len(old),"PLAN_COVERAGE")
    counts={"plans":0,"phase_components":0,"file_refs":0,"git_exact_metadata_lengths":0,"pinned_publisher_sha256":0,"unbound_pointer_refreshes":0,"unknown_integer_lengths":0,"new_observations":0,"rights_scopes":0,"conditional_alternatives":0,"acquisition_ready":0,"admitted":0}
    out=[]; seen=set()
    for p in d["plans"]:
        need(shape(p,"candidate_id profile_id decision git_tree observations rights file_reviews pointer_refresh components alternatives derived_boundary") and type(p["candidate_id"]) is str and type(p["profile_id"]) is str and p["decision"]=="HOLD" and message(p["derived_boundary"]),"PLAN_SHAPE")
        key=(p["candidate_id"],p["profile_id"])
        need(key in old and key not in seen,"PLAN_TARGET")
        seen.add(key)
        o=old[key]
        oldsrc={x["id"]:x for x in o["sources"]}
        expected={(f["source"],f["path"]):(i["phase"],i["component"]) for i in o["items"] for f in i["files"]}
        need(len(expected)==sum(len(i["files"]) for i in o["items"]),"PARENT_FILE_COVERAGE")
        parent_files={(f["source"],f["path"]):f for item in prior_reports[key]["requirements"] for f in item["files"]}
        need(set(expected)==set(parent_files),"PARENT_FILE_COVERAGE")
        evidence={}
        need(type(p["observations"]) is list and 0<len(p["observations"])<=64,"OBSERVATION_COUNT")
        for s in p["observations"]:
            need(shape(s,"id kind url repository revision path git_blob note") and valid_key(s["id"]) and s["id"] not in evidence and s["kind"] in OBS and https(s["url"]) and message(s["note"]),"OBSERVATION_SHAPE")
            need(s["repository"] is None or repository_ok(s["repository"]),"OBSERVATION_REPOSITORY")
            need(s["path"] is None or path_ok(s["path"]),"OBSERVATION_PATH")
            k=s["kind"];r=s["repository"];v=s["revision"];path=s["path"]
            if k=="git_text":
                need(r is not None and urlsplit(r).hostname=="github.com" and match(HEX40,v) and path is not None and match(HEX40,s["git_blob"]) and s["url"]==r+"/blob/"+v+"/"+path,"GIT_TEXT_PIN")
            else:
                need(s["git_blob"] is None,"NOT_GIT_TEXT")
                if k in {"pinned_card","pinned_listing","pinned_pointer","pinned_rendered_text"}:
                    need(r is not None and urlsplit(r).hostname=="huggingface.co" and match(HEX40,v),"HF_REVISION")
                    expected_url=r+"/tree/"+v if k=="pinned_listing" else r+"/blob/"+v+"/"+str(path)
                    need((path is None if k=="pinned_listing" else path is not None) and s["url"]==expected_url,"SOURCE_URL_BINDING")
                elif k!="not_retrieved":
                    need(v is None,"UNVERIFIED_REVISION")
                else:
                    need(v is None or match(HEX40,v),"UNVERIFIED_REVISION")
            evidence[s["id"]]=s
        def evid(ids):
            need(strings(ids) and len(ids)==len(set(ids)),"EVIDENCE_REF")
            for x in ids:
                need(x in evidence or x.startswith("prior:") and x[6:] in oldsrc,"EVIDENCE_REF")
        t=p["git_tree"]
        need(shape(t,"repository revision url files") and repository_ok(t["repository"]) and urlsplit(t["repository"]).hostname=="github.com" and match(HEX40,t["revision"]) and t["url"]=="https://api.github.com/repos/"+t["repository"][19:]+"/git/trees/"+t["revision"]+"?recursive=1","TREE_SOURCE")
        tf={}
        need(type(t["files"]) is list and 0<len(t["files"])<=64,"TREE_FILES")
        for f in t["files"]:
            need(shape(f,"path git_blob byte_length mode") and path_ok(f["path"]) and f["path"] not in tf and match(HEX40,f["git_blob"]) and type(f["byte_length"]) is int and 0<f["byte_length"]<=2**53-1 and f["mode"]=="100644","TREE_FILE")
            tf[f["path"]]=f
        rights={}
        need(type(p["rights"]) is list and 0<len(p["rights"])<=16,"RIGHTS_COUNT")
        for r in p["rights"]:
            need(shape(r,"id repository revision label basis evidence scope_note decision") and valid_key(r["id"]) and r["id"] not in rights and r["basis"] in RIGHTS and r["decision"]=="pending" and message(r["scope_note"]),"RIGHTS_SHAPE")
            need(r["repository"] is None or repository_ok(r["repository"]),"RIGHTS_SCOPE")
            need(r["revision"] is None or match(HEX40,r["revision"]),"RIGHTS_SCOPE")
            need(r["label"] is None if r["basis"]=="unknown" else message(r["label"]),"RIGHTS_LABEL")
            evid(r["evidence"])
            ev=[evidence[x] for x in r["evidence"] if x in evidence]
            scoped=[x for x in ev if x["repository"]==r["repository"] and x["revision"]==r["revision"]]
            basis=r["basis"]
            if basis=="pinned_license_text":
                need(any(x["kind"]=="git_text" and x["path"]=="LICENSE" for x in scoped),"RIGHTS_EVIDENCE")
            elif basis=="pinned_card_linked_text":
                need(any(x["kind"]=="pinned_card" for x in scoped) and any(x["kind"]=="git_text" and x["path"]=="LICENSE" for x in ev),"RIGHTS_EVIDENCE")
            elif basis=="pinned_card_standard_text":
                need(any(x["kind"]=="pinned_card" for x in scoped) and any(x["kind"]=="standard_license_text" for x in ev),"RIGHTS_EVIDENCE")
            elif basis in {"mutable_gated_terms","mutable_dataset_card","indexed_declaration"}:
                want={"mutable_gated_terms":"mutable_terms","mutable_dataset_card":"mutable_card","indexed_declaration":"indexed_only"}[basis]
                need(r["revision"] is None and any(x["kind"]==want for x in scoped),"RIGHTS_EVIDENCE")
            rights[r["id"]]=r
        reviews=[]
        seen_files=set()
        need(type(p["file_reviews"]) is list and len(p["file_reviews"])==len(expected),"FILE_COVERAGE")
        for x in p["file_reviews"]:
            need(shape(x,"source path rights") and type(x["source"]) is str and path_ok(x["path"]) and type(x["rights"]) is str and x["rights"] in rights,"FILE_REVIEW_SHAPE")
            pair=(x["source"],x["path"])
            need(pair in expected and pair not in seen_files,"FILE_COVERAGE")
            seen_files.add(pair)
            old_s=oldsrc[pair[0]]
            f=parent_files[pair]
            raw_file=next(y for y in old_s["files"] if y["path"]==pair[1])
            r=rights[x["rights"]]
            need((r["repository"],r["revision"])==(f["repository"],f["revision"]),"CROSS_SCOPE_RIGHTS")
            exact_length=None
            size_basis="rounded_publisher_label" if f["size_label"] else "not_established"
            if old_s["kind"]=="git_text":
                need((t["repository"],t["revision"])==(f["repository"],f["revision"]) and pair[1] in tf and tf[pair[1]]["git_blob"]==raw_file["git_blob"],"TREE_FILE_PIN")
                exact_length=tf[pair[1]]["byte_length"]
                size_basis="immutable_git_tree_metadata"
                counts["git_exact_metadata_lengths"]+=1
            else:
                counts["unknown_integer_lengths"]+=1
            if f["candidate_expected_sha256"] is not None: counts["pinned_publisher_sha256"]+=1
            reviews.append({"phase":expected[pair][0],"component":expected[pair][1],"source":pair[0],"repository":f["repository"],"revision":f["revision"],"path":pair[1],"source_confidence":f["observation"],"git_blob":raw_file["git_blob"],"publisher_size_label":f["size_label"],"exact_length_metadata":exact_length,"size_basis":size_basis,"publisher_sha256_candidate":f["candidate_expected_sha256"],"independently_approved_expected_sha256":None,"observed_sha256":None,"rights_scope":x["rights"],"license_declaration":r["label"],"rights_basis":r["basis"],"rights_review":"pending","loader_gate":f["format_gate"],"bytes_verified":False,"acquisition_ready":False})
        need(seen_files==set(expected),"FILE_COVERAGE")
        refreshed=set()
        need(type(p["pointer_refresh"]) is list and 0<len(p["pointer_refresh"])<=8,"POINTER_COVERAGE")
        for x in p["pointer_refresh"]:
            need(shape(x,"source path sha256 xet_hash evidence") and type(x["source"]) is str and x["source"] in oldsrc and x["source"] not in refreshed and path_ok(x["path"]) and match(HEX64,x["sha256"]) and match(HEX64,x["xet_hash"]) and x["sha256"]!=x["xet_hash"] and type(x["evidence"]) is str and x["evidence"] in evidence,"POINTER_SHAPE")
            s=oldsrc[x["source"]];ev=evidence[x["evidence"]]
            need(s["kind"] in {"hf_pinned_pointer","hf_mutable_pointer"} and ev["kind"]==("pinned_pointer" if s["kind"]=="hf_pinned_pointer" else "mutable_pointer") and (ev["repository"],ev["revision"],ev["path"])==(s["repository"],s["revision"],x["path"]),"POINTER_SCOPE")
            need(len(s["files"])==1 and (s["files"][0]["path"],s["files"][0]["sha256"],s["files"][0]["xet_hash"])==(x["path"],x["sha256"],x["xet_hash"]),"POINTER_DRIFT_REVIEW_REQUIRED")
            refreshed.add(x["source"])
            if s["kind"]=="hf_mutable_pointer": counts["unbound_pointer_refreshes"]+=1
        need(refreshed=={s["id"] for s in oldsrc.values() if s["kind"] in {"hf_pinned_pointer","hf_mutable_pointer"}},"POINTER_COVERAGE")
        required={(i["phase"],i["component"]) for i in o["items"]+o["supplements"]}
        c_seen=set()
        need(type(p["components"]) is list and len(p["components"])==len(required),"PHASE_COVERAGE")
        for c in p["components"]:
            need(shape(c,"component phase evidence rights loader actions status") and type(c["component"]) is str and type(c["phase"]) is str and c["loader"] in LOADERS and c["status"]=="HOLD" and strings(c["actions"]),"COMPONENT_SHAPE")
            k=(c["phase"],c["component"])
            need(k in required and k not in c_seen,"PHASE_COVERAGE")
            c_seen.add(k)
            evid(c["evidence"])
            need(strings(c["rights"]) and len(c["rights"])==len(set(c["rights"])) and all(x in rights for x in c["rights"]),"COMPONENT_RIGHTS")
            need({x["rights_scope"] for x in reviews if (x["phase"],x["component"])==k}<=set(c["rights"]),"COMPONENT_RIGHTS")
            if c["phase"]=="training_lineage": need(c["loader"]=="lineage_only","PHASE_LOADER")
            if c["phase"]=="conditional": need(c["loader"]=="conditional_not_selected","PHASE_LOADER")
        need(c_seen==required,"PHASE_COVERAGE")
        alternatives=[]
        need(type(p["alternatives"]) is list and len(p["alternatives"])<=4,"ALTERNATIVES")
        for a in p["alternatives"]:
            need(shape(a,"id phase repository revision path git_blob byte_length evidence rights selection note") and a["id"]=="projected-embedding-cache" and key[0]=="wam:parvulus" and a["phase"]=="conditional" and a["selection"]=="unselected" and message(a["note"]),"ALTERNATIVE_BOUNDARY")
            need((a["repository"],a["revision"])==(t["repository"],t["revision"]) and a["path"]=="assets/projected_embeddings_libero_40.json" and a["path"] in tf and (a["git_blob"],a["byte_length"])==(tf[a["path"]]["git_blob"],tf[a["path"]]["byte_length"]),"ALTERNATIVE_PIN")
            evid(a["evidence"])
            need(type(a["rights"]) is str and a["rights"] in rights and (rights[a["rights"]]["repository"],rights[a["rights"]]["revision"])==(a["repository"],a["revision"]),"CROSS_SCOPE_RIGHTS")
            alternatives.append({**a,"bytes_verified":False,"acquisition_ready":False,"rights_review":"pending","expected_sha256":None})
        need(len(alternatives)==(1 if key[0]=="wam:parvulus" else 0),"ALTERNATIVE_COVERAGE")
        # Narrow specific reviewer findings are not mutable caller authority.
        by={c["component"]:c for c in p["components"]}
        if key[0]=="wam:cosmos-policy":
            need(all(by[x]["loader"]=="unsafe_pickle_or_partial_load" for x in ("code","libero","libero-t5","base-visual-tokenizer")),"UNSAFE_LOADER_NOT_CLEARED")
            need(rights["cosmos-policy"]["label"]=="NVIDIA NSCLv1" and rights["cosmos-policy"]["basis"]=="pinned_card_linked_text","RIGHTS_NO_UPGRADE")
            need(rights["cosmos-base"]["basis"]=="mutable_gated_terms","RIGHTS_NO_UPGRADE")
        else:
            need(by["code"]["loader"]=="unsafe_pickle_or_partial_load" and by["t5"]["loader"]=="loader_selection_unresolved","UNSAFE_LOADER_NOT_CLEARED")
            need(rights["par-weights"]["basis"]=="indexed_declaration" and rights["par-weights"]["revision"] is None,"RIGHTS_NO_UPGRADE")
        counts["plans"]+=1;counts["phase_components"]+=len(c_seen);counts["file_refs"]+=len(reviews)
        counts["new_observations"]+=len(evidence);counts["rights_scopes"]+=len(rights);counts["conditional_alternatives"]+=len(alternatives)
        out.append({"candidate_id":key[0],"profile_id":key[1],"decision":"HOLD","file_reviews":reviews,"phase_requirements":p["components"],"conditional_alternatives":alternatives,"unbound_pointer_observations":prior_reports[key]["unbound_pointer_observations"],"derived_boundary":p["derived_boundary"],"acquisition_ready":False,"actual_custody_established":False,"loader_approved":False,"rights_clearance":False})
    need(seen==set(old),"PLAN_COVERAGE")
    return {"profile":"wam-knowledge-acquisition-readiness-local-report-v1","review_sha256":hashlib.sha256(raw).hexdigest(),"counts":counts,"plans":out,"actual_acquisition_authority":False,"artifact_bytes_verified":False,"publication_authority":False,"execution_authority":False,"live_writes":0}

if __name__=="__main__":
    print(json.dumps(verify(READINESS.read_bytes(),MANIFEST.read_bytes(),LINEAGE.read_bytes(),REVIEW.read_bytes(),PACKAGE.read_bytes(),INPUT.read_bytes(),SEED.read_bytes()),indent=2))
