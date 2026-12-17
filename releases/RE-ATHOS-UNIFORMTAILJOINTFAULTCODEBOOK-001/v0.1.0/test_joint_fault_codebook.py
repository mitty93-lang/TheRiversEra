from itertools import product
from random import Random
import unittest
from joint_fault_codebook import solve


def receipt_oracle(width,erasures,flips):
    classes=tuple(i for i,k in enumerate(width) for _ in range(k))
    N=len(classes); zero=tuple(0 for _ in range(N))
    E=[];F=[]
    for mask in product((0,1),repeat=N):
        counts=tuple(sum(flag for flag,c in zip(mask,classes) if c==i) for i in range(len(width)))
        for dest,budget in [(E,erasures),(F,flips)]:
            if any(all(a<=b for a,b in zip(counts,x)) for x in budget):dest.append(mask)
    patterns=[(a,b) for a in E for b in F if not any(i and j for i,j in zip(a,b))]
    words=list(product((0,1),repeat=N))
    received={w:frozenset(tuple(None if a else bit^b for bit,a,b in zip(w,g,t)) for g,t in patterns) for w in words}
    def search(rest,n):
        if n==0:return True
        for i,u in enumerate(rest):
            if len(rest)-i<n:return False
            compatible=[v for v in rest[i+1:] if not received[u]&received[v]]
            if search(compatible,n-1):return True
        return False
    return received,search,words


class Test(unittest.TestCase):
    def test_geometry(self):
        rs=Random(211017)
        for i in range(60):
            k=2+i%2;w=tuple(rs.randrange(3) for _ in range(k));n=rs.randrange(2,5)
            E=[tuple(rs.randrange(2) for _ in range(k)) for j in range(rs.randrange(1,3))]
            F=[tuple(rs.randrange(2) for _ in range(k)) for j in range(rs.randrange(1,3))]
            recv,check,words=receipt_oracle(w,E,F)
            f=solve([w],E,F,n)["frontier"]
            self.assertEqual(bool(f),check(words,n))
            if f:
                found=[tuple(map(int,b.replace('|',''))) for b in f[0]["codebook"]]
                self.assertEqual(len(set(found)),n)
                self.assertTrue(all(not recv[x]&recv[y] for j,x in enumerate(found) for y in found[j+1:]))
        print("60 literal received-set compatibility graphs")

    def test_worked(self):
        compare=[]
        widths=list(product(range(5),range(4)))
        for F in ([[1,0]],[[1,0],[0,1]]):
            g=solve(widths,[[1,1]],F,4)
            compare.append([x["width"] for x in g["frontier"]])
            for z in g["frontier"]:
                recv,_,_=receipt_oracle(z["width"],[[1,1]],F)
                W=[tuple(map(int,a.replace('|',''))) for a in z['codebook']]
                self.assertTrue(all(not recv[x]&recv[y] for j,x in enumerate(W) for y in W[j+1:]))
            for width in g["checked_infeasible_widths"]:
                _,check,words=receipt_oracle(width,[[1,1]],F)
                self.assertFalse(check(words,4))
        self.assertEqual(compare, [[[0,3],[4,2]], [[4,3]]])
        print("worked frontiers",compare)

    def test_validation(self):
        for q in [[],[[True,0]],[[6,6]],[[0,0],[0]]]:
            with self.assertRaises(ValueError):solve(q,[[0,0]],[[0,0]],4)
        self.assertEqual(solve([[1,0],[2,0]],[[0,0]],[[0,0]],3)['frontier'][0]['width'],[2,0])

if __name__=='__main__':unittest.main()
