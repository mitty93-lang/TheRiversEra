import unittest,json,tempfile,random,subprocess,sys,hashlib
from pathlib import Path
from fractions import Fraction as F
from measurepath import evaluate,canonical,digest,build_report
import reference
HERE=Path(__file__).resolve().parent
def study(prep,plans,obs,n=1):
    return {"schema":"measurepath.study.v1","qubits":n,"preparation":prep,"plans":plans,"observables":obs}
def plan(name,ops,post=None):return {"name":name,"operations":ops,"postselect":post or {}}
def m(word,label):return {"measure":word,"label":label}
def g(gate,q):return {"gate":gate,"qubit":q}
def rho_from(report):return [[complex(float(F(x[0])),float(F(x[1]))) for x in row] for row in report["density_matrix"]]
class Cases(unittest.TestCase):
    def test_noncommutation(self):
        v=study([{"product":["+"],"weight":1}],[plan("X_then_Z",[m("X","x"),m("Z","z")]),plan("Z_then_X",[m("Z","z"),m("X","x")])],["X","Z"])
        a,b=evaluate(v)["plans"];self.assertEqual([x["probability"] for x in a["branches"]],["1/2","1/2","0","0"]);self.assertEqual([x["probability"] for x in b["branches"]],["1/4"]*4)
    def test_bell_commuting_stabilizers_and_nonlocal_disturbance(self):
        v=study([{"bell":"phi+","weight":1}],[plan("commute",[m("XX","xx"),m("ZZ","zz")]),plan("local",[m("ZI","z")])],["XX","ZZ"],2);a,b=evaluate(v)["plans"]
        self.assertEqual(a["nonselective"]["expectations"],{"XX":"1","ZZ":"1"});self.assertEqual(a["branches"][0]["probability"],"1")
        self.assertEqual(b["nonselective"]["expectations"],{"XX":"0","ZZ":"1"});self.assertEqual(b["nonselective"]["purity"],"1/2")
    def test_postselection_zero_and_conditioned(self):
        v=study([{"product":["0"],"weight":1}],[plan("zero",[m("Z","z")],{"z":-1}),plan("selected",[m("X","x")],{"x":1})],["Z","X"])
        a,b=evaluate(v)["plans"];self.assertEqual(a["postselection"]["probability"],"0");self.assertIsNone(a["postselection"]["conditional"]);self.assertEqual(b["postselection"]["probability"],"1/2");self.assertEqual(b["postselection"]["conditional"]["expectations"]["X"],"1")
    def test_y_and_s_exact(self):
        v=study([{"product":["+"],"weight":1}],[plan("S_then_Y",[g("S",0),m("Y","y")])],["Y","X"])
        a=evaluate(v)["plans"][0];self.assertEqual(a["branches"][0]["probability"],"1");self.assertEqual(a["nonselective"]["expectations"]["Y"],"1")
    def test_h_cnot_prepares_bell(self):
        v=study([{"product":["0","0"],"weight":1}],[plan("entangled",[g("H",0),{"gate":"CNOT","control":0,"target":1},m("XX","xx")])],["XX","ZZ"],2);a=evaluate(v)["plans"][0]
        self.assertEqual(a["nonselective"]["expectations"],{"XX":"1","ZZ":"1"})
    def test_independent_statevector_reference(self):
        rng=random.Random(20261224);compared=0
        for n in (1,2):
            for case in range(96):
                prep=[{"product":[rng.choice(["0","1","+","-","+i","-i"]) for _ in range(n)],"weight":"2/3"},{"product":[rng.choice(["0","1","+","-","+i","-i"]) for _ in range(n)],"weight":"1/3"}]
                if n==2 and case%3==0:prep[1]={"bell":rng.choice(["phi+","phi-","psi+","psi-"]),"weight":"1/3"}
                obs=["X","Y","Z"] if n==1 else ["XI","IY","ZZ","XX","YZ"]
                ops=[]
                for k in range(3):
                    if n==2 and rng.randrange(4)==0:ops.append({"gate":"CNOT","control":k%2,"target":1-k%2})
                    else:ops.append(g(rng.choice(["I","X","Y","Z","H","S"]),rng.randrange(n)))
                    ops.append(m(rng.choice(obs),"m"+str(k)))
                p=plan("fixture",ops,{"m0":1,"m2":-1});v=study(prep,[p],obs,n);actual=evaluate(v)["plans"][0];expected=reference.report(v,p)
                total=[[0j]*(1<<n) for _ in range(1<<n)]
                for b in actual["branches"]:
                    k=tuple(b["record"][x] for x in ("m0","m1","m2"));mass,rho=expected[k];self.assertAlmostEqual(float(F(b["probability"])),mass,places=11)
                    for i in range(1<<n):
                        for j in range(1<<n):total[i][j]+=rho[i][j]
                    if mass>1e-11:
                        self.assertIsNotNone(b["conditional"]);z=rho_from(b["conditional"])
                        for i in range(1<<n):
                            for j in range(1<<n):self.assertAlmostEqual(abs(z[i][j]-rho[i][j]/mass),0,places=10)
                    else:self.assertIsNone(b["conditional"])
                    compared+=1
                state=rho_from(actual["nonselective"])
                # Independent trace/purity checks directly on the reference density.
                def ref_exp(rho,word):
                    value=0j
                    for j in range(len(rho)):
                        e=[0j]*len(rho);e[j]=1;Pcol=reference.pauli(e,word)
                        value+=sum(rho[j][i]*Pcol[i] for i in range(len(rho)))
                    return value.real
                for word in obs:self.assertAlmostEqual(float(F(actual["nonselective"]["expectations"][word])),ref_exp(total,word),places=10)
                pur=sum(abs(total[i][j])**2 for i in range(len(total)) for j in range(len(total)))
                self.assertAlmostEqual(float(F(actual["nonselective"]["purity"])),pur,places=10)
                selected=[rho for k,(mass,rho) in expected.items() if k[0]==1 and k[2]==-1]
                joint_mass=sum(mass for k,(mass,rho) in expected.items() if k[0]==1 and k[2]==-1)
                self.assertAlmostEqual(float(F(actual["postselection"]["probability"])),joint_mass,places=10)
                if joint_mass>1e-11:
                    conditional=rho_from(actual["postselection"]["conditional"])
                    for i in range(len(total)):
                        for j in range(len(total)):self.assertAlmostEqual(abs(conditional[i][j]-sum(rr[i][j] for rr in selected)/joint_mass),0,places=10)
                else:self.assertIsNone(actual["postselection"]["conditional"])
                for i in range(1<<n):
                    for j in range(1<<n):self.assertAlmostEqual(abs(state[i][j]-total[i][j]),0,places=10)
        self.assertEqual(compared,1536)
    def test_unsupported_or_malformed(self):
        v=study([{"product":["0"],"weight":1}],[plan("p",[m("Z","a")])],["Z"])
        bad=[{**v,"qubits":True},{**v,"observables":["I"]},{**v,"preparation":[{"product":["0"],"weight":"1/2"}]},{**v,"plans":[plan("p",[m("Z","a"),m("X","a")])]},{**v,"plans":[plan("p",[m("Z","a")],{"x":1})]},{**v,"plans":[plan("p",[m("Z","a"),{"gate":"eval","qubit":0}])]}]
        for x in bad:
            with self.assertRaises(ValueError):evaluate(x)
    def test_native_cli_exact_replay_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as td:
            d=Path(td);report=d/"report.json";src=HERE/"EXAMPLE.json"
            run=lambda *a:subprocess.run([sys.executable,"-B",str(HERE/"measurepath.py"),*map(str,a)],capture_output=True,text=True)
            r=run("study",src,report);self.assertEqual(r.returncode,0,r.stderr);pin=json.loads(r.stdout)["report_sha256"];raw=report.read_bytes();self.assertEqual(pin,digest(raw))
            self.assertEqual(run("verify",report,pin).returncode,0);self.assertIn("Retained mass",run("show",report,pin).stdout)
            self.assertEqual(run("study",src,report).returncode,2);self.assertEqual(report.read_bytes(),raw)
            altered=json.loads(raw);altered["plans"][0]["branches"][0]["probability"]="0";bad=d/"bad.json";bad.write_bytes(canonical(altered));self.assertEqual(run("verify",bad,digest(bad.read_bytes())).returncode,2)
            altered=json.loads(raw);altered["input_sha256"]="0"*64;bad.write_bytes(canonical(altered));self.assertEqual(run("verify",bad,digest(bad.read_bytes())).returncode,2)
            malformed=d/"invalid.json";malformed.write_text('{"schema":"a","schema":"b"}');self.assertEqual(run("study",malformed,d/"no.json").returncode,2);self.assertFalse((d/"no.json").exists())
if __name__=="__main__":unittest.main()
