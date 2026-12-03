"""Local exact-manifest REQUIREMENTS; no artifact fetch, loading, hashing or storage."""
import hashlib
import json
import re
from urllib.parse import urlsplit
from lineage_review import LINEAGE, REVIEW, PACKAGE, INPUT, SEED, ROOT, validate as validate_lineage, read_json, blob, https, shape, message, valid_key

MANIFEST=ROOT/"audit/wam-know-003c/manifest-requirements.json"
BASELINE={"commit":"5461d8bb3dd6e32e2405edf6bdea8b2e07ea794f","lineage_blob":"e436d41cd9b8480c335984c4a6e5478480374756"}
TARGETS={("wam:cosmos-policy","libero-predict2"),("wam:parvulus","action-only-libero")}
HEX40=re.compile(r"[0-9a-f]{40}\Z")
HEX64=re.compile(r"[0-9a-f]{64}\Z")
KINDS={"git_text","hf_pinned_tree","hf_pinned_pointer","hf_mutable_pointer","hf_pinned_card","hf_indexed","hf_gated","not_retrieved"}
SUPPLEMENTS={("wam:cosmos-policy","base-visual-tokenizer","inference"),("wam:cosmos-policy","t5-cache-miss-path","conditional")}
GATES=("INDEPENDENT_EXPECTED_MANIFEST_REQUIRED","EXACT_BYTE_LENGTHS_AND_SHA256_REQUIRED","VERIFIED_BYTE_CUSTODY_REQUIRED","LICENSE_ACCESS_AND_PURPOSE_REVIEW_REQUIRED","FORMAT_AND_SAFE_LOADER_REVIEW_REQUIRED","FULL_DEPENDENCY_CLOSURE_REQUIRED","EFFECTIVE_RUNTIME_AND_EVALUATOR_REQUIRED","CANONICAL_OWNER_ADMISSION_REQUIRED","REGIA_CUSTODY_DECISION_REQUIRED")

def need(ok,code):
    if not ok: raise ValueError(code)

def match(pattern,x):
    return type(x) is str and pattern.fullmatch(x) is not None

def path_ok(x):
    return type(x) is str and 0<len(x)<=300 and all(re.fullmatch(r"[A-Za-z0-9_.-]+",p) and p not in (".","..") for p in x.split("/"))

def repository_ok(x):
    if not https(x): return False
    p=urlsplit(x)
    return p.netloc in ("github.com","huggingface.co") and p.query=="" and len(p.path.split("/")) in (3,4) and all(path_ok(v) for v in p.path[1:].split("/"))

