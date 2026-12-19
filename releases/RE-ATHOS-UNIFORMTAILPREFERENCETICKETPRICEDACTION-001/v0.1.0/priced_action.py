from frontload import earliest
def choose(k,s,e,low,budget,early,late):
 if any(type(x)!=int or x<1 for x in (early,late)) or type(budget)!=int or budget<0:
  raise ValueError("positive integer prices and nonnegative budget required")
 return min((earliest(k,s,e,(a,b),low),a,b) for a in range(budget//early+1) for b in [(budget-a*early)//late])[:1]
if __name__=="__main__":
 print(choose(4,4,1,6,5,3,1)[0])
