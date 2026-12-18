"""KNOW-005A documentary delta acceptance; reuse 004C and historical validators.
No network, artifact loader, manifest store, acquisition, or real authority.
"""
import copy
import json
import re
import unittest
from test_acquisition_blocker_handoff import (
    REGISTER, DESIGN, READINESS, MANIFEST, LINEAGE, REVIEW, PACKAGE, INPUT, SEED, ROOT,
    validate_register, validate_inventory, verify_prior, read_json, blob, shape, message, need, TARGETS
)

DELTA=ROOT/"audit/wam-know-005a/metadata-delta.json"
BASELINE={"commit":"5c94c1a6a2a2d2ccea090c811cff262a0fac9b2d","register_blob":"9f4e6bf467e9e23b3bece970d3ddc2c90041de59","design_blob":"81b174b28a2a5ad4b5997ae886f02cda043bb97b","readiness_blob":"82fb0b6492a0eaee692b510b31adeb5162a8a205","manifest_blob":"d8e61b373dbed0d81b868fb6b09b61f54ae2212e","lineage_blob":"e436d41cd9b8480c335984c4a6e5478480374756"}
COS="wam:cosmos-policy"
PAR="wam:parvulus"
HEX64=re.compile(r"[0-9a-f]{64}\Z")
UNKNOWN=("independently_approved_expected_sha256","independently_approved_expected_byte_length","observed_sha256","observed_byte_length")
COORD={"checkpoint":"WAM-SYNC-03","central_commit":"7367b369ddc401419bebfa5317e276b443a9454d","central_manifest_blob":"5ef4f077eadaad053b42e1199ce5c691467c6c83","handoff_url":"https://github.com/OpenRGD/worldactionmodels.org/pull/9#issuecomment-7416925415","D01":"central_reconciliation_recorded","D02_D07":"PENDING","local_increment":1,"limit":3}
PINS={
 "cosmos-checkpoint":("wam:cosmos-policy","libero-predict2","libero-tree","Cosmos-Policy-LIBERO-Predict2-2B.pt","libero","pytorch_pt_filename","336b538a4170e92e1039eb75a1426d34916af366",3913017345,"checkpoint-main-pointer","selected_tree_last_change_only"),
 "cosmos-cache":("wam:cosmos-policy","libero-predict2","cache-pointer","libero_t5_embeddings.pkl","libero-t5","pickle_pkl_filename","537391c00b7d5dfb99190b9a0a7bf2c01fbfc6d0",41957938,"cache-pointer","selected_pointer_digest_and_last_change"),
 "parvulus-t5":("wam:parvulus","action-only-libero","t5-pointer","model.safetensors","t5","safetensors_filename","5bf53e1f76b1430d9302d735c613c5f5677e32a6",242043056,"t5-pointer","selected_pointer_digest_and_last_change")
}
RESIDUAL_KINDS={
 (COS,"libero-tree","config.json"):"pinned_commit_text_diff",
 (COS,"libero-tree","libero_dataset_statistics.json"):"pinned_listing_only",
 **{(PAR,"parvulus-index",p):"index_only_release_unresolved" for p in ("parvulus.safetensors","config.json","action_scale.json")},
 **{(PAR,"t5-tree",p):"pinned_rendered_file" for p in ("config.json","tokenizer.json")},
 **{(PAR,"t5-tree",p):"pinned_listing_only" for p in ("spiece.model","tokenizer_config.json")}
}

