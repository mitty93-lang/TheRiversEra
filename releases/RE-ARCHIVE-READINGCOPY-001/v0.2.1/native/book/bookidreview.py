"""Check saved ISBN entries and group equal identifiers without echoing input values."""
from collections import defaultdict
import json,re,sys

def key(s):
    if not isinstance(s,str) or len(s)>40 or not s.isascii():return '',None
    compact=re.sub(r'[ -]','',s).upper()
    if re.fullmatch(r'[0-9]{9}[0-9X]',compact):
        values=[10 if c=='X' else int(c) for c in compact]
        if sum(v*(10-i) for i,v in enumerate(values))%11:return 'checksum',None
        return '', '978'+compact[:9]
    if re.fullmatch(r'97[89][0-9]{10}',compact):
        if sum(int(c)*(1 if i%2==0 else 3) for i,c in enumerate(compact))%10:return 'checksum',None
        return '',compact[:12]
    return 'format',None

def audit(rows):
    if not isinstance(rows,list) or not 1<=len(rows)<=10000:raise ValueError('expected 1 to 10000 ISBN entries')
    bad_format=[];bad_sum=[];groups=defaultdict(list)
    for i,s in enumerate(rows,1):
        status,k=key(s)
        if k is None:
            (bad_sum if status=='checksum' else bad_format).append(i)
        else:groups[k].append(i)
    return {'total':len(rows),'valid':sum(map(len,groups.values())),'format_issue_rows':bad_format,
            'checksum_issue_rows':bad_sum,'duplicate_valid_groups':sorted(v for v in groups.values() if len(v)>1)}
def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: bookidreview.py entries.json')
        with open(sys.argv[1],'rb') as f:r=f.read(500001)
        if len(r)>500000:raise ValueError('input too large')
        x=audit(json.loads(r))
        print(json.dumps(x,sort_keys=True))
        return int(any(x[k] for k in ('format_issue_rows','checksum_issue_rows','duplicate_valid_groups')))
    except (OSError,ValueError,RecursionError) as e:
        print(e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
