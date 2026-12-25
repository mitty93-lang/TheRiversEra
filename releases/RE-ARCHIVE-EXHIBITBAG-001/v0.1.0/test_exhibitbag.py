import unittest,itertools,tempfile,subprocess,sys,zipfile,io,json,hashlib
from pathlib import Path
from exhibitbag import *
class Test(unittest.TestCase):
    def test_reference(self):
        samples=["plain","café","line\nend","line\r\nend","tab\tend","😀 clouds"]
        n=0
        for a,b,c in itertools.product(samples,repeat=3):
            obj={"schema":SCHEMA,"title":"Fictional lesson","exhibits":[{"id":"exhibit-"+i,"text":v} for i,v in zip("abc",(a,b,c))]}
            raw=json.dumps(obj,ensure_ascii=False).encode();packet=build(raw)
            want={"data/lesson.json":raw,**{"data/exhibit-"+i+".txt":v.encode() for i,v in zip("abc",(a,b,c))}}
            with zipfile.ZipFile(io.BytesIO(packet)) as z:
                self.assertEqual({x:z.read(x) for x in z.namelist() if x.startswith("data/")},want)
                for fname in ("manifest-sha256.txt","tagmanifest-sha256.txt"):
                    got={}
                    for line in z.read(fname).decode().splitlines():
                        h,name=line.split("  ");self.assertEqual(h,hashlib.sha256(z.read(name)).hexdigest());got[name]=h
                    self.assertEqual(set(got),set(want) if fname=="manifest-sha256.txt" else {"bagit.txt","bag-info.txt","manifest-sha256.txt"})
                self.assertIn(f'Payload-Oxum: {sum(map(len,want.values()))}.{len(want)}'.encode(),z.read("bag-info.txt"))
            self.assertEqual(verify(packet,sha(packet))[0],raw);n+=1
        self.assertEqual(n,216)
    def test_example(self):
        raw=Path("EXAMPLE.json").read_bytes();data=build(raw);self.assertEqual(data,Path("EXAMPLE-BAG.zip").read_bytes())
        self.assertEqual(verify(data,sha(data))[0],raw)
    def test_invalid(self):
        for raw in (b'{"schema":1,"schema":2}',b'\xff',b'{}',b' '*65537):
            with self.assertRaises(ValueError):build(raw)
        for name,v in (("id","../outside"),("id","exhibit-story"),("text","x\x00"),("text","x\ud800")):
            o=json.loads(Path("EXAMPLE.json").read_bytes());o["exhibits"][0][name]=v
            with self.assertRaises(ValueError):build(json.dumps(o).encode())
        o=json.loads(Path("EXAMPLE.json").read_bytes());o["title"]="Title\u2028Payload-Oxum: 1.1"
        with self.assertRaises(ValueError):build(json.dumps(o).encode())
    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);bag=p/"bag.zip";lesson=p/"restored.json";ex=p/"exhibit.txt"
            def call(*a):return subprocess.run([sys.executable,"-B","exhibitbag.py",*map(str,a)],capture_output=True)
            r=call("build","EXAMPLE.json",bag);self.assertEqual(r.returncode,0,r.stderr);pin=r.stdout.decode().strip()
            self.assertEqual(call("verify",bag,pin).returncode,0)
            self.assertEqual(call("restore-lesson",bag,pin,lesson).returncode,0);self.assertEqual(lesson.read_bytes(),Path("EXAMPLE.json").read_bytes())
            self.assertEqual(call("export-exhibit",bag,pin,"exhibit-story",ex).returncode,0)
            self.assertEqual(ex.read_bytes(),parse(Path("EXAMPLE.json").read_bytes())[1]["exhibit-story"])
            self.assertEqual(call("restore-lesson",bag,pin,lesson).returncode,2)
            self.assertEqual(call("build","EXAMPLE.json",bag).returncode,2)
            bag.write_bytes(bag.read_bytes()+b"tamper")
            self.assertEqual(call("restore-lesson",bag,sha(bag.read_bytes()),p/"bad.json").returncode,2);self.assertFalse((p/"bad.json").exists())
    def test_optimized_omission(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"broken.zip";code="import package; package.NAMES=tuple(x for x in package.NAMES if x!='exhibitbag.py'); package.build(__import__('pathlib').Path("+repr(str(out))+"))"
            r=subprocess.run([sys.executable,"-OB","-c",code],capture_output=True);self.assertNotEqual(r.returncode,0,r.stderr);self.assertFalse(out.exists())
if __name__=="__main__":unittest.main()
