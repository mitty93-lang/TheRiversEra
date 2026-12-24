import tempfile,unittest
from pathlib import Path
from reviewdesk import execute,example
class Tests(unittest.TestCase):
    def test_diff_and_unapproved_preservation(self):
        for before,after in [('a','a\n'),('α','β'),('a\x1b','b'),('','x'),('a\n\nb','a\nb')]:
            r=example(dict(before=before,after=after,approve=False))
            self.assertEqual(r['final'],dict(revision=0,text=before))
            self.assertEqual((r['preview']['before'],r['preview']['after']),(before,after))
            self.assertTrue(r['preview']['diff'])
            self.assertTrue(all('\x1b' not in s for s in r['preview']['diff']))
    def test_forged_cross_target_and_stale_never_commit(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x.sqlite'
            execute(p,dict(op='init',text='base'))
            for i in ('a','b'):execute(p,dict(op='stage',id=i,revision=0,text='next'))
            t=execute(p,dict(op='preview',id='a'))['confirmation']
            for k in (dict(id='b',confirmation=t),dict(id='a',confirmation='0'*64)):
                with self.assertRaises(ValueError):execute(p,dict(op='approve',revision=0,**k))
            self.assertEqual(execute(p,dict(op='read')),dict(revision=0,text='base'))
            self.assertEqual(execute(p,dict(op='approve',id='a',revision=0,confirmation=t)),dict(revision=1,text='next'))
            with self.assertRaises(ValueError):execute(p,dict(op='approve',id='a',revision=0,confirmation=t))
            execute(p,dict(op='undo',id='a',revision=1))
            with self.assertRaises(ValueError):execute(p,dict(op='preview',id='b'))
