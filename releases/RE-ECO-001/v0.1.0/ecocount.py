# SPDX-License-Identifier: MIT
"""EcoCount, by Adam Joseph Rivers, Synthicsoft Labs LLC."""
import argparse
from collections import Counter
import csv
import json
from math import exp,expm1,fsum,log,log1p
from pathlib import Path
import re

HEADER=("sample","taxon","count")
WORK_CAP=3_000_000

def parse(reader):
    if reader.fieldnames!=list(HEADER):
        raise ValueError("expected CSV header sample,taxon,count")
    groups={}
    for line,row in enumerate(reader,2):
        if line>30001 or set(row)!=set(HEADER) or any(row[k] is None for k in HEADER):
            raise ValueError(f"line {line}: wrong column count or row limit exceeded")
        sample,taxon,value=(row[k] for k in HEADER)
        if any(not k or len(k)>120 or not k.isprintable() for k in (sample,taxon)):
            raise ValueError(f"line {line}: invalid sample or taxon label")
        if not re.fullmatch(r"[0-9]{1,9}",value):
            raise ValueError(f"line {line}: counts must be integer observations in [0,999999999]")
        group=groups.setdefault(sample,{})
        if taxon in group:
            raise ValueError(f"line {line}: duplicate sample–taxon pair")
        group[taxon]=int(value)
    if not groups:
        raise ValueError("no samples")
    return {s:tuple(n for n in x.values() if n) for s,x in groups.items()}

def present(n,k,m):
    if m==0:
        return 0.
    if n-k<m:
        return 1.
    steps,excluded=sorted((k,m))
    return -expm1(fsum(log1p(-excluded/(n-i)) for i in range(steps)))

def expected(n,freq,m):
    return fsum(present(n,k,m)*copies for k,copies in freq.items())

def fmt(x):
    return format(x,".10f")

def summarize(groups,depths=None):
    if not groups or any(not counts for counts in groups.values()):
        raise ValueError("each sample needs at least one positive observation")
    limit=min(map(sum,groups.values()))
    if depths is None:
        depths=[limit]
    if not 1<=len(depths)<=16 or len(set(depths))!=len(depths) or any(not 0<=m<=limit for m in depths):
        raise ValueError("use at most sixteen distinct depths from 0 to the smallest sample size")
    depths=sorted(depths)
    groups={s:(sum(a),Counter(a)) for s,a in groups.items()}
    effort=sum(min(k,m) for n,h in groups.values() for m in depths for k in h if m<=n-k)
    if effort>WORK_CAP:
        raise ValueError("too many calculation steps; split the table or request fewer depths")
    results=[]
    for name,(n,freq) in groups.items():
        richness=sum(freq.values())
        entropy=fsum(-(k/n)*log(k/n)*copies for k,copies in freq.items())
        simpson=sum(k*k*copies for k,copies in freq.items())
        results.append({"sample":name,"observations":n,"hill_q0":richness,
                        "hill_q1":fmt(exp(entropy)),"hill_q2":fmt(n*n/simpson),
                        "rarefied_richness":[{"draws":m,"expected_taxa":fmt(expected(n,freq,m))} for m in depths]})
    return {"basis":"observed sample; no extrapolation","depths":depths,"samples":results}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("counts",type=Path)
    p.add_argument("--depth",type=int,nargs="+")
    a=p.parse_args(argv)
    try:
        if a.counts.stat().st_size>2_000_000:
            raise ValueError("input exceeds 2 MB")
        with a.counts.open(encoding="utf-8-sig",newline="") as f:
            result=summarize(parse(csv.DictReader(f,strict=True)),a.depth)
    except (OSError,ValueError,ArithmeticError,csv.Error) as e:
        p.exit(2,f"ecocount: {e}\n")
    print(json.dumps(result,ensure_ascii=True,indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
