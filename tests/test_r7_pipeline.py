import copy,sys,unittest,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import r7_pipeline as p
class Mutation(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.project=p.r6.Project();cls.decisions=p.load(p.R/'reviews/term-decisions.json')
 def packet(self,l):
  d=copy.deepcopy(l);d['links']=p.r6.candidates(d['lesson']['body'],self.project.terms);d['links']['structural_errors'].extend(p.r6.card_errors(d['lesson'],d['links'],self.project.terms));return d
 def test_integrated_approval_preserved(self):
  path=p.R/'reviews'/'assessment-f25-f27-final-independent.json'
  if not path.exists():self.skipTest('no integrated review yet')
  review=p.check_integrated_approval(self.project)
  self.assertEqual(len(review['fingerprints']),42)
  status=p.status(self.project,write=False)
  self.assertTrue(all(status['chapter_gates'][str(ch)]['status']=='approved' for ch in range(1,7)))
  self.assertTrue(all(next(x for x in status['rows'] if x['id']==id)['independent_ai']=='passed' for id in review['fingerprints']))
  stale=copy.deepcopy(review);stale['fingerprints']['run']='stale'
  self.assertRaises(AssertionError,p.check_integrated_approval,self.project,stale)
 def test_chapter78_correction_delta(self):
  path=p.R/'reviews'/'chapter78-corrections.json'
  if not path.exists():self.skipTest('no chapter 7/8 correction ledger')
  ledger=p.check_chapter78_corrections(self.project)
  self.assertEqual(len(ledger['defect_groups']),11)
  status=p.status(self.project,write=False)
  if p.load(p.R/'reviews'/'chapter78-evidence.json')['status']=='correction_ci_pending':
   self.assertTrue(all(status['chapter_gates'][str(ch)]['status']=='pending' for ch in (7,8)))
 def test_prior_eight_chapters_preserved(self):
  if not (p.r6.SRC/'redesign-r3'/'chapter10.json').exists():self.skipTest('chapter 10 not written')
  p.check_integrated_approval(self.project)
  ev=p.check_pair_approval(self.project,('7','8'),'chapter78-evidence.json')
  self.assertEqual(len(ev['fingerprints']),15)
  status=p.status(self.project,write=False)
  self.assertTrue(all(status['chapter_gates'][str(ch)]['status']=='approved' for ch in range(1,9)),status['chapter_gates'])
  self.assertTrue(all(next(x for x in status['rows'] if x['id']==id)['independent_ai']=='passed' for id in ev['fingerprints']))
 def test_removed_marker(self):
  x=copy.deepcopy(self.project.packet('run'));x['lesson']['body']=x['lesson']['body'].replace('<span data-reviewed-term="cpu">CPU</span>','CPU',1);x=self.packet(x);self.assertTrue(p.check_cards(x,self.decisions['run']))
 def test_wrong_marker_location(self):
  x=copy.deepcopy(self.project.packet('run'));d=copy.deepcopy(self.decisions['run']);d['cpu']['occurrence']='fake';self.assertTrue(p.check_cards(x,d))
 def test_missing_card(self):
  x=copy.deepcopy(self.project.packet('run'));del x['lesson']['term_context']['cpu'];x=self.packet(x);self.assertTrue(p.check_cards(x,self.decisions['run']))
 def test_deleted_example(self):
  b=p.load(p.R/'baselines/chapter1-r63.json');n=copy.deepcopy(b);n[0]['examples'].pop();self.assertRaises(AssertionError,p.verify_legacy_examples,b,n)
 def test_wrong_output(self):
  b=p.load(p.R/'baselines/chapter1-r63.json');n=copy.deepcopy(b);n[0]['examples'][0]['stdout']='13\n';self.assertRaises(AssertionError,p.verify_legacy_examples,b,n)
 def test_append_question_without_deletion(self):
  b=p.load(p.R/'baselines/chapter1-r63.json');n=copy.deepcopy(b);n[0]['extra_questions'].append(copy.deepcopy(n[0]['extra_questions'][0]));p.verify_legacy_examples(b,n)
 def test_changed_old_answer_rejected(self):
  b=p.load(p.R/'baselines/chapter1-r63.json');n=copy.deepcopy(b);n[0]['extra_questions'][0]['correct']=99;self.assertRaises(AssertionError,p.verify_legacy_examples,b,n)
 def test_exact_recorded_question_correction(self):
  b=p.load(p.R/'baselines/chapter1-r63.json');n=copy.deepcopy(b);repairs=p.load(p.R/'reviews/chapter1-question-repairs.json')['repairs']
  for fix in repairs:
   l=next(x for x in n if x['stable_id']==fix['stable_id']);l['extra_questions'][fix['extra_index']]=copy.deepcopy(fix['after'])
  p.verify_legacy_examples(b,n,repairs)
  self.assertRaises(AssertionError,p.verify_legacy_examples,b,n)
  n[4]['extra_questions'][0]['correct']=0
  self.assertRaises(AssertionError,p.verify_legacy_examples,b,n,repairs)
 def test_permutation_preserves_semantic_pairs(self):
  b=p.load(p.R/'baselines/chapter1-r63.json');n=copy.deepcopy(b)
  q=n[0];order=list(reversed(range(len(q['options']))))
  q['options']=[q['options'][i] for i in order];q['feedback']=[q['feedback'][i] for i in order];q['correct']=order.index(q['correct'])
  p.verify_legacy_examples(b,n,allow_reorder=True)
  q['feedback'][0]='wrong pairing'
  self.assertRaises(AssertionError,p.verify_legacy_examples,b,n,(),True)
 def test_chapter1_assessment(self):
  lessons=[self.project.current[i][1] for i in p.chapter_ids(self.project,'1')]
  p.check_assessment(lessons)
  for q in lessons[-1]['extra_questions']:
   for case in q.get('assessment_cases',[]):
    r=subprocess.run([sys.executable,'-c',f"exec(compile({case['code']!r}, '<assessment>', {case['mode']!r}))"],capture_output=True,text=True,timeout=10,check=True)
    self.assertEqual(r.stdout,case['stdout'],q['assessment'])
 def test_chapter2_assessment(self):
  lessons=[self.project.current[i][1] for i in p.chapter_ids(self.project,'2')]
  p.check_assessment(lessons)
  for q in lessons[-1]['extra_questions']:
   for case in q.get('assessment_cases',[]):
    r=subprocess.run([sys.executable,'-c',case['code']],capture_output=True,text=True,timeout=10)
    self.assertEqual(r.stdout,case['stdout'],q['assessment'])
    if case.get('error'):
     self.assertNotEqual(r.returncode,0)
     self.assertIn(case['error'],r.stderr)
    else:self.assertEqual(r.returncode,0,r.stderr)
 def test_chapter2_print_value_and_file_progress(self):
  import contextlib, io
  for source,expected in [('print(3 + 5)','8\n'),('print(print(8))','8\nNone\n'),('print(print(14 + 5))','19\nNone\n')]:
   out=io.StringIO()
   with contextlib.redirect_stdout(out): value=eval(source)
   self.assertIsNone(value,source)
   self.assertEqual(out.getvalue(),expected,source)
  # Interactive one-line submission is distinct from compiling a whole file.
  out=io.StringIO()
  with contextlib.redirect_stdout(out):
   exec(compile('print("受付")','<interactive>','single'))
   with self.assertRaises(SyntaxError): compile('print(40 *)','<interactive>','single')
  self.assertEqual(out.getvalue(),'受付\n')
 def test_choice_cue_mutation(self):
  bad=[{'options':['short','much longer correct answer','other'],'correct':1} for _ in range(8)]
  self.assertRaises(AssertionError,p.check_choice_cues,bad)
  bad=[{'options':['longer wrong answer','yes','another long answer'],'correct':1} for _ in range(8)]
  self.assertRaises(AssertionError,p.check_choice_cues,bad)
 def test_assessment_revision_scope(self):
  b=p.load(p.R/'baselines/chapter1-round2.json');n=p.historical_lessons(1)
  ledger=p.load(p.R/'reviews/chapter1-assessment-revision.json')['changes']
  p.verify_assessment_revision(b,n,ledger)
  n[0]['body']+='unexpected change'
  self.assertRaises(AssertionError,p.verify_assessment_revision,b,n,ledger)
 def test_assessment_refresh_scope(self):
  ledger=p.load(p.R/'reviews/assessment-f25-f27-ledger.json')['rows']
  for ch in range(1,7):
   before=p.historical_lessons(ch)
   after=[copy.deepcopy(self.project.current[i][1]) for i in p.chapter_ids(self.project,str(ch))]
   p.validate_assessment_delta(before,after,ledger)
   after[0]['body']+='unexpected change'
   self.assertRaises(AssertionError,p.validate_assessment_delta,before,after,ledger)
   after=[copy.deepcopy(self.project.current[i][1]) for i in p.chapter_ids(self.project,str(ch))]
   after[0]['correct']=(after[0]['correct']+1)%len(after[0]['options'])
   self.assertRaises(AssertionError,p.validate_assessment_delta,before,after,ledger)
 def test_corrections_unique_inventory_and_required_coverage(self):
  import contextlib, io
  l=self.project.current['state-check'][1];q=l['extra_questions'][9]
  self.assertEqual(q['assessment'],'before-after')
  self.assertEqual(q['revision'],'r7-c3-before-after-v2')
  self.assertIn('oldに保存',q['question'])
  self.assertIn('位置と順序',q['question'])
  for case in q['assessment_cases']:
   ns={};out=io.StringIO()
   with contextlib.redirect_stdout(out):exec(case['code'],ns)
   self.assertEqual(out.getvalue(),case['stdout'])
   valid=ns.get('old')==35 and ns.get('stock')==31 and out.getvalue()=='35\n31\n' and case['code'].endswith('print(old)\nprint(stock)')
   self.assertEqual(valid,case is q['assessment_cases'][0])
  for ident,needle in [('compare','=='),('boolean-logic','not blocked')]:
   l=self.project.current[ident][1];qs=[l]+l['extra_questions']
   self.assertTrue(any(q.get('required') and needle in q['question'] for q in qs))
 def test_chapter2_batch_a_figure_geometry(self):
  from xml.etree import ElementTree as ET
  import re
  body=self.project.current['value'][1]['body']
  svg=ET.fromstring(re.search(r'<svg .*?</svg>',body,re.S).group())
  upper=next(x for x in svg.findall('rect') if x.get('x')=='12' and x.get('y')=='24')
  self.assertEqual(upper.get('width'),'120')
  self.assertTrue(any('L208 120' in x.get('d','') for x in svg.findall('path')))
 def test_chapter2_batch_a_practice(self):
  lessons=[self.project.current[i][1] for i in p.chapter_ids(self.project,'2')[:6]]
  for l in lessons:
   for q in l['extra_questions']:
    for case in q.get('practice_cases',[]):
     r=subprocess.run([sys.executable,'-c',case['code']],capture_output=True,text=True,timeout=10)
     self.assertEqual(r.stdout,case['stdout'],case['code'])
     if case.get('error'):
      self.assertNotEqual(r.returncode,0)
      self.assertIn(case['error'],r.stderr)
     else:self.assertEqual(r.returncode,0,r.stderr)
 def test_script_and_interactive_display(self):
  for source,script,interactive in [('2 + 3','','5\n'),('print(2 + 3)','5\n','5\n'),('print(3 + 4)','7\n','7\n')]:
   for mode,expected in [('exec',script),('single',interactive)]:
    # CPython single-input compilation uses default displayhook; it is not a full REPL UI test.
    r=subprocess.run([sys.executable,'-c',f'exec(compile({source!r}, "<test>", {mode!r}))'],capture_output=True,text=True,timeout=10,check=True)
    self.assertEqual(r.stdout,expected)
 def test_temperature_direction(self):
  for source,expected in [('print(13 - 9)','4\n'),('print(9 - 13)','-4\n'),('print(13 - 13)','0\n'),('print(15 - 13)','2\n')]:
   r=subprocess.run([sys.executable,'-c',source],capture_output=True,text=True,timeout=10,check=True);self.assertEqual(r.stdout,expected)
 def test_stale_review(self):
  rec={'chapter':1,'role':'independent_ai','session_ref':'synthetic test','lessons':{id:{'fingerprint':'stale','verdict':'pass'} for id in p.chapter_ids(self.project,'1')}};self.assertRaises(AssertionError,p.validate_review,self.project,rec)
if __name__=='__main__':unittest.main()
