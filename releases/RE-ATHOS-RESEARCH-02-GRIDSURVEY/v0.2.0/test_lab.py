import unittest, tempfile, subprocess, json, sys
from pathlib import Path
P=Path(__file__).parent
class Lab(unittest.TestCase):
 def test_class_journey(self):
    with tempfile.TemporaryDirectory() as t:
        p=Path(t);db=p/'lesson.sqlite'
        def run(*a,ok=True):
            z=subprocess.run([sys.executable,'-B',str(P/'lab.py'),str(db),*map(str,a)],capture_output=True)
            self.assertEqual(z.returncode,0 if ok else 2,z.stderr)
            return json.loads(z.stdout) if ok else None
        run('init');run('exercise','grid',P/'lesson.json')
        run('handout','grid',p/'lesson.html');text=(p/'lesson.html').read_text();self.assertIn('<svg',text);self.assertNotIn('exact reference',text)
        a=run('submit','grid','learnerA',P/'attempt-one.json');self.assertEqual(a['report']['review_count'],1)
        b=run('submit','grid','learnerA',P/'attempt-two.json');self.assertEqual((b['attempt'],b['report']['review_count']),(2,0))
        run('submit','grid','learnerB',P/'attempt-one.json')
        run('feedback','grid','learnerA',p/'feedback.html',1);self.assertIn('3/4',(p/'feedback.html').read_text())
        run('feedback','grid','learnerA',p/'feedback.html',2,ok=False)
        run('cohort','grid',p/'cohort.csv');self.assertIn('learnerA,2,2,0',(p/'cohort.csv').read_text())
        run('submit','grid','bad=alias',P/'attempt-one.json',ok=False)
        (p/'bad.json').write_text('{"square-cutout":"4"}')
        run('submit','grid','learnerB',p/'bad.json',ok=False)
        run('exercise','grid',P/'lesson.json',ok=False)
        self.assertEqual(run('cohort','grid',p/'cohort2.csv')['rows'],3)
if __name__=='__main__':unittest.main()
