"""Exact synthetic diagnostic classification: 0/1 worst-case terminal loss."""
from functools import lru_cache
from itertools import permutations

MASKS = (881,720,336,797,727,474)
LABELS = (0,1,2,0,0,2,0,0,0,1)
ALL = (1 << len(LABELS))-1
CLASSES = tuple(sum(1 << i for i,y in enumerate(LABELS) if y==k) for k in range(3))

def policy(cap, order=None, worlds=ALL):
    """Return a zero-loss policy, or None; skips are irreversible and free."""
    ordered = order is not None
    choices = tuple(range(len(MASKS))) if order is None else tuple(order)
    @lru_cache(None)
    def visit(s, left, remain):
        for label, cls in enumerate(CLASSES):
            if not s & ~cls:
                return ("label", label)
        if not left:
            return None
        for j in remain[:1] if ordered else remain:
            rest = tuple(i for i in remain if i != j)
            yes = s & MASKS[j]
            no = s ^ yes
            if yes and no:
                a = visit(no,left-1,rest)
                if a is not None:
                    b = visit(yes,left-1,rest)
                    if b is not None:
                        return ("ask",j,a,b)
            if ordered:
                return visit(s,left,rest)
        return None
    return visit(worlds,cap,choices)

def thresholds():
    orders=tuple(permutations(range(len(MASKS))))
    for cap in range(len(MASKS)+1):
        result=(cap, policy(cap) is not None, sum(policy(cap,o) is not None for o in orders))
        yield result
        if result[2]:
            return

if __name__ == "__main__":
    for row in thresholds():
        print(*row)
    print(policy(3))
