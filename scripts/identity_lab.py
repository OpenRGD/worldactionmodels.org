"""Synthetic-only candidate identity resolution. No network, database, writes or authority."""
import hashlib
import json
import re
import unicodedata
from urllib.parse import urlsplit, urlunsplit
from audit_candidates import ROOT, PACKAGE, SEED, build, canonical, read_json, need, sha

INPUT = ROOT / "audit/wam-know-001b/identity-input.json"
FIXTURE = ROOT / "audit/wam-know-001b/catalog.synthetic.json"
AUDIT_COMMIT = "8461b9344f1e30024be68cca067ad67d4d3aa99f"
AUDIT_BLOB = "2ba58d84cac0e82f84306198e96a76f0ec947983"
KEY = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
PID = re.compile(r"(\d{4}\.\d{4,5})(?:v([1-9]\d*))?\Z", re.I)
KINDS = {"model_project","other_project","paper","technology"}
NODE_RULES = {
 "member_candidate":{"candidate_member_of"},
 "checkpoint_candidate":{"checkpoint_of"},
 "component":{"component_of","related_component"},
 "configuration":{"configuration_of"},
 "evaluation_context":{"evaluation_of"},
 "inference_mode":{"mode_of"},
 "unresolved_variant":{"variant_review_of"},
 "related_work":{"related_work","possible_successor"}
}
ROOT_REL = {"candidate_member_of","related_component","variant_review_of","related_work","possible_successor"}
OBS = {"public_metadata","prior_audit","collection_listed","git_text_read"}

def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\x00" + raw).hexdigest()

def norm_name(s):
    # Exact normalized label equality only; never substring/fuzzy approval.
    need(isinstance(s,str) and 0 < len(s) <= 512, "invalid label")
    return " ".join(re.findall(r"[^\W_]+", unicodedata.normalize("NFKC",s).casefold(), re.UNICODE))

def norm_url(s):
    need(isinstance(s,str) and 0 < len(s) <= 2048 and not any(c.isspace() or ord(c)<32 for c in s), "invalid URL")
    u = urlsplit(s)
    need(u.scheme == "https" and u.hostname and u.username is None and u.password is None and not u.fragment and u.port in (None,443), "URL not allowed")
    # Keep path case and query. No redirects, host alias or generic query removal.
    return urlunsplit(("https",u.hostname.lower(),u.path.rstrip("/"),u.query,""))

def arxiv(s):
    need(isinstance(s,str), "invalid arXiv identifier")
    t=s.strip()
    if t.lower().startswith("arxiv:"): t=t[6:]
    elif t.lower().startswith("https://arxiv.org/"):
        u=urlsplit(t)
        if u.query or u.fragment or u.netloc.lower()!="arxiv.org": return None
        m=re.fullmatch(r"/(?:abs|pdf)/([^/]+)",u.path)
        if not m: return None
        t=m[1].removesuffix(".pdf")
    m=PID.fullmatch(t)
    return (m[1],int(m[2]) if m[2] else None) if m else None

def doi(s):
    need(isinstance(s,str),"invalid DOI")
    t=re.sub(r"^(?:doi:|https://(?:dx\.)?doi\.org/)","",s.strip(),flags=re.I).lower()
    return t if re.fullmatch(r"10\.\d{4,9}/[^\s?#]+",t) else None

def array_of_strings(x,maxn=128):
    need(isinstance(x,list) and len(x)<=maxn and all(isinstance(s,str) for s in x), "invalid string array")
    need(len(x)==len(set(x)), "duplicate string")
    return x

