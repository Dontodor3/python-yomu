"""No live agents. Exercise chapter scheduling and the real per-lesson validators."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import r6_chapter as chapter
import r6_focus as focus
import r6_pipeline as p


def verdict(x, role, fail=False):
    return dict(id=x['id'], fingerprint=x['fingerprint'], role=role,
                verdict='fail' if fail else 'pass', link_decisions=[],
                checks=[dict(id=i,status='done',anchor='fixture',evidence='fixture')
                        for i in p.ROLES[role]])


class ChapterTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        paths=patch.multiple(p,WORK=Path(tmp.name),REV=Path(tmp.name)/'records')
        paths.start()
        self.addCleanup(paths.stop)
        self.pages={k:dict(id=k, fingerprint=k+'1',lesson={'body':'fixture'},
                           links=p.candidates('<p>fixture</p>',{})) for k in ('a','b')}
        for x in self.pages.values():
            p.dump(focus.folder(x)/'authored.json',{})

    def test_three_sessions_for_two_pages(self):
        for role in focus.ORDER:
            self.assertEqual(chapter.select(self.pages),(role,['a','b']))
            chapter.record(self.pages,role,['a','b'],
                           [verdict(x,role) for x in self.pages.values()])
        self.assertTrue(all(p.approved(x) for x in self.pages.values()))
        self.pages['b']['fingerprint']='b2'
        self.assertEqual(chapter.select(self.pages),('author',['b']))
        self.assertFalse(p.approved(self.pages['b']))

    def test_repair_does_not_repeat_good_reader(self):
        a,b=self.pages.values()
        chapter.record(self.pages,'reader',['a','b'],
                       [verdict(a,'reader'),verdict(b,'reader',True)])
        self.assertEqual(chapter.select(self.pages),('author',['b']))
        b['fingerprint']='b2'
        p.dump(focus.folder(b)/'authored.json',{})
        self.assertEqual(chapter.select(self.pages),('reader',['b']))
        chapter.record(self.pages,'reader',['b'],[verdict(b,'reader')])
        self.assertEqual(chapter.select(self.pages),('source',['a','b']))

    def test_incomplete_batch_never_writes(self):
        a,b=[verdict(x,'reader') for x in self.pages.values()]
        for invalid in ([a],[a,a],[a,dict(b,fingerprint='stale')],[a,dict(b,checks=[])]):
            with self.assertRaises(ValueError):
                chapter.record(self.pages,'reader',['a','b'],invalid)
            self.assertFalse(p.review_path('a','reader').exists())

    def test_dependencies_not_global(self):
        plan=dict(chapters=[dict(lessons=['a','b','c','d'])],
                  lessons=[dict(id=k,requires=['a'] if k=='b' else []) for k in 'abcd'],
                  concepts=[dict(id=k,firstLesson=k) for k in 'ac'],
                  conceptDependencies=[dict(conceptId='c',requiresConceptId='a')])
        first=p.impact_hashes(plan,{'a':(None,'before')})
        second=p.impact_hashes(plan,{'a':(None,'after')})
        self.assertEqual({k for k in first if first[k]!=second[k]}, {'b','c'})

    def test_full_inventory(self):
        project=p.Project()
        groups=chapter.chapters(project)
        ids=[k for _,keys in groups for k in keys]
        self.assertCountEqual(ids,project.ids)
        self.assertEqual(len(groups),len(project.plan['chapters'])+1)
        self.assertEqual(groups[0][1],project.plan['chapters'][0]['lessons'])


if __name__=='__main__':
    unittest.main()
