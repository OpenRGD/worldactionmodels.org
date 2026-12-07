"""005B local documentary correspondence checks. No retrieval or loader."""
import copy
import json
import unittest
from test_immutable_source_delta import (
    DELTA, REGISTER, DESIGN, READINESS, MANIFEST, LINEAGE, REVIEW, PACKAGE, INPUT, SEED, ROOT,
    validate_delta, validate_register, validate_inventory, verify_prior, read_json, blob, shape, message, need,
)
HERE=ROOT/"audit/wam-know-005b/distribution-correspondence.json"
BASELINE={"commit":"d572f188e27543819ad1bf7637a3c9c98f7c6913","metadata_delta_blob":"dd9401f75579252d22e4e588d81c1e44084c88a2"}
CH="https://huggingface.co/nvidia/Cosmos-Policy-LIBERO-Predict2-2B"
TH="https://huggingface.co/google-t5/t5-small"
PH="https://huggingface.co/aasivas/Parvulus"
PG="https://github.com/aasivas/Parvulus"
PR="f4aaecaf34d9da395494d40ffce9439f3cff8124"
CG="https://github.com/NVlabs/cosmos-policy"
CR="18a2accadf4e7a3531e56754102af5a24d2316da"
SEL="cb689ec0e3347c13667d70a78a3447388f5c3bb8"
PARENT="509f48d3a51da7a82a22ffe6d08a463090921af3"
R2="915c22f5e59fe35a8308b751e9f686cf220f31ca"
R3="0af3fb305777bc52434b69b0348d025959647d00"
CACHE="537391c00b7d5dfb99190b9a0a7bf2c01fbfc6d0"
STATS="843950f17acbffada856579b950fa0382c749c55"
ORIGIN="336b538a4170e92e1039eb75a1426d34916af366"
CK="Cosmos-Policy-LIBERO-Predict2-2B.pt"
TR="df1b051c49625cf57a3d0d8d3863ed4d13564fe4"
TC="ad26363d1dadacd02b8d1b627db00a2db488fcf7"
TO="5bf53e1f76b1430d9302d735c613c5f5677e32a6"
XET="c86c9427e3575b9b22048a0b5e202c7d01a0abf61ebdd6c09b203c67d28fa8d5"
EDGES=[
 (SEL,PARENT,["config.json"]),
 (PARENT,R2,["README.md"]),
 (R2,R3,["README.md"]),
 (R3,CACHE,["README.md"]),
 (CACHE,STATS,["libero_t5_embeddings.pkl"])
]
GIT_PINS={
 "project-link":("docs/index.html","8e9852d4787342a600cf012bc14b578215564c90"),
 "git-infer":("infer.py","f001d117d3185375052f07f47d1e94b04a0c8d47"),
 "git-policy":("policy.py","051bb91a12237ebe58aa15611d9c1ee801850ab5"),
 "git-benchmark":("scripts/evaluate_paper_benchmarks.sh","c1471e2dcb3a8aea1d1fea55c1b2803de4577adb"),
 "git-text":("src/text_encoder.py","f31aab3f35098f7f7dc6d7c0a23a60fafff45b9f")
}
AUTH={"approved_expected_sha256":None,"approved_expected_byte_length":None,"observed_sha256":None,"observed_byte_length":None,"acquisition":False,"custody":False,"rights":False,"loader":False,"execution":False,"publication":False}

def gitref(s,repo,rev,pins):
    need(shape(s,"id repository revision path git_blob url note") and s["id"] in pins and (s["path"],s["git_blob"])==pins[s["id"]] and s["repository"]==repo and s["revision"]==rev and s["url"]==repo+"/blob/"+rev+"/"+s["path"] and message(s["note"]),"GIT_SOURCE_PIN")

