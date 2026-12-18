import unittest
class Oracle(unittest.TestCase):
 def test_independent_exhaustive(self):
  import runpy
  runpy.run_module("cyclic_changes",run_name="__main__")
