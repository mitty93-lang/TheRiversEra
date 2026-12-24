import csv,io,itertools,json,pathlib,subprocess,sys,tempfile,unittest,zipfile
from decimal import Decimal as D,localcontext
from review import compare,packet,wire,sha
ROOT=pathlib.Path(__file__).resolve().parent
def sample(f,b,c,rule="aa-text",name="pair"):
    return wire({"tokens":{"f":f,"b":b,"c":c},"pairs":[{"id":name,"foreground":"f","background":"b","canvas":"c","rule":rule}]})
def reference(f,b,c):
    # Independently compose exact channel fractions then apply high precision Decimal transfer.
    with localcontext() as ctx:
        ctx.prec=48
        def channels(s):
            h=s[1:] if len(s)==9 else s[1:]+"FF"
            return [D(int(h[i:i+2],16))/255 for i in (0,2,4,6)]
        f,b,c=map(channels,(f,b,c));background=[b[j]*b[3]+c[j]*(1-b[3]) for j in range(3)]
        foreground=[f[j]*f[3]+background[j]*(1-f[3]) for j in range(3)]
        def luminance(ch):
            lin=[v/D("12.92") if v<=D("0.04045") else ((v+D(".055"))/D("1.055"))**D("2.4") for v in ch]
            return sum(v*w for v,w in zip(lin,map(D,(".2126",".7152",".0722"))))
        a,z=sorted([luminance(background),luminance(foreground)])
        return (z+D(".05"))/(a+D(".05"))
class Tests(unittest.TestCase):
    def test_reference(self):
        count=0
        colors=["#000000","#FFFFFF","#767676","#777777","#FF000080","#12121200","#00FF00FF"]
        backgrounds=["#FFFFFF","#000000","#12345680","#C0C0C0"]
        canvases=["#FFFFFF","#202020"]
        for f,b,c,rule,threshold in [(f,b,c,r,m) for f,b,c,(r,m) in itertools.product(colors,backgrounds,canvases,[("aa-text",D("4.5")),("aa-nontext",D("3")),("aaa-text",D("7"))])]:
            x=sample(f,b,c,rule);q=compare(x,x)["comparisons"][0];actual=q["before"]["measurement"];expected=reference(f,b,c)
            self.assertLess(abs(D(str(actual["ratio"]))-expected),D("0.000000000001"))
            self.assertEqual(actual["passes"],expected>=threshold)
            self.assertEqual(q["ratio_direction"],"same")
            self.assertEqual(q["threshold_transition"],"met-to-met" if expected>=threshold else "below-to-below");count+=1
        self.assertEqual(count,168)
    def test_example(self):
        r=compare((ROOT/"before.json").read_bytes(),(ROOT/"after.json").read_bytes())
        self.assertEqual(r["alignment_counts"],{"added":5,"declaration-changed":2,"removed":2,"same-declaration":2})
        a=next(x for x in r["comparisons"] if x["theme"]=="default" and x["pair"]=="text");self.assertEqual(a["threshold_transition"],"below-to-met")
        for q in r["comparisons"]:
            if q["alignment"]!="same-declaration":self.assertEqual((q["ratio_direction"],q["threshold_transition"]),(None,None))
    def test_declaration_and_csv(self):
        a=sample("#000000","#FFFFFF","#FFFFFF",name="-pair");b=sample("#000000","#FFFFFF","#FFFFFF","aaa-text",name="-pair")
        r=compare(a,b)["comparisons"][0];self.assertEqual(r["alignment"],"declaration-changed");self.assertIsNone(r["threshold_transition"])
        with zipfile.ZipFile(io.BytesIO(packet(a,b))) as z:
            self.assertTrue(any(r[1]=="'-pair" for r in csv.reader(io.StringIO(z.read("summary.csv").decode())) if len(r)>1))
            self.assertEqual(z.read("before.json"),a);self.assertIn(b"-pair",z.read("review.html"))
    def test_invalid(self):
        a=sample("#000000","#FFFFFF","#FFFFFF")
        for z in (b'{"tokens":{},"tokens":{}}',sample("#000000","#FFFFFF","#FFFFFF80"),sample("oops","#FFFFFF","#FFFFFF")):
            with self.assertRaises(ValueError):compare(a,z)
    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/"study.zip"
            def cli(mode):return subprocess.run([sys.executable,"-B",str(ROOT/"review.py"),mode,str(ROOT/"before.json"),str(ROOT/"after.json"),str(p)],capture_output=True)
            self.assertEqual(cli("export").returncode,0);self.assertEqual(cli("verify").returncode,0);self.assertEqual(cli("export").returncode,2)
            with zipfile.ZipFile(p) as z:
                self.assertIsNone(z.testzip())
                for l in z.read("SHA256SUMS").decode().splitlines():
                    h,n=l.split("  ");self.assertEqual(sha(z.read(n)),h)
            p.write_bytes(b"bad");self.assertEqual(cli("verify").returncode,2)
if __name__=="__main__":unittest.main()
