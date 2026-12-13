"""Draw an offline reproducible stratified sample from an ID roster."""
import argparse,csv,hashlib,io,json,re,sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

MAX_BYTES=4_000_000
MAX_ROWS=50_000
MAX_STRATA=2000
LABEL=re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}")

def valid_label(x):
    return isinstance(x,str) and LABEL.fullmatch(x) is not None

def read_population(raw):
    reader=csv.reader(io.StringIO(raw,newline=""),strict=True)
    if next(reader,[])!=["id","stratum"]:raise ValueError("CSV needs exact id,stratum header")
    groups=defaultdict(list);ids=set()
    for record in reader:
        if len(record)!=2 or not all(valid_label(field) for field in record):
            raise ValueError(f"CSV line {reader.line_num}: expected nonempty ASCII id and stratum labels")
        key,group=record
        if key in ids:raise ValueError(f"CSV line {reader.line_num}: duplicate id")
        ids.add(key);groups[group].append(key)
        if len(ids)>MAX_ROWS or len(groups)>MAX_STRATA:raise ValueError("population exceeds row or group limit")
    if not ids:raise ValueError("population is empty")
    return {key:sorted(seq) for key,seq in sorted(groups.items())}

def allocate(sizes,target,min_per):
    total=sum(sizes.values())
    if type(target) is not int or not 1<=target<=total:raise ValueError("requested sample must be between 1 and the population size")
    if type(min_per) is not int or not 0<=min_per<=MAX_ROWS:raise ValueError("minimum must be 0–50,000")
    reserve={key:min(min_per,size) for key,size in sizes.items()}
    remain=target-sum(reserve.values())
    if remain<0:raise ValueError("sample budget is smaller than the per-group reservations")
    rem_capacity={key:sizes[key]-reserve[key] for key in sizes}
    divisor=sum(rem_capacity.values())
    if not divisor:return reserve
    shares={key:divmod(rem_capacity[key]*remain,divisor) for key in sizes}
    result={key:reserve[key]+parts[0] for key,parts in shares.items()}
    need=target-sum(result.values())
    order=sorted((key for key in sizes if result[key]<sizes[key]),key=lambda key:(-shares[key][1],key))
    for key in order[:need]:result[key]+=1
    return result

class GroupRandom:
    """Versioned deterministic sampler; reject out-of-range 64-bit buckets."""
    def __init__(self,seed,group):
        self.prefix=b"SampleSlate.v1\0"+seed.to_bytes(8,"big")+b"\0"+group.encode("ascii")+b"\0"
        self.counter=0
    def below(self,n):
        if n<1:raise ValueError("empty sampling range")
        limit=(2**64//n)*n
        while True:
            block=hashlib.sha256(self.prefix+self.counter.to_bytes(8,"big")).digest()
            self.counter+=1
            value=int.from_bytes(block[:8],"big")
            if value<limit:return value%n

def sample_group(ids,count,rng):
    if count==len(ids):return sorted(ids)
    pool=list(ids)
    for i in range(count):
        j=i+rng.below(len(pool)-i)
        pool[i],pool[j]=pool[j],pool[i]
    return sorted(pool[:count])

def fingerprint(groups):
    h=hashlib.sha256()
    for group,ids in sorted(groups.items()):
        for key in sorted(ids):
            # CSV validation excludes embedded delimiters and line breaks.
            h.update(f"{key},{group}\n".encode("ascii"))
    return h.hexdigest()

def run(groups,target,min_per,seed):
    if type(seed) is not int or not 0<=seed<2**64:raise ValueError("seed must be between 0 and 2^64-1")
    sizes={key:len(ids) for key,ids in groups.items()}
    quotas=allocate(sizes,target,min_per)
    stats=[];selected=[]
    for key,ids in sorted(groups.items()):
        n,n_all=quotas[key],len(ids)
        stats.append({"stratum":key,"population":n_all,"sample":n,"reserve":min(min_per,n_all),
                      "inclusion_probability_design_exact":str(Fraction(n,n_all)),
                      "base_weight_design_exact":str(Fraction(n_all,n)) if n else None})
        for item in sample_group(sorted(ids),n,GroupRandom(seed,key)):
            selected.append({"id":item,"stratum":key})
    return {"schema":"sampleslate.selection.v1","population":sum(sizes.values()),"sample":len(selected),
            "seed":seed,"minimum_requested":min_per,"population_sha256":fingerprint(groups),
            "allocation":"reserve then remaining-capacity largest remainder; ties by stratum",
            "selection":"versioned SHA-256 stream with unbiased integer rejection and partial Fisher-Yates",
            "strata":stats,"zero_sample_strata":[r["stratum"] for r in stats if r["sample"]==0],
            "selected":selected}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("roster",type=Path)
    p.add_argument("--size",required=True,type=int)
    p.add_argument("--seed",required=True,type=int)
    p.add_argument("--min-per-stratum",type=int,default=0)
    p.add_argument("--allocation-only",action="store_true",help="omit selected IDs from the report")
    a=p.parse_args()
    try:
        with a.roster.open("rb") as f:raw=f.read(MAX_BYTES+1)
        if len(raw)>MAX_BYTES:raise ValueError("roster exceeds 4 MB")
        result=run(read_population(raw.decode("utf-8-sig")),a.size,a.min_per_stratum,a.seed)
    except (OSError,ValueError,csv.Error,ArithmeticError) as exc:
        p.exit(2,f"sampleslate: {exc}\n")
    if a.allocation_only:result.pop("selected")
    print(json.dumps(result,indent=2,sort_keys=True))
    return 0

if __name__=="__main__":sys.exit(main())

