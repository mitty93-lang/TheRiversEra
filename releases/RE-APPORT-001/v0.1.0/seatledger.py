# SPDX-License-Identifier: MIT
"""SeatLedger, by Adam Joseph Rivers, Synthicsoft Labs LLC."""
import argparse,csv,heapq,json,re
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from pathlib import Path

CORE=["unit","population"]

def parse(reader):
    checking=reader.fieldnames==CORE+["expected_seats"]
    if reader.fieldnames!=CORE and not checking:
        raise ValueError("expected CSV header unit,population[,expected_seats]")
    pops={}; checks={} if checking else None
    for line,row in enumerate(reader,2):
        if set(row)!=set(reader.fieldnames) or any(row[k] is None for k in reader.fieldnames):
            raise ValueError(f"line {line}: incorrect column count")
        label=row["unit"]
        if not label or not label.isprintable() or label!=label.strip() or label in pops or len(label)>120 or len(pops)>=5000:
            raise ValueError(f"line {line}: invalid or duplicate unit identifier or too many units")
        raw=row["population"]
        if not re.fullmatch(r"[0-9]{1,14}",raw) or int(raw)<1:
            raise ValueError(f"line {line}: population must be a positive integer with at most 14 digits")
        pops[label]=int(raw)
        if checking:
            raw=row["expected_seats"]
            if not re.fullmatch(r"[0-9]{1,5}",raw) or not 1<=int(raw)<=10000:
                raise ValueError(f"line {line}: invalid expected seats")
            checks[label]=int(raw)
    if not pops:
        raise ValueError("no units")
    return pops,checks

def ticket(pop,name,n):
    # Priorities are positive; exact squared ratios have the same order.
    return -F(pop*pop,n*(n-1)),name,n

def rank(item):
    p,name,n=item
    with localcontext() as c:
        c.prec=40
        disp=format((D(-p.numerator)/p.denominator).sqrt(),".9f")
    return {"unit":name,"unit_seat":n,"priority_display":disp}

def allocate(pops,house,expected=None,trace=False):
    if not 1<=len(pops)<=house<=10000:
        raise ValueError("total seats must cover one per unit and cannot exceed 10000")
    queue=[ticket(p,name,2) for name,p in pops.items()]
    heapq.heapify(queue)
    alloc={name:1 for name in pops}
    history=[]; ties=0; last=None
    for number in range(len(pops)+1,house+1):
        item=heapq.heappop(queue)
        tie=bool(queue and queue[0][0]==item[0])
        ties+=tie
        _,name,n=item
        alloc[name]=n
        last=item
        heapq.heappush(queue,ticket(pops[name],name,n+1))
        if trace:
            history.append({"overall_seat":number,"exact_tie_with_other_unit":tie,**rank(item)})
    out={"method":"equal proportions","worksheet_exact_tie_order":"case-sensitive unit label",
         "units":len(pops),"population_sum":sum(pops.values()),"seats":house,
         "exact_ties_among_awarded_choices":ties,"last_priority_award":rank(last) if last else None,
         "next_unawarded_priority":rank(queue[0]),
         "cutoff_tie":bool(last and last[0]==queue[0][0]),
         "allocation":[{"unit":name,"population":pops[name],"seats":alloc[name]} for name in sorted(pops)]}
    if trace: out["priority_trace"]=history
    if expected is not None:
        mismatches=[{"unit":name,"actual":alloc[name],"expected":expected[name]} for name in sorted(pops) if alloc[name]!=expected[name]]
        out["benchmark"]={"matched_units":len(pops)-len(mismatches),"mismatches":mismatches}
    return out

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("table",type=Path)
    p.add_argument("--seats",required=True,type=int)
    p.add_argument("--trace",action="store_true")
    a=p.parse_args(argv)
    try:
        if a.table.stat().st_size>2_000_000:
            raise ValueError("input exceeds 2 MB")
        with a.table.open(encoding="utf-8-sig",newline="") as f:
            pops,expected=parse(csv.DictReader(f,strict=True))
        out=allocate(pops,a.seats,expected,a.trace)
    except (OSError,ValueError,ArithmeticError,csv.Error) as e:
        p.exit(2,f"seatledger: {e}\n")
    print(json.dumps(out,ensure_ascii=True,indent=2))
    return 3 if out.get("benchmark",{}).get("mismatches") else 0

if __name__=="__main__":
    raise SystemExit(main())