def verify_input(raw,audit_raw,seed_raw):
    need(blob(audit_raw)==AUDIT_BLOB,"prior audit drift")
    prior=build(audit_raw,seed_raw)
    d=read_json(raw)
    need(set(d)=={"format","mode","source_audit","date","families"} and d["format"]=="wam-identity-review-input-v1" and d["mode"]=="offline_fixture_only","input boundary")
    need(d["source_audit"]=={"commit":AUDIT_COMMIT,"blob":AUDIT_BLOB},"audit pin mismatch")
    expected={x["source_row_id"]:x["payload"]["primary_pid"] for x in prior["rows"]}
    ids=set()
    pids=set()
    for f in d["families"]:
        need(set(f)=={"candidate_id","paper","family_aliases","family_urls","paper_urls","artifact_urls","related_only_urls","nodes"},"unexpected family fields")
        mid=f["candidate_id"]
        need(mid in expected and mid not in ids,"unknown or duplicate candidate")
        ids.add(mid)
        p=f["paper"]
        need(set(p)=={"title","arxiv","observed_version","observation","dois"},"unexpected paper fields")
        need(arxiv(p["arxiv"])==(p["arxiv"],None) and "arXiv:"+p["arxiv"]==expected[mid] and p["arxiv"] not in pids,"paper mismatch")
        pids.add(p["arxiv"])
        need(p["observed_version"] is None or type(p["observed_version"]) is int and p["observed_version"]>0,"invalid source version")
        need(p["observation"] in {"abstract_read","prior_audit_paper_refresh_failed"},"invalid paper observation")
        need(norm_name(p["title"]) and all(doi(x) for x in array_of_strings(p["dois"])),"invalid title or DOI")
        need(bool(f["family_aliases"]) and all(norm_name(x) for x in array_of_strings(f["family_aliases"])),"invalid aliases")
        scopes=[{norm_url(x) for x in array_of_strings(f[k])} for k in ("family_urls","paper_urls","artifact_urls","related_only_urls")]
        need(bool(scopes[0]) and all(not scopes[i]&scopes[j] for i in range(4) for j in range(i)),"source role collision")
        need(isinstance(f["nodes"],list) and 0<len(f["nodes"])<=128,"invalid nodes")
        nodes={}
        for node in f["nodes"]:
            need(set(node)=={"key","kind","label","relation","parent","source","note","identity_status"},"unexpected node fields")
            k=node["key"]
            need(isinstance(k,str) and KEY.fullmatch(k) and k not in nodes,"duplicate or invalid local node key")
            need(node["kind"] in NODE_RULES and node["relation"] in NODE_RULES[node["kind"]],"invalid typed relation")
            need(node["identity_status"]=="not_reviewed" and bool(norm_name(node["label"])) and isinstance(node["note"],str) and bool(node["note"]),"invalid identity claim")
            s=node["source"]
            need(set(s)=={"url","revision","observation"} and s["observation"] in OBS,"invalid source")
            norm_url(s["url"])
            need(s["revision"] is None or re.fullmatch(r"git:[0-9a-f]{40}",s["revision"]) and s["revision"][4:] in s["url"],"source pin invalid")
            nodes[k]=node
        for n in nodes.values():
            parent=n["parent"]
            if parent is None:
                need(n["relation"] in ROOT_REL,"missing parent")
            else:
                need(parent in nodes and nodes[parent]["kind"]=="member_candidate" and nodes[parent]["parent"] is None and n["kind"]!="member_candidate" and n["relation"] not in {"related_work","possible_successor","related_component"},"invalid parent or cycle")
            if n["kind"] in {"member_candidate","related_work"}:
                need(parent is None,"invalid root")
    need(ids==set(expected),"missing family")
    return d

def verify_catalog(raw):
    d=read_json(raw)
    need(set(d)=={"format","synthetic","entities"} and d["format"]=="wam-synthetic-catalog-v1" and d["synthetic"] is True,"synthetic-only fixture")
    need(isinstance(d["entities"],list) and len(d["entities"])<=256,"fixture limit")
    seen=set()
    for e in d["entities"]:
        need(set(e)=={"id","kind","names","urls","arxiv","dois"},"unexpected catalog fields")
        need(re.fullmatch(r"fixture:[a-z0-9]+(?:-[a-z0-9]+)*",e["id"]) and e["id"] not in seen and e["kind"] in KINDS,"non-fixture, duplicate or invalid entity")
        seen.add(e["id"])
        need(all(norm_name(x) for x in array_of_strings(e["names"])),"invalid names")
        need(all(norm_url(x) for x in array_of_strings(e["urls"])),"invalid URLs")
        need(all(arxiv(x) for x in array_of_strings(e["arxiv"])) and all(doi(x) for x in array_of_strings(e["dois"])),"invalid PID")
    return d

