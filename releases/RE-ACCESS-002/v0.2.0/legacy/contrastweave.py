#!/usr/bin/env python3
"""Evaluate declared sRGB foreground/background stacks against WCAG 2.2 contrast thresholds."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import json
from pathlib import Path
import re
import sys

THRESHOLDS={
 "aa-text":(4.5,"1.4.3"),"aa-large-text":(3.0,"1.4.3"),
 "aaa-text":(7.0,"1.4.6"),"aaa-large-text":(4.5,"1.4.6"),
 "aa-nontext":(3.0,"1.4.11"),
}
COLOR=re.compile(r"#[0-9a-fA-F]{6}(?:[0-9a-fA-F]{2})?\Z")
NAME=re.compile(r"[A-Za-z0-9_. -]{1,80}\Z")

def rgb(color):
    if not isinstance(color,str) or not COLOR.fullmatch(color):
        raise ValueError("expected #RRGGBB or #RRGGBBAA")
    s=(color+"ff" if len(color)==7 else color)[1:]
    return tuple(int(s[i:i+2],16)/255 for i in range(0,8,2))

def over(f,b):
    # The background is already opaque. Retain fractional sRGB before luminance conversion.
    return tuple(f[i]*f[3]+b[i]*(1-f[3]) for i in range(3))

def lum(color):
    def linear(c):return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
    return sum(w*linear(c) for w,c in zip((.2126,.7152,.0722),color))

def measure(f,b,c):
    if c[3]!=1:raise ValueError("canvas must be opaque")
    surface=over(b,c)
    ink=over(f,surface)
    lo,hi=sorted((lum(ink),lum(surface)))
    return (hi+.05)/(lo+.05)

def fields(obj,required,optional=()):
    if not isinstance(obj,dict) or not set(required)<=obj.keys()<=set(required)|set(optional):
        raise ValueError("unexpected or missing JSON fields")

def name(s):
    if not isinstance(s,str) or not NAME.fullmatch(s) or not s.strip():
        raise ValueError("name must contain 1–80 supported characters")

def audit(doc):
    fields(doc,("tokens","pairs"),("themes",))
    source=doc["tokens"]
    if not isinstance(source,dict) or not 1<=len(source)<=512:
        raise ValueError("provide 1–512 tokens")
    for s,v in source.items():name(s);rgb(v)
    themes=doc.get("themes",{})
    if not isinstance(themes,dict) or len(themes)>16 or "default" in themes:
        raise ValueError("provide at most 16 themes; 'default' is reserved")
    for s,patch in themes.items():
        name(s)
        if not isinstance(patch,dict) or patch.keys()-source.keys():
            raise ValueError(f"undefined theme token in {s}")
        for v in patch.values():rgb(v)
    pairs=doc["pairs"]
    if not isinstance(pairs,list) or not 1<=len(pairs)<=2000:
        raise ValueError("provide 1–2,000 pairs")
    used=set()
    for p in pairs:
        fields(p,("id","foreground","background","rule"),("canvas",))
        name(p["id"])
        if p["id"] in used:raise ValueError(f"duplicate pair: {p['id']}")
        used.add(p["id"])
        for key in ("foreground","background","rule"):
            if not isinstance(p[key],str):raise ValueError(f"{key} must be a string")
        if p["rule"] not in THRESHOLDS:raise ValueError(f"unknown rule: {p['rule']}")
    reports=[]
    for theme,patch in [("default",{}),*sorted(themes.items())]:
        palette={k:rgb(v) for k,v in (source|patch).items()}
        rows=[]
        for p in pairs:
            try:
                f=palette[p["foreground"]];b=palette[p["background"]]
                canvas=p.get("canvas")
                if canvas is None:
                    if b[3]!=1:raise ValueError("a translucent background requires an explicit opaque canvas token")
                    c=b
                elif not isinstance(canvas,str):raise ValueError("canvas must name a token")
                else:c=palette[canvas]
                ratio=measure(f,b,c)
            except KeyError as e:raise ValueError(f"undefined token {e.args[0]!r} for pair {p['id']!r}") from None
            except ValueError as e:raise ValueError(f"{p['id']} ({theme}): {e}") from None
            minimum,criterion=THRESHOLDS[p["rule"]]
            rows.append(dict(id=p["id"],criterion=criterion,rule=p["rule"],min_ratio=minimum,
                ratio=ratio,display_ratio=f"{ratio:.2f}:1",passes=ratio>=minimum))
        reports.append(dict(theme=theme,failures=sum(not q["passes"] for q in rows),pairs=rows))
    return dict(schema_version=1,audit="declared_srgb_color_pairs_only",themes=reports,
                failures=sum(r["failures"] for r in reports))

def duplicate_safe(pairs):
    result={}
    for k,v in pairs:
        if k in result:raise ValueError(f"duplicate JSON member {k!r}")
        result[k]=v
    return result

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest",type=Path)
    p.add_argument("--fail",action="store_true",help="exit 1 on a measured contrast failure")
    a=p.parse_args(argv)
    try:
        with a.manifest.open("rb") as f:raw=f.read(1_000_001)
        if len(raw)>1_000_000:raise ValueError("manifest exceeds 1 MB")
        data=json.loads(raw.decode("utf-8-sig"),object_pairs_hook=duplicate_safe)
        report=audit(data)
    except (ValueError,OSError,RecursionError) as e:
        print(f"contrastweave: {e}",file=sys.stderr);return 2
    print(json.dumps(report,indent=2,allow_nan=False))
    return int(a.fail and report["failures"]>0)

if __name__=="__main__":raise SystemExit(main())
