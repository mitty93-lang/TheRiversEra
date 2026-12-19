from cohort_linear import solve
def schedule(u,v,a,b,e,low,high,count):
    result=solve(u,v,a,b,e,low,high,count)
    if result is None:return None
    regret,x,y,p,q,m=result
    k=a+b;n=k+e+1;T=2*k+e+1
    return regret,(count,p,q,m,n,T,x-p*n)
def at(plan,index):
    count,p,q,m,n,T,aggregate=plan
    if type(index)!=int or not 0<=index<count:raise IndexError(index)
    first=index*p//count
    if (index+1)*p//count>first:return n,0
    i=index-first
    rest=count-p
    second=i*q//rest
    if (i+1)*q//rest>second:return 0,n
    j=i-second
    x=(j+1)*aggregate//m-j*aggregate//m
    return x,T-x
