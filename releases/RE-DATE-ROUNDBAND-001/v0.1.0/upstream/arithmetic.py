from decimal import Decimal as D, ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_EVEN
def shown(n, rounding=ROUND_HALF_EVEN):
    if n is None:
        return None
    x=n.quantize(D("0.001"),rounding=rounding)
    return format(abs(x) if not x else x,"f")
