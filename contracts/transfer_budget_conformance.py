"""Public budget vectors; no private data, semantic approval or runtime."""
import json
from pathlib import Path
import unittest
from unittest.mock import patch
import transfer_budget as b
from revision_content_proof import verify

def raw(x):
    return json.dumps(x,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode("utf-8")

def padded(size):
    return b"{}"+b" "*(size-2)

class BudgetTests(unittest.TestCase):
    def denied(self,code,fn,*args):
        with self.assertRaises(b.BudgetError) as caught:
            fn(*args)
        self.assertEqual(caught.exception.code,code)
    def test_owner_vectors_still_fit(self):
        cases=json.loads((Path(__file__).parent/"revision-proof-vectors.json").read_bytes())["cases"]
        for c in cases:
            export=raw(c["bundle"])
            self.assertLessEqual(b.inspect_export(export)["bytes"],b.SLOT_LIMITS[4])
            self.assertTrue(verify(raw(c["expected_ref"]),c["expected_export_sha256"],export)["sealed_assertion_membership_verified"])
    def test_exact_export_and_one_over(self):
        self.assertEqual(b.inspect_export(padded(b.SLOT_LIMITS[4]))["bytes"],b.SLOT_LIMITS[4])
        self.denied("RESOURCE_EXPORT_BYTES",b.inspect_export,padded(b.SLOT_LIMITS[4]+1))
    def test_all_slots_exact_and_one_over(self):
        for i,(name,cap) in enumerate(zip(b.SLOTS,b.SLOT_LIMITS)):
            with self.subTest(slot=name):
                parts=[None]*10
                parts[i]=b"x"*cap if i in (7,9) else padded(cap)
                self.assertEqual(b.inspect_envelope(parts)["slot_bytes"][i],cap)
                parts[i]+=b" "
                self.denied("RESOURCE_SLOT_"+name.upper(),b.inspect_envelope,parts)
    def test_aggregate_exact_and_one_over(self):
        p=[None]*10
        p[4]=padded(b.SLOT_LIMITS[4])
        p[0]=padded(b.SLOT_LIMITS[0])
        p[2]=padded(b.SLOT_LIMITS[2]-1)
        p[7]=b"x"
        self.assertEqual(b.inspect_envelope(p)["envelope_bytes"],b.MAX_ENVELOPE)
        p[7]+=b"x"
        self.denied("RESOURCE_ENVELOPE_TOTAL",b.inspect_envelope,p)
    def test_size_checks_precede_lexical_work(self):
        p=[None]*10;p[0]=b"["*100;p[4]=b"x"*(b.SLOT_LIMITS[4]+1)
        with patch.object(b,"scan_json",side_effect=AssertionError("must not scan")):
            self.denied("RESOURCE_SLOT_EXPORT",b.inspect_envelope,p)
    def test_wrong_shape_and_type(self):
        self.denied("RESOURCE_ENVELOPE_SHAPE",b.inspect_envelope,[None]*9)
        self.denied("RESOURCE_BYTES_REQUIRED",b.inspect_export,"{}")
        self.denied("RESOURCE_BYTES_REQUIRED",b.inspect_envelope,[False]+[None]*9)
    def test_null_and_empty_preserved(self):
        self.assertEqual(b.inspect_envelope([None]*10)["envelope_bytes"],0)
        self.assertEqual(b.inspect_envelope([b""]+[None]*9)["slot_bytes"][0],0)
    def test_depth_exact_and_one_over(self):
        self.assertGreater(b.scan_json(b"["*32+b"0"+b"]"*32),0)
        self.denied("RESOURCE_JSON_DEPTH",b.scan_json,b"["*33+b"0"+b"]"*33)
    def test_string_escaping_does_not_count_delimiters(self):
        data=raw({"text":'\\\"'+("[]{}"*100)+"é"})
        self.assertEqual(b.scan_json(data),5)
        self.denied("RESOURCE_JSON_STRUCTURE",b.scan_json,b'{"a":"unfinished')
        self.denied("RESOURCE_JSON_STRUCTURE",b.scan_json,b"[}")
    def test_string_lexeme_exact_and_one_over(self):
        n=b.MAX_STRING_LEXEME
        self.assertEqual(b.scan_json(b'"'+b"x"*n+b'"'),1)
        self.denied("RESOURCE_JSON_STRING",b.scan_json,b'"'+b"x"*(n+1)+b'"')
    def test_atom_limit(self):
        self.assertEqual(b.scan_json(b"1"*64),1)
        self.denied("RESOURCE_JSON_ATOM",b.scan_json,b"1"*65)
    def test_token_count_exact_and_one_over(self):
        n=b.MAX_JSON_TOKENS//2-2
        data=b"["+b"0,"*n+b"0]"
        self.assertEqual(b.scan_json(data),b.MAX_JSON_TOKENS-1)
        self.assertEqual(b.scan_json(data+b"0"),b.MAX_JSON_TOKENS)  # lexical only, not a valid JSON document
        self.denied("RESOURCE_JSON_TOKENS",b.scan_json,data+b",0")
    def test_token_flood(self):
        self.denied("RESOURCE_JSON_TOKENS",b.scan_json,b"["+b"0,"*b.MAX_JSON_TOKENS+b"0]")
    def test_combined_tokens(self):
        self.assertEqual(b.combined_tokens(65536,65536),b.MAX_TOTAL_TOKENS)
        self.denied("RESOURCE_TOTAL_TOKENS",b.combined_tokens,65536,65536,1)
    def test_inputs_result_disclosure_exact_and_one_over(self):
        for func,n,code in [(b.inspect_inputs,b.MAX_INPUTS,"RESOURCE_INPUT_BYTES"),
                            (b.inspect_result,b.MAX_RESULT,"RESOURCE_RESULT_BYTES"),
                            (b.inspect_disclosure,b.MAX_DISCLOSURE_POLICY,"RESOURCE_DISCLOSURE_BYTES")]:
            self.assertEqual(func(padded(n))["bytes"],n)
            self.denied(code,func,padded(n+1))
    def test_no_semantic_acceptance(self):
        self.assertEqual(b.inspect_export(b"{}")["bytes"],2)
        self.assertFalse(any("authorized" in k for k in b.inspect_export(b"{}")))

if __name__=="__main__":
    unittest.main(verbosity=2)
