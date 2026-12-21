"""Generate editable mm SVG sheets for the MB-01 optical proof kit."""
from html import escape
from pathlib import Path
P=Path(__file__).resolve().parent/"drawings"
P.mkdir(exist_ok=True)
def svg(name,w,h,body):
    t=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}" role="img">
<title>{escape(name)}</title>
<defs><marker id="end" markerWidth="5" markerHeight="5" refX="4" refY="2.5" orient="auto"><path fill="#244f66" d="M0 0L5 2.5 0 5Z"/></marker><style>text{{font:3px sans-serif;fill:#153346}}.head{{font-size:5px;font-weight:bold}}.lab{{font-weight:bold}}.rule{{stroke:#244f66;stroke-width:.35;fill:none}}.dash{{stroke:#899da6;stroke-width:.35;stroke-dasharray:1.4,1;fill:none}}.arr{{stroke:#244f66;stroke-width:.5;fill:none;marker-end:url(#end)}}.box{{fill:#eff5f7;stroke:#244f66;stroke-width:.35}}</style></defs>
{''.join(body)}
</svg>
'''
    (P/(name+".svg")).write_text(t,encoding="utf-8")
def txt(x,y,s,c=""):
    return f'<text x="{x}" y="{y}" class="{c}">{escape(s)}</text>'
def line(a,b,c,d,t="rule"):
    return f'<path class="{t}" d="M{a},{b}L{c},{d}"/>'
def box(x,y,w,h,c="box"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" class="{c}"/>'

a=[txt(10,13,"MB-01 / O-01 • OPTICAL STATION","head"),txt(10,20,"PLAN / SECTION • dimensions in mm • print at 100% only for scale checks")]
a.extend([box(30,30,100,64),box(40,43,80,38),line(18,62,143,62,"dash"),box(70,43,20,8),txt(71,48,"ROI"),txt(97,40,"strip edge"),
          txt(35,27,"100 base"),txt(41,90,"strip width 38.0"),txt(35,99,"top plan / base outline 100 x 64"),line(35,107,128,107,"arr"),txt(42,113,"forward feed direction"),
          txt(155,30,"SECTION S–S / CAMERA ABOVE","lab"),box(157,79,111,4),box(177,77,71,2),line(163,77,260,77,"dash"),
          box(185,40,31,10),txt(190,46,"camera"),line(188,51,179,76,"arr"),line(213,51,194,76,"arr"),txt(216,38,"Lens height: set on fixture"),
          txt(216,44,"No optical zoom changes between trials"),txt(198,71,"read plane"),txt(211,89,"base 4 mm"),txt(161,97,"ROI: fixed 20 longitudinal x 8 inward"),
          txt(161,104,"Mask pixels outside the selected edge window."),
          txt(10,131,"DATUM A: base top • DATUM B: guide edge • DATUM C: optical window center"),
          txt(10,139,"All dimensions are nominal design targets. Check actual print, media fit and focus before logging runs."),txt(10,149,"Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC · RE-MOBIUS-EDGE-001 · Rev A")])
svg("O-01-optical-station",280,155,a)

a=[txt(10,14,"MB-01 / T-02 • EDGE ADDRESS AND CONTROL","head"),txt(10,21,"Topology schematic • not to scale")]
for y,l in [(34,"UNTWISTED / two closed edge paths"),(79,"HALF-TWIST / one closed boundary")]:
    a+=[txt(10,y,l,"lab"),line(21,y+8,142,y+8,"arr"),line(21,y+24,142,y+24,"arr"),
        txt(22,y+6,"run A • position 00 → 23"),txt(22,y+22,"run B • position 00 → 23"),txt(150,y+8,"seam")]
    if y==34:
        a+=[txt(164,y+11,"A returns to A"),txt(164,y+24,"B returns to B")]
    else:
        a+=[line(146,y+8,159,y+24),line(146,y+24,159,y+8),txt(164,y+11,"A feeds B"),txt(164,y+24,"B feeds A")]
a+=[box(10,116,250,27),txt(14,123,"ADDRESS PATH","lab"),txt(14,130,"Read station index and edge witness in separate windows; compare with predeclared target."),
    txt(14,136,"Unknown or contradictory cue → HOLD. Match → read payload. Record truth separately."),
    txt(10,152,"The longitudinal position repeats on the second run. A lap counter is not a phase witness."),
    txt(10,160,"Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC · RE-MOBIUS-EDGE-001 · Rev A")]
svg("T-02-topology-and-witness",275,166,a)

a=[txt(10,14,"MB-01 / M-03 • PRINTABLE OPTICAL COUPON","head"),txt(10,21,"Print at actual size. Repeat on the reverse face with the same physical edges registered."),
   txt(10,29,"Mark short ends before cutting: datum end x0 at left; plain end x260 at right."),
   box(10,38,260,38,"rule"),line(20,38,20,76,"dash"),line(260,38,260,76,"dash"),
   txt(10,34,"x0"),txt(254,34,"x250"),txt(267,34,"x260"),txt(10,84,"A: outer top edge, witness 10 | B: outer bottom edge, witness 01"),
   txt(10,91,"Seam guards: 0..10 and 250..260 mm. 24 station centers per run, 15 + 10s mm, s = 0..23."),
   line(10,106,110,106),line(10,102,10,109),line(110,102,110,109),txt(37,113,"100 mm scale check"),
   txt(10,124,"Cells are read from the currently visible edge inward. See interface.md for bit order."),
   txt(10,135,"Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC · RE-MOBIUS-EDGE-001 · Rev A")]
def mark(x,y):
    return f'<rect x="{x:.2f}" y="{y:.2f}" width=".72" height=".72" fill="#111"/>'
for station in range(24):
    start=20+10*station
    for edge in range(2):
        def roi(v):return 38+v if edge==0 else 76-v-.72
        for k,bit in enumerate((1,0) if edge==0 else (0,1)):
            if bit:a.append(mark(start+.9+1.35*k,roi(1)))
        for k in range(5):
            if station&(1<<k):a.append(mark(start+.9+1.35*k,roi(2.8)))
        value=(station*37+edge*83+17)%256
        for k in range(8):
            if value&(1<<k):a.append(mark(start+.9+1.35*(k%4),roi(4.65+1.2*(k//4))))
        if (station.bit_count()+edge+value.bit_count())%2:a.append(mark(start+7.65,roi(4.65)))
        a.append(mark(start+7.65,roi(1)))
svg("M-03-printable-coupon",279,142,a)
