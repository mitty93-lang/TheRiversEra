"""Independent high-precision opaque sRGB classroom ratio oracle."""
from decimal import Decimal as D,localcontext
def luminosity(color):
    with localcontext() as ctx:
        ctx.prec=50
        channels=[D(int(color[i:i+2],16))/255 for i in (1,3,5)]
        return sum((w*(v/D("12.92") if v<=D(".04045") else ((v+D(".055"))/D("1.055"))**D("2.4")) for w,v in zip((D(".2126"),D(".7152"),D(".0722")),channels)),D(0))
def ratio(a,b):
    with localcontext() as ctx:
        ctx.prec=45
        x,y=sorted((luminosity(a),luminosity(b)))
        return (y+D(".05"))/(x+D(".05"))
