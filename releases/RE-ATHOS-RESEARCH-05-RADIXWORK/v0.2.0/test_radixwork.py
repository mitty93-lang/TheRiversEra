import json,subprocess,sys,unittest
from fractions import Fraction as F
from radixwork import expand
def ex(x,b=10,m=100):return expand(dict(fraction=x,base=b,max_digits=m))
def restore(x):
    b=x["base"];p=x["prefix"];r=x["repeat"];n=F(int(x["integer"],b))
    if p:n+=F(int(p,b),b**len(p))
    if r:n+=F(int(r,b),b**len(p)*(b**len(r)-1))
    if x["status"]=="truncated":n+=F(x["tail_remainder"],x["tail_denominator"]*b**len(p))
    return -n if x["sign"]=="-" else n
class Tests(unittest.TestCase):
    def test_examples(self):
        x=ex("1/28");self.assertEqual((x["prefix"],x["repeat"]),("03","571428"))
        self.assertEqual((ex("1/4",2)["prefix"],ex("1/4",2)["status"]),("01","terminating"))
    def test_truncation(self):
        x=ex("-4/7",10,2)
        self.assertEqual((x["status"],x["prefix"],x["repeat"]),("truncated","57",""))
        self.assertEqual(restore(x),F(-4,7))
    def test_oracle(self):
        for b in (2,3,7,10,16,36):
            for den in range(1,40):
                for num in (-11,0,5):
                    x=ex(f"{num}/{den}",b,10)
                    self.assertEqual(restore(x),F(num,den))
    def test_boundary_period(self):
        self.assertEqual(ex("1/3",10,1)["status"],"repeating")
        self.assertEqual(ex("4",16,0)["integer"],"4")
        self.assertEqual(ex("31/2",16)["integer"],"F")
    def test_reject(self):
        for a in (("3/0",10,1),("3",True,1),("1.0",10,1),("3",10,-1)):
            with self.assertRaises(ValueError):ex(*a)
    def test_cli(self):
        r=subprocess.run([sys.executable,"radixwork.py","example.json"],check=True,capture_output=True,text=True)
        self.assertEqual(json.loads(r.stdout)["repeat"],"571428")
