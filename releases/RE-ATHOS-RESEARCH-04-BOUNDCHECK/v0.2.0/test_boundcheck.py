from fractions import Fraction as F
from itertools import product
from pathlib import Path
import subprocess,sys,unittest
from boundcheck import evaluate
R=Path(__file__).resolve().parent
def case(a,b,op):
 return dict(inputs=dict(a=list(map(str,a)),b=list(map(str,b))),steps=[dict(name='result',left='a',right='b',op=op)])
class Tests(unittest.TestCase):
 def test_corner_oracle(self):
  for x,y in product(((-4,-2),(-3,2),(2,4)),repeat=2):
   for op,fn in [('add',lambda a,b:a+b),('subtract',lambda a,b:a-b),('multiply',lambda a,b:a*b),('divide',lambda a,b:a/b)]:
    if op=='divide'and y[0]<=0<=y[1]:continue
    data=[fn(F(a),F(b))for a,b in product(x,y)]
    r=evaluate(case(x,y,op))['steps'][0]
    self.assertEqual((F(r['lower']),F(r['upper'])),(min(data),max(data)))
 def test_exact_decimal(self):
  r=evaluate(case(('1.95','2.05'),('3.8','4.2'),'multiply'))['steps'][0]
  self.assertEqual((r['lower'],r['upper']),('741/100','861/100'))
 def test_dependency_inflation_is_explicit(self):
  r=evaluate(dict(inputs={'a':['1','2']},steps=[dict(name='diff',op='subtract',left='a',right='a')]))
  self.assertEqual(r['steps'][0],dict(name='diff',lower='-1',upper='1'))
 def test_bad_references_and_zero(self):
  with self.assertRaises(ValueError):evaluate(case((1,2),(0,2),'divide'))
  with self.assertRaises(ValueError):evaluate(case((3,2),(1,2),'multiply'))
  with self.assertRaises(ValueError):evaluate(case((1,2),(1,2),'power'))
 def test_precision_growth_guard(self):
  d=dict(inputs={'a':['1000000','1000000']},steps=[])
  for i in range(10):
   last=f's{i-1}' if i else 'a';d['steps'].append(dict(name=f's{i}',op='multiply',left=last,right=last))
  with self.assertRaisesRegex(ValueError,'256-bit'):evaluate(d)
 def test_cli(self):
  c=[sys.executable,str(R/'boundcheck.py')]
  r=subprocess.run(c+[str(R/'example.json')],check=True,capture_output=True);self.assertEqual(r.stdout,(R/'EXPECTED.json').read_bytes())
  r=subprocess.run(c+[str(R/'missing')],capture_output=True);self.assertEqual((r.returncode,r.stdout),(2,b''))
