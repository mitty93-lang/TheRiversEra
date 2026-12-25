from itertools import product
from pathlib import Path
from unittest import TestCase,mock
import json,tempfile,subprocess,sys,zipfile,io
from rowboundarycards import encoding,bundle,evaluate,sha
class StudioTests(TestCase):
    def test_independent_literal_oracle(self):
        samples=("", "a", "a,b", 'a"b', "a\r\nb", "é", " x ", "=fictional")
        cases=0
        for x,y,final in product(samples,samples,(True,False)):
            rows=[[x,y],[y,x]]
            for style in ("all","minimal"):
                def quoted(v):return '"'+v.replace('"','""')+'"' if style=="all" or any(c in v for c in ',\"\r\n') else v
                expected='\r\n'.join(','.join(map(quoted,r)) for r in rows)+ ('\r\n' if final else '')
                got=encoding(rows,style,final)
                self.assertEqual(json.loads(got["literal_json_string"]),expected)
                k=1
                for r,span in zip(rows,got["native"]["spans"]):
                    end=k+sum(v.count('\r\n') for v in r)
                    self.assertEqual((span["start_line"],span["end_line"]),(k,end));k=end+1
                self.assertEqual(got["native"]["fields_per_record"],2)
                self.assertEqual(got["native"]["sha256"],sha(expected.encode()))
                cases+=1
        self.assertEqual(cases,256)
    def test_one_field_and_examples(self):
        r=evaluate(Path("EXAMPLE.json").read_bytes())
        self.assertEqual(r["cases"][0]["encodings"][0]["native"]["spans"],[{"record":1,"start_line":1,"end_line":1},{"record":2,"start_line":2,"end_line":3},{"record":3,"start_line":4,"end_line":4}])
        self.assertEqual(json.loads(r["cases"][1]["encodings"][0]["literal_json_string"]), '""\r\n"maple\r\nseed"\r\n""')
        self.assertEqual(encoding([[""]],"minimal",False)["native"]["records"],1)
    def test_literal_packet(self):
        raw=Path("EXAMPLE.json").read_bytes()
        self.assertEqual(bundle(raw),Path("EXAMPLE-PACKET.zip").read_bytes())
        with zipfile.ZipFile(io.BytesIO(bundle(raw))) as z:
            self.assertEqual(set(z.namelist()),{"manifest.json","worksheet.txt","answer-key.txt","lesson.json","report.json"})
            worksheet=z.read("worksheet.txt")
            self.assertNotIn(b"start_line",worksheet)
            instruction=worksheet.splitlines()[3]
            self.assertIn(br"\r and \n stand for CR and LF",instruction)
            self.assertNotIn(bytes([13]),worksheet)
    def test_invalid(self):
        x=json.loads(Path("EXAMPLE.json").read_bytes())
        for bad in (None,12,"bad\nline","bad\rline","bad\x00"):
            x["cases"][0]["rows"][0][0]=bad
            with self.assertRaises(ValueError):evaluate(json.dumps(x).encode())
        with self.assertRaises(ValueError):evaluate(b'{"schema":1,"schema":2}')
    def test_actual_replay_and_limit(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"out.zip"; raw=Path("EXAMPLE.json").read_bytes()
            run=lambda *a:subprocess.run([sys.executable,"-B","rowboundarycards.py",*a],capture_output=True)
            self.assertEqual(run("build","EXAMPLE.json",str(p)).returncode,0)
            self.assertEqual(run("verify","EXAMPLE.json",str(p),sha(p.read_bytes())).returncode,0)
            self.assertEqual(run("verify","EXAMPLE.json",str(p),"0"*64).returncode,2)
            with mock.patch("rowboundarycards.MAX_PACKET",16):
                with self.assertRaises(ValueError):bundle(raw)
