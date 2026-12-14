"""Offline word-edit worksheet. Adam Joseph Rivers, Synthicsoft Labs LLC."""
import argparse
import json

def trace(a,b):
    if max(len(a),len(b))>512: raise ValueError("texts may contain at most 512 Unicode code points each")
    d=[list(range(len(b)+1))]
    for i,x in enumerate(a,1):
        row=[i]
        for j,y in enumerate(b,1):
            row.append(min(row[-1]+1,d[-1][j]+1,d[-1][j-1]+(x!=y)))
        d.append(row)
    i,j=len(a),len(b)
    out=[]
    while i or j:
        if i and j and d[i][j]==d[i-1][j-1]+(a[i-1]!=b[j-1]):
            x,y=a[i-1],b[j-1]; out.append(["keep" if x==y else "substitute",x,y]); i-=1; j-=1
        elif i and d[i][j]==d[i-1][j]+1:
            out.append(["delete",a[i-1],""]); i-=1
        else:
            out.append(["insert","",b[j-1]]); j-=1
    return {"distance":d[-1][-1],"steps":out[::-1]}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source"); p.add_argument("target")
    q=p.parse_args()
    try: print(json.dumps(trace(q.source,q.target),indent=2))
    except ValueError as e: p.error(str(e))
if __name__=="__main__": main()
