import contextlib
import unittest,tempfile,sqlite3,subprocess,sys,zipfile,io,itertools,shutil
from pathlib import Path
from datetime import date,timedelta
from studio import *
ROOT=Path(__file__).resolve().parent
def decisions(raw,values):
 r=native_review(raw)
 return wire({"schema":"archivecard.decisions.v1","source_sha256":r["source_sha256"],"review_sha256":r["review_sha256"],"decisions":[{"id":x["id"],"disposition":a} for x,a in zip(r["cards"],values)]})
class Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.d=Path(self.tmp.name);self.db=self.d/"x.db";init(self.db);self.raw=(ROOT/"example.json").read_bytes();self.dec=(ROOT/"example-decisions.json").read_bytes()
 def add(self):return intake(self.db,ROOT/"example.json",0)
 def test_example(self):
  r=native_review(self.raw);self.assertEqual(r,parse((ROOT/"EXPECTED.json").read_bytes()))
  self.assertEqual([x["window_overlap"] for x in r["cards"]],["guaranteed-overlap","possible-overlap","invalid-date","outside"])
  o=selected(self.raw,self.dec);self.assertEqual(o["counts"],{"include":1,"hold":2,"omit":1})
  with zipfile.ZipFile(io.BytesIO(bundle(self.raw,self.dec,1))) as z:
   for n in z.namelist():
    for marker in (b"Invented duplicate",b"Invented malformed",b"Invented outside",b"40615"):
     self.assertNotIn(marker,z.read(n))
 def test_all_explicit_decisions(self):
  n=0
  for ds in itertools.product(("include","hold","omit"),repeat=4):
   allowed=ds[2]!="include" and ds[3]!="include" and not(ds[0]==ds[1]=="include")
   d=decisions(self.raw,ds)
   if allowed:
    r=selected(self.raw,d);self.assertEqual(len(r["included_cards"]),ds.count("include"));n+=1
   else:
    with self.assertRaises(ValueError):selected(self.raw,d)
  self.assertEqual(n,32)
 def test_date_reference(self):
  # Compare native month-interval bounds against literal all valid start/end choices.
  n=0
  for day in range(1,31):
   start=date(2024,2,1)+timedelta(days=day-1);end=start
   a=[date(2024,2,i) for i in range(1,30)];b=[date(2024,3,i) for i in range(1,32)]
   pairs=list(itertools.product(a,b));matches=[x<=start<=y for x,y in pairs]
   src=parse(self.raw);src["window"]=[str(start),str(end)]
   r=native_review(wire(src))["cards"][0]
   self.assertEqual(r["window_overlap"],"guaranteed-overlap" if all(matches) else "possible-overlap" if any(matches) else "outside");n+=1
  self.assertEqual(n,30)
 def test_persistence(self):
  self.add();o=preview(self.db,1,ROOT/"example-decisions.json")
  with self.assertRaises(ValueError):archive(self.db,1)
  with self.assertRaises(ValueError):approve(self.db,1,ROOT/"example-decisions.json","0"*64)
  approve(self.db,1,ROOT/"example-decisions.json",o["receipt_sha256"]);old=archive(self.db,1);self.assertEqual(old,bundle(self.raw,self.dec,1))
  n=parse(self.raw);n["cards"][0]["title"]="Invented revision title";f=self.d/"second.json";f.write_bytes(wire(n));intake(self.db,f,1)
  with self.assertRaises(ValueError):approve(self.db,1,ROOT/"example-decisions.json",o["receipt_sha256"])
  self.assertEqual(archive(self.db,1),old)
  with contextlib.closing(sqlite3.connect(self.db)) as c, c:c.execute("DELETE FROM editions WHERE version=2")
  before=self.db.read_bytes()
  with self.assertRaises(ValueError):archive(self.db,1)
  self.assertEqual(self.db.read_bytes(),before)
 def test_corrupt_approval(self):
  self.add();o=preview(self.db,1,ROOT/"example-decisions.json");approve(self.db,1,ROOT/"example-decisions.json",o["receipt_sha256"])
  with contextlib.closing(sqlite3.connect(self.db)) as c, c:c.execute("UPDATE editions SET decisions=NULL")
  with self.assertRaises(ValueError):review(self.db,1)
 def test_cli(self):
  db=self.d/"cli.db";out=self.d/"a.zip";run=lambda *a:subprocess.run([sys.executable,"-B",str(ROOT/"studio.py"),*map(str,a)],capture_output=True)
  self.assertEqual(run("init",db).returncode,0);self.assertEqual(run("intake",db,0,ROOT/"example.json").returncode,0)
  o=parse(run("preview",db,1,ROOT/"example-decisions.json").stdout)
  self.assertEqual(run("approve",db,1,ROOT/"example-decisions.json",o["receipt_sha256"]).returncode,0)
  self.assertEqual(run("export",db,1,out).returncode,0);self.assertEqual(run("verify",ROOT/"example.json",ROOT/"example-decisions.json",1,out).returncode,0);self.assertEqual(run("export",db,1,out).returncode,2)
  out.write_bytes(out.read_bytes()+b"x");self.assertEqual(run("verify",ROOT/"example.json",ROOT/"example-decisions.json",1,out).returncode,2)
 def test_optimized_packager_manifest_inventory(self):
  root=self.d/"build";shutil.copytree(ROOT,root)
  manifest=root/"SHA256SUMS";original=manifest.read_bytes();rows=original.splitlines(keepends=True);studio=next(r for r in rows if r.endswith(b"  studio.py\n"))
  output=self.d/"build.zip"
  run=lambda:subprocess.run([sys.executable,"-O","-B",str(root/"package.py"),str(output)],capture_output=True)
  variants=[b"".join(r for r in rows if r!=studio),original+studio,original+b"0"*64+b"  ../extra\n",original+b"0"*64+b"  extra.txt\n",original.replace(studio,b"0"*64+b"  studio.py\n"),original.replace(b"  studio.py",b" studio.py"),original.replace(b"\n",b"\r\n"),original.rstrip(b"\n")]
  for bad in variants:
   manifest.write_bytes(bad);self.assertNotEqual(run().returncode,0);self.assertFalse(output.exists())
  manifest.write_bytes(original);member=root/"studio.py";original_studio=member.read_bytes();member.write_bytes(original_studio+b"\n# changed")
  self.assertNotEqual(run().returncode,0);self.assertFalse(output.exists());member.write_bytes(original_studio)
  if os.name=="posix":
   external=self.d/"manifest-copy";external.write_bytes(original);manifest.unlink();manifest.symlink_to(external)
   self.assertNotEqual(run().returncode,0);self.assertFalse(output.exists());manifest.unlink();manifest.write_bytes(original)
   external_member=self.d/"studio-copy";external_member.write_bytes(original_studio);member.unlink();member.symlink_to(external_member)
   self.assertNotEqual(run().returncode,0);self.assertFalse(output.exists());member.unlink();member.write_bytes(original_studio)
  (root/"private-not-in-release.txt").write_text("private")
  self.assertEqual(run().returncode,0)
  with zipfile.ZipFile(output) as z:self.assertEqual(len(z.namelist()),40);self.assertNotIn("private-not-in-release.txt",z.namelist())
  self.assertNotEqual(run().returncode,0)
if __name__=="__main__":unittest.main()

class Lifetime(unittest.TestCase):
 def test_init_closes_database(self):
  from unittest.mock import patch
  original=sqlite3.connect
  opened=[]
  def capture(*args,**kwargs):
   db=original(*args,**kwargs)
   opened.append(db)
   return db
  with tempfile.TemporaryDirectory() as temp,patch.object(sqlite3,'connect',capture):
   init(Path(temp)/'created.db')
   self.assertEqual(len(opened),1)
   with self.assertRaises(sqlite3.ProgrammingError):opened[0].execute("SELECT 1")
