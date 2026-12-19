def minimum_price(k,n,e,prices):
    """Regular stride k, fixed target 9/(10*k), one more exception than price entries."""
    prices=tuple(prices)
    if any(type(x)!=int or x<1 for x in (k,n,e,*prices)):raise ValueError("positive integer inputs required")
    total=paid=0
    for j in range(len(prices)+2):
        w=n+j*e
        needed=max(0,(10*(w%k)-w+k-1)//k)
        if j<2:
            if needed:return None
        elif needed>paid:
            total+=(needed-paid)*min(prices[:j-1]);paid=needed
    return total
if __name__=="__main__":
    print({n:minimum_price(4,n,1,(3,1)) for n in (12,16,20,24)})
