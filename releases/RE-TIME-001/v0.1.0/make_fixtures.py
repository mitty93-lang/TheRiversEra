"""Independently generate inert DriftGate calibration inputs with exact decimal offsets."""
from argparse import ArgumentParser
import csv
from decimal import Decimal
from pathlib import Path
import random
import sys

ATTR="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
START=Decimal("1700000000.123456789")

def generate(path):
    rng=random.Random(20261213)
    with Path(path).open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("segment","observation_id","local_seconds","reference_seconds","uncertainty_seconds"))
        for tag,ppm,offset,outliers in (
                ("calibrated",23,"0.008",{4,11,25,32,36}),
                ("fast-clock",-140,"-0.012",{5,13}),
                ("beyond-policy",1800,"0.001",set())):
            for i in range(40):
                dt=Decimal(i*11)
                t=START+dt
                jitter=Decimal(rng.randint(-22,22))/10**6
                impulse=Decimal("0.04") if i in outliers else Decimal(0)
                ref=t+Decimal(offset)+dt*Decimal(ppm)/10**6+jitter+impulse
                writer.writerow((tag,f"obs-{i:02}",t,ref,"0.000025"))

if __name__=="__main__":
    print(ATTR,file=sys.stderr)
    p=ArgumentParser(description=__doc__);p.add_argument("output",type=Path)
    generate(p.parse_args().output)
