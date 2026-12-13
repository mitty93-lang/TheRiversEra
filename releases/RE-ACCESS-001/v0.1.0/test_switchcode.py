import io
import subprocess
import sys
import unittest
from switchcode import Draft, Expression, run


class Tests(unittest.TestCase):
    def session(self, source):
        out, err = io.StringIO(), io.StringIO()
        result = run(io.StringIO(source), out, err)
        return result, out.getvalue(), err.getvalue()

    def test_switch_only(self):
        source = "\n \n\n \n\n\n \n\n\n \n \n"
        code, out, err = self.session(source)
        self.assertEqual((code, out), (0, "1 - 1\n"))
        self.assertIn("Review:", err)

    def test_text_edit_canonical(self):
        code, out, err = self.session("\n" * 5 + " \n  7*4  \n\n \n \n")
        self.assertEqual((code, out), (0, "7 * 4\n"))
        self.assertIn("Draft: 7 * 4", err)

    def test_requires_second_action(self):
        code, out, err = self.session("\n" * 6 + " \n")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("No output approved.", err)

    def test_cancel_does_not_approve(self):
        code, out, err = self.session("\n" * 6 + " \ncancel\n")
        self.assertEqual((code, out), (1, ""))

    def test_untrusted_text_rejected(self):
        for text in ("open('x')", "1 ** 2", "1 / 2", "05 + 2", "100 - 2", "1 + 2 # comment"):
            with self.subTest(text=text):
                d = Draft()
                d.index = 5
                d.select()
                with self.assertRaises(ValueError):
                    d.edit(text)
                self.assertEqual(d.expression.code(), "0 + 0")

    def test_oversized_or_partial_input(self):
        for x in ("x" * 90 + "\n", " "):
            rc, out, _ = self.session(x)
            self.assertEqual((rc, out), (2, ""))

    def test_operands_are_bounded(self):
        d = Draft()
        d.index = 1
        for _ in range(120):
            d.select()
        self.assertEqual(d.expression.left, 99)
        d.index = 0
        for _ in range(120):
            d.select()
        self.assertEqual(d.expression.left, 0)
        with self.assertRaises(ValueError):
            Expression(True, "+", 2)

    def test_real_cli_noninteractive(self):
        p = subprocess.run([sys.executable, "switchcode.py"], input="\n" * 6 + " \n \n",
                           capture_output=True, text=True, timeout=5)
        self.assertEqual((p.returncode, p.stdout), (0, "0 + 0\n"))
        self.assertIn("Adam Joseph Rivers", p.stderr)

    def test_direct_approval_is_not_available(self):
        with self.assertRaises(ValueError):
            Draft().approve()


if __name__ == "__main__":
    unittest.main()