def validate_delta(raw,parents,parent,register_counts):
    # Check source pins, not an external proof of authenticity.
    need(all(blob(parents[k])==BASELINE[k+"_blob"] for k in ("register","design","readiness","manifest","lineage")),"PARENT_PIN")
    need(register_counts["packages"]==15 and register_counts["vectors"]==36 and register_counts["files"]==28 and register_counts["executed_vectors"]==0 and register_counts["approved_acquisitions"]==register_counts["approved_loaders"]==0,"PRIOR_HOLD")
    d=read_json(raw)
    need(shape(d,"format mode review_date baseline coordination scope pointer_findings unresolved_file_refs supplement parvulus_release_observation attempts rights_handoff phase_boundary") and d["format"]=="wam-knowledge-immutable-source-metadata-delta-local-v1" and d["mode"]=="documentary-delta-only" and d["review_date"]=="2026-12-04" and d["baseline"]==BASELINE,"DELTA_BOUNDARY")
    need(d["coordination"]==COORD,"COORDINATION_BOUNDARY")
    need(d["scope"]=={"blockers":["AB01","AB02"],"status":"OPEN","profiles":"two_existing_profiles_only","other_profiles":"carry_forward_HOLD","shared_contract_impact":"NONE","authority_from_delta":False},"SCOPE_BOUNDARY")
    need(d["phase_boundary"]=={"AB12":"unselected","AB13":"unselected","AB14":"deferred","gates":"NOT_RUN","vectors":"NOT_RUN","decisions":"D02_D07_PENDING"},"PHASE_BOUNDARY")
    prior_m={(p["candidate_id"],p["profile_id"]):p for p in read_json(parents["manifest"])["plans"]}
    prior_r={(p["candidate_id"],p["profile_id"]):p for p in parent["plans"]}
    need(set(prior_m)==set(prior_r)==TARGETS,"TARGETS")
    sources={key:{s["id"]:s for s in p["sources"]} for key,p in prior_m.items()}
    files={(key[0],key[1],f["source"],f["path"]):f for key,p in prior_r.items() for f in p["file_reviews"]}
    need(len(files)==28 and all(f["independently_approved_expected_sha256"] is None and f["observed_sha256"] is None and f["acquisition_ready"] is False and f["rights_review"]=="pending" for f in files.values()),"PRIOR_FILE_HOLD")
    non_git={k for k,f in files.items() if f["exact_length_metadata"] is None}
    need(len(non_git)==12,"PRIOR_GAP_COUNT")
    def held(x):
        need(x["decision"]=="HOLD" and all(x[k] is None for k in UNKNOWN),"NO_PIN_PROMOTION")
    def key(x):return (x["candidate_id"],x["profile_id"],x["source"],x["path"])
    def prior_source(k,source):
        return sources[(k[0],k[1])].get(source)
    need(type(d["pointer_findings"]) is list and len(d["pointer_findings"])==3,"POINTER_COVERAGE")
    covered=set()
    ids=set()
    direct=0
    history=0
    for p in d["pointer_findings"]:
        need(shape(p,"id candidate_id profile_id source path phase component format_hint selection origin prior_pointer note independently_approved_expected_sha256 independently_approved_expected_byte_length observed_sha256 observed_byte_length decision") and p["id"] in PINS and p["id"] not in ids and message(p["note"]),"POINTER_SHAPE")
        held(p)
        k=key(p)
        need(k in non_git and k not in covered,"FILE_COVERAGE")
        prev=files[k]
        pin=PINS[p["id"]]
        need((*k,p["component"],p["format_hint"],p["origin"].get("revision"),p["origin"].get("declared_byte_length"),p["prior_pointer"],p["selection"].get("basis"))==pin and p["phase"]==prev["phase"]=="inference" and p["component"]==prev["component"],"POINTER_TARGET")
        s=p["selection"];o=p["origin"];base=prior_source(k,k[2]);ref=prior_source(k,p["prior_pointer"])
        need(shape(s,"repository revision observation_url last_change_commit basis declared_sha256") and shape(o,"repository revision path url observation pointer_version declared_sha256 declared_byte_length"),"POINTER_PROVENANCE")
        need(s["repository"]==o["repository"]==base["repository"]==ref["repository"]==prev["repository"] and s["revision"]==base["revision"]==prev["revision"] and s["last_change_commit"]==o["revision"] and o["path"]==k[3] and o["url"]==o["repository"]+"/commit/"+o["revision"] and o["observation"]=="rendered_added_lfs_pointer_diff" and o["pointer_version"]=="https://git-lfs.github.com/spec/v1","POINTER_PROVENANCE")
        rf=next(f for f in ref["files"] if f["path"]==k[3])
        need(type(o["declared_sha256"]) is str and HEX64.fullmatch(o["declared_sha256"]) and o["declared_sha256"]==rf["sha256"] and o["declared_sha256"]!=rf["xet_hash"] and type(o["declared_byte_length"]) is int and o["declared_byte_length"]>0,"POINTER_DECLARATION")
        if s["basis"]=="selected_tree_last_change_only":
            need(base["kind"]=="hf_pinned_tree" and ref["kind"]=="hf_mutable_pointer" and ref["revision"] is None and s["declared_sha256"] is None and prev["publisher_sha256_candidate"] is None and s["observation_url"]==base["url"],"HISTORY_ONLY")
            history+=1
        else:
            need(base["kind"]==ref["kind"]=="hf_pinned_pointer" and ref["revision"]==s["revision"] and s["declared_sha256"]==o["declared_sha256"]==prev["publisher_sha256_candidate"] and s["observation_url"]==base["url"],"DIRECT_POINTER_CONCORDANCE")
            direct+=1
        covered.add(k);ids.add(p["id"])
    need(ids==set(PINS),"POINTER_COVERAGE")
    need(type(d["unresolved_file_refs"]) is list and len(d["unresolved_file_refs"])==len(RESIDUAL_KINDS),"RESIDUAL_COVERAGE")
    for p in d["unresolved_file_refs"]:
        need(shape(p,"candidate_id profile_id source path phase component observation url note independently_approved_expected_sha256 independently_approved_expected_byte_length observed_sha256 observed_byte_length decision") and message(p["note"]),"RESIDUAL_SHAPE")
        held(p)
        k=key(p)
        need(k in non_git and k not in covered and (k[0],k[2],k[3]) in RESIDUAL_KINDS and p["observation"]==RESIDUAL_KINDS[(k[0],k[2],k[3])],"RESIDUAL_COVERAGE")
        f=files[k];s=prior_source(k,k[2]);kind=p["observation"]
        need(p["phase"]==f["phase"] and p["component"]==f["component"],"RESIDUAL_PHASE")
        expected_url=s["url"]
        if kind=="pinned_commit_text_diff":expected_url=s["repository"]+"/commit/"+s["revision"]
        elif kind=="pinned_rendered_file":expected_url=s["repository"]+"/blob/"+s["revision"]+"/"+k[3]
        need(p["url"]==expected_url,"RESIDUAL_PROVENANCE")
        if kind=="index_only_release_unresolved":need(s["kind"]=="hf_indexed" and s["revision"] is None,"INDEX_ONLY")
        covered.add(k)
    need(covered==non_git,"FILE_COVERAGE")
    v=d["supplement"]
    need(shape(v,"candidate_id profile_id component phase repository path observation url publisher_size_label revision declared_sha256 declared_byte_length independently_approved_expected_sha256 independently_approved_expected_byte_length observed_sha256 observed_byte_length decision note") and (v["candidate_id"],v["profile_id"],v["phase"],v["component"])==(COS,"libero-predict2","inference","base-visual-tokenizer") and message(v["note"]),"VAE_SCOPE")
    held(v)
    orig=next(s for s in prior_m[(COS,"libero-predict2")]["supplements"] if s["component"]==v["component"])
    u=orig["unresolved"][0]
    need(v["repository"]==u["repository"] and v["path"]==u["path"] and v["url"]==v["repository"]+"/tree/main/tokenizer" and v["observation"]=="gated_public_preview" and v["publisher_size_label"]=="508 MB" and v["revision"] is None and v["declared_sha256"] is None and v["declared_byte_length"] is None,"GATED_UNRESOLVED")
    p=d["parvulus_release_observation"]
    need(shape(p,"repository code_revision git_tree_url tree_reported_truncated returned_entries matching_weight_or_checkpoint_paths releases_url returned_releases tag_listing hf_release_revision decision note") and p["repository"]=="https://github.com/aasivas/Parvulus" and p["code_revision"]=="f4aaecaf34d9da395494d40ffce9439f3cff8124" and p["git_tree_url"]=="https://api.github.com/repos/aasivas/Parvulus/git/trees/"+p["code_revision"]+"?recursive=1" and p["tree_reported_truncated"] is False and type(p["returned_entries"]) is int and p["returned_entries"]==38 and p["matching_weight_or_checkpoint_paths"]==0 and p["returned_releases"]==0 and p["releases_url"]=="https://api.github.com/repos/aasivas/Parvulus/releases?per_page=30" and p["tag_listing"]=="connector_not_supported" and p["hf_release_revision"] is None and p["decision"]=="HOLD" and message(p["note"]),"PARVULUS_UNRESOLVED")
    need(type(d["attempts"]) is list and len(d["attempts"])==16,"ATTEMPT_COVERAGE")
    seen=set()
    for a in d["attempts"]:
        need(shape(a,"id url status") and message(a["id"]) and a["id"] not in seen and type(a["url"]) is str and a["url"].startswith("https://huggingface.co/") and "/resolve/" not in a["url"] and "/raw/" not in a["url"] and type(a["status"]) is str and a["status"].endswith("_not_retrieved"),"ATTEMPT_BOUNDARY")
        seen.add(a["id"])
    need({"cosmos-selected-checkpoint","cosmos-checkpoint-history","par-card","par-tree","par-api","par-pointer","vae-api"}<=seen,"ATTEMPT_COVERAGE")
    h=d["rights_handoff"]
    need(shape(h,"owner packages status notes") and h["owner"]=="Regia" and h["packages"]==["AB03","AB04","AB15"] and h["status"]=="pending" and type(h["notes"]) is list and len(h["notes"])==3 and all(message(x) for x in h["notes"]),"RIGHTS_HANDOFF")
    return {"profiles":2,"inherited_file_refs":len(files),"inherited_git_lengths":len(files)-len(non_git),"non_git_refs":len(non_git),"new_lfs_integer_declarations":len(ids),"selected_pointer_concordant":direct,"history_linked_only":history,"other_unresolved_refs":len(non_git)-len(ids),"selected_direct_digest_declarations":sum(f["publisher_sha256_candidate"] is not None for f in files.values()),"approved_expected_pins":0,"verified_external_bytes":0,"acquisition_ready":0}

class DeltaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=DELTA.read_bytes()
        cls.parents={k:p.read_bytes() for k,p in (("register",REGISTER),("design",DESIGN),("readiness",READINESS),("manifest",MANIFEST),("lineage",LINEAGE))}
        p=cls.parents
        cls.parent=verify_prior(p["readiness"],p["manifest"],p["lineage"],REVIEW.read_bytes(),PACKAGE.read_bytes(),INPUT.read_bytes(),SEED.read_bytes())
        dc=validate_inventory(p["design"],p["readiness"],p["manifest"],cls.parent)
        cls.rc,_=validate_register(p["register"],p["design"],p["readiness"],p["manifest"],p["lineage"],cls.parent,dc)
    def setUp(self):
        self.d=json.loads(self.raw)
    def report(self,d=None,parents=None):
        return validate_delta(self.raw if d is None else json.dumps(d).encode(),self.parents if parents is None else parents,self.parent,self.rc)
    def reject(self,fn,reason):
        d=copy.deepcopy(self.d);fn(d)
        with self.assertRaisesRegex(ValueError,"^"+reason+"$"):self.report(d)
    def pointer(self,d,i=0):return d["pointer_findings"][i]
    def test_inventory(self):
        self.assertEqual(self.report(),{"profiles":2,"inherited_file_refs":28,"inherited_git_lengths":16,"non_git_refs":12,"new_lfs_integer_declarations":3,"selected_pointer_concordant":2,"history_linked_only":1,"other_unresolved_refs":9,"selected_direct_digest_declarations":2,"approved_expected_pins":0,"verified_external_bytes":0,"acquisition_ready":0})
        self.assertEqual(self.report(),self.report())
        print("PASS KNOW-005A metadata delta inventory: "+json.dumps(self.report(),sort_keys=True))
    def test_parent_pin(self):
        parents=dict(self.parents);parents["register"]+=b" "
        with self.assertRaisesRegex(ValueError,"PARENT_PIN"):self.report(parents=parents)
    def test_no_d02_authority(self):
        self.reject(lambda d:d["coordination"].update(D02_D07="APPROVED"),"COORDINATION_BOUNDARY")
    def test_no_scope_upgrade(self):
        self.reject(lambda d:d["scope"].update(status="CLOSED"),"SCOPE_BOUNDARY")
    def test_no_other_profile_review(self):
        self.reject(lambda d:d["scope"].update(other_profiles="READY"),"SCOPE_BOUNDARY")
    def test_no_optional_activation(self):
        self.reject(lambda d:d["phase_boundary"].update(AB13="selected"),"PHASE_BOUNDARY")
    def test_no_observed_digest(self):
        self.reject(lambda d:self.pointer(d).update(observed_sha256="a"*64),"NO_PIN_PROMOTION")
    def test_no_approved_expected_size(self):
        self.reject(lambda d:self.pointer(d).update(independently_approved_expected_byte_length=3913017345),"NO_PIN_PROMOTION")
    def test_no_main_pointer_promotion(self):
        self.reject(lambda d:self.pointer(d)["selection"].update(declared_sha256=self.pointer(d)["origin"]["declared_sha256"]),"HISTORY_ONLY")
    def test_no_history_substitution(self):
        self.reject(lambda d:self.pointer(d)["selection"].update(last_change_commit="a"*40),"POINTER_PROVENANCE")
    def test_no_wrong_release(self):
        self.reject(lambda d:self.pointer(d)["selection"].update(revision="a"*40),"POINTER_PROVENANCE")
    def test_no_rounded_size_as_integer(self):
        self.reject(lambda d:self.pointer(d,1)["origin"].update(declared_byte_length=42000000),"POINTER_TARGET")
    def test_no_different_sha(self):
        self.reject(lambda d:self.pointer(d,2)["origin"].update(declared_sha256="a"*64),"POINTER_DECLARATION")
    def test_no_selected_pointer_mismatch(self):
        self.reject(lambda d:self.pointer(d,1)["selection"].update(declared_sha256="a"*64),"DIRECT_POINTER_CONCORDANCE")
    def test_no_origin_url_substitution(self):
        self.reject(lambda d:self.pointer(d)["origin"].update(url="https://huggingface.co/other/commit/"+self.pointer(d)["origin"]["revision"]),"POINTER_PROVENANCE")
    def test_no_alternate_path(self):
        self.reject(lambda d:self.pointer(d,2).update(path="pytorch_model.bin"),"FILE_COVERAGE")
    def test_no_missing_file(self):
        self.reject(lambda d:d["unresolved_file_refs"].pop(),"RESIDUAL_COVERAGE")
    def test_no_index_promotion(self):
        self.reject(lambda d:next(f for f in d["unresolved_file_refs"] if f["source"]=="parvulus-index").update(observation="pinned_rendered_file"),"RESIDUAL_COVERAGE")
    def test_no_residual_self_pin(self):
        self.reject(lambda d:d["unresolved_file_refs"][0].update(independently_approved_expected_sha256="a"*64),"NO_PIN_PROMOTION")
    def test_no_gated_revision_guess(self):
        self.reject(lambda d:d["supplement"].update(revision="a"*40),"GATED_UNRESOLVED")
    def test_no_gated_size_guess(self):
        self.reject(lambda d:d["supplement"].update(declared_byte_length=508000000),"GATED_UNRESOLVED")
    def test_no_code_release_equivalence(self):
        self.reject(lambda d:d["parvulus_release_observation"].update(hf_release_revision=d["parvulus_release_observation"]["code_revision"]),"PARVULUS_UNRESOLVED")
    def test_no_download_endpoint(self):
        self.reject(lambda d:d["attempts"][0].update(url="https://huggingface.co/repo/resolve/main/weights.pt"),"ATTEMPT_BOUNDARY")
    def test_rights_pending(self):
        self.reject(lambda d:d["rights_handoff"].update(status="approved"),"RIGHTS_HANDOFF")
    def test_public_boundary(self):
        self.assertFalse(any(f.name=="metadata-delta.json" for f in (ROOT/"dist").rglob("*")))
        self.assertEqual(json.loads((ROOT/"dist/registry.json").read_bytes()),json.loads(SEED.read_bytes()))

if __name__=="__main__":
    unittest.main(verbosity=2)
