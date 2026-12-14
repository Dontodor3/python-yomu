import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import r6_pipeline as p
class Tests(unittest.TestCase):
 def test_footer_alone_is_not_a_context_card(self):
  terms={'expr':{'name':'式'}}
  links=p.candidates('<p><button data-term="expr">式</button></p>',terms)
  lesson={'terms':['expr']}
  self.assertEqual(list(p.card_errors(lesson,links,terms)),[
   {'inline_order':[],'footer_order':['expr']},
   {'term':'expr','missing_context':['definition','explanation','example']}])
  links=p.candidates('<p><span data-reviewed-term="expr">式</span></p>',terms)
  lesson['term_context']={'expr':{'definition':'値を求める記述','example':'1 + 2','explanation':' '}}
  self.assertEqual(list(p.card_errors(lesson,links,terms)),[{'term':'expr','missing_context':['explanation']}])
  lesson['term_context']['expr']['explanation']='足し算で3を求める。'
  self.assertEqual(list(p.card_errors(lesson,links,terms)),[])

 def test_legacy_button_is_plain_text(self):
  links=p.candidates('<p><button data-term="expr">式</button></p>',{'expr':{'name':'式'}})
  self.assertFalse(links['groups']['expr'][0]['linked'])

 def test_disallowed_markers(self):
  for outer in ('a','button','span data-no-term','div class="exercise"','div class="demo"'):
   with self.subTest(outer=outer):
    body=f'<p><{outer}><span data-reviewed-term="expr">式</span></{outer.split()[0]}></p>'
    self.assertTrue(p.candidates(body,{'expr':{'name':'式'}})['structural_errors'])

 def test_metadata_is_not_evidence(self):
  x={'id':'x','fingerprint':'unused-hash','links':p.candidates('<p>式</p>',{})}
  r={'id':'x','role':'reader','fingerprint':x['fingerprint'],'verdict':'pass',
     'checks':[{'id':i,'status':'done','anchor':x['fingerprint'],'evidence':'fixture'} for i in p.ROLES['reader']],
     'link_decisions':[]}
  with self.assertRaisesRegex(ValueError,'Anchor absent'):p.validate(x,'reader',r)

 def test_portable_packet(self):
  project=p.Project()
  for ident in ('run','math-M1'):
   packet=project.packet(ident)
   self.assertNotIn('\\',packet['path'])
   self.assertTrue((p.ROOT/packet['path']).is_file())

 def test_output_is_not_prose(self):
  body='<p class="note r3-no-output">画面出力なし</p><div class="edu-terminal"><p>出力</p></div><p>出力</p>'
  links=p.candidates(body,{'out':{'name':'出力'}})
  self.assertEqual([b['text'] for b in links['blocks']],['出力'])
  self.assertEqual(len(links['groups']['out']),1)

 def test_abbreviation(self):
  links=p.candidates('<p>AIと人工知能。MAIN</p>',{'ai':{'name':'AI（人工知能）'}})
  self.assertEqual([hit['surface'] for hit in links['groups']['ai']],['AI','人工知能'])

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
