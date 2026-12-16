import itertools as it
from fractions import Fraction as F
from pathlib import Path
import json,subprocess,sys,unittest
from bellframebudget import solve
HERE=Path(__file__).parent
EX=json.loads((HERE/"EXAMPLE.json").read_text())
M={"I":((1,0),(0,1)),"X":((0,1),(1,0)),"Z":((1,0),(0,-1)),"Y":((0,-1j),(1j,0))}
S=[(1,0),(0,1),(1,1),(1,-1),(1,1j),(1,-1j)]
def act(seq,s):
    for k in seq:s=tuple(sum(a*b for a,b in zip(row,s)) for row in M[k])
    return s
def overlap(seq):
    out=[]
    for s in S:
        z=sum(complex(a).conjugate()*b for a,b in zip(s,act(seq,s)))
        out.append(F(int(z.real)**2+int(z.imag)**2,sum(int(abs(a))**2 for a in s)**2))
    return out
def key(x,y):
    for d in M:
        if overlap((x,y,d))==[1]*6:return d
U={(x,y):key(x,y) for x,y in it.product(M,repeat=2)}
V={p:sum(overlap(p))/6 for p in it.product(M,repeat=3)}
def law(A,B):
    return {k:{str(i):{p:str(F(n,sum(map(sum,rs)))) for p,n in zip(M,row)} for i,row in enumerate(rs)}
            for k,rs in (("left",A),("right",B))}
def direct(s):
    per=[]
    for row in s["left"].values():
        columns=[{c:sum(F(x)*F(y)*V[p,q,c] for p,x in row.items() for q,y in b.items()) for c in M}
                 for b in s["right"].values()]
        per.append([(U[x,y],columns[0][x]+columns[1][y]) for x,y in it.product(M,repeat=2)])
    scores=[F(0)]*3
    for plan in it.product(*per):
        k=len({x for x,_ in plan})
        v=sum(q for _,q in plan)
        for i in range(k-1,3):scores[i]=max(scores[i],v)
    return scores
class Qualification(unittest.TestCase):
    def test_golden(self):
        actual=solve(EX)
        self.assertEqual([F(x["identity"]) for x in actual],[F(315,1120),F(318,1120),F(319,1120)])
        self.assertEqual([F(x["mean_fidelity"]) for x in actual],direct(EX))
    def test_matrix_and_complete_table_oracle(self):
        for z in range(18):
            A=[[1+(z*j+i+j*j)%7 for j in range(4)] for i in (1,3,5)]
            B=[[1+(z+j*i+j*j)%8 for j in range(4)] for i in (2,5)]
            s=law(A,B)
            self.assertEqual([F(x["mean_fidelity"]) for x in solve(s)],direct(s))
    def test_extracted_cli(self):
        p=subprocess.run([sys.executable,"-B","-I",str(HERE/"bellframebudget.py"),str(HERE/"EXAMPLE.json")],capture_output=True,check=True)
        self.assertEqual(p.stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
