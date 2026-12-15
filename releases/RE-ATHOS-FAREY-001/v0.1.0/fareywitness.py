"""Count reduced ratios in a closed interval, with exact boundary witnesses."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import re

def fraction(value):
    if not isinstance(value, str) or not re.fullmatch(r'[0-9]{1,12}(?:/[1-9][0-9]{0,11})?', value):
        raise ValueError('bounds must be nonnegative integer or p/q strings')
    return Fraction(value)

def farey(order):
    a, b, c, d = 0, 1, 1, order
    yield a, b
    while c <= d:
        yield c, d
        if c == d:
            return
        k = (order+b)//d
        a, b, c, d = c, d, k*c-a, k*d-b

def analyze(cfg):
    if not isinstance(cfg, dict) or set(cfg) != {'order', 'lower', 'upper'}:
        raise ValueError('expected order, lower and upper')
    n = cfg['order']
    if type(n) is not int or not 1 <= n <= 2000:
        raise ValueError('order must be an integer from 1 to 2000')
    lo, hi = fraction(cfg['lower']), fraction(cfg['upper'])
    if not 0 <= lo <= hi <= 1:
        raise ValueError('bounds must satisfy 0 <= lower <= upper <= 1')
    lower_n, lower_d, upper_n, upper_d = lo.numerator, lo.denominator, hi.numerator, hi.denominator
    below = above = first = last = None
    count = 0
    for p, q in farey(n):
        if p*lower_d < q*lower_n:
            below = (p, q)
        elif p*upper_d > q*upper_n:
            above = (p, q)
            break
        else:
            if first is None:
                first = (p, q)
            last = (p, q)
            count += 1
    def fmt(pair):
        return None if pair is None else str(Fraction(*pair))
    return dict(order=n, lower=str(lo), upper=str(hi), count=count,
                first=fmt(first), last=fmt(last), predecessor=fmt(below),
                successor=fmt(above))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    ns = parser.parse_args()
    try:
        with ns.input.open('rb') as handle:
            raw = handle.read(4097)
        if len(raw) > 4096:
            raise ValueError('input exceeds 4096 bytes')
        result = analyze(json.loads(raw))
    except (OSError, ValueError, RecursionError) as exc:
        parser.exit(2, f'fareywitness: {exc}\n')
    print(json.dumps(result, indent=2))

if __name__ == '__main__':
    main()
