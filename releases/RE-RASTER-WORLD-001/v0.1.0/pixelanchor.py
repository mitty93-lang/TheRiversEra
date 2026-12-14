"""Audit an ASCII raster world file without opening the image or assuming a CRS."""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path
import re

def decimal(s):
    if len(s)>96 or not re.fullmatch(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]{1,2})?',s):
        raise ValueError('expected a finite decimal with exponent magnitude at most 99')
    return F(s)

def parse(data):
    lines=data.splitlines()
    if len(lines)!=6: raise ValueError('world file must have exactly six lines')
    a,d,b,e,c,f=map(lambda l:decimal(l.strip()),lines)
    if a*e-b*d==0: raise ValueError('world file affine is singular')
    return a,d,b,e,c,f

def report(transform, width,height,points=()):
    if not 1<=width<=10**9 or not 1<=height<=10**9:
        raise ValueError('width and height must be 1 to 1000000000 pixels')
    a,d,b,e,c,f=transform
    half=F(1,2)
    det=a*e-b*d
    def forward(col,row): return c+a*col+b*row,f+d*col+e*row
    def inverse(x,y):
        x-=c
        y-=f
        return (e*x-b*y)/det,(-d*x+a*y)/det
    def strings(pair):return [str(k) for k in pair]
    corners=[forward(col,row) for col,row in ((-half,-half),(width-half,-half),
                                              (width-half,height-half),(-half,height-half))]
    xs,ys=zip(*corners)
    ground=[]
    for x,y in points:
        col,row=inverse(x,y)
        ground.append({'world_xy':strings((x,y)),'pixel_center_index':strings((col,row)),
                       'inside_outer_edges':-half<=col<=width-half and -half<=row<=height-half})
    return {'upper_left_center_xy':strings((c,f)),
            'outer_corners_xy':[strings(pt) for pt in corners],
            'bounding_box_xy':strings((min(xs),min(ys),max(xs),max(ys))),
            'center_to_outer_origin_xy':strings((-(a+b)/2,-(d+e)/2)),
            'pixel_area_square_map_units':str(abs(det)),
            'pixel_corner_transform':strings((corners[0][0],a,b,corners[0][1],d,e)),
            'world_points':ground}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('worldfile',type=Path)
    p.add_argument('--width',type=int,required=True)
    p.add_argument('--height',type=int,required=True)
    p.add_argument('--probe',action='append',nargs=2,default=[],metavar=('X','Y'))
    a=p.parse_args()
    try:
        with a.worldfile.open('rb') as f:
            data=f.read(2049)
        if len(data)>2048 or len(a.probe)>100:
            raise ValueError('world file exceeds 2048 bytes or more than 100 probes')
        result=report(parse(data.decode('ascii')),a.width,a.height,
                      [tuple(map(decimal,pair)) for pair in a.probe])
    except (OSError,ValueError) as e:
        p.exit(2,f'pixelanchor: {e}\n')
    print(json.dumps(result,sort_keys=True,indent=2))
if __name__=='__main__':
    main()
