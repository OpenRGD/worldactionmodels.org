"""Offline acceptance of WAM-KNOW-001 candidate input; does not test scientific truth."""
import copy
import json
import unittest
from pathlib import Path
from audit_candidates import build, PACKAGE, SEED, ROOT

class CandidateAudit(unittest.TestCase):
    def setUp(self):
        self.raw = PACKAGE.read_bytes()
        self.seed = SEED.read_bytes()
        self.data = json.loads(self.raw)
    def run_data(self, data):
        return build(json.dumps(data).encode(), self.seed)
    def rejects(self, change):
        data = copy.deepcopy(self.data)
        change(data)
        with self.assertRaises((ValueError, KeyError, TypeError)):
            self.run_data(data)
    def test_exact_seed_and_deterministic(self):
        a = build(self.raw, self.seed)
        self.assertEqual(a, build(self.raw, self.seed))
        self.assertEqual(a["counts"], {"candidates":7,"unresolved":7,"admitted":0,"promoted":0,"live_writes":0})
        self.assertEqual(len({x["local_row_sha256"] for x in a["rows"]}), 7)
        self.assertTrue(all(x["decision"] == "HOLD" for x in a["rows"]))
    def test_seed_drift(self):
        with self.assertRaises(ValueError):
            build(self.raw, self.seed + b" ")
    def test_duplicate(self):
        self.rejects(lambda d: d["rows"].append(d["rows"][0]))
    def test_missing(self):
        self.rejects(lambda d: d["rows"].pop())
    def test_duplicate_key(self):
        with self.assertRaises(ValueError):
            build(self.raw.replace(b'"mode": "dry-run"', b'"mode": "live", "mode": "dry-run"', 1), self.seed)
    def test_fake_match(self):
        self.rejects(lambda d: d["rows"][0]["resolution"].update(catalog_project_id="00000000-0000-0000-0000-000000000001"))
    def test_promotion(self):
        self.rejects(lambda d: d["rows"][0]["payload"].update(admission_status="admitted"))
    def test_license_no_source(self):
        self.rejects(lambda d: d["rows"][0]["payload"]["artifacts"][0].update(license_declaration="MIT"))
    def test_fake_digest(self):
        self.rejects(lambda d: d["rows"][0]["payload"]["artifacts"][0].update(observed_binary_sha256="sha256:"+"a"*64))
    def test_false_comparability(self):
        self.rejects(lambda d: d["rows"][0]["payload"]["comparability"].update(independent_execution=True))
    def test_not_in_site(self):
        dist = ROOT / "dist"
        self.assertTrue(dist.is_dir())
        self.assertFalse((dist/"audit").exists())
        self.assertFalse(any("candidates.json" == f.name for f in dist.rglob("*")))
        self.assertEqual(json.loads((dist/"registry.json").read_bytes()), json.loads(self.seed))
    def test_variant_license_not_inherited(self):
        dream = next(x["payload"] for x in self.data["rows"] if x["source_row_id"]=="wam:dreamzero")
        weights = {a["key"]:a["license_declaration"] for a in dream["artifacts"] if a["kind"]=="weights"}
        self.assertEqual(weights, {"droid":"CC-BY-NC-4.0","agibot":"Apache-2.0"})
if __name__ == "__main__":
    unittest.main(verbosity=2)
