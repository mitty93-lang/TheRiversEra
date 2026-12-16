from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json,subprocess,sys,unittest
from bellflag import solve
HERE=Path(__file__).parent
EX=json.loads((HERE/"EXAMPLE.json").read_text())
PAULI={"I":((1,0),(0,1)),"X":((0,1),(1,0)),"Y":((0,-1j),(1j,0)),"Z":((1,0),(0,-1))}
STATES=[(1,0),(0,1),(1,1),(1,-1),(1,1j),(1,-1j)]

def transition(a,b,k):
    M=PAULI[a];N=PAULI[b];s=STATES[k]
    def mul(D,u):return [sum(v*w for v,w in zip(row,u)) for row in D]
    z=sum(complex(x).conjugate()*y for x,y in zip(s,mul(M,mul(N,s))))
    div=int(sum(abs(u)**2 for u in s))
    return F(int(z.real)**2+int(z.imag)**2,div**2)

TABLE={(a,b,k):transition(a,b,k) for a,b,k in product(PAULI,PAULI,range(6))}
def vector_scores(d,policy):
    return [sum(F(v)*TABLE[policy[i],p,k] for i,row in enumerate(d.values()) for p,v in row.items()) for k in range(6)]
def mean(scores):return sum(scores,F(0))/6

class Qualification(unittest.TestCase):
    def test_exact_flag_gain(self):
        r=solve(EX)
        self.assertEqual([r[k]["mean_pure_state_fidelity"] for k in ("ignore_flag","use_flag")],["2/3","5/6"])
    def test_independent_statevector_policy_grid(self):
        # Each two-flag law contains eight nonnegative weights totaling exactly two equal masses.
        cells=tuple(product(("a","b"),PAULI));count=0
        for i in range(8):
            for j in range(i,8):
                d={f:{} for f in ("a","b")}
                for k in (i,j):f,p=cells[k];d[f][p]=str(F(d[f].get(p,0))+F(1,2))
                r=solve(d)
                for key,policies in [("ignore_flag",[(p,p) for p in PAULI]),("use_flag",list(product(PAULI,repeat=2)))]:
                    record=r[key];p=tuple(record["corrections"][f] for f in d)
                    actual=vector_scores(d,p)
                    self.assertEqual(F(record["mean_pure_state_fidelity"]),max(mean(vector_scores(d,l)) for l in policies))
                    self.assertEqual(F(record["worst_pure_state_fidelity_for_selected_policy"]),min(actual))
                    self.assertEqual(F(record["mean_pure_state_fidelity"]),mean(actual))
                count+=1
        self.assertEqual(count,36)
    def test_flag_does_not_help_independent_noise(self):
        r=solve({"a":{"Y":"1/4","Z":"1/4"},"b":{"Y":"1/4","Z":"1/4"}})
        self.assertEqual(r["ignore_flag"]["mean_pure_state_fidelity"],r["use_flag"]["mean_pure_state_fidelity"])
    def test_bad_joint_mass(self):
        with self.assertRaises(ValueError):solve({"a":{"X":"1/2"}})
    def test_actual_cli(self):
        p=subprocess.run([sys.executable,"-B","-I",str(HERE/"bellflag.py"),str(HERE/"EXAMPLE.json")],capture_output=True,check=True)
        self.assertEqual(p.stdout,(HERE/"EXAMPLE-RESULT.json").read_bytes())
