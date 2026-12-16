"""Sharp second moment under a disconnected support and known branch mass."""
from fractions import Fraction as F
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cubicorbit import q

def solve(s):
    L,R,w,m=(q(s[k]) for k in ("left_cap","right_floor","high_mass","mean"))
    if not 0<=L<R<=1 or not 0<=w<=1 or not 0<=m<=1:raise ValueError("invalid gap or moments")
    a=max(w*R,m-(1-w)*L); b=min(w,m)
    if a>b:return {"status":"mean_infeasible"}
    def left_right(h,endpoint_mix):
        pieces=[]
        for mass,total,low,high in ((1-w,m-h,F(0),L),(w,h,R,F(1))):
            if not mass:continue
            x=total/mass
            if endpoint_mix and low<high:
                p=(x-low)/(high-low)
                pieces.extend(((low,mass*(1-p)),(high,mass*p)))
            else:pieces.append((x,mass))
        return {x:y for x,y in pieces if y}
    lo_law=left_right(min(b,max(a,w*m)),False);hi_law=left_right(b,True)
    def v(law):return sum(x*x*z for x,z in law.items())
    low,high=v(lo_law),v(hi_law)
    def encode(law):return [[str(x),str(z)] for x,z in sorted(law.items()) if z]
    result={"status":"moment_envelope","second_moment_interval":[str(low),str(high)],
            "minimum_law":encode(lo_law),"maximum_law":encode(hi_law)}
    if "target_second_moment" in s:
        target=q(s["target_second_moment"])
        if not low<=target<=high:return dict(result,target_status="outside_envelope")
        t=(target-low)/(high-low) if high!=low else F(0)
        law={x:(1-t)*lo_law.get(x,0)+t*hi_law.get(x,0) for x in set(lo_law)|set(hi_law)}
        result.update(target_status="attained",target_law=encode(law))
    return result

def main():
    try:
        if len(sys.argv)!=2:raise ValueError("supply JSON path")
        with Path(sys.argv[1]).open("rb") as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError("input too large")
        print(json.dumps(solve(json.loads(raw)),indent=2,sort_keys=True));return 0
    except (ValueError,KeyError,TypeError,OSError,RecursionError) as e:
        print(f"orbitgapmass: {e}",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
