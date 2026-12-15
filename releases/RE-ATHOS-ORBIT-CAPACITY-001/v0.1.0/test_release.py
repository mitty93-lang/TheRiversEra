import subprocess,sys,unittest
class CapacityReleaseTests(unittest.TestCase):
    def test_cli(self):
        subprocess.run([sys.executable,"test.py"],check=True)
    def test_oracle(self):
        p=subprocess.check_output([sys.executable,"capacity_oracle.py"],text=True)
        self.assertIn("46875 capacity-oracle cases passed",p)
