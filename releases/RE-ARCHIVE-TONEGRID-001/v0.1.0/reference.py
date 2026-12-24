"""Independent classroom coordinate-pair and exact frequency oracle."""
from collections import Counter
from fractions import Fraction
def metrics(flat,w,h,m):
    c=Counter(flat);hist=[sum(count for val,count in c.items() if k<=Fraction(16*val,m+1)<k+1) for k in range(16)]
    coords={(i//w,i%w):v for i,v in enumerate(flat)}
    hp=[abs(v-coords[(i,j+1)]) for (i,j),v in coords.items() if (i,j+1) in coords]
    vp=[abs(v-coords[(i+1,j)]) for (i,j),v in coords.items() if (i+1,j) in coords]
    return c,hist,sum(hp),sum(vp)
