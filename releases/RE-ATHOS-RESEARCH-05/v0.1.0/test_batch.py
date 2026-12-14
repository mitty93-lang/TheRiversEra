from pathlib import Path
from zipfile import ZipFile
import hashlib,json,subprocess,sys,tempfile,unittest
rows=json.loads(Path('FINDINGS.json').read_text())
class Tranche(unittest.TestCase):
 def test_package_inventory(self):
    self.assertGreater(len(rows),0)
    self.assertEqual(len(set(x['id'] for x in rows)),len(rows))
 def test_actual_workflows(self):
    for row in rows:
     with self.subTest(item=row['name']), tempfile.TemporaryDirectory() as d:
      item=Path(row['archive']);self.assertEqual(hashlib.sha256(item.read_bytes()).hexdigest(),row['sha256'])
      with ZipFile(item) as z:
       for f in z.namelist():
        self.assertEqual(f,Path(f).name)
       z.extractall(d)
      wk=Path(d)
      for l in (wk/'SHA256SUMS').read_text().splitlines():
       h,n=l.split('  ');self.assertEqual(hashlib.sha256((wk/n).read_bytes()).hexdigest(),h)
      command=[sys.executable,'-E','-s','-B',*row['entrypoint']]
      p=subprocess.run(command,capture_output=True,cwd=wk,timeout=15)
      self.assertIn(p.returncode,(0,1),p.stderr)
      if row['unit_tests']:
       self.assertEqual(json.loads(p.stdout),json.loads((wk/'EXPECTED.json').read_bytes()))
       t=subprocess.run([sys.executable,'-B','-m','unittest','-q'],capture_output=True,cwd=wk,timeout=15)
       self.assertEqual(t.returncode,0,t.stderr)
       command[5]='missing-example.json'
       bad=subprocess.run(command,capture_output=True,cwd=wk,timeout=10)
       self.assertIn(bad.returncode,(1,2));self.assertFalse(bad.stdout)
      else:
       self.assertEqual(p.returncode,0,p.stderr);self.assertTrue(p.stdout)
