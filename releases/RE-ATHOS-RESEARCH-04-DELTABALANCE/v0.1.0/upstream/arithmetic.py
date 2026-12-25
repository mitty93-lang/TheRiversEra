from fractions import Fraction

def integer(x):
    if type(x) is not int or not -1000<=x<=1000:
        raise ValueError("readings must be integers within ±1000")
    return x

def delta(row):
    return integer(row["after"])-integer(row["before"])

def summary(deltas):
    total=sum(deltas)
    return total,Fraction(total,len(deltas))
