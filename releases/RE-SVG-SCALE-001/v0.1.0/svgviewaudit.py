"""Audit declared SVG viewBox sizing, without rendering or fetching resources."""
from fractions import Fraction as F
import json,re,sys
from xml.etree import ElementTree as ET
UNITS={'':F(1),'px':F(1),'in':F(96),'cm':F(4800,127),'mm':F(480,127),'pt':F(4,3),'pc':F(16),'Q':F(120,127)}
NUM=r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)'
SVG='{http://www.w3.org/2000/svg}'

def length(s):
    m=re.fullmatch('('+NUM+')(px|in|cm|mm|pt|pc|Q)?',s.strip())
    if not m or len(m[1])>32:raise ValueError('root dimensions need explicit supported absolute lengths')
    v=F(m[1])*UNITS[m[2] or '']
    if v<=0:raise ValueError('nonpositive dimension')
    return v

def audit(s):
    if re.search(r'<!DOCTYPE|<!ENTITY|<\?xml-stylesheet',s,re.I):raise ValueError('document type, entities or external stylesheet not supported')
    el=ET.fromstring(s)
    if el.tag not in ('svg',SVG+'svg'):raise ValueError('not an SVG root')
    if 'style' in el.attrib or any(isinstance(x.tag,str) and x.tag.split('}')[-1]=='style' for x in el.iter()):
        raise ValueError('author styles require separate layout review')
    w,h=(length(el.get(k,'')) for k in ('width','height'))
    b=re.split(r'[ ,\t\r\n]+',el.get('viewBox','').strip())
    if len(b)!=4 or any(len(z)>32 or not re.fullmatch(NUM,z) for z in b):raise ValueError('expected four exact viewBox numbers')
    x,y,a,d=map(F,b)
    if min(a,d)<=0:raise ValueError('nonpositive viewBox')
    fields=el.get('preserveAspectRatio','xMidYMid meet').split()
    if fields==['none']:
        ax,ay=F(0),F(0); sx,sy=w/a,h/d; mode='none'
    else:
        if not fields or len(fields)>2:raise ValueError('unsupported preserveAspectRatio')
        m=re.fullmatch(r'x(Min|Mid|Max)Y(Min|Mid|Max)',fields[0])
        mode=fields[1] if len(fields)==2 else 'meet'
        if not m or mode not in ('meet','slice'):raise ValueError('unsupported preserveAspectRatio')
        offsets={'Min':F(0),'Mid':F(1,2),'Max':F(1)}
        ax,ay=map(offsets.get,m.groups())
        sx=sy=(min if mode=='meet' else max)(w/a,h/d)
    return {'mode':mode,'viewport_px':list(map(str,(w,h))),'scale':list(map(str,(sx,sy))),
            'translation_px':list(map(str,((w-a*sx)*ax-x*sx,(h-d*sy)*ay-y*sy))),
            'letterbox':mode=='meet' and (a*sx<w or d*sy<h),
            'slice_overflow':mode=='slice' and (a*sx>w or d*sy>h)}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: svgviewaudit.py file.svg')
        with open(sys.argv[1],'rb') as f:r=f.read(1048577)
        if len(r)>1048576:raise ValueError('file too large')
        print(json.dumps(audit(r.decode('utf-8-sig')),sort_keys=True))
    except (OSError,ValueError,ET.ParseError,RecursionError) as e:
        print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
