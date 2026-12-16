import concurrent.futures,subprocess,sys,tempfile,unittest,json
from pathlib import Path
from switchjournal import run
class Journal(unittest.TestCase):
    def test_concurrent_approval(self):
        for _ in range(20):
            with tempfile.TemporaryDirectory() as t:
                p=Path(t)/'doc.sqlite'
                run(p,dict(op='init',text='base'))
                for x in 'AB':run(p,dict(op='stage',id=x,revision=0,text=x))
                def commit(x):
                    try:return run(p,dict(op='confirm',id=x,revision=0))
                    except ValueError:return None
                with concurrent.futures.ThreadPoolExecutor(2) as pool:r=list(pool.map(commit,'AB'))
                wins=[x for x in r if x];self.assertEqual(len(wins),1);w=wins[0]
                self.assertEqual(run(p,dict(op='read')),w)
                with self.assertRaises(ValueError):run(p,dict(op='confirm',id='AB'.replace(w['text'],''),revision=1))
                self.assertEqual(run(p,dict(op='undo',id=w['text'],revision=1)),dict(revision=2,text='base'))
    def test_independent_cli_processes(self):
        exe=Path(__file__).with_name('switchjournal.py')
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'doc.sqlite';f=Path(t)/'cmd.json'
            def step(c):
                f.write_text(json.dumps(c));return subprocess.run([sys.executable,'-I','-B',exe,p,f],capture_output=True)
            for c,want in [(dict(op='init',text='α'),'α'),(dict(op='stage',id='i',revision=0,text='β'),'α'),(dict(op='confirm',id='i',revision=0),'β'),(dict(op='read'),'β'),(dict(op='undo',id='i',revision=1),'α')]:
                r=step(c);self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(r.stdout)['text'],want)
            r=step(dict(op='undo',id='i',revision=1));self.assertEqual((r.returncode,r.stdout),(2,b''))