def validate(raw,prior_raw,prior_counts,manifest_raw):
    need(blob(prior_raw)==BASELINE["metadata_delta_blob"],"PARENT_PIN")
    need(prior_counts["profiles"]==2 and prior_counts["new_lfs_integer_declarations"]==3 and prior_counts["other_unresolved_refs"]==9 and prior_counts["approved_expected_pins"]==prior_counts["verified_external_bytes"]==prior_counts["acquisition_ready"]==0,"PRIOR_HOLD")
    prior=read_json(prior_raw)
    d=read_json(raw)
    need(shape(d,"format mode review_date baseline coordination scope cosmos parvulus companion bounded_attempts residual authority phase_boundary") and d["format"]=="wam-knowledge-distribution-correspondence-local-v1" and d["mode"]=="documentary-delta-only" and d["review_date"]=="2026-12-04" and d["baseline"]==BASELINE,"BOUNDARY")
    need(d["coordination"]=={"checkpoint":"WAM-SYNC-03","local_increment":2,"limit":3,"D01":"central_reconciliation_recorded","D02_D07":"PENDING"},"COORDINATION")
    need(d["scope"]==prior["scope"] and d["phase_boundary"]==prior["phase_boundary"],"SCOPE")
    need(shape(d["authority"],"approved_expected_sha256 approved_expected_byte_length observed_sha256 observed_byte_length acquisition custody rights loader execution publication") and all(d["authority"][k] is v for k,v in AUTH.items()),"NO_AUTHORITY")
    prev=next(p for p in prior["pointer_findings"] if p["id"]=="cosmos-checkpoint")
    c=d["cosmos"]
    need(shape(c,"candidate_id profile_id prior_pointer_id repository path selected_revision origin_revision parent_edges missing_edge pointer_pages selected_tree_url selected_file_url selected_file_observation selected_direct_sha256 confidence complete_origin_parent_chain independent_git_membership_verified derived_publisher_candidate release_note code_link decision") and (c["candidate_id"],c["profile_id"],c["prior_pointer_id"],c["repository"],c["path"],c["selected_revision"],c["origin_revision"])==(prev["candidate_id"],prev["profile_id"],prev["id"],prev["selection"]["repository"],prev["path"],prev["selection"]["revision"],prev["origin"]["revision"]) and c["decision"]=="HOLD","COSMOS_TARGET")
    need(type(c["parent_edges"]) is list and len(c["parent_edges"])==len(EDGES),"EDGE_COVERAGE")
    for e,want in zip(c["parent_edges"],EDGES):
        need(shape(e,"revision parent url observation changed_paths note") and (e["revision"],e["parent"],e["changed_paths"])==want and e["url"]==CH+"/commit/"+e["revision"] and e["observation"]=="rendered_single_parent_and_changed_paths" and message(e["note"]),"EDGE_PROVENANCE")
        need(CK not in e["changed_paths"],"CHECKPOINT_CHANGE")
    g=c["missing_edge"]
    need(shape(g,"from to from_tree_url to_tree_url commit_url observation note") and (g["from"],g["to"])==(STATS,ORIGIN) and g["from_tree_url"]==CH+"/tree/"+STATS and g["to_tree_url"]==CH+"/tree/"+ORIGIN and g["commit_url"]==CH+"/commit/"+STATS and g["observation"]=="both_trees_rendered_parent_diff_unavailable" and message(g["note"]),"MISSING_EDGE")
    m=read_json(manifest_raw)
    ms=next(p for p in m["plans"] if p["candidate_id"]=="wam:cosmos-policy")
    rf=next(f for s in ms["sources"] if s["id"]=="checkpoint-main-pointer" for f in s["files"] if f["path"]==CK)
    want=prev["origin"]["declared_sha256"]
    need(type(c["pointer_pages"]) is list and len(c["pointer_pages"])==2,"POINTER_COVERAGE")
    for f,rev in zip(c["pointer_pages"],[PARENT,ORIGIN]):
        need(shape(f,"revision url last_change_commit declared_sha256 xet_hash remote_size_label observation") and f["revision"]==rev and f["url"]==CH+"/blob/"+rev+"/"+CK and f["last_change_commit"]==ORIGIN and f["declared_sha256"]==want==rf["sha256"] and f["xet_hash"]==XET==rf["xet_hash"] and f["xet_hash"]!=want and f["remote_size_label"]=="3.91 GB" and f["observation"]=="rendered_revision_file_pointer","POINTER_CONCORDANCE")
    need(c["selected_tree_url"]==prev["selection"]["observation_url"] and c["selected_file_url"]==CH+"/blob/"+SEL+"/"+CK and c["selected_file_observation"]=="not_retrieved" and c["selected_direct_sha256"] is None and c["complete_origin_parent_chain"] is False and c["independent_git_membership_verified"] is False and c["confidence"]=="publisher_parent_pointer_and_selected_diff_concordance","NO_MEMBERSHIP_PROMOTION")
    x=c["derived_publisher_candidate"]
    need(shape(x,"sha256 byte_length basis independently_approved") and x["sha256"]==want and type(x["byte_length"]) is int and x["byte_length"]==prev["origin"]["declared_byte_length"] and x["basis"]=="prior_origin_lfs_and_immediate_parent_pointer_and_selected_diff" and x["independently_approved"] is False,"DERIVED_DECLARATION_ONLY")
    z=c["release_note"]
    need(shape(z,"license_transition_commit release_date_edit_commit release_date_declarations note") and z["license_transition_commit"]==R3 and z["release_date_edit_commit"]==R2 and z["release_date_declarations"]==["2026-01-12","2026-01-22"] and message(z["note"]),"RELEASE_HISTORY")
    gitref(c["code_link"],CG,CR,{"cosmos-guide":("LIBERO.md","6640360c6b4d0fe5cedf8418212ba0946e0f7616")})
    p=d["parvulus"]
    need(shape(p,"candidate_id profile_id repository code_sources project_link indexed_distribution distribution_revision policy_sha256 policy_byte_length alias_equivalence_verified code_to_weights_correspondence_verified projection_correspondence_verified benchmark_correspondence_verified decision discrepancy") and (p["candidate_id"],p["profile_id"],p["repository"])==("wam:parvulus","action-only-libero",PH) and p["decision"]=="HOLD" and message(p["discrepancy"]),"PARVULUS_TARGET")
    need(type(p["code_sources"]) is list and len(p["code_sources"])==len(GIT_PINS),"GIT_COVERAGE")
    for s in p["code_sources"]:gitref(s,PG,PR,GIT_PINS)
    need({s["id"] for s in p["code_sources"]}==set(GIT_PINS),"GIT_COVERAGE")
    need(p["project_link"]=={"target":PH,"basis":"exact_git_project_page_link","git_source":"project-link","project_association_documented":True},"PROJECT_LINK")
    i=p["indexed_distribution"]
    need(shape(i,"url observation direct_card_retrieved declared_path declared_alias declared_entrypoint declared_format declared_license declared_t5_repository declared_t5_revision note") and (i["url"],i["observation"],i["declared_path"],i["declared_alias"],i["declared_entrypoint"],i["declared_format"],i["declared_license"],i["declared_t5_repository"],i["declared_t5_revision"])==(PH,"search_index_only","parvulus.safetensors","model.safetensors","ParvulusInference","safetensors","Apache-2.0",TH,TR) and i["direct_card_retrieved"] is False and message(i["note"]),"INDEX_ONLY")
    need(all(p[k] is None for k in ("distribution_revision","policy_sha256","policy_byte_length")) and all(p[k] is False for k in ("alias_equivalence_verified","code_to_weights_correspondence_verified","projection_correspondence_verified","benchmark_correspondence_verified")),"NO_DISTRIBUTION_PROMOTION")
    t=d["companion"]
    prev_t=next(x for x in prior["unresolved_file_refs"] if x["candidate_id"]=="wam:parvulus" and x["source"]=="t5-tree" and x["path"]=="tokenizer_config.json")
    need(shape(t,"candidate_id profile_id prior_source path repository selected_revision origin_revision origin_parent selected_tree_url origin_diff_url origin_file_url selected_commit_url observation declared_size_label added_lines selected_commit_changed_paths declared_max_length declared_extra_ids exact_byte_length declared_sha256 decision note") and (t["candidate_id"],t["profile_id"],t["prior_source"],t["path"])==(prev_t["candidate_id"],prev_t["profile_id"],prev_t["source"],prev_t["path"]) and t["repository"]==TH and t["selected_revision"]==TR and t["origin_revision"]==TC and t["origin_parent"]==TO and t["selected_tree_url"]==prev_t["url"] and t["origin_diff_url"]==TH+"/commit/"+TC and t["origin_file_url"]==TH+"/blob/"+TC+"/tokenizer_config.json" and t["selected_commit_url"]==TH+"/commit/"+TR and t["observation"]=="selected_tree_last_change_and_origin_text_diff" and message(t["note"]),"COMPANION_PROVENANCE")
    need(t["declared_size_label"]=="2.32 kB" and t["added_lines"]==111 and t["declared_max_length"]==512 and t["declared_extra_ids"]==100 and t["exact_byte_length"] is None and t["declared_sha256"] is None and t["decision"]=="HOLD","COMPANION_UNRESOLVED")
    need(type(t["selected_commit_changed_paths"]) is list and set(t["selected_commit_changed_paths"])=={"onnx/"+name+".onnx" for name in ("decoder_model","decoder_model_merged","decoder_model_merged_quantized","decoder_model_quantized","decoder_with_past_model","decoder_with_past_model_quantized","encoder_model","encoder_model_quantized")} and len(t["selected_commit_changed_paths"])==8,"ONNX_BOUNDARY")
    a=d["bounded_attempts"]
    need(type(a) is list and len(a)==12,"ATTEMPT_COVERAGE")
    ids=set()
    for x in a:
        need(shape(x,"id url status") and message(x["id"]) and x["id"] not in ids and type(x["url"]) is str and x["url"].startswith("https://huggingface.co/") and "/resolve/" not in x["url"] and "/raw/" not in x["url"] and x["status"]=="not_retrieved","ATTEMPT_BOUNDARY")
        ids.add(x["id"])
    need({"cosmos-selected-pointer","cosmos-statistics-commit","parvulus-card","parvulus-tree","parvulus-api","t5-selected-tokenizer-config"}<=ids,"ATTEMPT_COVERAGE")
    r=d["residual"]
    need(shape(r,"prior_unknown_integer_file_refs new_integer_declarations new_direct_selected_digest_declarations carried_forward next_decision") and r["prior_unknown_integer_file_refs"]==9 and r["new_integer_declarations"]==r["new_direct_selected_digest_declarations"]==0 and message(r["carried_forward"]) and message(r["next_decision"]),"RESIDUAL_HOLD")
    return {"profiles":2,"parent_edges":5,"missing_edges":1,"new_exact_revision_pointer_pages":2,"new_source_git_text_refs":6,"new_companion_origin_observations":1,"new_integer_declarations":0,"new_direct_selected_digest_declarations":0,"approved_expected_pins":0,"verified_external_bytes":0,"acquisition_ready":0}

class CorrespondenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=HERE.read_bytes()
        cls.prior=DELTA.read_bytes()
        parents={k:p.read_bytes() for k,p in (("register",REGISTER),("design",DESIGN),("readiness",READINESS),("manifest",MANIFEST),("lineage",LINEAGE))}
        cls.m=parents["manifest"]
        parent=verify_prior(parents["readiness"],cls.m,parents["lineage"],REVIEW.read_bytes(),PACKAGE.read_bytes(),INPUT.read_bytes(),SEED.read_bytes())
        dc=validate_inventory(parents["design"],parents["readiness"],cls.m,parent)
        rc,_=validate_register(parents["register"],parents["design"],parents["readiness"],cls.m,parents["lineage"],parent,dc)
        cls.pc=validate_delta(cls.prior,parents,parent,rc)
    def setUp(self):self.d=json.loads(self.raw)
    def report(self,d=None,prior=None):return validate(self.raw if d is None else json.dumps(d).encode(),self.prior if prior is None else prior,self.pc,self.m)
    def reject(self,fn,reason):
        d=copy.deepcopy(self.d);fn(d)
        with self.assertRaisesRegex(ValueError,"^"+reason+"$"):self.report(d)
    def test_inventory(self):
        self.assertEqual(self.report(),{"profiles":2,"parent_edges":5,"missing_edges":1,"new_exact_revision_pointer_pages":2,"new_source_git_text_refs":6,"new_companion_origin_observations":1,"new_integer_declarations":0,"new_direct_selected_digest_declarations":0,"approved_expected_pins":0,"verified_external_bytes":0,"acquisition_ready":0})
        self.assertEqual(self.report(),self.report())
        print("PASS KNOW-005B correspondence inventory: "+json.dumps(self.report(),sort_keys=True))
    def test_prior_pin(self):
        with self.assertRaisesRegex(ValueError,"PARENT_PIN"):self.report(prior=self.prior+b" ")
    def test_no_scope_upgrade(self):
        self.reject(lambda d:d["scope"].update(status="CLOSED"),"SCOPE")
    def test_no_d02_approval(self):
        self.reject(lambda d:d["coordination"].update(D02_D07="APPROVED"),"COORDINATION")
    def test_no_missing_edge_promotion(self):
        self.reject(lambda d:d["cosmos"]["missing_edge"].update(observation="verified_parent"),"MISSING_EDGE")
    def test_no_parent_substitution(self):
        self.reject(lambda d:d["cosmos"]["parent_edges"][0].update(parent=ORIGIN),"EDGE_PROVENANCE")
    def test_no_changed_path_omission(self):
        self.reject(lambda d:d["cosmos"]["parent_edges"][0].update(changed_paths=[]),"EDGE_PROVENANCE")
    def test_no_checkpoint_change_claim(self):
        self.reject(lambda d:d["cosmos"]["parent_edges"][0]["changed_paths"].append(CK),"EDGE_PROVENANCE")
    def test_no_direct_selected_pin(self):
        self.reject(lambda d:d["cosmos"].update(selected_direct_sha256=d["cosmos"]["derived_publisher_candidate"]["sha256"]),"NO_MEMBERSHIP_PROMOTION")
    def test_no_chain_completion(self):
        self.reject(lambda d:d["cosmos"].update(complete_origin_parent_chain=True),"NO_MEMBERSHIP_PROMOTION")
    def test_no_independent_membership(self):
        self.reject(lambda d:d["cosmos"].update(independent_git_membership_verified=True),"NO_MEMBERSHIP_PROMOTION")
    def test_no_pointer_scope_change(self):
        self.reject(lambda d:d["cosmos"]["pointer_pages"][0].update(revision=SEL),"POINTER_CONCORDANCE")
    def test_xet_not_sha(self):
        self.reject(lambda d:d["cosmos"]["pointer_pages"][0].update(declared_sha256=XET),"POINTER_CONCORDANCE")
    def test_no_candidate_approval(self):
        self.reject(lambda d:d["cosmos"]["derived_publisher_candidate"].update(independently_approved=True),"DERIVED_DECLARATION_ONLY")
    def test_no_size_rounding(self):
        self.reject(lambda d:d["cosmos"]["derived_publisher_candidate"].update(byte_length=3910000000),"DERIVED_DECLARATION_ONLY")
    def test_no_release_date_rewrite(self):
        self.reject(lambda d:d["cosmos"]["release_note"].update(release_date_declarations=["2026-01-22"]),"RELEASE_HISTORY")
    def test_no_project_pin_substitution(self):
        self.reject(lambda d:d["parvulus"]["code_sources"][0].update(git_blob="a"*40),"GIT_SOURCE_PIN")
    def test_project_not_distribution(self):
        self.reject(lambda d:d["parvulus"].update(distribution_revision=PR),"NO_DISTRIBUTION_PROMOTION")
    def test_no_alias_equivalence(self):
        self.reject(lambda d:d["parvulus"].update(alias_equivalence_verified=True),"NO_DISTRIBUTION_PROMOTION")
    def test_no_projection_equivalence(self):
        self.reject(lambda d:d["parvulus"].update(projection_correspondence_verified=True),"NO_DISTRIBUTION_PROMOTION")
    def test_no_index_upgrade(self):
        self.reject(lambda d:d["parvulus"]["indexed_distribution"].update(direct_card_retrieved=True),"INDEX_ONLY")
    def test_no_companion_exact_length(self):
        self.reject(lambda d:d["companion"].update(exact_byte_length=2320),"COMPANION_UNRESOLVED")
    def test_no_onnx_selection(self):
        self.reject(lambda d:d["companion"]["selected_commit_changed_paths"].append("model.safetensors"),"ONNX_BOUNDARY")
    def test_no_download_endpoint(self):
        self.reject(lambda d:d["bounded_attempts"][0].update(url=CH+"/resolve/main/"+CK),"ATTEMPT_BOUNDARY")
    def test_no_real_authority(self):
        self.reject(lambda d:d["authority"].update(acquisition=True),"NO_AUTHORITY")
    def test_public_boundary(self):
        self.assertFalse(any(f.name=="distribution-correspondence.json" for f in (ROOT/"dist").rglob("*")))
        self.assertEqual(json.loads((ROOT/"dist/registry.json").read_bytes()),json.loads(SEED.read_bytes()))

if __name__=="__main__":
    unittest.main(verbosity=2)
