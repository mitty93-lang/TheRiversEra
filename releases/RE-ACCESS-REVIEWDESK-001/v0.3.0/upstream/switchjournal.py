"""Durable local transaction journal for explicit, revision-bound assistive drafts."""
import json,sqlite3,sys
from contextlib import closing

def run(path,cmd):
    if not isinstance(cmd,dict) or 'op' not in cmd:raise ValueError('missing op')
    op=cmd['op']
    specs=dict(init={'text'},stage={'id','revision','text'},confirm={'id','revision'},undo={'id','revision'},read=set())
    if op not in specs or set(cmd)!={'op'}|specs[op]:raise ValueError('invalid command fields')
    if 'text' in cmd and (not isinstance(cmd['text'],str) or len(cmd['text'])>4096):raise ValueError('text must contain at most 4096 characters')
    if 'id' in cmd and (not isinstance(cmd['id'],str) or not 1<=len(cmd['id'])<=80):raise ValueError('invalid proposal ID')
    if 'revision' in cmd and (type(cmd['revision'])!=int or not 0<=cmd['revision']<=10**9):raise ValueError('revision must be a nonnegative integer')
    with closing(sqlite3.connect(path,timeout=5,isolation_level=None)) as db:
        db.execute('BEGIN IMMEDIATE')
        db.execute('CREATE TABLE IF NOT EXISTS doc(single INTEGER PRIMARY KEY CHECK(single=1),revision INTEGER NOT NULL,text TEXT NOT NULL)')
        db.execute('CREATE TABLE IF NOT EXISTS proposals(id TEXT PRIMARY KEY, base INTEGER NOT NULL, candidate TEXT NOT NULL, before TEXT, applied INTEGER, undone INTEGER)')
        prior=db.execute('SELECT revision,text FROM doc WHERE single=1').fetchone()
        if op=='init':
            if prior is not None:raise ValueError('document already exists')
            db.execute('INSERT INTO doc VALUES(1,0,?)',(cmd['text'],))
        elif prior is None:raise ValueError('initialize document first')
        else:
            rev,old=prior
            if op!='read' and rev!=cmd['revision']:raise ValueError('stale document revision')
            if op=='stage':
                db.execute('INSERT INTO proposals(id,base,candidate) VALUES(?,?,?)',(cmd['id'],rev,cmd['text']))
            elif op in ('confirm','undo'):
                q=db.execute('SELECT base,candidate,before,applied,undone FROM proposals WHERE id=?',(cmd['id'],)).fetchone()
                if q is None:raise ValueError('no such proposal')
                base,cand,before,applied,undone=q
                if op=='confirm':
                    if applied is not None or base!=rev:raise ValueError('proposal does not match current revision')
                    db.execute('UPDATE proposals SET before=?, applied=? WHERE id=?',(old,rev+1,cmd['id']))
                    db.execute('UPDATE doc SET revision=?,text=? WHERE single=1',(rev+1,cand))
                else:
                    if applied!=rev or undone is not None:raise ValueError('undo requires the current applied revision')
                    db.execute('UPDATE proposals SET undone=? WHERE id=?',(rev+1,cmd['id']))
                    db.execute('UPDATE doc SET revision=?,text=? WHERE single=1',(rev+1,before))
        r,text=db.execute('SELECT revision,text FROM doc WHERE single=1').fetchone()
        db.execute('COMMIT')
        return dict(revision=r,text=text)
if __name__=='__main__':
    try:
        if len(sys.argv)!=3:raise ValueError('provide SQLite path and JSON operation')
        with open(sys.argv[2],'rb') as f:raw=f.read(32769)
        if len(raw)>32768:raise ValueError('input exceeds 32 KiB')
        print(json.dumps(run(sys.argv[1],json.loads(raw)),ensure_ascii=True))
    except (ValueError,TypeError,OSError,sqlite3.Error,RecursionError) as e:print(e,file=sys.stderr);sys.exit(2)
