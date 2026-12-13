import itertools,json,random,subprocess,sys,tempfile,unittest
from pathlib import Path
from pagenest import audit,csv_data,load_layout,plan
ROOT=Path(__file__).resolve().parent

def fold_reading_order(placements,binding):
    """Independent physical reading traversal: fold inner sheets into outer."""
    by={}
    for row in placements:
        by.setdefault((row["signature"],row["sheet"]),{})[row["side"]]=(row["left"],row["right"])
    books={}
    for (signature,sheet),sides in sorted(by.items(),reverse=True):
        front,back=sides["front"],sides["back"]
        exposed=books.get(signature,[])
        if binding=="left":
            # First expose outside right, open the sheet, step into the insert,
            # then return to the other face of the outer sheet.
            spread=[front[1],back[0],*exposed,back[1],front[0]]
        else:
            spread=[front[0],back[1],*exposed,back[0],front[1]]
        books[signature]=spread
    return list(itertools.chain.from_iterable(books[k] for k in sorted(books)))

class PageTests(unittest.TestCase):
    def cli(self,*args):
        return subprocess.run([sys.executable,"-B",str(ROOT/"pagenest.py"),*map(str,args)],capture_output=True,text=True)
    def test_published_16_page_reference(self):
        rows=plan(16,1,None,"left","minimal")["placements"]
        self.assertEqual([(r["left"],r["right"]) for r in rows[:2]],[(16,1),(2,15)])
        self.assertEqual([(r["left"],r["right"]) for r in rows[-2:]],[(10,7),(8,9)])
    def test_22_page_worked_plan(self):
        r=plan(22,1,16,"left","minimal")
        self.assertEqual((r["logical_pages"],r["sheets"],r["blank_positions"]),(22,6,2))
        self.assertEqual([s["logical_pages"] for s in r["signatures"]],[16,6])
        self.assertEqual(fold_reading_order(r["placements"],"left"),list(range(1,23))+[None,None])
    def test_full_tail_and_offset(self):
        r=plan(22,101,16,"left","full")
        self.assertEqual(r["blank_positions"],10)
        self.assertEqual(r["sheets"],8)
        self.assertEqual(fold_reading_order(r["placements"],"left"),list(range(101,123))+[None]*10)
    def test_minimum_and_right_binding(self):
        a=plan(1,1,None,"right","minimal")
        self.assertEqual(a["sheets"],1)
        self.assertEqual(a["blank_positions"],3)
        self.assertEqual((a["placements"][0]["left"],a["placements"][0]["right"]),(1,None))
        self.assertEqual(fold_reading_order(a["placements"],"right"),[1,None,None,None])
    def test_reference_inverse_for_240_cases(self):
        rng=random.Random(621)
        for trial in range(240):
            n=rng.randrange(1,260);start=rng.randrange(1,400)
            size=rng.choice((4,8,12,16,28,64,128,None))
            bind=rng.choice(("left","right"))
            tail=rng.choice(("minimal","full")) if size else "minimal"
            r=plan(n,start,size,bind,tail)
            folded=fold_reading_order(r["placements"],bind)
            self.assertEqual([page for page in folded if page is not None],list(range(start,start+n)),trial)
            self.assertEqual(folded,[*range(start,start+n)]+[None]*r["blank_positions"],trial)
    def test_10000_page_bound(self):
        p=plan(10000,1,128,"right","minimal")
        self.assertEqual((p["sheets"],p["blank_positions"]),(2500,0))
        self.assertEqual(fold_reading_order(p["placements"],"right"),list(range(1,10001)))
        with self.assertRaises(ValueError):plan(10001,1,128,"left","minimal")
    def test_audit_mismatch_kinds(self):
        r=plan(8,1,None,"left","minimal")
        got=load_layout(csv_data(r))
        got.pop((1,1,"front"))
        got[(1,2,"back")]=(4,3)
        got[(2,1,"front")]=(None,1)
        a=audit(r,got)
        self.assertFalse(a["passes"])
        self.assertEqual([x["issue"] for x in a["differences"]],["missing_side","wrong_page_placement","extra_side"])
    def test_audit_actual_cli_and_reordered_rows(self):
        source=(ROOT/"sample-layout.csv").read_text()
        ok=self.cli("audit",22,"--signature-pages",16,"--layout",ROOT/"sample-layout.csv")
        self.assertEqual(ok.returncode,0,ok.stderr)
        self.assertTrue(json.loads(ok.stdout)["passes"])
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp,"own.csv")
            header,*rows=source.splitlines()
            p.write_text(header+"\n"+"\n".join(reversed(rows)))
            self.assertEqual(self.cli("audit",22,"--signature-pages",16,"--layout",p).returncode,0)
            p.write_text(header+"\n"+"\n".join(rows[:-1]))
            bad=self.cli("audit",22,"--signature-pages",16,"--layout",p)
            self.assertEqual(bad.returncode,1)
            self.assertEqual(json.loads(bad.stdout)["differences"][0]["issue"],"missing_side")
    def test_malformed_duplicates_and_non_numeric(self):
        for src in ("printpage,left,right\n1,2,3\n","signature,sheet,side,left,right\n1,1,front,cat,2\n",
                   "signature,sheet,side,left,right\n1,1,front,8,1\n1,1,front,8,1\n"):
            with self.assertRaises(ValueError):load_layout(src)
    def test_input_ranges_and_tail_dependency(self):
        for args in ((0,1,None,"left","minimal"),(10,1,5,"left","minimal"),(4,999998,None,"left","minimal"),
                     (3,1,None,"left","full"),(8,1,16,"up","minimal")):
            with self.assertRaises(ValueError):plan(*args)
    def test_actual_output_formats(self):
        args=("plan",22,"--signature-pages",16)
        values=self.cli(*args,"--format","json")
        self.assertEqual(values.stdout,(ROOT/"EXAMPLE-RESULT.json").read_text())
        self.assertEqual(self.cli(*args,"--format","csv").stdout,(ROOT/"sample-layout.csv").read_text())
        text=self.cli(*args).stdout
        self.assertIn("22 pages, 6 sheets, 2 blanks",text)
        self.assertIn("left 16; right 1",text)

