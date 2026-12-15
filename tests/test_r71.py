import sys, unittest, tempfile, json, copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import r71 as x
class TestR71(unittest.TestCase):
    def fixture(self):
        l={'stable_id':'a','body':'<p>actual anchor</p>'}
        p={'fingerprints':{'a':'f'},'lessons':[{'id':'a','lesson':l}]}
        scope={'required_ids':['a'],'prior_defects':[]}
        row={'id':'a','fingerprint':'f','verdict':'pass','checks':{k:{'status':'pass','anchor':'actual anchor','evidence':'reason'} for k in x.CATEGORIES},'defects':[]}
        return p,scope,{'rows':[row],'resolutions':[],'limitations':[]}
    def test_review_guards(self):
        p,s,a=self.fixture();self.assertTrue(x.review_shape(p,s,a))
        for edit in ('stale','anchor','duplicate','missing','defect'):
            b=copy.deepcopy(a)
            if edit=='stale':b['rows'][0]['fingerprint']='old'
            if edit=='anchor':b['rows'][0]['checks']['accuracy']['anchor']='invented'
            if edit=='duplicate':b['rows']*=2
            if edit=='missing':del b['rows'][0]['checks']['assessment']
            if edit=='defect':b['rows'][0]['checks']['accuracy']['status']='fail'
            with self.assertRaises(ValueError):x.review_shape(p,s,b)
    def test_prior_resolution(self):
        p,s,a=self.fixture();s['prior_defects']=[{'id':'D1'}]
        with self.assertRaises(ValueError):x.review_shape(p,s,a)
        a['resolutions']=[{'id':'D1','status':'unresolved','evidence':'not fixed'}]
        self.assertFalse(x.review_shape(p,s,a))
    def test_scope_reuse(self):
        p,_,a=self.fixture();l=p['lessons'][0]['lesson']
        prior={'lessons':{'a':{'fingerprint':'f','verdict':'pass'}}}
        self.assertEqual(x.scopes(p,prior,[l]),([],['a']))
        self.assertEqual(x.scopes(p,prior,[{**l,'body':'different'}]),(['a'],[]))
        prior['lessons']['a']['fingerprint']='old'
        self.assertEqual(x.scopes(p,prior,[l]),(['a'],[]))
    def test_events(self):
        s='\n'.join(map(json.dumps,[{'type':'thread.started','thread_id':'session-1'},{'type':'turn.completed','usage':{'input_tokens':5}}]))
        self.assertEqual(x.events_meta(s)['session_ref'],'codex-exec:session-1')
        with self.assertRaises(ValueError):x.events_meta('not an event')
        with self.assertRaises(ValueError):x.events_meta(s+'\n{"type":"thread.started","thread_id":"session-2"}')
    def test_manifest_mutation(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/'packet.json').write_text('{}');x.save(p/'manifest.json',x.manifest(p));x.verify_manifest(p)
            (p/'packet.json').write_text('changed')
            with self.assertRaises(ValueError):x.verify_manifest(p)
    def test_score_no_unadjudicated(self):
        case={'expected':[{'id':'C','severity':'major'}]}
        a={'rows':[{'id':'a','defects':[{}]}]}
        with self.assertRaises(ValueError):x.score(case,a,[])
        self.assertEqual(x.score(case,a,[{'lesson':'a','index':0,'label':'match','gold_id':'C','reason':'actual evidence'}])['detected'],['C'])
        self.assertEqual(x.score(case,a,[{'lesson':'a','index':0,'label':'partial','gold_id':'C','reason':'incomplete'}])['missed_major_medium'],['C'])
    def test_incomplete_review_checkpoint(self):
        p,s,a=self.fixture()
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);folder=root/'packet';folder.mkdir()
            x.save(folder/'packet.json',p);x.save(folder/'scope.json',s);x.save(folder/'manifest.json',x.manifest(folder))
            out=root/'result';out.mkdir();x.save(out/'review.json',a)
            self.assertFalse(x.existing_review(folder,out))
            self.assertFalse(out.exists())
            self.assertEqual(len(list(root.glob('result-incomplete-*'))),1)
            x.save(root/'answer.json',a)
            x.capture_cloud(folder,out,root/'answer.json','actual-thread','activity')
            self.assertTrue(x.existing_review(folder,out))
    def test_config_and_schemas(self):
        import tomllib
        with (x.ROOT/'.codex/config.toml').open('rb') as f:conf=tomllib.load(f)
        self.assertEqual(conf['agents']['max_depth'],1)
        self.assertEqual(conf['agents']['max_threads'],2)
        for name in ('r71-reviewer','r71-author','r71-spec'):
            with (x.ROOT/'.codex/agents'/f'{name}.toml').open('rb') as f:agent=tomllib.load(f)
            self.assertEqual(agent['name'],name);self.assertTrue(agent['developer_instructions'])
        s=x.load(x.OPS/'adjudication.schema.json')
        self.assertEqual(set(s['properties']['cases']['properties']),{'case-a','case-b','case-c'})
    def test_operations_allowlist(self):
        self.assertTrue(x.operations_only(['AGENTS.md','scripts/r71.py','.codex/agents/r71-reviewer.toml']))
        for path in ('src/redesign-r3/chapter2.json','docs/education/r7/WORKFLOW.md','scripts/build_redesign_r3.py','.github/workflows/r7-pilot.yml'):
            self.assertFalse(x.operations_only([path]))
    def test_cloud_capture_binding(self):
        p,s,a=self.fixture()
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);folder=root/'packet';folder.mkdir()
            x.save(folder/'packet.json',p);x.save(folder/'scope.json',s);x.save(folder/'manifest.json',x.manifest(folder))
            x.save(root/'answer.json',a)
            with self.assertRaises(ValueError):x.capture_cloud(folder,root/'bad',root/'answer.json','codex-exec:fake','activity')
            x.capture_cloud(folder,root/'out',root/'answer.json','actual-thread','activity-ref')
            _,m=x.load_bound_review(folder,root/'out')
            self.assertEqual(m['session_ref'],'cloud:actual-thread')
            x.save(root/'out'/'review.json',{})
            with self.assertRaises(ValueError):x.load_bound_review(folder,root/'out')
    def test_production_packet(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'packet';s=x.prepare(p);x.verify_manifest(p)
            self.assertEqual(set(s['required_ids']),{'expr','operator','precedence','value-check'})
            self.assertEqual(set(s['reused_ids']),{'value','type','arith'})
            self.assertEqual({v['id'] for v in s['prior_defects']},{'C2-01','C2-02','C2-03','C2-04'})
            self.assertEqual(s['fingerprints'],x.load(x.OPS/'pilot.json')['fingerprints'])
            self.assertFalse((p/'.git').exists());self.assertFalse((p/'docs/education/r7/reviews').exists())
    def test_historical_packets(self):
        for case in x.load(x.OPS/'benchmarks.json')['cases']:
            with tempfile.TemporaryDirectory() as d:
                p=Path(d)/'packet';x.benchmark_packet(case,p);x.verify_manifest(p)
                self.assertFalse((p/'.git').exists());self.assertFalse((p/'docs/education/r7/reviews').exists())
                s=x.load(p/'scope.json');self.assertEqual(s['prior_defects'],[])
                self.assertEqual(s['required_ids'],list(s['fingerprints']))
                self.assertNotIn('expected',s)
if __name__=='__main__':unittest.main()
