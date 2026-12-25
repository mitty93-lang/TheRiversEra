import json,itertools,unittest,tempfile,subprocess,sys,hashlib,shutil
from pathlib import Path
from html.parser import HTMLParser
from unittest.mock import patch
import headercards as m
H=Path(__file__).resolve().parent
class Parser(HTMLParser):
    def __init__(self):super().__init__();self.tags=[]
    def handle_starttag(self,t,a):self.tags.append((t,dict(a)))
class Test(unittest.TestCase):
    def test_example(self):
        r=json.loads(m.evaluate((H/"EXAMPLE.json").read_bytes())["report.json"]);self.assertEqual(r["native"]["before"]["issue_count"],3);self.assertEqual(r["native"]["after"]["issue_count"],0);self.assertEqual(r["contract_mismatch_counts"],{"before":4,"after":0})
        self.assertEqual(r["cells"][0]["before"]["structural_issues"],[]);self.assertFalse(r["cells"][0]["before"]["contract_match"])
    def test_independent_actual_markup(self):
        tokens=["row-a","row-b","col-x","col-y","absent"];choices=[[]]+[[x] for x in tokens]+[list(x) for x in itertools.product(tokens,repeat=2)];n=0
        for q in choices:
            o={"schema":m.SCHEMA,"title":"Toy <table>","rows":[{"id":"a","label":"A"},{"id":"b","label":"B"}],"columns":[{"id":"x","label":"X"},{"id":"y","label":"Y"}],"cells":[[{"text":"Toy & value","before":q,"after":["row-"+r,"col-"+c]} for c in "xy"] for r in "ab"]}
            files=m.evaluate(json.dumps(o).encode());report=json.loads(files["report.json"])
            for stage in ("before","after"):
                p=Parser();p.feed(files[stage+".html"].decode());heads={attrs["id"] for t,attrs in p.tags if t=="th" and "id" in attrs};cells=[attrs for t,attrs in p.tags if t=="td"]
                for k,attrs in enumerate(cells):
                    refs=attrs["headers"].split();row=report["cells"][k];want={"row-"+row["row"],"col-"+row["column"]}
                    issues=int(not refs)+len({x for x in refs if refs.count(x)>1})+len(set(refs)-heads)
                    self.assertEqual(len(row[stage]["structural_issues"]),issues);self.assertEqual(row[stage]["contract_match"],len(refs)==2 and set(refs)==want);n+=1
                self.assertFalse(any(t in ("script","form","iframe","img") for t,_ in p.tags))
        self.assertEqual(n,248)
    def test_invalid(self):
        o=json.loads((H/"EXAMPLE.json").read_bytes());o["cells"][0][0]["before"]=["<bad>"]
        with self.assertRaises(ValueError):m.evaluate(json.dumps(o).encode())
    def test_cli_bound(self):
        with tempfile.TemporaryDirectory() as d:
            src=H/"EXAMPLE.json";out=Path(d)/"p.zip";base=[sys.executable,"-B",str(H/"headercards.py")]
            pin=subprocess.check_output(base+["build",str(src),str(out)],text=True).strip();self.assertEqual(out.read_bytes(),(H/"EXAMPLE-PACKET.zip").read_bytes());subprocess.check_call(base+["verify",str(src),str(out),pin]);out.write_bytes(out.read_bytes()+b"x")
            self.assertEqual(subprocess.run(base+["verify",str(src),str(out),hashlib.sha256(out.read_bytes()).hexdigest()],capture_output=True).returncode,2)
            blocked=Path(d)/"blocked.zip"
            with patch.object(m,"MAX_PACKET",32),patch.object(sys,"argv",["headercards.py","build",str(src),str(blocked)]):self.assertEqual(m.main(),2)
            self.assertFalse(blocked.exists())
    def test_optimized_manifest_guards(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d);copy=d/"copy";shutil.copytree(H,copy,ignore=shutil.ignore_patterns("__pycache__"));manifest=copy/"SHA256SUMS";original=manifest.read_bytes()
            def reject(tag):
                out=d/(tag+".zip");r=subprocess.run([sys.executable,"-OB",str(copy/"package.py"),str(out)],capture_output=True);self.assertNotEqual(r.returncode,0);self.assertFalse(out.exists())
            manifest.unlink();reject("absent");manifest.mkdir();reject("directory");manifest.rmdir()
            outside=d/"exact";outside.write_bytes(original);manifest.symlink_to(outside);reject("symlink");manifest.unlink()
            manifest.write_bytes(b"".join(line for line in original.splitlines(keepends=True) if not line.endswith(b"  headercards.py\n")));reject("omission")
            manifest.write_bytes(original);subprocess.check_call([sys.executable,"-OB",str(copy/"package.py"),str(d/"valid.zip")])
if __name__=="__main__":unittest.main()
