"""Two-switch digit selection and review for a bounded plain-text arithmetic draft."""
import argparse,sys
from dataclasses import replace
from switchcode import Expression,OPS,CREDIT
MENU=("left tens","left ones","operator","right tens","right ones","review","reset","quit")
DIGITS=tuple(str(i) for i in range(10))+("cancel",)
REVIEW=("return to editing","approve visible text")
class Session:
    def __init__(self):
        self.expression=Expression();self.mode="main";self.index=0;self.field=None
    def items(self):
        return MENU if self.mode=="main" else DIGITS if self.mode=="digit" else OPS+("cancel",) if self.mode=="operator" else REVIEW
    def event(self,advance):
        if self.mode in ("approved","quit"):raise ValueError("session ended")
        menu=self.items()
        if advance:self.index=(self.index+1)%len(menu);return
        item=menu[self.index]
        if self.mode=="main":
            if item=="quit":self.mode="quit"
            elif item=="reset":self.expression=Expression();self.index=0
            elif item=="review":self.mode="review";self.index=0
            elif item=="operator":self.mode="operator";self.index=OPS.index(self.expression.operator)
            else:
                self.mode="digit";self.field=item;operand,place=item.split();v=getattr(self.expression,operand);self.index=v//10 if place=="tens" else v%10
        elif self.mode=="digit":
            if item!="cancel":
                operand,place=self.field.split();v=getattr(self.expression,operand);n=int(item)
                self.expression=replace(self.expression,**{operand:(n*10+v%10 if place=="tens" else (v//10)*10+n)})
            self.mode="main";self.index=MENU.index(self.field);self.field=None
        elif self.mode=="operator":
            if item!="cancel":self.expression=replace(self.expression,operator=item)
            self.mode="main";self.index=MENU.index("operator")
        elif item=="return to editing":self.mode="main";self.index=MENU.index("review")
        else:self.mode="approved"
    def prompt(self):return f"Draft: {self.expression.code()} | {self.mode}: {self.items()[self.index]}"
def run(stdin,stdout,stderr,session_type=Session):
    s=session_type();print(f"SwitchDraft digit selection | {CREDIT}",file=stderr)
    print("Enter advances; one Space then Enter selects. Review begins at return to editing.",file=stderr)
    while s.mode not in ("approved","quit"):
        print(s.prompt(),file=stderr,flush=True)
        line=stdin.readline(4)
        if not line:return 1
        if line not in ("\n"," \n","\r\n"," \r\n"):
            print("Invalid or incomplete input; no output approved.",file=stderr);return 2
        s.event(line in ("\n","\r\n"))
    if s.mode=="approved":print(s.expression.code(),file=stdout,flush=True);return 0
    return 1
def main():
    p=argparse.ArgumentParser(description=__doc__);p.parse_args();return run(sys.stdin,sys.stdout,sys.stderr)
if __name__=="__main__":raise SystemExit(main())
