import unittest,itertools,tempfile,subprocess,sys,zipfile,io,json
from pathlib import Path
from texttable import *
from reference import csv_bytes,spans
class Test(unittest.TestCase):
    def test_reference(self):
        vals=["","text","one,two",'a"b',"a\nb","a\rb","a\r\nb"," café ","001","日本語"]
        n=0
        for a,b,c in itertools.product(vals,repeat=3):
            rows=[["A","B"],[a,b],[c,"end"]]
            data=encode_csv(rows);self.assertEqual(data,csv_bytes(rows));self.assertEqual(audit(data)["spans"],spans(rows))
            self.assertEqual(list(csv.reader(io.StringIO(data.decode(),newline=""),strict=True)),rows);n+=1
        self.assertEqual(n,1000)
    def test_packet(self):
        raw=Path("EXAMPLE.json").read_bytes();packet,data=build(raw);self.assertEqual(packet,Path("EXAMPLE-PACKET.zip").read_bytes())
        with zipfile.ZipFile(io.BytesIO(packet)) as z:
            self.assertEqual(set(z.namelist()),{"lesson.json","table.csv","report.json","manifest.json"})
            self.assertEqual(z.read("lesson.json"),raw);self.assertEqual(z.read("table.csv"),data)
            manifest=json.loads(z.read("manifest.json"))["files"];self.assertTrue(all(sha(z.read(k))==h for k,h in manifest.items()))
            report=json.loads(z.read("report.json"));self.assertEqual(report["data_rows"],3);self.assertEqual(report["empty_cells"],1);self.assertEqual(report["multiline_cells"],1)
            self.assertNotIn("Paper leaves",z.read("report.json").decode())
    def test_invalid(self):
        for raw in (b'{"schema":1,"schema":2}',b'\xff',b'{}',b' '*65537):
            with self.assertRaises(ValueError):build(raw)
        for value in ("=SUM(1)"," +a","-number","@tag","\tfoo","\x00","\ufefffoo",1):
            o=json.loads(Path("EXAMPLE.json").read_bytes());o["rows"][0][0]=value
            with self.assertRaises(ValueError):build(canonical(o))
        o=json.loads(Path("EXAMPLE.json").read_bytes());o["columns"][0]="description"
        with self.assertRaises(ValueError):build(canonical(o))
    def test_compatibility_formula_prefixes(self):
        raw=Path("EXAMPLE.json").read_bytes()
        for symbol in "＝＋－＠":
            for prefix in (""," "," "):
                for location in ("cell","heading"):
                    o=json.loads(raw)
                    value=prefix+symbol+"literal"
                    if location=="cell":o["rows"][0][0]=value
                    else:o["columns"][0]=value
                    with self.assertRaises(ValueError):build(canonical(o))
        for symbol in "＝＋－＠":
            o=json.loads(raw);o["rows"][0][0]="literal "+symbol+" preserved"
            _,data=build(canonical(o));rows=list(csv.reader(io.StringIO(data.decode(),newline=""),strict=True))
            self.assertEqual(rows[1][0],o["rows"][0][0])
    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            packet=Path(d)/"packet.zip";out=Path(d)/"table.csv"
            def call(*a):return subprocess.run([sys.executable,"-B","texttable.py",*map(str,a)],capture_output=True)
            r=call("build","EXAMPLE.json",packet);self.assertEqual(r.returncode,0,r.stderr);pin=r.stdout.decode().strip()
            self.assertEqual(call("verify","EXAMPLE.json",packet,pin).returncode,0)
            self.assertEqual(call("export-csv","EXAMPLE.json",packet,pin,out).returncode,0)
            self.assertEqual(out.read_bytes(),build(Path("EXAMPLE.json").read_bytes())[1])
            self.assertEqual(call("export-csv","EXAMPLE.json",packet,pin,out).returncode,2)
            self.assertEqual(call("build","EXAMPLE.json",packet).returncode,2)
            packet.write_bytes(packet.read_bytes()+b"tamper");bad=Path(d)/"bad.csv"
            self.assertEqual(call("export-csv","EXAMPLE.json",packet,sha(packet.read_bytes()),bad).returncode,2);self.assertFalse(bad.exists())
    def test_optimized_package_omission(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"broken.zip";code="import package; package.NAMES=tuple(x for x in package.NAMES if x!='texttable.py'); package.build(__import__('pathlib').Path("+repr(str(out))+"))"
            r=subprocess.run([sys.executable,"-OB","-c",code],capture_output=True);self.assertNotEqual(r.returncode,0,r.stderr);self.assertFalse(out.exists())
if __name__=="__main__":unittest.main()
