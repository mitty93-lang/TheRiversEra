import argparse, hashlib, json, re, sys
from html.parser import HTMLParser
from pathlib import Path
VOID={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
HIDDEN={'script','style','template','noscript','head'}

class Outliner(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack=[]
        self.headings=[]
    def handle_starttag(self,tag,attrs):
        a={k:v or '' for k,v in attrs}
        hide=any(x[1] for x in self.stack) or tag in HIDDEN or 'hidden' in a or 'inert' in a or a.get('aria-hidden','').lower()=='true'
        natural=int(tag[1]) if re.fullmatch(r'h[1-6]',tag) else None
        role=a.get('role','').lower().split()
        explicit=bool(role and role[0]=='heading')
        override=bool(role and not explicit and role[0] in {'none','presentation'})
        heading=None
        if not hide and (explicit or natural and not override):
            level=natural
            if explicit or 'aria-level' in a:
                source=a.get('aria-level','')
                level=int(source) if re.fullmatch(r'[1-9][0-9]{0,2}',source) else None
                if level is None and natural is not None: level=natural
            line,col=self.getpos()
            heading=dict(line=line,column=col+1,tag=tag,level=level,
                         missing_aria_level=(explicit or 'aria-level' in a) and not re.fullmatch(r'[1-9][0-9]{0,2}',a.get('aria-level','')),
                         label=a.get('aria-label',''),labelled_by=bool(a.get('aria-labelledby','')),text=[])
            self.headings.append(heading)
        if tag not in VOID: self.stack.append((tag,hide,heading))
        elif tag=='img' and not hide and a.get('alt'): self.handle_data(a['alt'])
        elif tag=='br' and not hide: self.handle_data(' ')
    def handle_startendtag(self,tag,attrs):
        self.handle_starttag(tag,attrs)
        if tag not in VOID:self.handle_endtag(tag)
    def handle_endtag(self,tag):
        for i in range(len(self.stack)-1,-1,-1):
            if self.stack[i][0]==tag:
                del self.stack[i:]
                break
    def handle_data(self,txt):
        if self.stack and self.stack[-1][1]:return
        for _,_,h in reversed(self.stack):
            if h is not None:
                h['text'].append(txt)
                break

def outline(raw):
    p=Outliner();p.feed(raw.decode('utf-8-sig'));p.close()
    headings=p.headings
    warnings=[]
    if not headings: warnings.append({'rule':'no-heading'})
    if headings and not any(h['level']==1 for h in headings): warnings.append({'rule':'no-level-one'})
    previous=None
    for h in headings:
        loc={'line':h['line'],'column':h['column']}
        h['text']=' '.join(''.join(h['text']).split())
        h['label']=' '.join(h['label'].split())
        if h.pop('missing_aria_level'):warnings.append(dict(loc,rule='aria-heading-level-review'))
        if not h['text'] and not h['label'] and not h['labelled_by']:warnings.append(dict(loc,rule='empty-heading-candidate'))
        if h['labelled_by']:warnings.append(dict(loc,rule='referenced-name-review'))
        n=h['level']
        if n is not None and previous is not None and n>previous+1: warnings.append(dict(loc,rule='skipped-level-descending',from_level=previous,to_level=n))
        if n is not None:previous=n
    return dict(source_sha256=hashlib.sha256(raw).hexdigest(),heading_count=len(headings),level_one_count=sum(h['level']==1 for h in headings),
                warning_count=len(warnings),warnings=warnings,headings=headings)
def main():
    p=argparse.ArgumentParser(description='Review static HTML heading structure before testing with assistive technology.')
    p.add_argument('page',type=Path);p.add_argument('--before',type=Path)
    a=p.parse_args()
    try:
        v=outline(a.page.read_bytes())
        if a.before:
            prev=outline(a.before.read_bytes())
            v=dict(before=prev,after=v,heading_count_change=v['heading_count']-prev['heading_count'],
                   warning_count_change=v['warning_count']-prev['warning_count'])
        print(json.dumps(v,indent=2,ensure_ascii=True))
    except (OSError,ValueError) as e:print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':raise SystemExit(main())
