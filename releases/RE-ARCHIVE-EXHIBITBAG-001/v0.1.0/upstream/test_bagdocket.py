import hashlib
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile
from bagdocket import audit

class ArchiveTests(unittest.TestCase):
    def test_golden(self):
        r=audit(Path(__file__).with_name('EXAMPLE.zip'))
        self.assertEqual((r['verified_files'],r['payload_bytes'],r['computed_oxum']),(2,8,'8.2'))
    def test_independent_inventory(self):
        with tempfile.TemporaryDirectory() as t:
            for n in range(1,41):
                payload={f'data/lab notes/{i}': bytes([i])*i for i in range(n)}
                archive=Path(t)/'x.zip'
                with ZipFile(archive,'w') as z:
                    z.writestr('bagit.txt','BagIt-Version: 1.0\nTag-File-Character-Encoding: UTF-8\n')
                    z.writestr('manifest-sha256.txt',''.join(f'{hashlib.sha256(b).hexdigest()}  {p}\n' for p,b in payload.items()))
                    for p,b in payload.items():
                        z.writestr(p,b)
                r=audit(archive)
                self.assertEqual((r['verified_files'],r['payload_bytes']),(n,n*(n-1)//2))
    def test_failures(self):
        with self.assertRaisesRegex(ValueError,'Payload-Oxum'):
            audit(Path(__file__).with_name('INVALID.zip'))
        with tempfile.TemporaryDirectory() as t:
            archive=Path(t)/'x.zip'
            for kind in ('bad_digest','extra'):
                with ZipFile(archive,'w') as z:
                    z.writestr('bagit.txt','BagIt-Version: 1.0\nTag-File-Character-Encoding: UTF-8\n')
                    z.writestr('manifest-sha256.txt',('0'*64 if kind=='bad_digest' else hashlib.sha256(b'x').hexdigest())+'  data/x\n')
                    z.writestr('data/x',b'x')
                    if kind=='extra':
                        z.writestr('data/y',b'y')
                with self.assertRaises(ValueError):
                    audit(archive)
