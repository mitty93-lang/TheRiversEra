def variation(s):
    t=s.replace('0','');return sum(p!=q for p,q in zip(t,t[1:]))
