import json,random,subprocess,sys,tempfile,unittest
from fractions import Fraction
from pathlib import Path
from sampleslate import GroupRandom,allocate,read_population,run,sample_group
ROOT=Path(__file__).resolve().parent
class SampleTests(unittest.TestCase):
    def setUp(self):
        self.raw=(ROOT/"example.csv").read_text()
        self.groups=read_population(self.raw)
    def cli(self,*args):
        return subprocess.run([sys.executable,"-B",str(ROOT/"sampleslate.py"),*map(str,args)],capture_output=True,text=True)
    def test_sample_and_reference_quota(self):
        r=run(self.groups,7,1,42)
        self.assertEqual(r["population"],16)
        self.assertEqual(r["sample"],7)
        self.assertEqual([(x["stratum"],x["sample"],x["inclusion_probability_design_exact"]) for x in r["strata"]],
                         [("Central",4,"4/9"),("North",2,"2/5"),("South",1,"1/2")])
        self.assertEqual(r["strata"][0]["base_weight_design_exact"],"9/4")
        self.assertEqual(len({x["id"] for x in r["selected"]}),7)
    def test_proportions_and_ties(self):
        self.assertEqual(allocate({"b":1,"a":1,"z":1},1,0),{"a":1,"b":0,"z":0})
        self.assertEqual(allocate({"Large":70,"Small":30},20,0),{"Large":14,"Small":6})
    def test_proportional_allocation_against_fraction_reference(self):
        rand=random.Random(112934)
        for i in range(150):
            sizes={chr(97+j):rand.randrange(1,13) for j in range(rand.randrange(1,18))}
            each=rand.randrange(4)
            base={k:min(each,v) for k,v in sizes.items()}
            free={k:sizes[k]-q for k,q in base.items()}
            total=sum(sizes.values());n=rand.randrange(max(sum(base.values()),1),total+1)
            if sum(free.values()):
                remain=n-sum(base.values())
                ideal={k:Fraction(size*remain,sum(free.values()))+base[k] for k,size in free.items()}
                result={k:int(v) for k,v in ideal.items()}
                tie=sorted(ideal,key=lambda k:(int(ideal[k])-ideal[k],k))
                for k in tie[:n-sum(result.values())]:result[k]+=1
            else:
                result=base
            self.assertEqual(allocate(sizes,n,each),result,i)
    def test_low_budget_checks(self):
        with self.assertRaisesRegex(ValueError,"reservations"):run(self.groups,2,1,1)
        with self.assertRaisesRegex(ValueError,"population size"):run(self.groups,17,0,1)
        with self.assertRaisesRegex(ValueError,"seed"):run(self.groups,1,0,-1)
    def test_full_roster_and_uncovered_groups(self):
        full=run(self.groups,16,60,0)
        self.assertEqual(len(full["selected"]),16)
        self.assertEqual(full["zero_sample_strata"],[])
        self.assertEqual({s["base_weight_design_exact"] for s in full["strata"]},{"1"})
        tiny=run(self.groups,1,0,1)
        self.assertEqual(tiny["zero_sample_strata"],["North","South"])
        self.assertIsNone(tiny["strata"][1]["base_weight_design_exact"])
    def test_row_order_canonical_and_no_duplicate_across_groups(self):
        lines=self.raw.splitlines()
        reordered=lines[0]+"\n"+"\n".join(reversed(lines[1:]))+"\n"
        self.assertEqual(run(self.groups,7,1,42),run(read_population(reordered),7,1,42))
        with self.assertRaisesRegex(ValueError,"duplicate id"):
            read_population(self.raw+"Central-01,North\n")
    def test_reject_bad_labels_and_headers(self):
        for text in ("id,stratum\n","id,stratum\n A,B\n","id,stratum\nA,B,C\n","unit,stratum\nA,B\n"):
            with self.subTest(text=text),self.assertRaises(ValueError):read_population(text)
    def test_prng_range_and_repeatability(self):
        a=GroupRandom(12,"g");b=GroupRandom(12,"g")
        first=[a.below(19) for _ in range(50)]
        self.assertEqual(first,[b.below(19) for _ in range(50)])
        self.assertTrue(all(0<=x<19 for x in first))
        records=list(map(str,range(40)))
        results={tuple(sample_group(records,8,GroupRandom(seed,"g"))) for seed in range(12)}
        self.assertEqual(len(results),12)
        self.assertTrue(all(len(set(r))==8 for r in results))
    def test_file_limits(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d,"too-big.csv");f.write_bytes(b"x"*4000001)
            probe=self.cli(f,"--size","1","--seed","5")
            self.assertEqual(probe.returncode,2)
            self.assertIn("4 MB",probe.stderr)
    def test_real_cli_and_allocation_only(self):
        args=(ROOT/"example.csv","--size",7,"--min-per-stratum",1,"--seed",42)
        p=self.cli(*args)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual(p.stdout,(ROOT/"EXAMPLE-RESULT.json").read_text())
        p=self.cli(*args,"--allocation-only")
        self.assertNotIn("selected",json.loads(p.stdout))
        self.assertNotIn("Central-01",p.stdout)
    def test_large_roster_boundary(self):
        raw="id,stratum\n"+"".join(f"R{i:05},G{i%100:02}\n" for i in range(50000))
        groups=read_population(raw)
        r=run(groups,1000,5,42)
        self.assertEqual((r["population"],r["sample"],len(r["strata"])),(50000,1000,100))
        self.assertEqual({x["sample"] for x in r["strata"]},{10})
        with self.assertRaisesRegex(ValueError,"limit"):
            read_population(raw+"overflow,extra\n")

