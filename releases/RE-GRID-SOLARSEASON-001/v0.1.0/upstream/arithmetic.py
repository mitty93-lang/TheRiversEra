import math
def balance(g, before, soc, spill, direct, served, loss):
    residual = math.fsum([g, before, -soc, -spill, -(direct+served), -loss])
    return residual
