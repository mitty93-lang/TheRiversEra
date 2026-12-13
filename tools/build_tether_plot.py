# SPDX-License-Identifier: MIT
"""Regenerate the accessible TetherForge comparison SVG from versioned JSON."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"releases/RE-SPACE-001/v0.1.0/example-result.json"
rows=json.loads(DATA.read_text())["results"]
width,height=880,420
left,right,top,bottom=75,832,72,340
xmax=rows[0]["top_altitude_km"]
ymax=12
def points(x,y): return f"{left+(right-left)*x/xmax:.1f},{bottom-(bottom-top)*y/ymax:.1f}"
x=lambda v: left+(right-left)*v/xmax
y=lambda v: bottom-(bottom-top)*v/ymax
s=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 420" role="img" aria-labelledby="ttl desc">',
'<title id="ttl">TetherForge static taper with altitude</title>',
'<desc id="desc">Both material curves start at zero and rise beyond ten orders of magnitude by geostationary altitude. The illustrative one thousand times line is crossed well below the endpoint.</desc>',
'<rect width="880" height="420" rx="16" fill="#0c1b30"/>',
'<g font-family="system-ui,sans-serif" fill="#ecf9ff">',
'<text x="25" y="34" font-size="20" font-weight="700">Ideal tether taper vs altitude</text>',
'<text x="25" y="57" font-size="12" fill="#aecddd">Rotating Earth • constant axial stress • safety factor 2</text>']
for v in (0,3,6,9,12):
    s.append(f'<path d="M{left} {y(v):.1f}H{right}" stroke="#376078" stroke-width="1"/>')
    s.append(f'<text x="{left-11}" y="{y(v)+4:.1f}" text-anchor="end" font-size="12">{v}</text>')
for v,l in ((0,"0"),(10000,"10,000"),(20000,"20,000"),(30000,"30,000"),(xmax,"GEO")):
    s.append(f'<text x="{x(v):.1f}" y="{bottom+22}" text-anchor="middle" font-size="12">{l}</text>')
s.extend([f'<path d="M{left} {y(3):.1f}H{right}" stroke="#ccd3dc" stroke-dasharray="5 6"/>',
'<text x="567" y="268" font-size="12" fill="#d2dae7">Illustrative 1,000× taper</text>',
'<text x="452" y="392" text-anchor="middle" font-size="13">Altitude (km)</text>',
'<text x="17" y="220" text-anchor="middle" transform="rotate(-90 17 220)" font-size="13">log₁₀(top / base area)</text>'])
for row,color,name in zip(rows,("#64e7ec","#ffd278"),("Toray T1100G","Zylon HM")):
    pts=' '.join(points(p["altitude_km"],p["log10_area_ratio"]) for p in row["profile"])
    s.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="3.5"/>')
    oy=116 if name.startswith("Toray") else 137
    s.append(f'<circle cx="101" cy="{oy-4}" r="4" fill="{color}"/>')
    s.append(f'<text x="113" y="{oy}" fill="{color}" font-size="13">{name}</text>')
s.extend(['</g>','</svg>'])
(ROOT/"assets/tetherforge-taper.svg").write_text('\n'.join(s)+'\n',encoding="utf-8")
