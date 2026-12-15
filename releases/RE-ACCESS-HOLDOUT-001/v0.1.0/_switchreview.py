"""Replay a bounded, explicitly confirmed text edit from simulated switch inputs."""
import argparse,json
from pathlib import Path

def checkint(v,lo,hi):
    if type(v) is not int or not lo<=v<=hi:raise ValueError('integer field outside supported range')
    return v
def text(v,maxlen):
    if not isinstance(v,str) or len(v)>maxlen or any(ord(c)<32 and c not in '\n\t' or ord(c)==127 for c in v):
        raise ValueError('invalid bounded text')
    return v
def patch(p):
    if not isinstance(p,list) or len(p)!=3:raise ValueError('expected [start,end,replacement]')
    a,b=checkint(p[0],0,4096),checkint(p[1],0,4096)
    if a>b:raise ValueError('patch start exceeds end')
    return a,b,text(p[2],256)
def apply(doc,p):
    a,b,value=p
    if b>len(doc) or len(doc)-(b-a)+len(value)>4096:return None
    return doc[:a]+value+doc[b:]
def train(rows):
    if not isinstance(rows,list) or not 2<=len(rows)<=128:raise ValueError('provide 2–128 labeled calibration samples')
    for p in rows:
        if not isinstance(p,list) or len(p)!=2 or type(p[1]) is not bool:raise ValueError('expected [score, boolean target]')
        checkint(p[0],0,100)
    if {r[1] for r in rows}!={False,True}:raise ValueError('both calibration classes required')
    def cost(t):
        fp=sum(s>=t and not y for s,y in rows)
        fn=sum(s<t and y for s,y in rows)
        return (4*fp+fn,fp,fn,-t)
    return min(range(102), key=cost)
def run(x,baseline=False):
    if not isinstance(x,dict) or set(x)!={'document','options','calibration','events'}:raise ValueError('expected document, options, calibration and events')
    doc=text(x['document'],4096); opts=x['options']; events=x['events']
    if not isinstance(opts,list) or not 1<=len(opts)<=16 or not isinstance(events,list) or len(events)>512:
        raise ValueError('invalid option/event count')
    opts=[patch(p) for p in opts]
    threshold=train(x['calibration']); threshold=50 if baseline else threshold
    cursor=rev=0;pending=undo=None;history=[]
    counters=dict(events=len(events),scan_steps=0,accepted_pulses=0,ignored_pulses=0,previews=0,commits=0,stale_rejections=0,undos=0,blocked=0)
    for event in events:
        if not isinstance(event,list) or not event or not isinstance(event[0],str):raise ValueError('invalid event')
        kind,*args=event
        if kind=='scan' and not args:
            cursor=(cursor+1)%len(opts);counters['scan_steps']+=1
        elif kind=='pulse' and len(args)==1:
            if checkint(args[0],0,100)<threshold:
                counters['ignored_pulses']+=1
                continue
            counters['accepted_pulses']+=1
            a,b,v=opts[cursor]
            if apply(doc,(a,b,v)) is None:
                counters['blocked']+=1;pending=None;continue
            pending=[rev,(a,b,v)]
            history.append(dict(event='preview',revision=rev,original=doc[a:b],replacement=v,option=cursor))
            counters['previews']+=1
        elif kind=='edit_preview' and len(args)==1 and pending is not None:
            a,b,v=pending[1];v=text(args[0],256)
            pending=[pending[0],(a,b,v)]
            history.append(dict(event='preview_edit',revision=pending[0],replacement=v))
        elif kind=='confirm' and len(args)==1:
            expected=checkint(args[0],0,1024)
            if pending is None:
                counters['blocked']+=1;continue
            if expected!=rev or pending[0]!=rev:
                counters['stale_rejections']+=1;continue
            updated=apply(doc,pending[1])
            if updated is None:counters['blocked']+=1;continue
            undo=(rev+1,doc);doc=updated;rev+=1;pending=None
            counters['commits']+=1
        elif kind=='external' and len(args)==1:
            doc=text(args[0],4096);rev+=1
        elif kind=='undo' and len(args)==1:
            expected=checkint(args[0],0,1024)
            if expected!=rev or undo is not None and undo[0]!=rev:
                counters['stale_rejections']+=1;continue
            if undo is None:counters['blocked']+=1;continue
            doc=undo[1];rev+=1;pending=undo=None;counters['undos']+=1
        elif kind=='cancel' and not args:pending=None
        else:raise ValueError('unsupported event or missing pending preview')
    return dict(threshold=threshold,final_revision=rev,document=doc,metrics=counters,history=history)
def solve(x):return dict(calibrated=run(x),fixed_threshold_reference=run(x,True))
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);a=p.parse_args()
    try:
        with a.input.open('rb') as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError('input exceeds 64 KiB')
        r=solve(json.loads(raw))
    except (ValueError,OSError,RecursionError) as e:p.exit(2,f'switchreview: {e}\n')
    print(json.dumps(r,indent=2))
if __name__=='__main__':main()
