"""Local fixtures only. No agent, network, or changes to real review records."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import r6_autopilot as auto
import r6_focus as focus
import r6_pipeline as p


class Workflow(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=p.ROOT)
        self.addCleanup(temp.cleanup)
        paths = patch.multiple(p, WORK=Path(temp.name), REV=Path(temp.name)/'records')
        paths.start()
        self.addCleanup(paths.stop)
        self.x = dict(id='fixture', fingerprint='v1', path='fixture', plan={},
                      lesson={'body':'<p>実行</p>'}, dictionary={},
                      links=p.candidates('<p>実行</p>', {}))

    def review(self, role, verdict='pass'):
        return dict(id='fixture', fingerprint='v1', role=role, verdict=verdict,
                    checks=[dict(id=i, anchor='実行', evidence='test fixture', status='done')
                            for i in p.ROLES[role]], link_decisions=[])

    def test_early_return_and_resume(self):
        x = self.x
        with patch.object(p, 'Project') as project, patch.object(auto, 'agent') as agent:
            project.return_value.packet.return_value = x
            p.dump(focus.folder(x)/'authored.json', {'fingerprint':'v1'})
            agent.return_value = self.review('reader')
            self.assertEqual(auto.run_page('fixture', 1, 1), (1, False))
            self.assertEqual(focus.next_role(x), 'source')
            agent.return_value = self.review('source', 'fail')
            self.assertEqual(auto.run_page('fixture', 3, 0), (1, False))
            self.assertEqual(agent.call_count, 2)
            self.assertEqual(focus.next_role(x), 'author')
            self.assertFalse(p.approved(x))

    def test_block_and_stale(self):
        for role in focus.ORDER:
            p.dump(p.review_path('fixture',role),self.review(role))
        self.assertEqual(focus.next_role(self.x),'approved')
        self.assertTrue(p.approved(self.x))
        p.dump(p.review_path('fixture','reader'),self.review('reader','blocked'))
        self.assertEqual(focus.next_role(self.x),'blocked')
        self.x['fingerprint']='v2'
        self.assertEqual(focus.next_role(self.x),'author')
        self.assertFalse(p.approved(self.x))

    def test_real_views_lossless(self):
        x = p.Project().packet('run')
        views = focus.views(x)
        self.assertEqual(views['lesson']['lesson'],x['lesson'])
        self.assertEqual(views['dictionary'],x['dictionary'])
        links = views['links']
        self.assertEqual(links['blocks'],[b['text'] for b in x['links']['blocks']])
        restored = {k:[dict(zip(links['columns'],row)) for row in rows]
                    for k,rows in links['groups'].items()}
        self.assertEqual(restored,x['links']['groups'])


if __name__ == '__main__':
    unittest.main()
