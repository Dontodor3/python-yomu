import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import r7_batch as b

class BatchTests(unittest.TestCase):
    def setUp(self):
        self.plan={"lessons":[{"id":"a","requires":[]},{"id":"b","requires":["a"]},
                              {"id":"c","requires":["b"]},{"id":"x","requires":[]}]}
        self.local={"severity":"minor","status":"corrected_pending_review","affects_prerequisite":False,"sections":["a"]}
    def test_local_does_not_block(self):
        self.assertEqual(b.blocked(self.plan,[self.local]),set())
    def test_transitive_block_and_unrelated_work(self):
        d=dict(self.local,severity="major")
        self.assertEqual(b.blocked(self.plan,[d]),{"a","b","c"})
        self.assertEqual(b.blocked(self.plan,[dict(d,status="independently_resolved")]),set())
    def test_minor_prerequisite_and_global(self):
        self.assertEqual(b.blocked(self.plan,[dict(self.local,affects_prerequisite=True)]),{"a","b","c"})
        self.assertEqual(b.blocked(self.plan,[dict(self.local,global_impact=True)]),{"a","b","c","x"})
    def test_unknown_risk_rejected(self):
        for d in (dict(self.local,severity="unknown"),dict(self.local,sections=["unknown"],severity="major")):
            with self.assertRaises(ValueError):b.blocked(self.plan,[d])
    def test_legacy_evidence_is_not_aggregate(self):
        import r7_pipeline as rp
        legacy=rp.load(rp.R/"reviews/chapter78-evidence.json")
        self.assertFalse(isinstance(legacy.get("batch"),dict) and "new_chapters" in legacy["batch"])
    def test_exact_exception_with_and_without_message(self):
        import subprocess
        from r7_runtime_evidence import matches_exception
        for code in ("assert False", "assert False, 'expected mismatch'", "raise StopIteration"):
            expected="StopIteration" if "StopIteration" in code else "AssertionError"
            result=subprocess.run([sys.executable,"-c",code],capture_output=True,text=True)
            self.assertTrue(matches_exception(result,expected))
            self.assertFalse(matches_exception(result,"ValueError"))
        for code in ("print('AssertionError: mentioned')", "raise ValueError('AssertionError: mentioned')", "import sys; sys.exit(1)"):
            result=subprocess.run([sys.executable,"-c",code],capture_output=True,text=True)
            self.assertFalse(matches_exception(result,"AssertionError"))
    def test_batch_scope(self):
        self.assertEqual(b.scope([11,12,13,14,15,16],{"carry_chapters":[11,12],"new_chapters":[13,14,15,16]}),list(range(11,17)))
        self.assertEqual(b.scope([17,18,19,20],{"new_chapters":[17,18,19,20]}),list(range(17,21)))
        self.assertEqual(b.scope(list(range(11,21)),{"carry_chapters":list(range(11,17)),"new_chapters":list(range(17,21))}),list(range(11,21)))
        with self.assertRaises(ValueError):b.scope(list(range(12,21)),{"carry_chapters":list(range(12,17)),"new_chapters":list(range(17,21))})
        for chapters,plan in (([13,14,15,16,17],{"new_chapters":[13,14,15,16,17]}),([13,15],{"new_chapters":[13,15]}),([12,13],{"carry_chapters":[12],"new_chapters":[13]})):
            with self.assertRaises(ValueError):b.scope(chapters,plan)

if __name__=="__main__":unittest.main()
