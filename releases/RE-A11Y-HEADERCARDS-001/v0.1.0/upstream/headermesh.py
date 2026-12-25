"""Review explicit HTML data-table header associations from a saved UTF-8 file."""
import argparse
from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path
import re

class Tables(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.tables = [], []
        self.ids = Counter()
    def handle_starttag(self, tag, attributes):
        a=dict(attributes)
        ident=a.get('id')
        if ident: self.ids[ident]+=1
        if tag=='table':
            t={'line':self.getpos()[0],'cells':[],'row':0,'active':None}
            self.stack.append(t)
            self.tables.append(t)
        elif self.stack:
            t=self.stack[-1]
            if tag=='tr':
                t['row']+=1
                t['active']=None
            elif tag in ('td','th'):
                c={'kind':tag,'row':t['row'],'line':self.getpos()[0],'id':ident,
                   'headers':a.get('headers') or '', 'explicit':'headers' in a,'parts':[],'child':False}
                t['cells'].append(c)
                t['active']=c
            elif t['active'] is not None:
                t['active']['child']=True
    def handle_endtag(self, tag):
        if self.stack:
            if tag=='table': self.stack.pop()
            elif tag in ('tr','th','td'): self.stack[-1]['active']=None
    def handle_data(self, data):
        if self.stack and self.stack[-1]['active'] is not None:
            self.stack[-1]['active']['parts'].append(data)
    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

def audit(html):
    p=Tables()
    p.feed(html)
    p.close()
    tables=[]
    for i,t in enumerate(p.tables,1):
        cells=t['cells']
        if not any(c['explicit'] for c in cells): continue
        heads={c['id']:c for c in cells if c['kind']=='th' and c['id']}
        records=[]
        for c in cells:
            if c['kind']=='th' and not c['explicit']: continue
            if (c['kind']=='td' and not c['explicit'] and not c['id'] and
                    not c['child'] and not ''.join(c['parts']).strip()): continue
            tokens=re.findall(r'[^\t\n\f\r ]+',c['headers'])
            problems=[]
            if not tokens: problems.append('missing_explicit_headers')
            labels=[]
            for token,count in Counter(tokens).items():
                if count>1: problems.append('repeated:'+token)
                if p.ids[token]>1: problems.append('ambiguous_id:'+token)
                if token not in heads: problems.append('not_same_table_header:'+token)
                elif token==c['id']: problems.append('self_reference:'+token)
                elif p.ids[token]==1:
                    h=heads[token]
                    labels.append({'id':token,'text':' '.join(' '.join(h['parts']).split())})
            records.append({'line':c['line'],'row':c['row'],'kind':c['kind'],
                            'headers':labels,'issues':problems})
        tables.append({'table':i,'line':t['line'],'checks':records})
    return {'tables':tables,'issue_count':sum(len(c['issues']) for t in tables for c in t['checks'])}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('html',type=Path)
    a=p.parse_args()
    try:
        with a.html.open('rb') as f:
            raw=f.read(2000001)
        if len(raw)>2000000: raise ValueError('input exceeds 2 MB')
        result=audit(raw.decode('utf-8-sig'))
    except (OSError,ValueError) as e:
        p.exit(2,f'headermesh: {e}\n')
    print(json.dumps(result,ensure_ascii=True,sort_keys=True,indent=2))
    return 1 if result['issue_count'] else 0
if __name__=='__main__':
    raise SystemExit(main())
