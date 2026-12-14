import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import r6_pipeline as p
class Tests(unittest.TestCase):
 def test_missing_first(self):
  d=p.candidates('<h3>式</h3><p>式。<span data-reviewed-term="expr">式</span></p><pre><code>式</code></pre>',{'expr':{'name':'式'}})
  self.assertEqual(len(d['groups']['expr']),2)
  self.assertFalse(d['groups']['expr'][0]['linked'])
  self.assertTrue(d['groups']['expr'][1]['linked'])
 def test_homonyms(self):
  d=p.candidates('<p>学校のテストとコードのテスト。</p>',{'test':{'name':'テスト'}})
  self.assertEqual(len(d['groups']['test']),2)
  self.assertFalse(any(x['linked'] for x in d['groups']['test']))
 def test_forbidden_heading(self):
  self.assertTrue(p.candidates('<h3><span data-reviewed-term="expr">式</span></h3>',{'expr':{'name':'式'}})['structural_errors'])
 def test_stale_and_wrong_first(self):
  links=p.candidates('<p>式。<span data-reviewed-term="expr">式</span></p>',{'expr':{'name':'式'}})
  x={'id':'x','fingerprint':'f','links':links}
  r={'id':'x','role':'implementation','fingerprint':'f','verdict':'pass','checks':[{'id':i,'status':'done','anchor':'式','evidence':'fixture','repair':''} for i in p.ROLES['implementation']],'link_decisions':[{'term':'expr','status':'linked','occurrence':links['groups']['expr'][0]['id'],'reason':'first use'}]}
  with self.assertRaises(ValueError):p.validate(x,'implementation',r)
  r['fingerprint']='stale'
  with self.assertRaises(ValueError):p.validate(x,'implementation',r)
if __name__=='__main__':unittest.main()
