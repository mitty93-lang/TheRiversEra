from fractions import Fraction
from io import BytesIO
from itertools import product
from pathlib import Path
import struct
import unittest
import wave
from pcmledger import inspect

class PCMTests(unittest.TestCase):
    def test_package_fixtures(self):
        d=Path(__file__).parent
        with (d/'EXAMPLE.wav').open('rb') as f:
            result=inspect(f)
        self.assertEqual((result['frames'],result['duration_seconds_exact'],result['top_level_chunks']),(48,'1/1000',3))
        with (d/'INVALID.wav').open('rb') as f,self.assertRaisesRegex(ValueError,'block alignment'):
            inspect(f)
    def test_independent_wave_reader(self):
        for channels,width,rate,n in product((1,2,4),(1,2,3,4),(8000,44100,48000),(24,48,96)):
            s=BytesIO()
            with wave.open(s,'wb') as w:
                w.setparams((channels,width,rate,0,'NONE','not compressed'))
                w.writeframes(bytes(n*channels*width))
            raw=s.getvalue()
            with wave.open(BytesIO(raw),'rb') as r:
                ref=(r.getnchannels(),r.getsampwidth()*8,r.getframerate(),r.getnframes())
            got=inspect(BytesIO(raw))
            self.assertEqual(tuple(got[k] for k in ('channels','bits_per_sample','sample_rate_hz','frames')),ref)
            self.assertEqual(got['duration_seconds_exact'],str(Fraction(n,rate)))
    def test_truncation(self):
        raw=Path(__file__).with_name('EXAMPLE.wav').read_bytes()
        for n in range(len(raw)):
            with self.assertRaises(ValueError):
                inspect(BytesIO(raw[:n]))
        corrupted=bytearray(raw)
        struct.pack_into('<I',corrupted,16,len(raw))
        with self.assertRaises(ValueError):
            inspect(BytesIO(corrupted))
