"""Review the exact stored samples in one Netpbm P5 grayscale image."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re
from struct import iter_unpack

SPACE=b' \t\r\n'

def skip_header(data,i):
    while i<len(data):
        if data[i] in SPACE:
            i+=1
        elif data[i]==35:
            m=re.search(rb'[\r\n]',data[i+1:])
            i=i+m.end()+1 if m else len(data)
        else:
            return i
        if i>32768:
            raise ValueError('image header exceeds 32 KiB')
    return i

def audit(data):
    if len(data)<3 or data[:2]!=b'P5' or data[2] not in SPACE:
        raise ValueError('expected binary P5 graymap')
    i=2
    values=[]
    for _ in range(3):
        i=skip_header(data,i)
        end=i
        while end<len(data) and 48<=data[end]<=57 and end-i<10:
            end+=1
        if not i<end<len(data) or data[end] not in SPACE:
            raise ValueError('expected bounded decimal width, height and maxval')
        values.append(int(data[i:end]))
        i=end
    w,h,maximum=values
    pixels=w*h
    if w<1 or h<1 or pixels>4_000_000 or not 1<=maximum<=65535:
        raise ValueError('dimensions or maxval outside supported range')
    encoded=1 if maximum<256 else 2
    # Exactly one separator; a white-looking first sample is still image data.
    if len(data)-i-1 != pixels*encoded:
        raise ValueError('raster length differs from the single-image header')
    raster=memoryview(data)[i+1:]
    samples=iter(raster) if encoded==1 else (t[0] for t in iter_unpack('>H',raster))
    bins=[0]*16
    lo,hi,total,black,white=maximum,0,0,0,0
    for value in samples:
        if value>maximum:
            raise ValueError('sample exceeds declared maxval')
        lo=min(lo,value)
        hi=max(hi,value)
        total+=value
        black+=value==0
        white+=value==maximum
        bins[value*16//(maximum+1)]+=1
    return dict(width=w,height=h,maxval=maximum,bytes_per_sample=encoded,
                raster_sha256=sha256(raster).hexdigest(),min_sample=lo,max_sample=hi,
                mean_sample_exact=str(Fraction(total,pixels)),black_samples=black,
                maxval_samples=white,histogram_16=bins)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path)
    a=p.parse_args()
    try:
        with a.input.open('rb') as f:
            raw=f.read(8_032_769)
        if len(raw)>8_032_768:
            raise ValueError('image exceeds bounded input size')
        r=audit(raw)
    except (OSError,ValueError) as exc:
        p.exit(2,f'grayledger: {exc}\n')
    print(json.dumps(r,indent=2))

if __name__=='__main__':
    main()
