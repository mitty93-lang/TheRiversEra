import unittest,subprocess,sys,tempfile,zipfile,io,json,itertools
from pathlib import Path
from html.parser import HTMLParser
from legendprint import *
from reference import ratio
class Reader(HTMLParser):
    def __init__(self):super().__init__(convert_charrefs=True);self.headings=[];self.current=None;self.tags=[]
    def handle_starttag(self,t,a):
        self.tags.append(t)
        if t=="h2":self.current=""
    def handle_data(self,d):
        if self.current is not None:self.current+=d
    def handle_endtag(self,t):
        if t=="h2":self.headings.append(self.current);self.current=None
class Test(unittest.TestCase):
    def test_independent_colors(self):
        n=0
        for r,g,b in itertools.product([0,51,102,153,204,255],repeat=3):
            bg=f"#{r:02x}{g:02x}{b:02x}"
            for ink in ("#000000","#ffffff","#777777"):
                want=ratio(ink,bg);got=contrast(ink,bg)
                self.assertAlmostEqual(got["ratio"],float(want),places=12)
                self.assertEqual(got["passes"],want>=4.5);n+=1
            raw=canonical({"schema":SCHEMA,"title":"Toy","cards":[{"code":"A","label":"Paper","description":"Classroom","swatch":bg,"proposed_ink":"#777777"},{"code":"B","label":"Book","description":"Classroom","swatch":"#000000","proposed_ink":"#ffffff"}]})
            v=analyze(raw)["cards"][0];self.assertEqual(v["chosen_ink"],"#000000" if ratio("#000000",bg)>=ratio("#ffffff",bg) else "#ffffff");self.assertTrue(v["chosen_passes"])
        self.assertEqual(n,648)
    def test_packet(self):
        raw=Path("EXAMPLE.json").read_bytes();data=bundle(raw);self.assertEqual(data,Path("EXAMPLE-PACKET.zip").read_bytes())
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            self.assertEqual(set(z.namelist()),{"lesson.json","report.json","cards.html","manifest.json"})
            self.assertEqual(z.read("lesson.json"),raw)
            manifest=json.loads(z.read("manifest.json"))["files"]
            self.assertTrue(all(sha(z.read(k))==v for k,v in manifest.items()))
            h=Reader();h.feed(z.read("cards.html").decode());self.assertEqual(h.headings,["A — Paper leaves","B — Paper clouds","C — Story pages"]);self.assertNotIn("script",h.tags)
        o=json.loads(raw);o["cards"][0]["label"]="A <script> & B";p=Reader();p.feed(render(analyze(canonical(o))).decode());self.assertEqual(p.headings[0],"A — A <script> & B");self.assertNotIn("script",p.tags)
    def test_invalid(self):
        for raw in (b'{"schema":1,"schema":2}',b'\xff',b'{}',b' '*32769):
            with self.assertRaises(ValueError):analyze(raw)
        for key,v in (("code","B"),("label","Paper clouds"),("swatch","#aabbccff"),("swatch","red;background:white"),("description","x\u001b")):
            o=json.loads(Path("EXAMPLE.json").read_bytes());o["cards"][0][key]=v
            with self.assertRaises(ValueError):analyze(canonical(o))
    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"a.zip"
            def call(*a):return subprocess.run([sys.executable,"-B","legendprint.py",*map(str,a)],capture_output=True)
            r=call("build","EXAMPLE.json",out);self.assertEqual(r.returncode,0,r.stderr);pin=r.stdout.decode().strip()
            self.assertEqual(call("verify","EXAMPLE.json",out,pin).returncode,0);self.assertEqual(call("build","EXAMPLE.json",out).returncode,2)
            out.write_bytes(out.read_bytes()+b"tamper");self.assertEqual(call("verify","EXAMPLE.json",out,sha(out.read_bytes())).returncode,2)
    def test_optimized_package_omission(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"broken.zip";code="import package; package.NAMES=tuple(x for x in package.NAMES if x!='legendprint.py'); package.build(__import__('pathlib').Path("+repr(str(out))+"))"
            r=subprocess.run([sys.executable,"-OB","-c",code],capture_output=True);self.assertNotEqual(r.returncode,0,r.stderr);self.assertFalse(out.exists())
if __name__=="__main__":unittest.main()
