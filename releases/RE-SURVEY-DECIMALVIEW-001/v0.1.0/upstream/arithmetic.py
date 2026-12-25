from decimal import Decimal,localcontext

def fmt(x):
    with localcontext() as ctx:
        ctx.prec=50
        return str((Decimal(x.numerator)/Decimal(x.denominator)).quantize(Decimal('0.000000000001')))
