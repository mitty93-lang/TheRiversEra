# SPDX-License-Identifier: MIT
import json,sys
def solve(data):
    initial,demand,steps=data
    if type(initial) is not int or type(demand) is not int or initial<0 or demand<0: raise ValueError()
    if type(steps) is not list or not steps or any(type(x) is not int for x in steps): raise ValueError()
    cumulative=peak=drawdown=0
    for change in steps:
        cumulative+=change-demand
        if initial+cumulative<0: return "impossible"
        drawdown=max(drawdown,peak-cumulative)
        peak=max(peak,cumulative)
    return max(initial,drawdown)

if __name__=='__main__':
    print('Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra',file=sys.stderr)
    try:print(json.dumps(solve(json.load(sys.stdin))))
    except (ValueError,TypeError,KeyError,OverflowError):sys.exit(2)
