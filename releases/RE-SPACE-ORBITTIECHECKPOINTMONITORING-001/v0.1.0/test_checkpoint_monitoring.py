from itertools import product
from random import Random
import unittest
from tie_checkpoint_monitoring import solve


def partitions(h,sc,cp,scheduled):
    rows=[(-1,0,-1),*sc]
    signatures=[[] for _ in rows]
    out=[]
    for t in range(h):
        for i,(a,n,k) in enumerate(rows):
            down=t in range(a,a+n)
            signatures[i].append((down,None if down and t not in scheduled else t==k))
        if t in cp:
            cluster={}
            for j,row in enumerate(signatures):cluster.setdefault(tuple(row),[]).append(j)
            out.append(sorted(tuple(a) for a in cluster.values()))
    return out


class Tests(unittest.TestCase):
    def test_illustrative_price_vs_count(self):
        args=dict(horizon=4,scenarios=[[0,2,0],[0,2,1],[1,2,1],[1,2,2]],checkpoints=[3])
        w=solve(**args,costs=[1,3,1,0])
        self.assertEqual((w["cost"],w["selected_slots"]),(2,[0,2]))
        self.assertEqual([o["eligible_slots"] for o in w["essential_obligations"]],[[0,1],[1,2]])
        w=solve(**args,costs=[1,1,1,1])
        self.assertEqual((w["cost"],w["selected_slots"]),(1,[1]))
        w=solve(**(args|{"checkpoints":[0,1,2,3]}),costs=[1,1,1,1])
        self.assertEqual((w["cost"],w["selected_slots"]),(2,[0,1]))

    def test_literal_all_masks(self):
        rng=Random(202612172050);checks=0
        for h in range(2,8):
            uni=[(a,n,k) for a in range(h) for n in range(1,h-a+1) for k in range(h)]
            for _ in range(12):
                sc=rng.sample(uni,rng.randrange(1,min(9,len(uni))+1))
                cp=sorted(rng.sample(range(h),rng.randrange(1,h+1)))
                costs=[rng.randrange(5) for _ in range(h)]
                full=partitions(h,sc,cp,set(range(h)))
                feasible=[]
                for flags in product((0,1),repeat=h):
                    cand=tuple(i for i,b in enumerate(flags) if b)
                    if partitions(h,sc,cp,set(cand))==full:
                        feasible.append((sum(costs[i] for i in cand),len(cand),cand))
                    checks+=1
                v=solve(h,sc,cp,costs)
                self.assertEqual(min(feasible),(v["cost"],len(v["selected_slots"]),tuple(v["selected_slots"])))
        self.assertEqual(checks,3024)
        print(f"72 generated cases / {checks} literal observation schedules")

    def test_empty_obligation_and_invalid_inputs(self):
        self.assertEqual(solve(4,[[1,1,1]],[0],[0,0,0,0])["selected_slots"],[])
        for bad in ([],[True],[4]):
            with self.assertRaises(ValueError):solve(4,[[1,1,1]],bad,[0,0,0,0])
        with self.assertRaises(ValueError):solve(4,[[1,1,1]],[0],[-1,2,3,4])

if __name__=="__main__":unittest.main()
