import unittest,subprocess,sys,zipfile,tempfile,json,hashlib,io,itertools
from fractions import Fraction as F
from pathlib import Path
from circlechord import evaluate,bundle
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
    def test_example(self):
        r=evaluate((H/"EXAMPLE.json").read_bytes());self.assertEqual(r["radius_squared"],"25")
        self.assertEqual([x["length_squared"] for x in r["chords"]],["100","36","36","50"])
        self.assertEqual([x["center_midpoint_distance_squared"] for x in r["chords"]],["0","16","16","25/2"])
        self.assertEqual(r["equal_length_groups"][0]["ids"],["upper","lower"])
    def test_independent_parametric_chords(self):
        # Independent known circles; squared chord distance is 4r²(t-u)²/[(1+t²)(1+u²)].
        n=0
        for x,y,r in itertools.product(range(-2,3),range(-2,3),range(1,4)):
            ts=list(map(F,[-3,-2,-1,0,1,2,3]))
            pts=[[str(x+r*(1-t*t)/(1+t*t)),str(y+r*2*t/(1+t*t))] for t in ts]
            cs=list(itertools.combinations(range(7),2))
            doc={"schema":"athos.circlechord.lesson.v1","title":"Invented circle","points":pts[:3],"chords":[{"id":"chord-"+str(i),"endpoints":[pts[a],pts[b]]} for i,(a,b) in enumerate(cs)]}
            result=evaluate(json.dumps(doc).encode())
            self.assertEqual(result["center"],[str(x),str(y)])
            for row,(a,b) in zip(result["chords"],cs):
                t,u=ts[a],ts[b];expected=4*r*r*(t-u)**2/((1+t*t)*(1+u*u))
                self.assertEqual(F(row["length_squared"]),expected)
                self.assertEqual(F(row["center_midpoint_distance_squared"]),r*r-expected/4)
                self.assertEqual(row["orthogonality_dot"],"0");n+=1
        self.assertEqual(n,1575)
    def test_bad(self):
        for endpoints in ([[5,0],[5,0]],[[5,0],[1,1]],[[5,0],[True,0]]):
            o=json.loads((H/"EXAMPLE.json").read_bytes());o["chords"][0]["endpoints"]=endpoints
            with self.assertRaises(ValueError):evaluate(json.dumps(o).encode())
    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"report.zip";base=[sys.executable,"-B",str(H/"circlechord.py")]
            source=H/"EXAMPLE.json";pin=subprocess.check_output(base+["build",str(source),str(out)],text=True).strip()
            self.assertEqual(out.read_bytes(),bundle(source.read_bytes()));self.assertEqual(out.read_bytes(),(H/"EXAMPLE-PACKET.zip").read_bytes())
            subprocess.check_call(base+["verify",str(source),str(out),pin])
            out.write_bytes(out.read_bytes()+b"x");bad=hashlib.sha256(out.read_bytes()).hexdigest()
            self.assertEqual(subprocess.run(base+["verify",str(source),str(out),bad],capture_output=True).returncode,2)
if __name__=="__main__":unittest.main()
