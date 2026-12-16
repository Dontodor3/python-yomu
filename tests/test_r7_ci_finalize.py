"""Fail-closed tests for the mechanical finalizer, independent of GitHub API."""
import copy
import sys
import unittest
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

if __name__=="__main__":unittest.main()
