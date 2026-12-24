import copy,json,subprocess,sys,tempfile,unittest
from html.parser import HTMLParser
from pathlib import Path
from chartteller import dataset,packet,render_html,summary
ROOT=Path(__file__).resolve().parent

class Markup(HTMLParser):
    def __init__(self):super().__init__();self.tags=[]
    def handle_starttag(self,tag,attrs):self.tags.append((tag,dict(attrs)))

class ChartTests(unittest.TestCase):
    def setUp(self):
        self.raw=(ROOT/"example.csv").read_text()
        self.meta=json.loads((ROOT/"example-meta.json").read_text())

    def cli(self,*args):
        return subprocess.run([sys.executable,"-B",str(ROOT/"chartteller.py"),*map(str,args)],capture_output=True,text=True)

    def test_example_matches_analytic_result(self):
        r=packet(*dataset(self.raw,self.meta))
        visits,reading=r["series"]
        self.assertEqual(visits["endpoint_change"],{"delta":"3","direction":"up"})
        self.assertEqual(visits["maximum"],{"value":"23","dates":["2026-12-02","2026-12-05"]})
        self.assertEqual(reading["endpoint_change"]["delta"],"0.6")
        self.assertEqual(reading["missing_cells"],1)
        self.assertEqual(visits["largest_observed_adjacent_change"]["delta"],"3")
        self.assertEqual(reading["largest_observed_adjacent_change"]["delta"],"-0.3")
        self.assertEqual(r["cadence_breaks"],[{"from":"2026-12-02","to":"2026-12-04","elapsed_days":2,"omitted_grid_dates":1}])

    def test_avoids_interpolation_across_gap(self):
        raw="date,A\n2026-01-01,1\n2026-01-02,\n2026-01-03,99\n2026-01-05,100\n"
        r=packet(*dataset(raw,{"title":"Test","units":{"A":"count"},"expected_step_days":1}))
        self.assertNotIn("largest_observed_adjacent_change",r["series"][0])
        self.assertEqual(r["series"][0]["endpoint_change"]["delta"],"99")

    def test_zero_missing_ties_and_single_value(self):
        r=packet(*dataset("date,A,B,C\n2026-01-01,0,,1\n2026-01-02,-0,,\n",{"title":"Test","units":{"A":"n","B":"n","C":"n"}}))
        a,b,c=r["series"]
        self.assertEqual(a["endpoint_change"]["direction"],"unchanged")
        self.assertEqual(a["maximum"]["value"],"0")
        self.assertEqual(len(a["maximum"]["dates"]),2)
        self.assertNotIn("minimum",b)
        self.assertNotIn("endpoint_change",c)

    def test_html_semantics_and_missing_label(self):
        r=packet(*dataset(self.raw,self.meta));html=render_html(r)
        parser=Markup();parser.feed(html)
        self.assertIn(("html",{"lang":"en"}),parser.tags)
        self.assertIn(("caption",{}),parser.tags)
        self.assertEqual(sum(t=="th" and a.get("scope")=="col" for t,a in parser.tags),3)
        self.assertEqual(sum(t=="th" and a.get("scope")=="row" for t,a in parser.tags),4)
        self.assertIn("<td>Missing</td>",html)

    def test_literal_markup_in_labels(self):
        r=packet(*dataset(self.raw,dict(self.meta,title="History <em>and science</em>")))
        html=render_html(r);parser=Markup();parser.feed(html)
        self.assertNotIn(("em",{}),parser.tags)
        self.assertIn("&lt;em&gt;",html)
        self.assertIn("<title>History &lt;em&gt;and science&lt;/em&gt;</title>",html)

    def test_duplicate_and_non_increasing_dates(self):
        for raw in (self.raw.replace("2026-12-04","2026-12-02"),self.raw.replace("2026-12-04","2026-11-01")):
            with self.assertRaisesRegex(ValueError,"increasing"):
                dataset(raw,self.meta)

    def test_non_finite_and_wrong_csv_width(self):
        for raw in (self.raw.replace("3.30","NaN"),self.raw.replace("3.30","1e20"),
                    self.raw.replace(",3.30","")):
            with self.assertRaises(ValueError):dataset(raw,self.meta)

    def test_cadence_nonmultiple_and_unit_validation(self):
        r=packet(*dataset(self.raw,dict(self.meta,expected_step_days=3)))
        self.assertEqual(len(r["cadence_breaks"]),3)
        self.assertIsNone(r["cadence_breaks"][0]["omitted_grid_dates"])
        with self.assertRaisesRegex(ValueError,"units"):
            dataset(self.raw,dict(self.meta,units={"Visits":"visits"}))
        with self.assertRaises(ValueError):dataset(self.raw,dict(self.meta,expected_step_days=True))

    def test_actual_cli_three_formats(self):
        args=(ROOT/"example.csv",ROOT/"example-meta.json")
        txt=self.cli(*args)
        self.assertEqual(txt.returncode,0,txt.stderr)
        self.assertIn("Endpoint change 0.6 minutes",txt.stdout)
        result=self.cli(*args,"--format","json")
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual(len(json.loads(result.stdout)["data"]),4)
        html=self.cli(*args,"--format","html")
        self.assertEqual(html.returncode,0,html.stderr)
        self.assertIn("<table>",html.stdout)

    def test_file_bound_and_duplicate_metadata(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d,"input.csv");path.write_bytes(b"x"*1000001)
            self.assertIn("exceeds 1 MB",self.cli(path,ROOT/"example-meta.json").stderr)
            path.write_text('{"title":"a","title":"b","units":{}}')
            self.assertIn("duplicate metadata",self.cli(ROOT/"example.csv",path).stderr)

    def test_decimal_math_exact(self):
        raw="date,A\n2026-01-01,0.10000000000001\n2026-01-02,0.10000000000003\n"
        d=packet(*dataset(raw,{"title":"Precise","units":{"A":"units"}}))
        self.assertEqual(d["series"][0]["endpoint_change"]["delta"],"0.00000000000002")

    def test_optional_chart_type_is_declared_not_inferred(self):
        actual=packet(*dataset(self.raw,self.meta))
        self.assertEqual(actual["chart_type"],"line")
        self.assertTrue(summary(actual)[0].startswith("Line chart"))
        alternate=dict(self.meta);alternate.pop("chart_type")
        unknown=packet(*dataset(self.raw,alternate))
        self.assertIsNone(unknown["chart_type"])
        self.assertNotIn("chart:",summary(unknown)[0])
        with self.assertRaisesRegex(ValueError,"chart_type"):
            dataset(self.raw,dict(self.meta,chart_type="unspecified"))
