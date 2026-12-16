"""Fail-closed tests for the mechanical finalizer, independent of GitHub API."""
import copy
import sys
import unittest
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import r7_ci_finalize as f

class FinalizerTests(unittest.TestCase):
    def setUp(self):
        self.e={"status":"correction_ci_pending","automation":{"ready":True,"reviewer":"審査チャット2"},
                "publication":"prohibited","candidate_commit":None,"fingerprints":{},
                "author_review":{"status":"reviewed_with_limits","limits":"human trial not run"},
                "scope":{"chapters":[11,12],"sections":["new1","new2"]},
                "independent_review":{"status":"pending","defects_to_recheck":["X"]}}
        self.progress={"independent_approved":1,"human_tested":0,"rows":[
            {"id":"old","fingerprint":"oldfp","independent_ai":"passed","implemented":True},
            *[dict(id=k,fingerprint=None,independent_ai="pending",implemented=True,author="reviewed",mechanical="pending",human_trial="not_run") for k in ("new1","new2")]],
            "chapter_gates":{str(i):{"status":"approved"} for i in range(1,11)}}
        self.pilot={"lessons":{"old":{"fingerprint":"oldfp","independent_ai":"passed"}}}
        self.actual={"old":"oldfp","new1":"n1","new2":"n2"}
        self.report={"approved_count":1,"new_count":2,"approved_fingerprints":{"old":"oldfp"},"reports":[
            {"chapter":11,"fingerprints":{"new1":"n1"},"questions":4,"examples":2},
            {"chapter":12,"fingerprints":{"new2":"n2"},"questions":4,"examples":2}]}
    def check(self):
        return f.check_report(self.report,[11,12],["new1","new2"],self.actual,self.progress,self.pilot,self.progress["chapter_gates"])
    def test_ready_only(self):
        f.check_ready(self.e,[11,12])
        for status in ("independent_review_pending","approved","independent_review_failed"):
            e=copy.deepcopy(self.e);e["status"]=status
            self.assertFalse(f.eligible(e))
        e=copy.deepcopy(self.e);e["automation"]["ready"]=False
        self.assertFalse(f.eligible(e))
        e=copy.deepcopy(self.e);e["author_review"]["status"]="initial_review"
        with self.assertRaises(ValueError):f.check_ready(e,[11,12])
    def test_mismatches(self):
        self.check()
        for mutate in (
            lambda:self.actual.update(old="changed"),
            lambda:self.actual.update(new1="changed"),
            lambda:self.report.update(new_count=3),
            lambda:self.pilot["lessons"]["old"].update(fingerprint="stale"),
            lambda:self.actual.update(extra="unreviewed"),
            lambda:self.progress["chapter_gates"]["10"].update(status="pending")):
            self.setUp();mutate()
            with self.assertRaises(ValueError):self.check()
    def test_preserve_approval_and_old_records(self):
        old,new=self.check()
        ci={"run_id":1,"job_id":2,"steps":[{"conclusion":"success"}]}
        ver={"candidate_commit":"sha","approved_fingerprints":old,"counts":self.report["reports"],"question_model_cases":5,"browser_pages":3}
        e,p,s,h=f.success_updates(self.e,self.progress,self.pilot,self.report,new,ci,ver,"evidence.json")
        self.assertEqual(e["status"],"independent_review_pending")
        self.assertFalse(f.eligible(e))
        self.assertEqual(e["independent_review"]["defects_to_recheck"],["X"])
        self.assertEqual(p["rows"][0],self.progress["rows"][0])
        self.assertEqual(s["lessons"]["old"],self.pilot["lessons"]["old"])
        self.assertEqual(p["independent_approved"],1)
        self.assertEqual(p["human_tested"],0)
        self.assertTrue(all(r["independent_ai"]=="pending" for r in p["rows"][1:]))
        self.assertTrue(all(p["chapter_gates"][str(i)]["status"]=="pending" for i in (11,12)))
        self.assertIn("審査チャット2",h)
        self.assertEqual(self.e["status"],"correction_ci_pending")
    def test_failed_job_never_success(self):
        j={"name":"verify","head_sha":"sha","status":"completed","conclusion":"failure","steps":[{"name":"test","status":"completed","conclusion":"failure"}]}
        self.assertEqual(f.verify_job([j],"sha","failure"),j)
        for result,sha in (("success","sha"),("failure","wrong")):
            with self.assertRaises(ValueError):f.verify_job([j],sha,result)
        j["conclusion"]="success"
        with self.assertRaises(ValueError):f.verify_job([j],"sha","success")
    def test_success_job_missing_steps(self):
        j={"name":"verify","head_sha":"sha","status":"completed","conclusion":"success","steps":[{"name":"test","status":"completed","conclusion":"success"}]}
        with self.assertRaises(ValueError):f.verify_job([j],"sha","success")

    def test_raw_log_api_uses_opt_in_only_for_logs(self):
        path="repos/owner/repo/actions/jobs/123/logs"
        raw=b"\x1b[36;1mCHAPTER1112 {}\x1b[0m\n"
        with patch.object(f.subprocess,"check_output",return_value=raw) as call:
            self.assertEqual(f.api(path,as_json=False),raw)
            call.assert_called_once_with(["gh","api","--allow-escape-sequences",path],cwd=f.ROOT)
        with patch.object(f.subprocess,"check_output",return_value=b'{"ok":true}') as call:
            self.assertEqual(f.api("repos/owner/repo/actions/runs/1"),{"ok":True})
            call.assert_called_once_with(["gh","api","repos/owner/repo/actions/runs/1"],cwd=f.ROOT)
        with patch.object(f.subprocess,"check_output") as call:
            with self.assertRaises(ValueError):f.api("repos/owner/repo",as_json=False)
            call.assert_not_called()

    def test_log_normalization_preserves_evidence_and_removes_controls(self):
        import json,re,hashlib
        raw=(b"2026-12-16T03:57:28Z \x1b[36;1mCHAPTER1112 "
             b'{"approved_count":72,"new_count":14}\x1b[0m\r\n'
             b"\x1b]8;;https://example.invalid\x1b\\Checking 393px R3-12.7\x1b]8;;\x1b\\\n"
             b"\x1b[32mR3: 86 new lessons, 356 verified examples, 96 retained reference lessons, 17 unchanged math lessons; CPython 3.14.10.\x1b[0m\n")
        before=hashlib.sha256(raw).hexdigest()
        text=f.normalize_log(raw)
        self.assertEqual(json.loads(re.search(r"CHAPTER1112 (\{[^\r\n]+\})",text)[1]),{"approved_count":72,"new_count":14})
        self.assertEqual(re.findall(r"Checking (\d+)px (R3-\d+\.\d+)",text),[("393","R3-12.7")])
        self.assertIn("CPython 3.14.10.",text)
        self.assertNotIn("\x1b",text)
        self.assertEqual(hashlib.sha256(raw).hexdigest(),before)
        self.assertNotEqual(hashlib.sha256(text.encode()).hexdigest(),before)

    def test_log_normalization_rejects_unknown_escape_and_invalid_utf8(self):
        with self.assertRaises(ValueError):f.normalize_log(b"bad\x1b")
        with self.assertRaises(UnicodeDecodeError):f.normalize_log(b"\xff")

    def test_real_verify_log_and_external_examples(self):
        fixture=f.load(f.ROOT/"tests/fixtures/r7-49714941857-verify.json")
        text=f.normalize_log(("\n".join(fixture["lines"])+"\n").encode())
        inv=fixture["example_inventory"]
        self.assertEqual((inv["total"],inv["embedded"],len(inv["external_only"])),(357,356,1))
        result=f.check_log_evidence(text,"chapter1112",fixture["report"],fixture["lesson_ids"],inv)
        self.assertEqual(result["browser_checks"],344)
        self.assertEqual([b["embedded_examples"] for b in result["builds"]],[356,356])
        for bad in (text.replace("356 verified examples","357 verified examples",1),
                    text.replace("CPython 3.12.16","CPython 3.14.10",1),
                    text.replace("Checking 360px R3-1.1","Checking 360px R3-99.1",1),
                    text.replace('"approved_count": 72','"approved_count": 71',1)):
            self.assertNotEqual(bad,text)
            with self.assertRaises(ValueError):f.check_log_evidence(bad,"chapter1112",fixture["report"],fixture["lesson_ids"],inv)
        bad=copy.deepcopy(inv);bad["embedded"]=357
        with self.assertRaises(ValueError):f.check_log_evidence(text,"chapter1112",fixture["report"],fixture["lesson_ids"],bad)
        lessons=[{"id":"R3-4.6","examples":[{"title":"input","external_only":True},{"title":"print"}]},
                 {"id":"R3-4.7","examples":[{"title":"other","external_only":False}]}]
        self.assertEqual(f.example_inventory(lessons),{"total":3,"embedded":2,"external_only":[{"lesson":"R3-4.6","title":"input"}]})

if __name__=="__main__":unittest.main()

