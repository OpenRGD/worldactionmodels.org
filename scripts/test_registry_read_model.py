"""Tests of the local view only; no new registry verifier."""
import json
import unittest
from registry_read_model import inputs, project, INPUTS

class ReadModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=inputs()
        cls.view=project(cls.raw)
        cls.models={m["id"]:m for m in cls.view["models"]}
    def profile(self,mid,pid):
        return next(p for p in self.models[mid]["profiles"] if p["id"]==pid)
    def test_exact_seed_identity(self):
        seed=json.loads(self.raw["seed"])
        self.assertEqual([m["id"] for m in self.view["models"]],[m["id"] for m in seed["models"]])
        self.assertEqual(self.view["counts"]["models"],7)
        self.assertEqual(self.view["counts"]["profiles"],15)
    def test_real_revision_and_authority_empty(self):
        self.assertTrue(all(m["decision"]=="HOLD" and m["admitted_revision"] is None and m["canonical_model_ref"] is None for m in self.models.values()))
        self.assertTrue(all(p["decision"]=="HOLD" for m in self.models.values() for p in m["profiles"]))
        self.assertFalse(any(self.view["authority"].values()))
    def test_file_coverage_and_no_clearance(self):
        detailed=[p for m in self.models.values() for p in m["profiles"] if p["coverage"]=="file_requirements"]
        self.assertEqual(len(detailed),2)
        self.assertEqual(sum(len(p["files"]) for p in detailed),28)
        self.assertEqual(sum(len(p["rights"]) for p in detailed),11)
        self.assertTrue(all(not f["bytes_verified"] and not f["expected_pin_approved"] and f["rights_review"]=="pending" for p in detailed for f in p["files"]))
        self.assertTrue(all(r["decision"]=="pending" for p in detailed for r in p["rights"]))
    def test_cosmos_supplement_and_optional(self):
        p=self.profile("wam:cosmos-policy","libero-predict2")
        self.assertIn("base-visual-tokenizer",{x["id"] for x in p["phases"]["inference"]})
        self.assertIn("t5-cache-miss-path",{x["id"] for x in p["phases"]["conditional"]})
        self.assertNotIn("t5-cache-miss-path",{x["id"] for x in p["phases"]["inference"]})
        self.assertNotIn("libero-train",{x["id"] for x in p["phases"]["inference"]})
    def test_parvulus_t5_and_source_scoped_paths(self):
        p=self.profile("wam:parvulus","action-only-libero")
        ids={x["id"] for x in p["phases"]["inference"]}
        self.assertIn("t5",ids);self.assertFalse({"full","auxiliary"}&ids)
        configs=[f for f in p["files"] if f["path"]=="config.json"]
        self.assertEqual(len(configs),2);self.assertEqual(len({f["repository"] for f in configs}),2)
        self.assertEqual(p["alternatives"][0]["selection"],"unselected")
    def test_lineage_not_file_manifest(self):
        p=self.profile("wam:dreamzero","droid-hosted")
        self.assertEqual(p["coverage"],"lineage_only")
        self.assertEqual(p["files"],[])
        self.assertEqual({x["role"] for x in p["phases"]["inference"]},{"remote_service"})
    def test_publisher_hash_separation(self):
        p=self.profile("wam:cosmos-policy","libero-predict2")
        weights=next(f for f in p["files"] if f["component"]=="libero")
        self.assertIsNone(weights["publisher_sha256_candidate"])
        self.assertEqual(weights["lf_declaration"]["length"],3913017345)
        self.assertEqual(weights["lf_declaration"]["basis"],"publisher_parent_pointer_and_selected_diff_concordance")
        all_files=[f for m in self.models.values() for p in m["profiles"] for f in p["files"]]
        self.assertEqual(sum(f["lf_declaration"] is not None for f in all_files),3)
        self.assertEqual(sum(f["publisher_sha256_candidate"] is not None for f in all_files),2)
    def test_synthetic_cases_separate(self):
        fs={f["case"]:f for f in self.view["fixtures"]}
        self.assertEqual(len(fs),3)
        self.assertEqual(fs["historical-revision-1"]["model_revision"],1)
        self.assertEqual(fs["successor-revision-2"]["model_revision"],2)
        self.assertNotEqual(fs["historical-revision-1"]["registry_revision"],fs["successor-revision-2"]["registry_revision"])
        self.assertEqual(fs["empty-manifest"]["assertion_count"],0)
        self.assertTrue(all(f["synthetic"] and f["membership"] and not f["current_eligibility_verified"] for f in fs.values()))
        self.assertFalse(set(self.models)&{f["model_id"] for f in fs.values()})
    def test_no_raw_export_or_private_ids(self):
        serialized=json.dumps(self.view)
        for key in ('"bundle":','"artifact_assertions":','"catalog_project_id":','"catalog_paper_id":','"source_paper_id":','"catalog_dataset_id":','"expected_ref":','"assertions":','"locator":'):
            self.assertNotIn(key,serialized)
    def test_refuse_mutated_inputs(self):
        for k in INPUTS:
            with self.subTest(k=k):
                bad=dict(self.raw);bad[k]+=b" "
                with self.assertRaisesRegex(ValueError,"REVIEW_INPUT_DRIFT"):project(bad)
    def test_refuse_additional_inputs(self):
        with self.assertRaisesRegex(ValueError,"VIEW_INPUT_SET"):project(dict(self.raw,unknown=b"{}"))
    def test_deterministic(self):
        self.assertEqual(self.view,project(self.raw))

if __name__=="__main__":
    unittest.main(verbosity=2)
