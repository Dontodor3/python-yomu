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
    def test_multiple_assessment_sections_and_optional_tail(self):
        import r7_pipeline as rp
        def q(i,assessment=None,required=True):
            x={"question":"独立の問い "+str(i),"options":["甲","乙","丙"],"correct":i%3,
               "feedback":["甲の説明","乙の説明","丙の説明"],"required":required,"requirement_reason":"評価"}
            if assessment:x["assessment"]=assessment
            return x
        def block(name):
            x=q(0,required=False)
            return {**x,"id":name,"stable_id":name,"body":"説明","examples":[],"practice_count":1,
                    "extra_questions":[q(i,name+str(i),i<6) for i in range(8)]}
        a,b=block("a"),block("b")
        tail={**q(2,required=False),"id":"optional","stable_id":"optional","body":"任意","examples":[],"extra_questions":[]}
        self.assertEqual(rp.check_assessment([a,b,tail],["a","b"])[1],16)
        for ids in (["a"],["b","a"],["a","b","optional"]):
            with self.assertRaises(AssertionError):rp.check_assessment([a,b,tail],ids)
        with self.assertRaises(AssertionError):rp.check_assessment([a,b,tail])
        import copy
        misplaced=copy.deepcopy(tail)
        misplaced["extra_questions"]=[q(0,"outside")]
        with self.assertRaises(AssertionError):rp.check_assessment([a,b,misplaced],["a","b"])
        duplicate=copy.deepcopy(b);duplicate["extra_questions"][0]["assessment"]="a0"
        with self.assertRaises(AssertionError):rp.check_assessment([a,duplicate,tail],["a","b"])

    def test_new_assessment_fold_coverage(self):
        import ast,json
        import r7_pipeline as rp
        script=ast.parse((rp.ROOT/'tests/redesign_r3_browser.py').read_text(encoding='utf-8'))
        start=next(i for i,n in enumerate(script.body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='answer_counts' for t in n.targets))
        end=next(i for i,n in enumerate(script.body) if isinstance(n,ast.With))
        lessons=[]
        for file in sorted((rp.ROOT/'src/redesign-r3').glob('chapter*.json')):
            lessons.extend(rp.load(file))
        scope={'root':rp.ROOT,'json':json,'lessons':lessons}
        exec(compile(ast.Module(body=script.body[start:end],type_ignores=[]),'<fold coverage>','exec'),scope)
        self.assertTrue(all(scope['answer_counts'][k]==1 for k in ('R3-17.6','R3-18.10','R3-19.6','R3-20.8','R3-20.9')))
        self.assertNotIn('R3-19.7',scope['answer_counts'])
        self.assertEqual(scope['answer_counts']['R3-2.7'],2)

    def test_historical_defect_requires_certified_resolution(self):
        import r7_pipeline as rp
        from unittest.mock import patch
        p=rp.r6.Project()
        plan=rp.load(b.PLAN)
        entry=next(d for d in plan["known_defects"] if d["id"]=="C16-03-residual")
        if entry["status"]=="independently_resolved":
            b.check_historical_resolution(p,entry,entry)
            with self.assertRaises(ValueError):
                b.check_historical_resolution(p,entry,dict(entry,resolution_candidate="invalid"))
            with patch.object(rp,"check_pair_approval",side_effect=AssertionError("stale")):
                with self.assertRaises(AssertionError):
                    b.check_historical_resolution(p,entry,entry)
        with self.assertRaises(ValueError):
            b.check_historical_resolution(p,entry,None)
        with self.assertRaises(ValueError):
            b.check_historical_resolution(p,entry,dict(entry,sections=["unrelated"]))

    def test_batch_scope(self):
        self.assertEqual(b.scope([11,12,13,14,15,16],{"carry_chapters":[11,12],"new_chapters":[13,14,15,16]}),list(range(11,17)))
        self.assertEqual(b.scope([17,18,19,20],{"new_chapters":[17,18,19,20]}),list(range(17,21)))
        self.assertEqual(b.scope(list(range(11,21)),{"carry_chapters":list(range(11,17)),"new_chapters":list(range(17,21))}),list(range(11,21)))
        with self.assertRaises(ValueError):b.scope(list(range(12,21)),{"carry_chapters":list(range(12,17)),"new_chapters":list(range(17,21))})
        for chapters,plan in (([13,14,15,16,17],{"new_chapters":[13,14,15,16,17]}),([13,15],{"new_chapters":[13,15]}),([12,13],{"carry_chapters":[12],"new_chapters":[13]})):
            with self.assertRaises(ValueError):b.scope(chapters,plan)

if __name__=="__main__":unittest.main()
