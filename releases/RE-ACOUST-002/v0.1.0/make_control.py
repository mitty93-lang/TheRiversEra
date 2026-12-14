"""Generate an independently specified exponential energy-decay calibration CSV."""
import csv,math,sys
with open(sys.argv[1],"w",encoding="ascii",newline="") as f:
    w=csv.writer(f,lineterminator="\n")
    w.writerow(["bin","width_seconds","mean_square"])
    for i in range(400):
        w.writerow([i,"0.005",format(.16*math.exp(-6*math.log(10)*i*.005/.63),".17g")])
