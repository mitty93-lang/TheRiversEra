def controls(vals):
    return [sum(i**p*x for i,x in enumerate(vals,1)) for p in range(3)]
