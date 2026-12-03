"""Additive scientific review delta. Reuse historical audit/identity validations; no writes."""
import hashlib
import json
import re
from urllib.parse import urlsplit
from audit_candidates import ROOT, PACKAGE, SEED, build, read_json
from identity_lab import INPUT, FIXTURE, resolve

REVIEW=ROOT/"audit/wam-know-003a/review.json"
BASELINE={"commit":"0381bdae8f2f0e0b0ec0b6c69a7c86cd74f0ec05","audit_blob":"2ba58d84cac0e82f84306198e96a76f0ec947983","identity_blob":"e2e2751571925f6e019862faa5780b2528789793","registry_blob":"eed4fb698fe8c9783580b9427bc683f169d4dfd8"}
KEY=re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
HEX=re.compile(r"[0-9a-f]{40}\Z")
SOURCE_KINDS={"paper","paper_table","project","code_text","license_text","model_card","dataset_card","artifact_listing"}
OBS={"git_text_read","version_metadata_read","mutable_metadata_read","head_link_observed","not_retrieved","prior_review_only"}
DECISIONS={"member_candidate":{"retain_candidate","hold_unresolved"},"checkpoint_candidate":{"retain_checkpoint_candidate","hold_unresolved"},"component":{"retain_component","hold_unresolved"},"configuration":{"retain_configuration","hold_unresolved"},"evaluation_context":{"retain_context","hold_unresolved"},"inference_mode":{"retain_mode","hold_unresolved"},"unresolved_variant":{"hold_unresolved"},"related_work":{"related_only"}}
ART_OBS={"git_text_read","metadata_observed","listing_observed","reported_locator","reported_unavailable","related_only","unknown"}

def need(ok,code):
    if not ok:
        raise ValueError(code)
def shape(x,keys):
    return type(x) is dict and set(x)==set(keys.split())
def blob(b):
    return hashlib.sha1(b"blob "+str(len(b)).encode("ascii")+b"\x00"+b).hexdigest()
def valid_key(x):
    return type(x) is str and len(x)<=124 and KEY.fullmatch(x) is not None
def message(x):
    return type(x) is str and bool(x.strip()) and len(x)<=8192
def https(x):
    if type(x) is not str or len(x)>2048 or any(c.isspace() or ord(c)<32 for c in x):
        return False
    try:
        p=urlsplit(x)
        return p.scheme=="https" and bool(p.hostname) and p.username is None and p.password is None and not p.fragment
    except ValueError:
        return False

