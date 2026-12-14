"""Measure broadband acoustic decay from local PCM impulse-response recordings."""
import argparse,csv,hashlib,io,json,math,statistics,wave
from pathlib import Path

HEADER=["bin","width_seconds","mean_square"]

def open_bytes(p,limit=20_000_000):
    with Path(p).open("rb") as f: raw=f.read(limit+1)
    if not raw or len(raw)>limit:raise ValueError("input empty or over size limit")
    return raw,hashlib.sha256(raw).hexdigest()

def load_wave(raw,channel,onset_s,bin_ms):
    with wave.open(io.BytesIO(raw),"rb") as w:
        rate,n,nc,sw=w.getframerate(),w.getnframes(),w.getnchannels(),w.getsampwidth()
        if w.getcomptype()!="NONE" or sw not in {2,3,4} or not 8000<=rate<=192000 or not 1<=channel<=nc or n>rate*30:
            raise ValueError("expected authorized PCM WAV (16, 24 or 32 bit, 8–192 kHz, <=30 s)")
        if not 0<=onset_s<n/rate:raise ValueError("onset is outside the recording")
        w.setpos(round(onset_s*rate))
        samples=w.readframes(n-w.tell())
    stride=nc*sw;ofs=(channel-1)*sw
    length=round(rate*bin_ms/1000)
    scale=2**(8*sw-1)
    values=[];clip=0;e=0;count=0
    for j in range(ofs,len(samples),stride):
        x=int.from_bytes(samples[j:j+sw],"little",signed=True)
        if x in {-scale,scale-1}:clip+=1
        e+=(x/scale)**2;count+=1
        if count==length:
            values.append(e/length);e=0;count=0
    return values,length/rate,clip

def load_csv(raw):
    csvr=csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline=""),strict=True)
    if csvr.fieldnames!=HEADER:raise ValueError("expected decay energy CSV schema")
    p=[];w=None
    for row in csvr:
        if set(row)!=set(HEADER) or int(row["bin"])!=len(p):raise ValueError("invalid bin sequence")
        g=float(row["width_seconds"]); e=float(row["mean_square"])
        if w is not None and abs(g-w)>1e-12:raise ValueError("varying bin widths")
        if not .001<=g<=.02 or not math.isfinite(e) or not 0<=e<=1:raise ValueError("invalid bin width or energy")
        w=g;p.append(e)
    return p,w

def edc_fit(bins,w,lo,hi):
    subtotal=0.0
    curve=[]
    for n in range(len(bins)-1,-1,-1):
        subtotal+=bins[n];curve.append(subtotal)
    curve.reverse()
    points=[(n*w,10*math.log10(e/subtotal),n,e) for n,e in enumerate(curve) if e>0]
    fit=[(t,d,n,e) for t,d,n,e in points if hi<=d<=lo]
    if len(fit)<5 or not points or points[-1][1]>hi: return {"quality":"insufficient-decay-range"}
    tt,dd=zip(*[(t,d) for t,d,_,_ in fit])
    slope,_=statistics.linear_regression(tt,dd)
    if slope>=0:return {"quality":"nondecaying"}
    r2=statistics.correlation(tt,dd)**2
    _,_,index,energy=fit[-1]
    nt=max(5,len(bins)//10)
    tail=statistics.mean(bins[-nt:])
    background=tail*(len(bins)-index)
    margin=math.inf if background==0 else 10*math.log10(energy/background)
    out={"rt60_seconds":round(-60/slope,6),"r2":round(r2,6),"fit_bins":len(fit),
         "noise_margin_db":round(margin,6) if math.isfinite(margin) else None}
    out["quality"]="low-noise-margin" if margin<10 else "poor-fit-linearity" if r2<.98 else "usable-fit"
    return out

def analyze(bins,w,digest,clip):
    if w is None or not 20<=len(bins)<=30000 or sum(bins)<=0:raise ValueError("insufficient nonzero impulse response")
    n=round(.08/w)
    early=sum(bins[:n]);late=sum(bins[n:])
    return {"schema":"decayreview/1","input_sha256":digest,"bin_width_seconds":round(w,9),"bins":len(bins),
        "clipped_samples":clip,"clip_scan":"not-available-from-energy-csv" if clip is None else "pcm-sample-scan",
        "clarity_approximate_boundary_ms":round(n*w*1000,6),"clarity_db":round(10*math.log10(early/late),6) if early and late else None,
        "t20":edc_fit(bins,w,-5,-25),"t30":edc_fit(bins,w,-5,-35)}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input")
    p.add_argument("--channel",type=int,default=1)
    p.add_argument("--onset-ms",type=float,default=0)
    p.add_argument("--bin-ms",type=int,default=5)
    p.add_argument("--emit-energy-csv",action="store_true")
    p.add_argument("--require-usable-t20",action="store_true")
    a=p.parse_args()
    try:
        raw,d= open_bytes(a.input)
        if not 1<=a.bin_ms<=20 or not math.isfinite(a.onset_ms) or a.onset_ms<0:raise ValueError("invalid bin or onset")
        if a.input.lower().endswith(".wav"):
            values,width,clip=load_wave(raw,a.channel,a.onset_ms/1000,a.bin_ms)
        elif a.input.lower().endswith(".csv"):
            if (a.channel,a.onset_ms,a.bin_ms)!=(1,0,5) or a.emit_energy_csv:raise ValueError("timing controls apply to WAV only")
            values,width=load_csv(raw);clip=None
        else:raise ValueError("use WAV or decay energy CSV")
        result=analyze(values,width,d,clip)
    except (ValueError,OSError,EOFError,csv.Error,wave.Error) as e:p.error(str(e))
    if a.emit_energy_csv:
        import sys
        w=csv.writer(sys.stdout,lineterminator="\n");w.writerow(HEADER)
        w.writerows((i,format(width,".17g"),format(v,".17g")) for i,v in enumerate(values))
    else:print(json.dumps(result,sort_keys=True,indent=2,allow_nan=False))
    return int(a.require_usable_t20 and (result["t20"]["quality"]!="usable-fit" or bool(clip)))

if __name__=="__main__":raise SystemExit(main())
