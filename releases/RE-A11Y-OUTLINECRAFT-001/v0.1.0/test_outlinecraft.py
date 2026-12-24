import unittest,itertools,tempfile,subprocess,sys,zipfile,io,json
from html.parser import HTMLParser
from pathlib import Path
from outlinecraft import *
class Reader(HTMLParser):
    def __init__(self):super().__init__(convert_charrefs=True);self.stack=[];self.h=[];self.p=[];self.links=[];self.tags=[];self.ids=[];self.collect=None;self.li=[];self.depth=0
    def handle_starttag(self,t,attrs):
        a=dict(attrs);self.tags.append(t)
        if "id" in a:self.ids.append(a["id"])
        if t=="li":self.li.append(None)
        if t=="a" and a.get("href","").startswith("#section-"):
            i=a["href"][1:];parent=self.li[-2] if len(self.li)>1 else None;self.links.append((i,parent));self.li[-1]=i
        if t in {"h1","h2","h3","h4","h5","h6","p"}:self.collect=[t,a.get("id"),""]
    def handle_data(self,d):
        if self.collect:self.collect[2]+=d
    def handle_endtag(self,t):
        if t=="li":self.li.pop()
        if self.collect and t==self.collect[0]:
            (self.p if t=="p" else self.h).append(tuple(self.collect));self.collect=None
class Test(unittest.TestCase):
    def test_independent_hierarchies(self):
        n=0;cells=0
        for levels in itertools.product(range(2,6),repeat=4):
            if any(q>p+1 for p,q in zip((1,*levels),levels)):continue
            section=[{"id":"section-"+i,"heading":"Heading "+i+" & <tag>","level":min(6,l+1),"paragraphs":["Literal <script> "+i]} for i,l in zip("abcd",levels)]
            repairs=[{"id":s["id"],"level":l} for s,l in zip(section,levels)]
            raw=canonical({"schema":SCHEMA,"title":"Toy","sections":section,"repairs":repairs})
            with zipfile.ZipFile(io.BytesIO(build(raw))) as z:
                before=Reader();after=Reader();before.feed(z.read("before.html").decode());after.feed(z.read("after.html").decode())
                self.assertEqual(before.p,after.p);self.assertEqual(after.h[0],("h1",None,"Toy"))
                self.assertEqual(after.h[1:],[(f"h{l}",s["id"],s["heading"]) for l,s in zip(levels,section)])
                want=[]
                for i,(s,l) in enumerate(zip(section,levels)):
                    parent=next((section[j]["id"] for j in range(i-1,-1,-1) if levels[j]<l),None);want.append((s["id"],parent))
                self.assertEqual(after.links,want);self.assertEqual(len(after.ids),len(set(after.ids)));self.assertNotIn("script",after.tags)
                self.assertEqual(json.loads(z.read("report.json"))["after"]["warning_count"],0)
                n+=1;cells+=4
        self.assertEqual((n,cells),(14,56))
    def test_example(self):
        raw=Path("EXAMPLE.json").read_bytes();packet=build(raw);self.assertEqual(packet,Path("EXAMPLE-PACKET.zip").read_bytes())
        with zipfile.ZipFile(io.BytesIO(packet)) as z:
            self.assertEqual(set(z.namelist()),{"lesson.json","before.html","after.html","report.json","manifest.json"})
            q=json.loads(z.read("report.json"));self.assertEqual(len(q["changes"]),3);self.assertEqual(q["before"]["warning_count"],3);self.assertEqual(q["after"]["warning_count"],0)
            self.assertIn(b'tabindex="-1"',z.read("after.html"))
    def test_invalid(self):
        for raw in (b'{"schema":1,"schema":2}',b'\xff',b'{}',b' '*65537):
            with self.assertRaises(ValueError):build(raw)
        for edits in ([{"id":"section-garden","level":2}],[{"id":"section-missing","level":2}],[{"id":"section-garden","level":True}],[]):
            o=json.loads(Path("EXAMPLE.json").read_bytes());o["repairs"]=edits
            with self.assertRaises(ValueError):build(canonical(o))
    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"packet.zip"
            def call(*a):return subprocess.run([sys.executable,"-B","outlinecraft.py",*map(str,a)],capture_output=True)
            r=call("build","EXAMPLE.json",out);self.assertEqual(r.returncode,0,r.stderr);pin=r.stdout.decode().strip()
            self.assertEqual(call("verify","EXAMPLE.json",out,pin).returncode,0);self.assertEqual(call("build","EXAMPLE.json",out).returncode,2)
            out.write_bytes(out.read_bytes()+b"tamper");self.assertEqual(call("verify","EXAMPLE.json",out,sha(out.read_bytes())).returncode,2)
    def test_optimized_package_omission(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"broken.zip";code="import package; package.NAMES=tuple(x for x in package.NAMES if x!='outlinecraft.py'); package.build(__import__('pathlib').Path("+repr(str(out))+"))"
            r=subprocess.run([sys.executable,"-OB","-c",code],capture_output=True);self.assertNotEqual(r.returncode,0,r.stderr);self.assertFalse(out.exists())
if __name__=="__main__":unittest.main()
