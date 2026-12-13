#!/usr/bin/env python3
"""Score the real UCI FS1 hydraulic-rig archive using a fixed chronological split."""
import argparse
import hashlib
import json
from pathlib import Path
from statistics import median
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from cyclesnr import CREDIT,fit,lines,score
ARCHIVE="24128aad2ee45eea7e6b63ebbd9992cdf25d0483a2cebefbfc13bc69079af1f2"
PROFILE=(3,100,0,130,1)

def sha(path):
    with Path(path).open("rb") as f:
        h=hashlib.sha256()
        for b in iter(lambda:f.read(1024*1024),b""):
            h.update(b)
        return h.hexdigest()

def verify(archive):
    if sha(archive)!=ARCHIVE:
        raise ValueError("expected original UCI archive checksum")
    with ZipFile(archive) as z, TemporaryDirectory() as work:
        fs1=Path(work)/"FS1.txt";pr=Path(work)/"profile.txt"
        fs1.write_bytes(z.read("FS1.txt"));pr.write_bytes(z.read("profile.txt"))
        profile=[tuple(map(int,line.split())) for line in pr.read_text().splitlines()]
        rows = list(lines(fs1,600))
        if len(rows)!=len(profile) or len(rows)!=2205:
            raise ValueError("unexpected number of cycles")
        train=Path(work)/"train.tsv"
        matched=[n for n,m in enumerate(profile,1) if m==PROFILE]
        train_ids=matched[:100]; calibration_ids=matched[100:140]; test_ids=matched[140:]
        train.write_text("".join("\t".join(map(str,rows[n-1][1]))+"\n" for n in train_ids),encoding="utf-8")
        m=fit(train,10)
        threshold=sorted(score(m,rows[n-1][1],0)["quality_db"] for n in calibration_ids)[1]
        fixed=set(matched)
        contrast=[n for n,_ in rows if n>max(calibration_ids) and n not in fixed]
        def summarize(indices):
            scores=[score(m,rows[n-1][1],threshold) for n in indices]
            return {"n":len(scores),"first_source_row":indices[0],"last_source_row":indices[-1],
                    "median_quality_db":round(median(x["quality_db"] for x in scores if x["quality_db"] is not None),6),
                    "review":sum(x["status"]=="review" for x in scores)}
        return {"source":"UCI 447 FS1 measured flow, 10 Hz","archive_sha256":ARCHIVE,
                "training":summarize(train_ids),"calibration":summarize(calibration_ids),
                "matched_holdout":summarize(test_ids),"other_profiles_after_calibration":summarize(contrast),
                "minimum_db":round(threshold,8),"matched_profile":PROFILE,
                "threshold_rule":"second-lowest calibration value; strictly below is review",
                "qualification":"Real measurements; analytical deviation, not verified physical noise."}

if __name__=="__main__":
    print(CREDIT,file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("uci_zip",type=Path)
    try:
        print(json.dumps(verify(p.parse_args().uci_zip),indent=2,sort_keys=True))
    except (OSError,ValueError) as e:
        p.exit(2,f"{e}\n")
