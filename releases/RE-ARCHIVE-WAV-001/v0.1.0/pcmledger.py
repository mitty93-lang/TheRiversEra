"""Audit an uncompressed WAVE file and report its exact duration."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
from struct import unpack

def inspect(f):
    f.seek(0,2)
    length=f.tell()
    f.seek(0)
    header=f.read(12)
    if len(header)!=12 or header[:4]!=b'RIFF' or header[8:]!=b'WAVE':
        raise ValueError('expected little-endian RIFF/WAVE header')
    end=unpack('<I',header[4:8])[0]+8
    if length!=end:
        raise ValueError('RIFF declared size differs from file length')
    pos, chunk_count, meta, data=12,0,None,None
    while pos<end:
        f.seek(pos)
        chunk=f.read(8)
        if len(chunk)!=8:
            raise ValueError('short chunk header')
        typ, size=unpack('<4sI',chunk)
        body=pos+8
        pos=body+size+(size%2)
        chunk_count+=1
        if pos>end or chunk_count>50_000:
            raise ValueError('chunk exceeds archive bounds or chunk-count limit')
        if size%2:
            f.seek(pos-1)
            if f.read(1)!=b'\0':
                raise ValueError('odd chunk requires a zero padding byte')
        if typ==b'fmt ':
            if meta is not None or size not in (16,18):
                raise ValueError('duplicate or unsupported PCM format chunk')
            f.seek(body)
            raw=f.read(size)
            tag,channels,rate,byte_rate,align,bits=unpack('<HHIIHH',raw[:16])
            if tag!=1 or (size==18 and raw[16:]!=b'\0\0'):
                raise ValueError('only format-tag 1 PCM is supported')
            if channels<1 or rate<1 or bits not in (8,16,24,32):
                raise ValueError('unsupported channel count, sample rate or sample width')
            if align!=channels*bits//8 or byte_rate!=rate*align:
                raise ValueError('block alignment or byte rate disagrees with PCM layout')
            meta=(channels,rate,align,bits)
        elif typ==b'data':
            if meta is None or data is not None:
                raise ValueError('data must follow one format chunk and cannot repeat')
            data=size
    if meta is None or data is None:
        raise ValueError('format and audio data chunks are required')
    channels,rate,align,bits=meta
    if data%align:
        raise ValueError('audio data ends inside a sample frame')
    frames=data//align
    return dict(channels=channels,sample_rate_hz=rate,bits_per_sample=bits,
                frames=frames,duration_seconds_exact=str(Fraction(frames,rate)),
                audio_data_bytes=data,top_level_chunks=chunk_count)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path)
    a=p.parse_args()
    try:
        with a.input.open('rb') as f:
            r=inspect(f)
    except (OSError,ValueError) as exc:
        p.exit(2,f'pcmledger: {exc}\n')
    print(json.dumps(r,indent=2))

if __name__=='__main__':
    main()
