import unittest,subprocess,sys,tempfile,json,itertools,hashlib
from unittest.mock import patch
import partitiontiles
from fractions import Fraction as F
from pathlib import Path
from partitiontiles import evaluate,bundle
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
    def test_example(self):
        v=evaluate((H/"EXAMPLE.json").read_bytes())
        self.assertEqual(v["grand_mean"],"5/2");self.assertEqual(v["total_ss_invariant"],"5")
        self.assertEqual([(x["native"]["ss_within"],x["native"]["ss_between"]) for x in v["partitions"]],[("1","4"),("5","0"),("2","3")])
    def test_independent_pairwise(self):
        keys=list("abcd");n=0
        for vs in itertools.product(["-1/2","0","2"],repeat=4):
            values=dict(zip(keys,map(F,vs)))
            def ss(ids):return sum(((values[a]-values[b])**2 for a,b in itertools.combinations(ids,2)),F(0))/len(ids)
            for mask in range(1,15):
                groups={"a":[k for i,k in enumerate(keys) if mask>>i&1],"b":[k for i,k in enumerate(keys) if not mask>>i&1]}
                q={"schema":"athos.partitiontiles.lesson.v1","title":"Fictional tiles","tiles":dict(zip(keys,vs)),"partitions":[{"id":"one","groups":groups}]}
                result=evaluate(json.dumps(q).encode())["partitions"][0]["native"];within=sum(ss(x) for x in groups.values());total=ss(keys)
                self.assertEqual(F(result["ss_total"]),total);self.assertEqual(F(result["ss_within"]),within);self.assertEqual(F(result["ss_between"]),total-within);n+=1
        self.assertEqual(n,1134)
    def test_bad(self):
        for ids in (["a","a"],["a"],["a","unknown"]):
            o=json.loads((H/"EXAMPLE.json").read_bytes());o["partitions"][0]["groups"]["left"]=ids
            with self.assertRaises(ValueError):evaluate(json.dumps(o).encode())
    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"p.zip";src=H/"EXAMPLE.json";base=[sys.executable,"-B",str(H/"partitiontiles.py")]
            pin=subprocess.check_output(base+["build",str(src),str(out)],text=True).strip()
            self.assertEqual(out.read_bytes(),bundle(src.read_bytes()));self.assertEqual(out.read_bytes(),(H/"EXAMPLE-PACKET.zip").read_bytes())
            subprocess.check_call(base+["verify",str(src),str(out),pin]);out.write_bytes(out.read_bytes()+b"x")
            self.assertEqual(subprocess.run(base+["verify",str(src),str(out),hashlib.sha256(out.read_bytes()).hexdigest()],capture_output=True).returncode,2)
    def test_large_replay_and_shared_limit(self):
        with tempfile.TemporaryDirectory() as d:
            src=H/"STRESS.json";out=Path(d)/"large.zip";base=[sys.executable,"-B",str(H/"partitiontiles.py")]
            self.assertEqual(src.stat().st_size,57918)
            pin=subprocess.check_output(base+["build",str(src),str(out)],text=True).strip()
            self.assertGreater(out.stat().st_size,1048576)
            self.assertLessEqual(out.stat().st_size,partitiontiles.MAX_PACKET)
            subprocess.check_call(base+["verify",str(src),str(out),pin])
            blocked=Path(d)/"blocked.zip"
            with patch.object(partitiontiles,"MAX_PACKET",1024),patch.object(sys,"argv",["partitiontiles.py","build",str(H/"EXAMPLE.json"),str(blocked)]):
                self.assertEqual(partitiontiles.main(),2)
            self.assertFalse(blocked.exists())
if __name__=="__main__":unittest.main()
