"""SwitchDraft: deliberate switch input for bounded arithmetic code drafts."""
from dataclasses import dataclass, replace
import argparse
import re
import sys

CREDIT = "Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
OPS = ("+", "-", "*")
MENU = ("left down", "left up", "next operator", "right down", "right up",
        "preview text edit", "review for approval", "reset draft", "quit")
MAX = 99
MAX_LINE = 80
EXPR = re.compile(r"(0|[1-9][0-9]?)\s*([+*-])\s*(0|[1-9][0-9]?)", re.ASCII)


@dataclass(frozen=True)
class Expression:
    left: int = 0
    operator: str = "+"
    right: int = 0

    def __post_init__(self):
        if type(self.left) is not int or type(self.right) is not int:
            raise ValueError("Use whole-number operands.")
        if not 0 <= self.left <= MAX or not 0 <= self.right <= MAX or self.operator not in OPS:
            raise ValueError("Use operands 0 through 99 and +, -, or *.")

    def code(self):
        return f"{self.left} {self.operator} {self.right}"


class Draft:
    def __init__(self):
        self.expression = Expression()
        self.index = 0
        self.mode = "scan"

    def advance(self):
        if self.mode != "scan":
            raise ValueError("Return to scanning before advancing.")
        self.index = (self.index + 1) % len(MENU)

    def selected(self):
        return MENU[self.index]

    def select(self):
        if self.mode != "scan":
            raise ValueError("Return to scanning before choosing a menu item.")
        pos = self.index
        if pos in (0, 1):
            self.expression = replace(self.expression, left=max(0, min(MAX, self.expression.left + (-1 if not pos else 1))))
        elif pos == 2:
            self.expression = replace(self.expression, operator=OPS[(OPS.index(self.expression.operator) + 1) % len(OPS)])
        elif pos in (3, 4):
            self.expression = replace(self.expression, right=max(0, min(MAX, self.expression.right + (-1 if pos == 3 else 1))))
        elif pos == 5:
            self.mode = "edit"
        elif pos == 6:
            self.mode = "review"
        elif pos == 7:
            self.expression = Expression()
        elif pos == 8:
            self.mode = "quit"

    def edit(self, text):
        if self.mode != "edit":
            raise ValueError("Select the text edit menu item first.")
        m = EXPR.fullmatch(text.strip()) if len(text) <= MAX_LINE else None
        if m is None:
            raise ValueError("Enter only an arithmetic draft such as 3 * 7.")
        left, op, right = m.groups()
        self.expression = Expression(int(left), op, int(right))
        self.mode = "scan"

    def cancel(self):
        self.mode = "scan"

    def approve(self):
        if self.mode != "review":
            raise ValueError("Select review before approving output.")
        return self.expression.code()


def run(stdin, stdout, stderr):
    draft = Draft()
    print(f"SwitchDraft | {CREDIT}", file=stderr)
    print("Empty line advances. Space then Enter selects. Type cancel to leave edit or review.", file=stderr)
    while True:
        print(f"Draft: {draft.expression.code()}", file=stderr)
        prompt = {"scan": f"Selected: {draft.selected()}.", "edit": "Type a bounded expression, or cancel.",
                  "review": "Review: space then Enter approves this text; cancel returns to scanning."}[draft.mode]
        print(prompt, file=stderr, flush=True)
        inp = stdin.readline(MAX_LINE + 2)
        if not inp:
            print("No output approved.", file=stderr)
            return 1
        if len(inp) > MAX_LINE + 1 or not inp.endswith("\n"):
            print("Incomplete or oversized input; no output approved.", file=stderr)
            return 2
        line = inp[:-1].removesuffix("\r")
        try:
            if line == "cancel":
                draft.cancel()
            elif draft.mode == "edit":
                draft.edit(line)
            elif draft.mode == "review":
                if line != " ":
                    raise ValueError("Choose space then Enter to approve, or type cancel.")
                print(draft.approve(), file=stdout, flush=True)
                return 0
            elif line == "":
                draft.advance()
            elif line == " ":
                draft.select()
                if draft.mode == "quit":
                    print("No output approved.", file=stderr)
                    return 1
            else:
                raise ValueError("Use an empty line or a single space followed by Enter.")
        except ValueError as e:
            print(str(e), file=stderr)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.parse_args()
    return run(sys.stdin, sys.stdout, sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
