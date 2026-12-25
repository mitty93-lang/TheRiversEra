"""Offline independent reference check for the W3C tutorial page saved by the reader."""
import argparse
import html
import re
from pathlib import Path
from headermesh import audit

def check(page):
    examples=re.findall(r'<pre class="highlight"><code>(.*?)</code></pre>',page,re.S)
    cleaned=[html.unescape(re.sub(r'<[^>]+>','',x)) for x in examples]
    table,=[x for x in cleaned if '<table' in x and 'headers=' in x]
    actual=audit(table)
    cells=[c for t in actual['tables'] for c in t['checks']]
    triplets=[tuple(h['id'] for h in c['headers']) for c in cells if c['kind']=='td']
    # Independently read WAI's documented two locations, three bedroom rows
    # each, and four accommodation headings in example 2.
    expected=[(loc,f'{loc[0]}bed{bed}',kind)
              for loc in ('par','rome') for bed in (1,2,3) for kind in ('stud','apt','chal','villa')]
    if triplets != expected or actual['issue_count'] or len(cells)!=30:
        raise ValueError(f'expected 24 ordered data associations and 6 bedroom associations: {triplets}')
    return '24 data associations, 6 header associations, 0 broken references'

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('page',type=Path)
    a=p.parse_args()
    try:
        print(check(a.page.read_text(encoding='utf-8')))
    except (OSError,ValueError) as e:
        p.exit(2,f'benchmark: {e}\n')
