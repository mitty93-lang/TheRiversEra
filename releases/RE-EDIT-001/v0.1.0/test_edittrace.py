import itertools
import json
import subprocess
import sys
import unittest
from collections import deque
from edittrace import trace

def graph(a,b):
    q=deque([(a,0)]); seen={a}
    while q:
        s,k=q.popleft()
        if s==b: return k
        nxt={s[:i]+s[i+1:] for i in range(len(s))}
        nxt.update(s[:i]+x+s[i+1:] for i in range(len(s)) for x in "ab")
        if len(s)<4: nxt.update(s[:i]+x+s[i:] for i in range(len(s)+1) for x in "ab")
        for z in nxt-seen: q.append((z,k+1))
        seen.update(nxt)

class Tests(unittest.TestCase):
    def test_known(self): self.assertEqual(trace("kitten","sitting")["distance"],3)
    def test_graph_and_replay(self):
        words=["".join(x) for n in range(5) for x in itertools.product("ab",repeat=n)]
        for a,b in itertools.product(words,repeat=2):
            r=trace(a,b); s=r["steps"]
            self.assertEqual(r["distance"],graph(a,b))
            self.assertEqual("".join(x[1] for x in s),a)
            self.assertEqual("".join(x[2] for x in s),b)
            self.assertEqual(sum(x[0]!="keep" for x in s),r["distance"])
    def test_empty(self): self.assertEqual(trace("","x")["steps"],[["insert","","x"]])
    def test_unicode(self): self.assertEqual(trace("e\u0301","é")["distance"],2)
    def test_limits(self):
        with self.assertRaises(ValueError): trace("x"*513,"x")
    def test_cli(self):
        x=json.loads(subprocess.check_output([sys.executable,"-B","edittrace.py","kitten","sitting"]))
        self.assertEqual(x["distance"],3)
