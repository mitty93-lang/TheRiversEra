"""Offline revision-bound previews for assistive text review."""
from pathlib import Path
import json,sys,runpy,tempfile,sqlite3,hashlib,difflib
from contextlib import closing
J=runpy.run_path(str(Path(__file__).with_name('switchjournal.py')))
def token(id_,rev,before,after):
    return hashlib.sha256(json.dumps([id_,rev,before,after],ensure_ascii=True,separators=(',',':')).encode()).hexdigest()
def peek(path,id_):
    with closing(sqlite3.connect(path,timeout=5)) as db:
        db.execute('BEGIN')
        doc=db.execute('SELECT revision,text FROM doc WHERE single=1').fetchone()
        row=db.execute('SELECT base,candidate,applied FROM proposals WHERE id=?',(id_,)).fetchone()
        if doc is None or row is None or doc[0]!=row[0] or row[2] is not None:raise ValueError('proposal is absent or no longer current')
        return doc[0],doc[1],row[1]
def preview(path,id_):
    rev,before,after=peek(path,id_)
    def lines(x):return [ascii(v) for v in x.splitlines(keepends=True)]
    diff=list(difflib.unified_diff(lines(before),lines(after),fromfile='current',tofile='candidate',lineterm=''))
    return dict(revision=rev,before=before,after=after,diff=diff,confirmation=token(id_,rev,before,after))
def execute(path,op):
    if not isinstance(op,dict) or 'op' not in op:raise ValueError('invalid operation')
    k=op['op']
    if k=='preview' and set(op)=={'op','id'} and isinstance(op['id'],str):
        return preview(path,op['id'])
    if k=='approve' and set(op)=={'op','id','revision','confirmation'}:
        if not isinstance(op['id'],str) or type(op['revision']) is not int or not isinstance(op['confirmation'],str):raise ValueError('invalid approval')
        r=preview(path,op['id'])
        if r['revision']!=op['revision'] or r['confirmation']!=op['confirmation']:raise ValueError('confirmation does not match current preview')
        return J['run'](path,dict(op='confirm',id=op['id'],revision=op['revision']))
    if k in ('init','stage','read','undo'):return J['run'](path,op)
    raise ValueError('unknown operation or incorrect fields')
def example(c):
    if not isinstance(c,dict) or set(c)!={'before','after','approve'} or type(c['approve']) is not bool:raise ValueError('expected before, after and explicit example approval')
    with tempfile.TemporaryDirectory() as t:
        p=str(Path(t)/'journal.sqlite')
        execute(p,dict(op='init',text=c['before']))
        execute(p,dict(op='stage',id='demo',revision=0,text=c['after']))
        v=execute(p,dict(op='preview',id='demo'))
        if not c['approve']:return dict(preview=v,final=execute(p,dict(op='read')))
        a=execute(p,dict(op='approve',id='demo',revision=0,confirmation=v['confirmation']))
        return dict(preview=v,final=a)
if __name__=='__main__':
    try:
        if len(sys.argv) not in (2,3):raise ValueError('provide JSON path with optional SQLite path before it')
        with open(sys.argv[-1],'rb') as f:raw=f.read(32769)
        if len(raw)>32768:raise ValueError('input exceeds 32 KiB')
        c=json.loads(raw)
        print(json.dumps(example(c) if len(sys.argv)==2 else execute(sys.argv[1],c),ensure_ascii=True,indent=2))
    except (ValueError,TypeError,KeyError,OSError,sqlite3.Error,RecursionError) as e:print(e,file=sys.stderr);sys.exit(2)
