"""Negative and positive documentary cases; no real catalog rows."""
import copy
import json
import unittest
from identity_lab import *

class IdentityLab(unittest.TestCase):
    def setUp(self):
        self.input=INPUT.read_bytes()
        self.fixture=FIXTURE.read_bytes()
        self.prior=PACKAGE.read_bytes()
        self.seed=SEED.read_bytes()
        self.d=json.loads(self.input)
        self.c=json.loads(self.fixture)
    def report(self,d=None,c=None):
        return resolve(self.input if d is None else json.dumps(d).encode(), self.fixture if c is None else json.dumps(c).encode(),self.prior,self.seed)
    def row(self,id,d=None,c=None):
        return next(x for x in self.report(d,c)["rows"] if x["candidate_id"]=="wam:"+id)
    def reject(self,fn,which="input"):
        d=copy.deepcopy(self.d)
        c=copy.deepcopy(self.c)
        fn(d if which=="input" else c)
        with self.assertRaises((ValueError,TypeError,KeyError)):
            self.report(d,c)
    def test_exact_input_binding(self):
        with self.assertRaises(ValueError):
            resolve(self.input,self.fixture,self.prior+b" ",self.seed)
    def test_deterministic(self):
        self.assertEqual(self.report(),self.report())
        self.c["entities"].reverse()
        self.assertEqual(self.report()["rows"],self.report(c=self.c)["rows"])
    def test_no_authority(self):
        a=self.report()
        self.assertEqual(a["counts"],{"candidates":7,"admitted":0,"canonical_writes":0,"live_writes":0})
        self.assertTrue(all(x["decision"]=="HOLD" and x["catalog_project_id"] is None and x["catalog_paper_id"] is None and x["family_member_key"] is None for x in a["rows"]))
    def test_vpp_exact_family_and_versioned_paper(self):
        a=self.row("vpp")
        self.assertEqual(a["family_suggestions"],["fixture:vpp-family"])
        self.assertEqual(a["paper_suggestions"],["fixture:vpp-paper"])
        self.assertEqual(a["family_disposition"],"review_required")
        self.assertEqual(a["paper_disposition"],"review_required")
    def test_vpp2_distinct(self):
        a=self.row("vpp")
        self.assertNotIn("fixture:vpp2-family",a["family_suggestions"])
        self.assertNotIn("fixture:vpp2-paper",a["paper_suggestions"])
        self.assertTrue(any(x["entity"]=="fixture:vpp2-family" and x["signals"]==["related_only_url"] for x in a["signals"]))
    def test_avdc_not_alias(self):
        a=self.row("unipi")
        self.assertEqual(a["family_suggestions"],[])
        self.assertEqual(a["paper_suggestions"],["fixture:unipi-paper"])
    def test_ambiguity(self):
        self.assertEqual(self.row("dreamzero")["family_disposition"],"conflict")
    def test_wrong_kind(self):
        self.assertEqual(self.row("cosmos-policy")["family_disposition"],"conflict")
        self.assertEqual(self.row("cosmos-policy")["family_suggestions"],[])
    def test_paper_on_project_is_not_family(self):
        self.assertEqual(self.row("mimic-video")["family_suggestions"],[])
        self.assertEqual(self.row("mimic-video")["paper_suggestions"],[])
    def test_artifact_not_family(self):
        a=self.row("dreamdojo")
        self.assertEqual(a["family_suggestions"],[])
        self.assertTrue(any(x["signals"]==["artifact_url"] for x in a["signals"]))
    def test_title_only_not_pid(self):
        self.assertEqual(self.row("parvulus")["paper_disposition"],"weak_only")
    def test_empty_fixture_not_absence(self):
        self.c["entities"]=[]
        self.assertTrue(all(r["family_disposition"]=="no_family_match_in_fixture" and r["decision"]=="HOLD" for r in self.report(c=self.c)["rows"]))
    def test_wrong_pid_conflict(self):
        p=next(x for x in self.c["entities"] if x["id"]=="fixture:unipi-paper")
        p["arxiv"]=["2610.10270"]
        self.assertEqual(self.row("unipi",c=self.c)["paper_disposition"],"conflict")
    def test_duplicate_paper_pid_conflict(self):
        p=copy.deepcopy(next(x for x in self.c["entities"] if x["id"]=="fixture:vpp-paper"))
        p["id"]="fixture:duplicate-paper"
        self.c["entities"].append(p)
        self.assertEqual(self.row("vpp",c=self.c)["paper_disposition"],"conflict")
    def test_cross_family_project(self):
        p=next(x for x in self.c["entities"] if x["id"]=="fixture:vpp-family")
        p["urls"].append("https://github.com/dreamzero0/dreamzero")
        self.assertEqual(self.row("vpp",c=self.c)["family_disposition"],"conflict")
    def test_weak_duplicate_label_conflict(self):
        self.c["entities"].append({"id":"fixture:vpp-label","kind":"model_project","names":["VPP"],"urls":[],"arxiv":[],"dois":[]})
        self.assertEqual(self.row("vpp",c=self.c)["family_disposition"],"conflict")
    def test_related_and_family_conflict(self):
        p=next(x for x in self.c["entities"] if x["id"]=="fixture:vpp2-family")
        p["names"].append("VPP")
        self.assertEqual(self.row("vpp",c=self.c)["family_disposition"],"conflict")
    def test_url_no_query_or_path_collapse(self):
        self.assertNotEqual(norm_url("https://openreview.net/forum?id=a"),norm_url("https://openreview.net/forum?id=b"))
        self.assertNotEqual(norm_url("https://example.invalid/Repo"),norm_url("https://example.invalid/repo"))
        self.assertNotEqual(norm_url("https://github.com/a/vpp"),norm_url("https://github.com/a/vpp2"))
    def test_arxiv_document_version_not_identity(self):
        self.assertEqual(arxiv("https://arxiv.org/pdf/2412.14803v2.pdf"),("2412.14803",2))
        self.assertEqual(arxiv("arXiv:2412.14803"),("2412.14803",None))
        self.assertIsNone(arxiv("https://arxiv.org.evil/abs/2412.14803"))
    def test_doi_normalization(self):
        self.assertEqual(doi("https://doi.org/10.52202/075280-0403"),"10.52202/075280-0403")
    def test_reject_production_id(self):
        self.reject(lambda c:c["entities"][0].update(id="12345678-0000-0000-0000-000000000000"),"fixture")
    def test_reject_non_synthetic(self):
        self.reject(lambda c:c.update(synthetic=False),"fixture")
    def test_reject_unknown_candidate(self):
        self.reject(lambda d:d["families"][0].update(candidate_id="wam:vpp2"))
    def test_reject_duplicate_candidate(self):
        self.reject(lambda d:d["families"].append(d["families"][0]))
    def test_reject_source_scope_collision(self):
        self.reject(lambda d:d["families"][0]["family_urls"].append(d["families"][0]["related_only_urls"][0]))
    def test_reject_missing_parent(self):
        self.reject(lambda d:d["families"][1]["nodes"][1].update(parent="missing"))
    def test_reject_new_model_id(self):
        self.reject(lambda d:d["families"][0]["nodes"][0].update(model_id="wam:unipi-original"))
    def test_reject_promoted_node(self):
        self.reject(lambda d:d["families"][0]["nodes"][0].update(identity_status="approved"))
    def test_reject_component_as_member(self):
        self.reject(lambda d:d["families"][1]["nodes"][1].update(kind="member_candidate"))
    def test_reject_bad_pin(self):
        self.reject(lambda d:d["families"][1]["nodes"][1]["source"].update(revision="git:"+"a"*40))
    def test_reject_duplicate_node(self):
        self.reject(lambda d:d["families"][0]["nodes"].append(d["families"][0]["nodes"][0]))
    def test_reject_extra_json_field(self):
        self.reject(lambda d:d.update(catalog_project_id="fixture:fake"))
    def test_prior_audit_and_public_dist(self):
        dist=ROOT/"dist"
        self.assertTrue(dist.is_dir())
        self.assertFalse(any(f.name in {"identity-input.json","catalog.synthetic.json"} for f in dist.rglob("*")))
        self.assertEqual(json.loads((dist/"registry.json").read_bytes()),json.loads(self.seed))

if __name__=="__main__":
    unittest.main(verbosity=2)
