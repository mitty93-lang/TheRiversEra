# SPDX-License-Identifier: MIT
"""OrbitReserve | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
Input [capacity Wh, signed changes Wh]. Find the minimum initial energy for an ideal lossless orbital reservoir with excess generation spilled. Work backwards from zero final requirement. Each prior state must cover the remaining need minus the next change. A need above capacity is impossible."""
import json,sys

def solve(x):

 c,d=x
 if type(c)!=int or c<0 or type(d)!=list or any(type(v)!=int for v in d):raise ValueError
 need=0
 for v in reversed(d):
  need=max(0,need-v)
  if need>c:return 'impossible'
 return need

if __name__=='__main__':
 print('Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra',file=sys.stderr)
 try:print(json.dumps(solve(json.load(sys.stdin)),allow_nan=False))
 except (KeyError,IndexError,ValueError,TypeError,OverflowError):sys.exit("Invalid input")
