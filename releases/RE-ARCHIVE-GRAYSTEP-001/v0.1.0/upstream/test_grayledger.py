from collections import Counter
from fractions import Fraction
from pathlib import Path
from random import Random
import unittest
from grayledger import audit

class GrayTests(unittest.TestCase):
    def test_published_fixture(self):
        r=audit(Path(__file__).with_name('EXAMPLE.pgm').read_bytes())
        self.assertEqual((r['width'],r['height'],r['bytes_per_sample'],r['mean_sample_exact']), (3,2,2,'21849/2'))
        self.assertEqual((r['min_sample'],r['max_sample'],r['black_samples'],r['maxval_samples']),(0,65535,2,1))
    def test_independent_counts(self):
        rng=Random(1550)
        for m in (1,2,15,31,255,256,1023,65535):
            for n in range(1,19):
                v=[rng.randrange(m+1) for _ in range(n)]
                raw=b''.join(x.to_bytes(1 if m<256 else 2,'big') for x in v)
                rt=audit(f'P5\n{n} 1\n{m}\n'.encode()+raw)
                counts=Counter(v)
                histogram=[sum(c for i,c in counts.items() if j*(m+1)<=16*i<(j+1)*(m+1)) for j in range(16)]
                self.assertEqual((rt['histogram_16'],rt['mean_sample_exact']),(histogram,str(Fraction(sum(v),n))))
    def test_negatives_and_whitespace(self):
        self.assertEqual(audit(b'P5\n1 1\n255\n\n')['min_sample'],10)
        for x in (b'P2\n1 1\n5\n0',b'P5\n1 1\n5\n\x06',b'P5\n1 1\n255\n',
                  b'P5\n1 1\n255\n\x00\xab',b'P5\n0 1\n255\n'):
            with self.assertRaises(ValueError):
                audit(x)
