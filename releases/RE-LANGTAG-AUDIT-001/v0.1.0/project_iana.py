"""Select unmodified IANA factual registry entries used for the offline benchmark."""
import argparse,re,sys
from pathlib import Path
KEEP=set('en gb latn i-klingon tlh en-gb-oed en-gb-oxendict iw he il zh hant tw zh-hant-tw sl rozaj sl-rozaj qaa..qtz'.split())
def extract(raw):
    chunks=re.split(rb'(?m)^(%%[^\S\n]*\r?\n)',raw)
    out=bytearray(chunks[0])
    for i in range(1,len(chunks),2):
        sep,body=chunks[i:i+2]
        m=re.search(rb'(?mi)^(?:Subtag|Tag): ([A-Za-z0-9.\-]+)\r?$',body)
        if m and m[1].decode('ascii').lower() in KEEP:out.extend(sep+body)
    return bytes(out)
def main():
 p=argparse.ArgumentParser();p.add_argument('file',type=Path)
 sys.stdout.buffer.write(extract(p.parse_args().file.read_bytes()))
if __name__=='__main__':main()
