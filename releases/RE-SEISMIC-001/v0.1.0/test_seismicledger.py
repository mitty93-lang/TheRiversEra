import csv,json,subprocess,sys,tempfile,unittest
from pathlib import Path
from seismicledger import audit,csv_events,geo_events,time

C=Path("usgs-2024-01.csv")
G=Path("usgs-2024-01.geojson")

class Tests(unittest.TestCase):
    def test_real_export(self):
        r=audit(C,G)
        a={x["id"] for x in csv.DictReader(C.read_text().splitlines())}
        b={x["id"] for x in json.loads(G.read_text())["features"]}
        self.assertEqual(a,b)
        self.assertEqual((r["shared_events"],r["compared_fields"],r["status"]),(12,96,"aligned"))
    def test_cli_exact(self):
        self.assertEqual(subprocess.check_output([sys.executable,"seismicledger.py",str(C),str(G),"--strict"]),Path("EXAMPLE-RESULT.json").read_bytes())
    def test_historical_independent_time_control(self):
        self.assertEqual(time("2024-01-28T09:38:56.538Z"),1706434736538)
        self.assertEqual(time("1969-12-31T23:59:59.999Z"),-1)
        with self.assertRaises(ValueError): time("2024-02-31T00:00:00Z")
    def test_geojson_modification_and_missing(self):
        data=json.loads(G.read_bytes())
        first=data["features"][0]
        first["properties"]["mag"]=None; first["geometry"]["coordinates"][0]+=1
        deleted=data["features"].pop(1)["id"];data["metadata"]["count"]-=1
        p=self.tempfile(data)
        r=audit(C,p)
        self.assertEqual(r["status"],"review")
        self.assertIn(deleted,r["csv_only"])
        self.assertEqual(r["unavailable_fields"][first["id"]],["magnitude"])
        self.assertEqual(set(r["field_differences"][first["id"]]),{"longitude","magnitude"})
        self.assertEqual(subprocess.run([sys.executable,"seismicledger.py",str(C),str(p),"--strict"],capture_output=True).returncode,1)
    def test_duplicate_and_count_rejected(self):
        raw=C.read_bytes()
        with self.assertRaisesRegex(ValueError,"duplicate event"): csv_events(raw+raw.splitlines()[1]+b"\n")
        data=json.loads(G.read_bytes());data["metadata"]["count"]=11
        with self.assertRaisesRegex(ValueError,"count mismatch"): geo_events(json.dumps(data))
    def test_bad_coords_and_json_duplicate(self):
        data=json.loads(G.read_bytes());data["features"][0]["geometry"]["coordinates"][0]=200
        with self.assertRaisesRegex(ValueError,"out of range"): geo_events(json.dumps(data))
        with self.assertRaisesRegex(ValueError,"duplicate JSON"): geo_events('{"type":"FeatureCollection","type":"FeatureCollection"}')
    def test_empty_inputs_are_not_success(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup)
        c=Path(t.name,"empty.csv");c.write_text(C.read_text().splitlines()[0]+"\n")
        p=self.tempfile({"type":"FeatureCollection","metadata":{"count":0},"features":[]})
        self.assertEqual(audit(c,p)["status"],"empty")
    def tempfile(self,obj):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup)
        p=Path(t.name,"fixture.geojson");p.write_text(json.dumps(obj))
        return p

if __name__=="__main__": unittest.main()
