import unittest,subprocess,sys,tempfile,itertools,io,json,zipfile
from xml.etree import ElementTree as ET
from pathlib import Path
from bookletforge import *
P="{http://www.idpf.org/2007/opf}";X="{http://www.w3.org/1999/xhtml}"
class Test(unittest.TestCase):
    def test_all_orders(self):
        chapter=[{"id":"chapter-"+i,"heading":"Heading "+i+" & <literal>","paragraphs":["Text <script> cannot execute.","Fictional café & notes "+i]} for i in "abcd"]
        checks=0
        for order in itertools.permutations([c["id"] for c in chapter]):
            raw=json.dumps({"schema":SCHEMA,"title":"A & B","chapters":chapter,"order":list(order)},ensure_ascii=False).encode()
            data=make(raw);self.assertEqual(data,make(raw))
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                self.assertIsNone(z.testzip());self.assertEqual(z.infolist()[0].filename,"mimetype");self.assertEqual(z.infolist()[0].compress_type,zipfile.ZIP_STORED)
                self.assertEqual(z.read("mimetype"),b"application/epub+zip")
                opf=ET.fromstring(z.read("EPUB/book.opf"));self.assertEqual([n.get("idref") for n in opf.find(P+"spine")],list(order))
                nav=ET.fromstring(z.read("EPUB/nav.xhtml"));links=nav.findall(".//"+X+"a")
                self.assertEqual([a.get("href") for a in links],[i+".xhtml" for i in order])
                for i in order:
                    c=next(c for c in chapter if c["id"]==i);x=ET.fromstring(z.read("EPUB/"+i+".xhtml"))
                    self.assertEqual(x.find(".//"+X+"h1").text,c["heading"])
                    self.assertEqual([p.text for p in x.findall(".//"+X+"p")],c["paragraphs"])
                    self.assertFalse(x.findall(".//"+X+"script"));checks+=1
                self.assertEqual(set(z.namelist()),{"mimetype","META-INF/container.xml","EPUB/book.opf","EPUB/nav.xhtml",*["EPUB/"+i+".xhtml" for i in order]})
        self.assertEqual(checks,96)
    def test_example(self):
        raw=Path("EXAMPLE.json").read_bytes();self.assertEqual(make(raw),Path("EXAMPLE.epub").read_bytes())
    def test_invalid(self):
        for raw in (b'{"schema":1,"schema":2}',b'\xff',b'{}',b' '*65537):
            with self.assertRaises(ValueError):make(raw)
        obj=json.loads(Path("EXAMPLE.json").read_bytes())
        for key,value in (("id","../bad"),("paragraphs",["x\u001b"]),("paragraphs",[]),("heading","x\ud800")):
            o=json.loads(json.dumps(obj));o["chapters"][0][key]=value
            with self.assertRaises(ValueError):make(json.dumps(o).encode())
        o=json.loads(json.dumps(obj));o["order"][0]=o["order"][1]
        with self.assertRaises(ValueError):make(json.dumps(o).encode())
    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"book.epub"
            def call(*a):return subprocess.run([sys.executable,"-B","bookletforge.py",*map(str,a)],capture_output=True)
            r=call("build","EXAMPLE.json",out);self.assertEqual(r.returncode,0,r.stderr);pin=r.stdout.decode().strip()
            self.assertEqual(call("verify","EXAMPLE.json",out,pin).returncode,0);self.assertEqual(call("build","EXAMPLE.json",out).returncode,2)
            out.write_bytes(out.read_bytes()+b"tamper");self.assertEqual(call("verify","EXAMPLE.json",out,sha(out.read_bytes())).returncode,2)
    def test_optimized_package_omission(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"broken.zip";code="import package; package.NAMES=tuple(x for x in package.NAMES if x!='bookletforge.py'); package.build(__import__('pathlib').Path("+repr(str(out))+"))"
            r=subprocess.run([sys.executable,"-OB","-c",code],capture_output=True);self.assertNotEqual(r.returncode,0,r.stderr);self.assertFalse(out.exists())
if __name__=="__main__":unittest.main()
