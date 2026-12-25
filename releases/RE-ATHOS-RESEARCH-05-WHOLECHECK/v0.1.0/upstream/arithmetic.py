from fractions import Fraction as F
def whole(row):
    vals=[F(x) for x in row]
    return sum(vals), sum(vals)!=1
