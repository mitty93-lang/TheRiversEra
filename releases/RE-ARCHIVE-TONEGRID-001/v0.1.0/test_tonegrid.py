import unittest,itertools,random,tempfile,subprocess,sys
from pathlib import Path
from tonegrid import *
from reference import metrics
class Test(unittest.TestCase):
    def test_reference(self):
        count=0
        for flat in itertools.product(range(2),repeat=4):
            g=[list(flat[:2]),list(flat[2:])]
            for other in itertools.product(range(2),repeat=4):
                h=[list(other[:2]),list(other[2:])]
                raw=canonical({"schema":SCHEMA,"cases":[{"id":"case-oracle","maxval":1,"left":g,"right":h}]})
                r=analyze(raw)["cases"][0]
                a,ha,ah,av=metrics(flat,2,2,1);b,hb,bh,bv=metrics(other,2,2,1)
                self.assertEqual(r["left"]["native"]["histogram_16"],ha)
                self.assertEqual(r["left"]["horizontal_neighbor_absolute_sum"],ah);self.assertEqual(r["left"]["vertical_neighbor_absolute_sum"],av)
                self.assertEqual(r["right"]["horizontal_neighbor_absolute_sum"],bh);self.assertEqual(r["right"]["vertical_neighbor_absolute_sum"],bv)
                c=r["comparison"];self.assertEqual(c["coarse_histogram_equal"],ha==hb);self.assertEqual(c["exact_frequency_equal"],a==b)
                self.assertEqual(c["identical_arrangement"],flat==other)
                self.assertEqual(c["absolute_difference_sum"],sum(abs(x-y) for x,y in zip(flat,other)))
                count+=1
        self.assertEqual(count,256)
        rng=random.Random(79)
        for k in range(180):
            m=[15,255,256,65535][k%4];w=k%8+1;h=k%5+1
            flat=[rng.randrange(m+1) for _ in range(w*h)];g=[flat[i*w:(i+1)*w] for i in range(h)]
            a,ha,x,y=metrics(flat,w,h,m);r=describe(g,m)
            self.assertEqual(r["native"]["histogram_16"],ha)
            self.assertEqual(r["exact_frequencies"],{str(i):v for i,v in a.items()})
            self.assertEqual((r["horizontal_neighbor_absolute_sum"],r["vertical_neighbor_absolute_sum"]),(x,y))
            self.assertEqual(r["native"]["bytes_per_sample"],1 if m<256 else 2)
    def test_examples(self):
        c=analyze(Path("EXAMPLE.json").read_bytes())["cases"]
        self.assertTrue(c[0]["comparison"]["exact_frequency_equal"]);self.assertFalse(c[0]["comparison"]["identical_arrangement"])
        self.assertTrue(c[1]["comparison"]["coarse_histogram_equal"]);self.assertFalse(c[1]["comparison"]["exact_frequency_equal"])
        self.assertTrue(c[2]["comparison"]["identical_arrangement"])
    def test_invalid(self):
        for raw in (b'{"schema":1,"schema":2}',b'\xff',b'{}',b' '*32769):
            with self.assertRaises(ValueError):analyze(raw)
        for key,val in (("left",[[0],[0,1]]),("left",[[True,0],[0,1]]),("left",[[0,16],[0,1]]),("right",[[0]]),("maxval",65536),("maxval",0)):
            o=json.loads(Path("EXAMPLE.json").read_bytes());o["cases"][0][key]=val
            with self.assertRaises(ValueError):analyze(canonical(o))
    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"report.json"
            def call(*a):return subprocess.run([sys.executable,"-B","tonegrid.py",*map(str,a)],capture_output=True)
            r=call("study","EXAMPLE.json",out);self.assertEqual(r.returncode,0,r.stderr);pin=r.stdout.decode().strip()
            self.assertEqual(call("verify",out,pin).returncode,0);self.assertEqual(call("study","EXAMPLE.json",out).returncode,2)
            obj=json.loads(out.read_bytes());obj["cases"][0]["comparison"]["changed_count"]=0;out.write_bytes(canonical(obj))
            self.assertEqual(call("verify",out,sha(out.read_bytes())).returncode,2)
    def test_optimized_package_omission(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"broken.zip";code="import package; package.NAMES=tuple(x for x in package.NAMES if x!='tonegrid.py'); package.build(__import__('pathlib').Path("+repr(str(out))+"))"
            r=subprocess.run([sys.executable,"-OB","-c",code],capture_output=True)
            self.assertNotEqual(r.returncode,0);self.assertFalse(out.exists())
if __name__=="__main__":unittest.main()
