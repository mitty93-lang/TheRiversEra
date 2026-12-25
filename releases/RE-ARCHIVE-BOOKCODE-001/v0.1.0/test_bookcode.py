import unittest,itertools,tempfile,subprocess,sys,zipfile,io,json
from pathlib import Path
from bookcode import *
def independent(mask):
    pos=[i for i,x in enumerate(mask) if x=="?"];alph=["0123456789X" if len(mask)==10 and i==9 else "0123456789" for i in pos];out=[]
    for v in itertools.product(*alph):
        row=list(mask)
        for i,x in zip(pos,v):row[i]=x
        values=[10 if x=="X" else int(x) for x in row]
        value=sum((10-i)*x for i,x in enumerate(values))%11 if len(row)==10 else sum(x*(1+2*(i%2)) for i,x in enumerate(values))%10
        if value==0:out.append(list(v))
    return out
class Test(unittest.TestCase):
    def test_reference(self):
        n=0;counts=set()
        for template in ("1234567890","0000000000","987654321X","9781234567890","9790000000000"):
            positions=range(len(template)) if len(template)==10 else range(3,13)
            for count in (1,2):
                for p in itertools.combinations(positions,count):
                    m="".join("?" if i in p else x for i,x in enumerate(template));r=solve(m);want=independent(m)
                    self.assertEqual(r["replacement_tuples"],want);self.assertEqual(r["possibility_count"],len(want));counts.add(r["status"]);n+=1
        self.assertEqual(n,275);self.assertEqual(counts,{"unique","ambiguous"})
        self.assertEqual(solve("?00000000X")["replacement_tuples"],independent("?00000000X"));self.assertEqual(solve("?00000000X")["status"],"no solution")
    def test_packet(self):
        raw=Path("EXAMPLE.json").read_bytes();b=build(raw);self.assertEqual(b,Path("EXAMPLE-PACKET.zip").read_bytes())
        with zipfile.ZipFile(io.BytesIO(b)) as z:
            self.assertEqual(set(z.namelist()),{"lesson.json","worksheet.txt","answer-key.txt","report.json","manifest.json"})
            q=json.loads(z.read("report.json"));self.assertEqual([x["possibility_count"] for x in q["cases"]],[1,1,10,10])
            self.assertNotIn("123456789X",z.read("answer-key.txt").decode())
    def test_invalid(self):
        for value in ("9781234567890","978123???????","97?1234567890","12345678X?","123456789？",True):
            with self.assertRaises(ValueError):solve(value)
        for raw in (b'{"schema":1,"schema":2}',b'\xff',b'{}',b' '*32769):
            with self.assertRaises(ValueError):build(raw)
    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"packet.zip"
            def call(*a):return subprocess.run([sys.executable,"-B","bookcode.py",*map(str,a)],capture_output=True)
            r=call("build","EXAMPLE.json",out);self.assertEqual(r.returncode,0,r.stderr);pin=r.stdout.decode().strip()
            self.assertEqual(call("verify","EXAMPLE.json",out,pin).returncode,0);self.assertEqual(call("build","EXAMPLE.json",out).returncode,2)
            out.write_bytes(out.read_bytes()+b"tamper");self.assertEqual(call("verify","EXAMPLE.json",out,sha(out.read_bytes())).returncode,2)
    def test_optimized_omission(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"broken.zip";code="import package; package.NAMES=tuple(x for x in package.NAMES if x!='bookcode.py'); package.build(__import__('pathlib').Path("+repr(str(out))+"))"
            r=subprocess.run([sys.executable,"-OB","-c",code],capture_output=True);self.assertNotEqual(r.returncode,0,r.stderr);self.assertFalse(out.exists())
if __name__=="__main__":unittest.main()
