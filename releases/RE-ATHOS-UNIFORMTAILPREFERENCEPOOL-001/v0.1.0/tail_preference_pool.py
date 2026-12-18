"""Pool one budget across up-front plan tariffs and worst-path question charges."""
from fractions import Fraction as F
from tail_preference_tariffs import priced_portfolio

def pooled_frontier(menu,bounds,questions,prices,budget,epsilon=0,depth=2,groups=()):
    """Return rows (regret, prep quote, reserved question credits, ready menu, tree)."""
    if not menu or set(prices)!=set(menu) or any(type(x)!=int or x<1 for x in prices.values()):
        raise ValueError("each plan requires one positive integer preparation tariff")
    if type(budget)!=int or budget<min(prices.values()):
        raise ValueError("pooled budget must cover at least one plan")
    low=min(prices.values())
    tables={p:priced_portfolio(menu,bounds,questions,budget-p,prices,p,epsilon,depth,groups)
            for p in range(low,min(sum(prices.values()),budget)+1)}
    return {b:min((v,p0,q,ready,tree)
                  for prep,table in tables.items() if prep<=b
                  for q in range(b-prep+1)
                  for v,p0,ready,tree in (table[q],))
            for b in range(low,budget+1)}

def fixture(e=0):
    menu={"steady":(8,8),"middle":(3,9),"spiky":(0,10)}
    bounds=((F(7,10),F(7,10)),(F(3,10),F(3,10)))
    questions={F(3,8):(3,1),F(1,2):(2,2),F(7,12):(2,2)}
    prices={"steady":2,"middle":5,"spiky":1}
    return pooled_frontier(menu,bounds,questions,prices,11,epsilon=e)

if __name__=="__main__":
    import json
    print(json.dumps({str(e):fixture(e) for e in (F(0),F(1,40))},indent=2,default=str))