def verify(raw,lineage_raw,review_raw,audit_raw,identity_raw,seed_raw):
    need(blob(lineage_raw)==BASELINE["lineage_blob"],"LINEAGE_DRIFT")
    lineage=validate_lineage(lineage_raw,review_raw,audit_raw,identity_raw,seed_raw)
    need(lineage["counts"]["admitted"]==0 and lineage["counts"]["ready"]==0,"PRIOR_ADMISSION")
    expected={(f["candidate_id"],p["profile_id"]):p for f in lineage["families"] for p in f["profiles"] if (f["candidate_id"],p["profile_id"]) in TARGETS}
    need(set(expected)==TARGETS,"TARGET_DRIFT")
    d=read_json(raw)
    need(shape(d,"format mode review_date baseline plans") and d["format"]=="wam-knowledge-manifest-requirements-local-v1" and d["mode"]=="documentary-only" and d["baseline"]==BASELINE and d["review_date"]=="2026-12-04","BOUNDARY")
    need(type(d["plans"]) is list and len(d["plans"])==2,"PLAN_COVERAGE")
    seen=set()
    results=[]
    counts={"plans":0,"components":0,"supplements":0,"sources":0,"selected_file_refs":0,"unbound_pointer_observations":0,"pinned_declared_hashes":0,"ready":0,"admitted":0}
    for plan in d["plans"]:
        need(shape(plan,"candidate_id profile_id decision sources items supplements unbound_observations excluded rights_notes") and type(plan["candidate_id"]) is str and type(plan["profile_id"]) is str and plan["decision"]=="HOLD","PLAN_SHAPE")
        key=(plan["candidate_id"],plan["profile_id"])
        need(key in expected and key not in seen,"PLAN_TARGET")
        seen.add(key)
        sources={}
        need(type(plan["sources"]) is list and 0<len(plan["sources"])<=48,"SOURCE_COUNT")
        for s in plan["sources"]:
            need(shape(s,"id kind repository revision url files note") and valid_key(s["id"]) and s["id"] not in sources and s["kind"] in KINDS and repository_ok(s["repository"]) and https(s["url"]) and message(s["note"]),"SOURCE_SHAPE")
            k=s["kind"]; repo=s["repository"]; rev=s["revision"]
            need(type(s["files"]) is list and len(s["files"])<=64,"SOURCE_FILES")
            pinned=k in {"git_text","hf_pinned_tree","hf_pinned_pointer","hf_pinned_card"}
            need(match(HEX40,rev) if pinned else rev is None or k=="not_retrieved" and match(HEX40,rev),"SOURCE_REVISION")
            if k.startswith("hf_"): need(urlsplit(repo).hostname=="huggingface.co","SOURCE_HOST")
            if k=="git_text": need(urlsplit(repo).hostname=="github.com" and len(s["files"])==1,"GIT_SCOPE")
            if k in {"hf_pinned_pointer","hf_mutable_pointer"}: need(len(s["files"])==1,"POINTER_SHAPE")
            if k in {"hf_pinned_card","hf_gated","not_retrieved"}: need(not s["files"],"NO_INVENTED_LISTING")
            if k in {"hf_pinned_tree","hf_indexed"}: need(bool(s["files"]),"SOURCE_FILES")
            paths=set()
            for f in s["files"]:
                need(shape(f,"path size_label sha256 xet_hash git_blob") and path_ok(f["path"]) and f["path"] not in paths,"FILE_SHAPE")
                paths.add(f["path"])
                need(f["size_label"] is None or type(f["size_label"]) is str and re.fullmatch(r"[0-9]+(?:\.[0-9]+)? (?:Bytes|kB|MB|GB)",f["size_label"]),"SIZE_METADATA")
                if k in {"hf_pinned_pointer","hf_mutable_pointer"}:
                    need(match(HEX64,f["sha256"]) and match(HEX64,f["xet_hash"]) and f["sha256"]!=f["xet_hash"] and f["git_blob"] is None,"POINTER_DIGEST")
                elif k=="git_text":
                    need(match(HEX40,f["git_blob"]) and f["sha256"] is None and f["xet_hash"] is None,"GIT_NOT_BINARY_DIGEST")
                else:
                    need(f["sha256"] is None and f["xet_hash"] is None and f["git_blob"] is None,"UNVERIFIED_DIGEST")
            if k=="hf_pinned_tree": need(s["url"]==repo+"/tree/"+rev,"SOURCE_URL_BINDING")
            elif k in {"git_text","hf_pinned_pointer","hf_mutable_pointer"}: need(s["url"]==repo+"/blob/"+(rev or "main")+"/"+s["files"][0]["path"],"SOURCE_URL_BINDING")
            elif k=="hf_pinned_card": need(s["url"]==repo+"/blob/"+rev+"/README.md","SOURCE_URL_BINDING")
            elif k in {"hf_indexed","hf_gated"}: need(s["url"]==repo,"SOURCE_URL_BINDING")
            sources[s["id"]]=s
        def evidence(ids):
            need(type(ids) is list and 0<len(ids)<=16 and all(type(x) is str and x in sources for x in ids) and len(ids)==len(set(ids)),"EVIDENCE_REF")
        def file_ref(x,unbound=False):
            need(shape(x,"source path") and type(x["source"]) is str and x["source"] in sources and path_ok(x["path"]),"FILE_REF")
            s=sources[x["source"]]
            f=next((v for v in s["files"] if v["path"]==x["path"]),None)
            need(f is not None,"FILE_NOT_IN_SOURCE")
            need((s["kind"]=="hf_mutable_pointer") if unbound else s["kind"] in {"git_text","hf_pinned_tree","hf_pinned_pointer","hf_indexed"},"MUTABLE_POINTER_NOT_PIN")
            ext=f["path"].rsplit(".",1)[-1].lower()
            risk="unsafe_serialization_review_required" if ext in {"pt","pth","pkl","bin","pickle","ckpt"} else "format_and_loader_review_required"
            return {"source":s["id"],"repository":s["repository"],"revision":s["revision"],"path":f["path"],
                    "observation":s["kind"],"size_label":f["size_label"],"exact_byte_length":None,
                    "declared_sha256":f["sha256"],"candidate_expected_sha256":f["sha256"] if s["kind"]=="hf_pinned_pointer" else None,
                    "observed_sha256":None,"format_gate":risk,"bytes_verified":False}
        def unknown(x):
            need(shape(x,"repository path reason evidence") and (x["repository"] is None or repository_ok(x["repository"])) and (x["path"] is None or path_ok(x["path"])) and message(x["reason"]),"UNRESOLVED_SHAPE")
            evidence(x["evidence"])
        need(type(plan["items"]) is list and 0<len(plan["items"])<=32,"ITEMS")
        phases=expected[key]["closure"]
        required={(p,c) for p,ids in phases.items() for c in ids}
        covered=set()
        records=[]
        selected=set()
        def item_files(item):
            need(type(item["files"]) is list and len(item["files"])<=24 and type(item["unresolved"]) is list and len(item["unresolved"])<=24 and bool(item["files"] or item["unresolved"]) and message(item["note"]),"ITEM_EMPTY")
            for u in item["unresolved"]: unknown(u)
            out=[]
            for x in item["files"]:
                a=file_ref(x)
                ident=(a["repository"],a["revision"],a["path"])
                need(ident not in selected,"DUPLICATE_SELECTED_FILE")
                selected.add(ident)
                out.append(a)
                counts["selected_file_refs"]+=1
                if a["candidate_expected_sha256"] is not None: counts["pinned_declared_hashes"]+=1
            return out
        for item in plan["items"]:
            need(shape(item,"component phase files unresolved note") and type(item["component"]) is str and type(item["phase"]) is str,"ITEM_SHAPE")
            k=(item["phase"],item["component"])
            need(k in required and k not in covered,"COMPONENT_COVERAGE")
            covered.add(k)
            out=item_files(item)
            records.append({"phase":item["phase"],"component":item["component"],"files":out,"unresolved_count":len(item["unresolved"]),"status":"HOLD"})
        need(covered==required,"COMPONENT_COVERAGE")
        need(type(plan["supplements"]) is list and len(plan["supplements"])<=8,"SUPPLEMENTS")
        supplements=set()
        for item in plan["supplements"]:
            need(shape(item,"component phase evidence files unresolved note") and valid_key(item["component"]) and type(item["phase"]) is str,"SUPPLEMENT_SHAPE")
            k=(key[0],item["component"],item["phase"])
            need(k in SUPPLEMENTS and k not in supplements,"SUPPLEMENT_SCOPE")
            supplements.add(k)
            evidence(item["evidence"])
            need(not item["files"] and bool(item["unresolved"]),"SUPPLEMENT_NOT_APPROVED")
            records.append({"phase":item["phase"],"component":item["component"],"files":item_files(item),"unresolved_count":len(item["unresolved"]),"status":"HOLD","supplement":True})
        need(supplements=={x for x in SUPPLEMENTS if x[0]==key[0]},"SUPPLEMENT_SCOPE")
        need(type(plan["unbound_observations"]) is list and len(plan["unbound_observations"])<=8,"UNBOUND_COUNT")
        unbound=[file_ref(x,True) for x in plan["unbound_observations"]]
        need(len({(x["repository"],x["path"]) for x in unbound})==len(unbound),"DUPLICATE_UNBOUND")
        need({x["source"] for x in unbound}=={s["id"] for s in sources.values() if s["kind"]=="hf_mutable_pointer"},"UNBOUND_COVERAGE")
        need(type(plan["excluded"]) is list and len(plan["excluded"])<=16,"EXCLUSIONS")
        excluded=set()
        for x in plan["excluded"]:
            need(shape(x,"repository path reason") and repository_ok(x["repository"]) and (x["path"] is None or path_ok(x["path"])) and message(x["reason"]),"EXCLUSION_SHAPE")
            need((x["repository"],x["path"]) not in excluded,"DUPLICATE_EXCLUSION")
            excluded.add((x["repository"],x["path"]))
        need(not any((r,p) in excluded for r,_,p in selected),"EXCLUDED_FILE_SELECTED")
        need(type(plan["rights_notes"]) is list and len(plan["rights_notes"])<=8,"RIGHTS_NOTES")
        for x in plan["rights_notes"]:
            need(shape(x,"source scope label note") and type(x["source"]) is str and x["source"] in sources and sources[x["source"]]["kind"] in {"hf_pinned_card","hf_pinned_tree","hf_gated"} and x["scope"]==sources[x["source"]]["repository"] and message(x["label"]) and message(x["note"]),"RIGHTS_SCOPE")
        # Narrow reviewer decisions anchored to selected lineage, not general loader support.
        by_component={r["component"]:r for r in records}
        def names(c): return {(f["repository"],f["path"],f["revision"]) for f in by_component[c]["files"]}
        if key[0]=="wam:cosmos-policy":
            r="https://huggingface.co/nvidia/Cosmos-Policy-LIBERO-Predict2-2B"; rev="cb689ec0e3347c13667d70a78a3447388f5c3bb8"
            need(names("libero")=={(r,"Cosmos-Policy-LIBERO-Predict2-2B.pt",rev)} and names("libero-stats")=={(r,"libero_dataset_statistics.json",rev)} and names("libero-t5")=={(r,"libero_t5_embeddings.pkl",rev)},"COSMOS_FILE_BINDING")
        else:
            r="https://huggingface.co/google-t5/t5-small"; rev="df1b051c49625cf57a3d0d8d3863ed4d13564fe4"
            need(names("action-only")=={("https://huggingface.co/aasivas/Parvulus","parvulus.safetensors",None)},"PARVULUS_UNRESOLVED_RELEASE")
            need(names("t5")=={(r,p,rev) for p in ("model.safetensors","config.json","spiece.model","tokenizer.json","tokenizer_config.json")},"T5_FILE_BINDING")
        results.append({"candidate_id":key[0],"profile_id":key[1],"requirements":records,"unbound_pointer_observations":unbound,"decision":"HOLD","blockers":list(GATES),"actual_custody_established":False,"acquisition_authorized":False,"execution_authority":False})
        counts["plans"]+=1
        counts["components"]+=len(covered)
        counts["supplements"]+=len(supplements)
        counts["sources"]+=len(sources)
        counts["unbound_pointer_observations"]+=len(unbound)
    need(seen==TARGETS,"PLAN_COVERAGE")
    return {"profile":"wam-knowledge-manifest-requirements-local-report-v1","local_review_sha256":hashlib.sha256(raw).hexdigest(),"counts":counts,"plans":results,"external_artifact_bytes_verified":False,"actual_custody_established":False,"acquisition_authorized":False,"publication_authority":False,"execution_authority":False,"live_writes":0}

if __name__=="__main__":
    print(json.dumps(verify(MANIFEST.read_bytes(),LINEAGE.read_bytes(),REVIEW.read_bytes(),PACKAGE.read_bytes(),INPUT.read_bytes(),SEED.read_bytes()),indent=2))
