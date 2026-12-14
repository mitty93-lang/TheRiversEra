"""Optional independent local libxml2 (lxml) verification of downloaded W3C examples."""
import argparse, json, pathlib, re
from versions import SOURCES
from outlineproof import outline

def main():
    from lxml import html
    p=argparse.ArgumentParser()
    p.add_argument('before',type=pathlib.Path);p.add_argument('after',type=pathlib.Path)
    a=p.parse_args()
    expected=json.loads(pathlib.Path('OFFICIAL-BENCHMARK.json').read_text())
    for kind,path in (('before',a.before),('after',a.after)):
        raw=path.read_bytes()
        r=outline(raw)
        if r['source_sha256']!=expected[kind]['source_sha256']:
            raise SystemExit(f'{kind}: source checksum changed; examine the current page before comparing')
        dom=html.fromstring(raw)
        independent=[int(n.tag[1]) for n in dom.iter() if isinstance(n.tag,str) and re.fullmatch(r'h[1-6]',n.tag)]
        actual=[q['level'] for q in r['headings']]
        if actual!=independent or actual!=expected[kind]['levels']:
            raise SystemExit(f'{kind}: heading levels do not match')
        print(f"{kind}: {len(independent)} native headings agree",SOURCES[kind])
if __name__=='__main__':main()
