import copy,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import r7_pipeline as p
class Mutation(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.project=p.r6.Project();cls.decisions=p.load(p.R/'reviews/term-decisions.json')
 def packet(self,l):
  d=copy.deepcopy(l);d['links']=p.r6.candidates(d['lesson']['body'],self.project.terms);d['links']['structural_errors'].extend(p.r6.card_errors(d['lesson'],d['links'],self.project.terms));return d
 def test_removed_marker(self):
  x=self.project.packet('run');x['lesson']['body']=x['lesson']['body'].replace('<span data-reviewed-term="cpu">CPU</span>','CPU',1);x=self.packet(x);self.assertTrue(p.check_cards(x,self.decisions['run']))
 def test_wrong_marker_location(self):
  x=self.project.packet('run');d=copy.deepcopy(self.decisions['run']);d['cpu']['occurrence']='fake';self.assertTrue(p.check_cards(x,d))
 def test_missing_card(self):
  x=self.project.packet('run');del x['lesson']['term_context']['cpu'];x=self.packet(x);self.assertTrue(p.check_cards(x,self.decisions['run']))
 def test_deleted_example(self):
  b=p.load(p.R/'baselines/chapter1-r63.json');n=copy.deepcopy(b);n[0]['examples'].pop();self.assertRaises(AssertionError,p.verify_legacy_examples,b,n)
 def test_wrong_output(self):
  b=p.load(p.R/'baselines/chapter1-r63.json');n=copy.deepcopy(b);n[0]['examples'][0]['stdout']='13\n';self.assertRaises(AssertionError,p.verify_legacy_examples,b,n)
 def test_stale_review(self):
  rec={'chapter':1,'role':'independent_ai','session_ref':'synthetic test','lessons':{id:{'fingerprint':'stale','verdict':'pass'} for id in p.chapter_ids(self.project,'1')}};self.assertRaises(AssertionError,p.validate_review,self.project,rec)
if __name__=='__main__':unittest.main()
