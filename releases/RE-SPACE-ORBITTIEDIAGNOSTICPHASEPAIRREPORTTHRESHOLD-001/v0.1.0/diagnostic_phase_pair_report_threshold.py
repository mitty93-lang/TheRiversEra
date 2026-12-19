from diagnostic_phase_pair_survival import scenarios,PAIRS
def threshold(flips,erasures):
 if any(type(v)!=int or v<0 for v in (flips,erasures)):
  raise ValueError("nonnegative integer fault counts required")
 return 2*flips+erasures+1
def report():
 s=scenarios();q={}
 for p in PAIRS:
  a,b,c=s[(p[0],)],s[(p[1],)],s[p]
  full=min(map(len,(a,b,c)))
  blind=len(a&b&c)
  named=(min(len(a&c),len(b)),min(len(b&c),len(a)))
  q[p]=(blind,len(a&b),named,full)
 return q
if __name__=="__main__":
 print(report())
