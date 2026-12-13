"""SpectraPin: offline wavelength calibration and out-of-fit validation.
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | Licensed under MIT.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re


def keys(x,names):
    if not isinstance(x,dict) or set(x)!=set(names.split()):
        raise ValueError("Expected exactly: "+names)
    return x


def scalar(x,lo,hi,name):
    if type(x) not in (int,float) or not lo<=x<=hi:
        raise ValueError(name+" must be finite and in range")
    return float(x)


def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,47}',x):
        raise ValueError('Invalid observation ID')
    return x


def qr(a,b):
    """Small-column weighted solve by twice-reorthogonalized modified Gram-Schmidt."""
    q=[]; n=len(a); r=[[0.0]*n for _ in range(n)]
    for j,v in enumerate(a):
        u=list(v)
        for _ in range(2):
            for i,col in enumerate(q):
                delta=math.fsum(x*y for x,y in zip(col,u))
                r[i][j]+=delta
                u=[x-delta*y for x,y in zip(u,col)]
        norm=math.sqrt(math.fsum(x*x for x in u))
        if norm <= 1e-9 or (j and norm < r[0][0]*1e-7):
            raise ValueError('Calibration points are rank-deficient or poorly conditioned')
        r[j][j]=norm
        q.append([x/norm for x in u])
    c=[math.fsum(x*y for x,y in zip(row,b)) for row in q]
    for i in range(n-1,-1,-1):
        c[i]=(c[i]-math.fsum(r[i][j]*c[j] for j in range(i+1,n)))/r[i][i]
    return c


def calibrate(doc):
    keys(doc,'medium unit degree direction holdout_limit_nm references observations queries')
    conversion={'nm':1.,'angstrom':0.1}
    if doc['medium'] not in ('air','vacuum') or not isinstance(doc['unit'],str) or doc['unit'] not in conversion:
        raise ValueError('Declare air or vacuum and nm or angstrom')
    scale=conversion[doc['unit']]
    n=doc['degree']
    if type(n) is not int or n not in (1,2) or doc['direction'] not in ('increasing','decreasing'):
        raise ValueError('Use degree 1 or 2 and an explicit monotonic direction')
    epsilon=scalar(doc['holdout_limit_nm'],.000001,100,'holdout_limit_nm')
    references=doc['references']
    if not isinstance(references,dict) or not 5<=len(references)<=2000:
        raise ValueError('Provide 5 to 2000 reference lines')
    table={}
    for k,v in references.items():
        ident(k)
        table[k]=scalar(v,100/scale,10000/scale,'wavelength')*scale
    if not isinstance(doc['observations'],list) or not 5<=len(doc['observations'])<=2000:
        raise ValueError('Provide 5 to 2000 observations')
    training=[]; held=[]; used=set(); pixels=[]
    for x in doc['observations']:
        keys(x,'id pixel sigma_nm set')
        i=ident(x['id'])
        if i in used or i not in table:
            raise ValueError('Unknown or duplicate reference line')
        used.add(i)
        p=scalar(x['pixel'],0,1e7,'pixel')
        sigma=scalar(x['sigma_nm'],.000001,100,'sigma_nm')
        pixels.append(p)
        row=(i,p,table[i],sigma)
        if x['set']=='fit': training.append(row)
        elif x['set']=='validate': held.append(row)
        else: raise ValueError('Choose fit or validate')
    if len(training)<n+2 or len(held)<2 or len(set(pixels))!=len(pixels):
        raise ValueError('Need degree+2 fit lines, at least two holdout lines, and distinct pixels')
    lo=min(r[1] for r in training)
    hi=max(r[1] for r in training)
    if hi-lo<1.0:
        raise ValueError('Calibration pixels must span at least one pixel')
    mid=(lo+hi)/2; radius=(hi-lo)/2
    def x(p): return (p-mid)/radius
    if any(not lo<=p<=hi for _,p,_,_ in held):
        raise ValueError('Holdout pixels must be inside the calibrated interval')
    s0=min(r[3] for r in training)
    weights=[s0/r[3] for r in training]
    c=qr([[w*x(row[1])**i for w,row in zip(weights,training)] for i in range(n+1)],
         [w*row[2] for w,row in zip(weights,training)])
    orient=1 if doc['direction']=='increasing' else -1
    derivative=[orient*(c[1]+(2*c[2]*end if n==2 else 0)) for end in (-1,1)]
    if min(derivative)<=1e-10:
        raise ValueError('Fitted polynomial is not strictly monotonic in the declared direction')
    def fit(p): return math.fsum(v*x(p)**i for i,v in enumerate(c))
    def results(rows):
        return [{'id':i,'pixel':p,'reference_nm':target,'predicted_nm':fit(p),'residual_nm':fit(p)-target}
                for i,p,target,_ in rows]
    observed=results(held)
    biggest=max(abs(r['residual_nm']) for r in observed)
    queries=doc['queries']
    if not isinstance(queries,list) or len(queries)>10000:
        raise ValueError('Provide up to 10000 query pixels')
    queries=[scalar(p,lo,hi,'query pixel (no extrapolation)') for p in queries]
    return {'schema':'spectrapin.v1','medium':doc['medium'],'unit':'nm','degree':n,'direction':doc['direction'],
            'domain_px':[lo,hi],'pixel_center':mid,'pixel_scale':radius,'coefficients_nm':c,
            'training':results(training),'holdout':observed,'holdout_limit_nm':epsilon,
            'holdout_rmse_nm':math.sqrt(math.fsum(r['residual_nm']**2 for r in observed)/len(observed)),
            'holdout_max_abs_nm':biggest,'accepted':biggest<=epsilon,
            'predictions':[{'pixel':p,'wavelength_nm':fit(p)} for p in queries] if biggest<=epsilon else []}


def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d: raise ValueError('Duplicate JSON field')
        d[k]=v
    return d


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('observations',type=Path);a=p.parse_args()
    try:
        with a.observations.open('rb') as f: raw=f.read(1_048_577)
        if len(raw)>1_048_576: raise ValueError('Input exceeds 1 MiB')
        result=calibrate(json.loads(raw,object_pairs_hook=unique))
        result['input_sha256']=hashlib.sha256(raw).hexdigest()
        print(json.dumps(result,indent=2,allow_nan=False))
    except (ValueError,OSError,RecursionError,OverflowError) as e:
        p.exit(2,'SpectraPin: '+str(e)+'\n')
    return 0 if result['accepted'] else 1


if __name__=='__main__':
    raise SystemExit(main())
