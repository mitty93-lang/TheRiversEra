"""PlanarSheet exact geometry workbook: a bounded set of explicit mathematical queries."""
import argparse,hashlib,json,sys
from pathlib import Path
from planar import measure,unique
from planar_moments import moments
import planar_affine,planar_clip,planar_components,planar_concave_overlap,planar_coverage,planar_gap,planar_hausdorff,planar_holes,planar_hull_gap,planar_intersection,planar_minkowski,planar_partition,planar_perimeter,planar_region_overlap,planar_spread,planar_union
OPERATIONS={"area":measure,"moments":moments,"holes":planar_holes.solve,"affine":planar_affine.solve,"components":planar_components.solve,"clip":planar_clip.solve,"intersection":planar_intersection.solve,"union":planar_union.solve,"gap":planar_gap.solve,"hausdorff":planar_hausdorff.solve,"minkowski":planar_minkowski.solve,"partition":planar_partition.solve,"concave-overlap":planar_concave_overlap.solve,"region-overlap":planar_region_overlap.solve,"coverage":planar_coverage.solve,"spread":planar_spread.solve,"perimeter":planar_perimeter.solve,"hull-gap":planar_hull_gap.solve}
def solve(book):
    if type(book)is not dict or set(book)!={"queries"} or type(book["queries"])is not list or not 1<=len(book["queries"])<=32:raise ValueError("expected one to 32 queries")
    out=[];seen=set()
    for q in book["queries"]:
        if type(q)is not dict or set(q)!={"id","operation","input"} or type(q["id"])is not str or not 1<=len(q["id"])<=64 or q["id"] in seen or type(q["operation"])is not str or q["operation"] not in OPERATIONS:raise ValueError("invalid query")
        seen.add(q["id"])
        result=OPERATIONS[q["operation"]](q["input"])
        out.append({"id":q["id"],"operation":q["operation"],"result":result})
    return {"schema":"athos.planarsheet.workbook.v1","results":out}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("workbook",type=Path);p.add_argument("--verify",type=Path);a=p.parse_args()
    try:
        with a.workbook.open("rb") as f:b=f.read(65537)
        if len(b)>65536:raise ValueError("worksheet exceeds 64 KiB")
        result=solve(json.loads(b,object_pairs_hook=unique));result["input_sha256"]=hashlib.sha256(b).hexdigest()
        out=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
        if a.verify:
            with a.verify.open("rb") as f:prior=f.read(2_000_001)
            if prior!=out:raise ValueError("exact workbook result differs")
            out=(json.dumps({"verified":True,"report_sha256":hashlib.sha256(out).hexdigest()},sort_keys=True)+"\n").encode()
        sys.stdout.buffer.write(out)
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
