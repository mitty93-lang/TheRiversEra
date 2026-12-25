import ast
def combine(l,r,op):
    return tuple(x+(y if isinstance(op,ast.Mult) else -y) for x,y in zip(l,r))
