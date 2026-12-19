from itertools import combinations
def frontier(blockers,prices):
    rows=tuple(frozenset(s) for s in blockers);prices=dict(prices)
    if any(not row or not row<=set(prices) for row in rows) or any(type(x)!=int or x<0 or type(c)!=int or c<=0 for x,c in prices.items()):
        raise ValueError("known nonempty blockers with positive integer costs required")
    remaining=list(rows)
    result={0:(0,())}
    def prune(table):
        best=None;out={}
        for count,(cost,plan) in sorted(table.items()):
            if best is None or cost<best:
                out[count]=(cost,plan);best=cost
        return out
    while remaining:
        block=[remaining.pop()];nodes=set(block[0])
        i=0
        while i<len(remaining):
            if not nodes.isdisjoint(remaining[i]):
                row=remaining.pop(i);block.append(row);nodes.update(row);i=0
            else:i+=1
        local={}
        for n in range(len(nodes)+1):
            best=min(((sum(prices[j] for j in ids),ids) for ids in combinations(sorted(nodes),n)
                      if all(not s.isdisjoint(ids) for s in block)),default=None)
            if best is not None:local[n]=best
        incoming={}
        for n,(cost,ids) in result.items():
            for m,(extra,more) in prune(local).items():
                item=(cost+extra,tuple(sorted(ids+more)))
                if n+m not in incoming or item<incoming[n+m]:incoming[n+m]=item
        result=prune(incoming)
    return tuple((n,cost,ids) for n,(cost,ids) in sorted(result.items()))
