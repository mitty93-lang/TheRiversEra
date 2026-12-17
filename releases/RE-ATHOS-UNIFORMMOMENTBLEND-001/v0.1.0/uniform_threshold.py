from fractions import Fraction as F
from itertools import product
from math import factorial
import argparse,json
def cdf(intervals,x):
 pairs=[(F(a),F(b)) for a,b in intervals];x=F(x)
 if not 1<=len(pairs)<=12 or any(a>=b for a,b in pairs):raise ValueError("invalid supports")
 l=sum(a for a,b in pairs);w=[b-a for a,b in pairs];n=len(w)
 if x<=l:return F(0)
 if x>=l+sum(w):return F(1)
 d=F(factorial(n))
 for z in w:d*=z
 return sum((-1 if sum(bits)%2 else 1)*max(0,x-l-sum(q for q,flag in zip(w,bits) if flag))**n for bits in product((0,1),repeat=n))/d
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("threshold");p.add_argument("intervals_json");a=p.parse_args()
 z=cdf(json.loads(a.intervals_json),a.threshold)
 print(json.dumps({"probability_sum_at_or_below":str(z),"probability_above":str(1-z),"declared_independent_uniform_model":True},sort_keys=True))