def compare(f,e):
    p=f["paper"]
    names={norm_name(x) for x in e["names"]}
    urls={norm_url(x) for x in e["urls"]}
    # arXiv paper equivalence strips revision only for matching the paper identity.
    epids={arxiv(x)[0] for x in e["arxiv"]}
    epids.update(a[0] for x in e["urls"] if (a:=arxiv(x)))
    edois={doi(x) for x in e["dois"]}
    edois.update(a for x in e["urls"] if x.lower().startswith("https://doi.org/") and (a:=doi(x)))
    pd={doi(x) for x in p["dois"]}
    pd.add("10.48550/arxiv."+p["arxiv"]) # Search-equivalent DOI candidate, not verified DOI grant.
    signals=[]
    for field,signal in (("family_urls","family_url"),("paper_urls","paper_url"),("artifact_urls","artifact_url"),("related_only_urls","related_only_url")):
        if urls & {norm_url(x) for x in f[field]}: signals.append(signal)
    if names & {norm_name(x) for x in f["family_aliases"]}: signals.append("family_label")
    if norm_name(p["title"]) in names: signals.append("paper_title")
    if p["arxiv"] in epids: signals.append("arxiv_pid")
    if edois & pd: signals.append("doi_candidate")
    if not signals: return None
    kind=e["kind"]
    family_strong=kind=="model_project" and "family_url" in signals
    family_label=kind=="model_project" and "family_label" in signals
    wrong_kind=kind in {"technology","other_project"} and bool({"family_url","family_label"}&set(signals))
    # A paper URL or a PID on a project is only contextual; never promote to model-family match.
    paper_strong=kind=="paper" and bool({"arxiv_pid","doi_candidate"}&set(signals))
    pid_conflict=kind=="paper" and bool(epids-{p["arxiv"]}) and bool({"arxiv_pid","doi_candidate","paper_title","paper_url"}&set(signals))
    # A related-only URL cannot be used as evidence for matching the candidate.
    related_conflict="related_only_url" in signals and bool({"family_url","family_label","arxiv_pid","doi_candidate","paper_title"}&set(signals))
    return {"entity":e["id"],"kind":kind,"signals":sorted(signals),"family_strong":family_strong,"family_label":family_label,"paper_strong":paper_strong,"wrong_kind":wrong_kind,"pid_conflict":pid_conflict,"related_conflict":related_conflict}

def resolve(identity_raw,catalog_raw,audit_raw,seed_raw):
    d=verify_input(identity_raw,audit_raw,seed_raw)
    catalog=verify_catalog(catalog_raw)
    rows=[]
    for f in sorted(d["families"],key=lambda x:x["candidate_id"]):
        hits=sorted((h for e in catalog["entities"] if (h:=compare(f,e)) is not None),key=lambda h:h["entity"])
        family=[h["entity"] for h in hits if h["family_strong"]]
        family_labels=[h["entity"] for h in hits if h["family_label"]]
        papers=[h["entity"] for h in hits if h["paper_strong"]]
        family_conflict=len(family)>1 or bool(family and set(family_labels)-set(family)) or any(h["wrong_kind"] or h["related_conflict"] for h in hits)
        paper_conflict=len(papers)>1 or any(h["pid_conflict"] for h in hits)
        rows.append({"candidate_id":f["candidate_id"],"family_disposition":"conflict" if family_conflict else "review_required" if len(family)==1 else "weak_only" if family_labels else "no_family_match_in_fixture",
        "paper_disposition":"conflict" if paper_conflict else "review_required" if len(papers)==1 else "weak_only" if any(h["kind"]=="paper" and ("paper_title" in h["signals"] or "paper_url" in h["signals"]) for h in hits) else "no_paper_match_in_fixture",
        "family_suggestions":family,"paper_suggestions":papers,"signals":hits,
        "node_counts":{k:sum(n["kind"]==k for n in f["nodes"]) for k in sorted(NODE_RULES)},
        "catalog_project_id":None,"catalog_paper_id":None,"family_member_key":None,"decision":"HOLD"})
    # One fixture project suggested for two families is an explicit collision, not a merge.
    for r in rows:
        other=set(x for q in rows if q is not r for x in q["family_suggestions"])
        if set(r["family_suggestions"])&other:
            r["family_disposition"]="conflict"
    return {"format":"wam-identity-fixture-report-v1","mode":"synthetic_only","input_sha256":sha(identity_raw),"catalog_sha256":sha(catalog_raw),"source_audit_commit":AUDIT_COMMIT,"rows":rows,"counts":{"candidates":len(rows),"admitted":0,"canonical_writes":0,"live_writes":0},"authority":"none"}

if __name__=="__main__":
    print(json.dumps(resolve(INPUT.read_bytes(),FIXTURE.read_bytes(),PACKAGE.read_bytes(),SEED.read_bytes()),indent=2,ensure_ascii=False))
