"""Audit measured graph-paper outlines against exact area and grid references."""
import argparse,csv,hashlib,io,json,re,sys
from fractions import Fraction as F
from pathlib import Path
from planar import measure,value,unique
from lattice import solve as count
KEY=re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}\Z")
def scan_grid(points):
    lo,hi=min(p[0] for p in points),max(p[0] for p in points)
    bot,top=min(p[1] for p in points),max(p[1] for p in points)
    if (hi-lo+1)*(top-bot+1)*len(points)>250000:
        return None
    edges=list(zip(points,points[1:]+points[:1]))
    spin=1 if sum(a[0]*b[1]-a[1]*b[0] for a,b in edges)>0 else -1
    boundary=interior=0
    for x in range(lo,hi+1):
        for y in range(bot,top+1):
            signs=[spin*((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0])) for a,b in edges]
            if min(signs)>0:interior+=1
            elif min(signs)==0:boundary+=1
    return interior,boundary

def survey(raw):
    spec=json.loads(raw,object_pairs_hook=unique)
    if type(spec) is not dict or set(spec)!={"unit","unit_per_grid_step","allowed_area_error","outlines"}:
        raise ValueError("expected grid survey declaration")
    unit=spec["unit"]; scale=value(spec["unit_per_grid_step"]); tolerance=value(spec["allowed_area_error"]); outlines=spec["outlines"]
    if type(unit) is not str or not re.fullmatch(r"[A-Za-z]{1,16}",unit) or scale<=0 or tolerance<0 or type(outlines) is not list or not 1<=len(outlines)<=100:
        raise ValueError("invalid common scale, tolerance or outline count")
    result=[];seen=set()
    for item in outlines:
        if type(item) is not dict or set(item)!={"id","vertices","recorded_area","integer_grid_audit"} or type(item["id"]) is not str or not KEY.fullmatch(item["id"]) or item["id"] in seen or type(item["integer_grid_audit"]) is not bool:
            raise ValueError("invalid or duplicate survey item")
        seen.add(item["id"]);out=measure({"unit":"grid","vertices":item["vertices"]})
        expected=F(out["area_exact"])*scale**2
        observed=value(item["recorded_area"])
        if observed<0:raise ValueError("recorded area cannot be negative")
        discrepancy=observed-expected; crosscheck=None; reasons=[]
        if abs(discrepancy)>tolerance:reasons.append("recorded_area_outside_tolerance")
        if item["integer_grid_audit"]:
            points=[[value(a) for a in row] for row in item["vertices"]]
            if any(v.denominator!=1 for row in points for v in row):
                reasons.append("integer_grid_not_applicable")
            else:
                p_integer=[[int(a) for a in row] for row in points]
                try:g=count(p_integer)
                except ValueError:reasons.append("convex_integer_grid_not_applicable")
                else:
                    counted=scan_grid(p_integer)
                    if counted is None:
                        interior,boundary=g["interior"],g["boundary"]
                        method="formula_consistency_only"
                    else:
                        interior,boundary=counted
                        method="independent_half_plane_enumeration"
                        if counted!=(g["interior"],g["boundary"]):reasons.append("grid_counts_disagree")
                    pick=F(interior)+F(boundary,2)-1
                    crosscheck={"boundary_points":boundary,"interior_points":interior,"method":method,"grid_area_equal":pick==F(out["area_exact"])}
                    if not crosscheck["grid_area_equal"]:reasons.append("grid_methods_disagree")
        result.append({"id":item["id"],"computed_area":str(expected),"recorded_area":str(observed),"signed_area_difference":str(discrepancy),"scaled_centroid":[str(scale*F(k)) for k in out["centroid_exact"]],"grid_audit":crosscheck,"issues":reasons})
    return {"manifest_sha256":hashlib.sha256(raw).hexdigest(),"area_unit":unit+"^2","review_count":sum(bool(r["issues"]) for r in result),"outlines":result}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("manifest",type=Path);p.add_argument("--csv",action="store_true");a=p.parse_args()
    try:
        with a.manifest.open("rb") as f:raw=f.read((1<<20)+1)
        if len(raw)>1<<20:raise ValueError("input exceeds 1 MiB")
        r=survey(raw)
        if a.csv:
            s=io.StringIO(newline="");w=csv.writer(s,lineterminator="\n");w.writerow(("id","area_unit","computed","recorded","difference","issues"))
            w.writerows((q["id"],r["area_unit"],q["computed_area"],q["recorded_area"],q["signed_area_difference"],";".join(q["issues"])) for q in r["outlines"]);sys.stdout.write(s.getvalue())
        else:print(json.dumps(r,indent=2))
        return int(bool(r["review_count"]))
    except (OSError,ValueError,TypeError,RecursionError) as e:
        print("invalid grid survey: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
