import csv,io,itertools,json,pathlib,subprocess,sys,tempfile,unittest,zipfile
from fractions import Fraction
from review import compare,export,wire,sha
ROOT=pathlib.Path(__file__).resolve().parent
def inputs(a,b,ua="tokens",ub="tokens"):
    def chart(s,u):
        # None row means missing value; "absent" means no dated row.
        data="date,A\n"+"2020-01-01,9\n"+("2020-01-02,"+("" if s is None else str(s))+"\n" if s!="absent" else "")
        return data.encode(),wire({"title":"Toy","units":{"A":u}})
    x,m=chart(a,ua);y,n=chart(b,ub)
    return {"before.csv":x,"before-meta.json":m,"after.csv":y,"after-meta.json":n}
class Tests(unittest.TestCase):
    def test_literal_reference(self):
        count=0
        # Independent literal coordinate pairing; first date present both sides.
        for a,b,ua,ub in itertools.product(("absent",None,"0","-1.25","3.5"),("absent",None,"0","-1.25","3.5"),("tokens","marks"),("tokens","marks")):
            r=compare(inputs(a,b,ua,ub));rows=[t for t in r["cells"] if t["date"]=="2020-01-02"]
            if a==b=="absent":self.assertEqual(rows,[])
            else:
                self.assertEqual(len(rows),1);t=rows[0]
                sa={"absent":"absent-date",None:"missing"}.get(a,"observed");sb={"absent":"absent-date",None:"missing"}.get(b,"observed")
                expected=(None,"unit-changed") if sa==sb=="observed" and ua!=ub else (str(Fraction(b)-Fraction(a)),"unchanged" if Fraction(a)==Fraction(b) else "value-changed") if sa==sb=="observed" else (None,"unchanged-state" if sa==sb else sa+"-to-"+sb)
                self.assertEqual((t["delta"],t["status"]),expected)
                self.assertEqual((t["before"]["state"],t["after"]["state"]),(sa,sb))
            count+=1
        self.assertEqual(count,100)
    def test_example(self):
        d={k:(ROOT/k).read_bytes() for k in ("before.csv","before-meta.json","after.csv","after-meta.json")}
        r=compare(d);self.assertEqual(r["series_added"],["New"]);self.assertEqual(r["series_removed"],["Old"]);self.assertEqual(r["date_rows_added"],["2020-01-04"]);self.assertEqual(r["date_rows_removed"],["2020-01-03"]);self.assertEqual(r["units_changed"],{"Length":{"before":"marks","after":"segments"}})
        self.assertEqual(sum(r["status_counts"].values()),len(r["cells"]));self.assertEqual(r["status_counts"]["unit-changed"],2)
    def test_alias_and_formula(self):
        d=inputs("0","3");d["after.csv"]=b"date,a\n2020-01-01,3\n";d["after-meta.json"]=wire({"title":"Toy","units":{"a":"tokens"}})
        self.assertEqual(compare(d)["case_aliases"],[["A","a"]])
        d["after.csv"]=b"date,=X\n2020-01-01,3\n";d["after-meta.json"]=wire({"title":"Toy","units":{"=X":"@text"}})
        with zipfile.ZipFile(io.BytesIO(export(d))) as z:
            rows=list(csv.reader(io.StringIO(z.read("cells.csv").decode())))
            self.assertTrue(any(r[1]=="'=X" and r[7]=="'@text" for r in rows[1:]))
    def test_unicode_formula_prefixes(self):
        for sign in ("＝","＋","－","＠"):
            d=inputs("0","3")
            name=sign+"Toy";unit=sign+"Unit"
            d["after.csv"]=("date,"+name+"\n2020-01-01,3\n").encode()
            d["after-meta.json"]=wire({"title":"Toy","units":{name:unit}})
            with zipfile.ZipFile(io.BytesIO(export(d))) as z:
                rows=list(csv.reader(io.StringIO(z.read("cells.csv").decode())))
                self.assertTrue(any(r[1]=="'"+name and r[7]=="'"+unit for r in rows[1:]))
                self.assertEqual(z.read("after.csv"),d["after.csv"])
                self.assertEqual(z.read("after-meta.json"),d["after-meta.json"])
                result=json.loads(z.read("review.json"))
                self.assertTrue(any(r["series"]==name and r["after_unit"]==unit for r in result["cells"]))
                self.assertIn(name,z.read("review.html").decode())
                self.assertIn(unit,z.read("review.html").decode())
    def test_invalid(self):
        d=inputs("0","3");d["before.csv"]=b"date,A\n2020-01-01,2\n2020-01-01,3\n"
        with self.assertRaises(ValueError):compare(d)
        d=inputs("0","3");d["after-meta.json"]=b'{"title":"A","title":"B","units":{"A":"tokens"}}'
        with self.assertRaises(ValueError):compare(d)
    def test_cli(self):
        with tempfile.TemporaryDirectory() as t:
            file=pathlib.Path(t)/"study.zip"
            def cli(mode):return subprocess.run([sys.executable,"-B",str(ROOT/"review.py"),mode,*[str(ROOT/k) for k in ("before.csv","before-meta.json","after.csv","after-meta.json")],str(file)],capture_output=True)
            self.assertEqual(cli("export").returncode,0);self.assertEqual(cli("verify").returncode,0);self.assertEqual(cli("export").returncode,2)
            with zipfile.ZipFile(file) as z:
                self.assertIsNone(z.testzip())
                for l in z.read("SHA256SUMS").decode().splitlines():
                    h,n=l.split("  ");self.assertEqual(sha(z.read(n)),h)
            file.write_bytes(b"changed");self.assertEqual(cli("verify").returncode,2)
if __name__=="__main__":unittest.main()