def verify(raw,audit_raw,identity_raw,seed_raw):
    need(blob(audit_raw)==BASELINE["audit_blob"] and blob(identity_raw)==BASELINE["identity_blob"] and blob(seed_raw)==BASELINE["registry_blob"],"BASELINE_DRIFT")
    # Reuse the two existing data checks, not a second registry resolver.
    prior=build(audit_raw,seed_raw)
    graph=resolve(identity_raw,FIXTURE.read_bytes(),audit_raw,seed_raw)
    need(all(r["decision"]=="HOLD" for r in prior["rows"]+graph["rows"]),"BASELINE_ADMISSION")
    old={x["source_row_id"]:x["payload"] for x in prior["rows"]}
    ids={x["candidate_id"]:x for x in read_json(identity_raw)["families"]}
    d=read_json(raw)
    need(shape(d,"format review_date mode baseline rows") and d["format"]=="wam-knowledge-review-delta-v1" and d["mode"]=="documentary-review-only" and d["baseline"]==BASELINE and d["review_date"]=="2026-12-03","REVIEW_BOUNDARY")
    need(type(d["rows"]) is list and len(d["rows"])==7,"COVERAGE")
    seen=set()
    counts={"candidates":0,"nodes":0,"baseline_artifacts":0,"additional_artifacts":0,"sources":0,"papers_refreshed":0,"pinned_license_texts":0,"admitted":0}
    out=[]
    for r in d["rows"]:
        need(shape(r,"candidate_id paper sources node_reviews artifact_reviews findings decision catalog_project_id catalog_paper_id approved_member_key independent_execution comparability"),"ROW_SHAPE")
        mid=r["candidate_id"]
        need(type(mid) is str and mid in old and mid not in seen,"CANDIDATE_ID")
        seen.add(mid)
        need(r["decision"]=="HOLD" and all(r[k] is None for k in ("catalog_project_id","catalog_paper_id","approved_member_key")) and r["independent_execution"] is False and r["comparability"]=="not_established","NO_AUTHORITY")
        need(type(r["sources"]) is list and 0<len(r["sources"])<=64,"SOURCE_COUNT")
        sources={}
        for s in r["sources"]:
            need(shape(s,"id kind url observation revision git_blob note") and valid_key(s["id"]) and s["id"] not in sources and s["kind"] in SOURCE_KINDS and s["observation"] in OBS and https(s["url"]) and message(s["note"]),"SOURCE_INVALID")
            ob=s["observation"]
            if ob=="git_text_read":
                need(s["kind"] in {"code_text","license_text"} and type(s["revision"]) is str and s["revision"].startswith("git:") and HEX.fullmatch(s["revision"][4:]) and type(s["git_blob"]) is str and HEX.fullmatch(s["git_blob"]) and "/blob/"+s["revision"][4:]+"/" in s["url"] and urlsplit(s["url"]).hostname=="github.com","GIT_SOURCE_PIN")
                if s["kind"]=="license_text": counts["pinned_license_texts"]+=1
            elif ob=="head_link_observed":
                need(s["kind"]=="artifact_listing" and s["git_blob"] is None and type(s["revision"]) is str and s["revision"].startswith("git:") and HEX.fullmatch(s["revision"][4:]) and urlsplit(s["url"]).hostname=="huggingface.co","HEAD_NOT_CONTENT_PIN")
            elif ob=="version_metadata_read":
                need(s["kind"]=="paper" and s["git_blob"] is None and type(s["revision"]) is str and re.fullmatch(r"arxiv:\d{4}\.\d{5}v[1-9]\d*",s["revision"]) and s["url"]=="https://arxiv.org/abs/"+s["revision"][6:],"PAPER_VERSION_PIN")
            else:
                need(s["git_blob"] is None and s["revision"] is None,"UNVERIFIED_PIN")
            if ob=="prior_review_only":
                need(s["url"] in {n["source"]["url"] for n in ids[mid]["nodes"]},"PRIOR_SOURCE_BOUNDARY")
            sources[s["id"]]=s
        def evidence(e):
            need(type(e) is list and 0<len(e)<=16 and all(type(x) is str and x in sources for x in e) and len(set(e))==len(e),"EVIDENCE_REF")
            return [sources[x] for x in e]
        p=r["paper"]
        need(shape(p,"arxiv observed_version doi evidence observation note") and p["arxiv"]==ids[mid]["paper"]["arxiv"] and message(p["note"]),"PAPER_ID")
        need(type(p["evidence"]) is str and p["evidence"] in sources,"PAPER_EVIDENCE")
        ps=sources[p["evidence"]]
        need(ps["kind"]=="paper" and ps["observation"]==p["observation"],"PAPER_STATUS")
        if p["observation"]=="version_metadata_read":
            need(type(p["observed_version"]) is int and p["observed_version"]>=1 and ps["revision"]=="arxiv:"+p["arxiv"]+"v"+str(p["observed_version"]) and p["doi"]=="10.48550/arXiv."+p["arxiv"],"PAPER_VERSION")
            counts["papers_refreshed"]+=1
        else:
            need(p["observation"]=="not_retrieved" and p["observed_version"] is None and p["doi"] is None and ps["url"]=="https://arxiv.org/abs/"+p["arxiv"],"UNKNOWN_PAPER")
        nodes={n["key"]:n for n in ids[mid]["nodes"]}
        covered=set()
        need(type(r["node_reviews"]) is list and 0<len(r["node_reviews"])<=len(nodes),"NODE_COVERAGE")
        for n in r["node_reviews"]:
            need(shape(n,"node_keys decision evidence note") and type(n["node_keys"]) is list and bool(n["node_keys"]) and message(n["note"]),"NODE_SHAPE")
            evidence(n["evidence"])
            for k in n["node_keys"]:
                need(type(k) is str and k in nodes and k not in covered and n["decision"] in DECISIONS[nodes[k]["kind"]],"NODE_BOUNDARY")
                covered.add(k)
        need(covered==set(nodes),"NODE_COVERAGE")
        slots={(a["kind"],a["key"]) for a in old[mid]["artifacts"]}
        old_seen=set()
        all_slots=set()
        need(type(r["artifact_reviews"]) is list and 0<len(r["artifact_reviews"])<=64,"ARTIFACT_COUNT")
        for a in r["artifact_reviews"]:
            need(shape(a,"kind key baseline_slot node_key evidence observation locator license declared_binary_sha256 observed_binary_sha256 rights_clearance note") and a["kind"] in {"code","weights","dataset","configuration"} and valid_key(a["key"]) and type(a["baseline_slot"]) is bool and a["observation"] in ART_OBS and message(a["note"]),"ARTIFACT_SHAPE")
            pair=(a["kind"],a["key"])
            need(pair not in all_slots,"ARTIFACT_DUPLICATE")
            all_slots.add(pair)
            ev=evidence(a["evidence"])
            if a["observation"]=="git_text_read":
                need(any(s["observation"]=="git_text_read" for s in ev),"OBSERVATION_EVIDENCE")
            elif a["observation"]=="metadata_observed":
                need(any(s["observation"]=="mutable_metadata_read" and s["url"]==a["locator"] for s in ev),"OBSERVATION_EVIDENCE")
            elif a["observation"]=="listing_observed":
                need(any(s["observation"]=="head_link_observed" and s["url"]==str(a["locator"])+"/tree/main" for s in ev),"OBSERVATION_EVIDENCE")
            elif a["observation"] in {"reported_locator","reported_unavailable","related_only"}:
                need(any(s["observation"] in {"git_text_read","mutable_metadata_read","version_metadata_read"} for s in ev),"OBSERVATION_EVIDENCE")
            if a["baseline_slot"]:
                need(pair in slots and a["node_key"] is None,"ARTIFACT_BASELINE")
                old_seen.add(pair)
            else:
                need(pair not in slots and a["kind"]=="weights" and a["node_key"]==a["key"] and a["node_key"] in nodes and nodes[a["node_key"]]["kind"] in {"component","checkpoint_candidate"},"NEW_ARTIFACT_NODE")
            need(a["locator"] is None or https(a["locator"]),"ARTIFACT_LOCATOR")
            need(a["observation"] not in {"metadata_observed","listing_observed","reported_locator","git_text_read","related_only"} or a["locator"] is not None,"ARTIFACT_LOCATOR_REQUIRED")
            need(a["declared_binary_sha256"] is None and a["observed_binary_sha256"] is None and a["rights_clearance"]=="not_reviewed","NO_BYTE_OR_RIGHTS_CLAIM")
            lic=a["license"]
            if lic is not None:
                need(shape(lic,"label basis source") and message(lic["label"]) and type(lic["source"]) is str and lic["source"] in a["evidence"],"LICENSE_SOURCE")
                s=sources[lic["source"]]
                if lic["basis"]=="pinned_license_text":
                    need(a["kind"]=="code" and a["observation"]=="git_text_read" and s["kind"]=="license_text" and s["observation"]=="git_text_read" and a["locator"]==s["url"].replace("/blob/","/tree/").rsplit("/",1)[0],"LICENSE_SCOPE")
                elif lic["basis"]=="mutable_card_declaration":
                    need(a["kind"] in {"weights","dataset"} and a["observation"] in {"metadata_observed","listing_observed"} and s["kind"]==("model_card" if a["kind"]=="weights" else "dataset_card") and s["observation"]=="mutable_metadata_read" and a["locator"]==s["url"],"LICENSE_SCOPE")
                else:
                    need(False,"LICENSE_BASIS")
            need(a["observation"] not in {"unknown","reported_unavailable","related_only"} or lic is None,"UNKNOWN_LICENSE")
        need(old_seen==slots,"ARTIFACT_COVERAGE")
        need(type(r["findings"]) is list and bool(r["findings"]) and all(message(x) for x in r["findings"]),"FINDINGS")
        counts["candidates"]+=1
        counts["nodes"]+=len(covered)
        counts["baseline_artifacts"]+=len(old_seen)
        counts["additional_artifacts"]+=len(all_slots-old_seen)
        counts["sources"]+=len(sources)
        out.append({"candidate_id":mid,"decision":"HOLD","reviewed_node_count":len(covered),"reviewed_baseline_slots":len(old_seen),"proposed_additional_slots":len(all_slots-old_seen),"paper_observation":p["observation"],"canonical_resolution":"unresolved","rights_clearance":"not_reviewed"})
    need(seen==set(old),"COVERAGE")
    return {"profile":"wam-knowledge-review-local-report-v1","review_sha256":hashlib.sha256(raw).hexdigest(),"counts":counts,"rows":sorted(out,key=lambda x:x["candidate_id"]),"scientific_truth_verified_by_software":False,"live_writes":0,"publication_authority":False}

if __name__=="__main__":
    print(json.dumps(verify(REVIEW.read_bytes(),PACKAGE.read_bytes(),INPUT.read_bytes(),SEED.read_bytes()),indent=2))
