"""Two-switch text drafting with bounded undo and redo, without expression execution."""
import argparse,sys
from switch_digits import Session,MENU,run
class HistorySession(Session):
    def __init__(self):
        super().__init__();self.undo=[];self.redo=[];self.limit=64
    def items(self):
        return MENU+("undo last edit","redo edit") if self.mode=="main" else super().items()
    def event(self,advance):
        if self.mode=="main" and not advance:
            item=self.items()[self.index]
            if item=="undo last edit":
                if self.undo:
                    self.redo.append(self.expression);self.expression=self.undo.pop()
                return
            elif item=="redo edit":
                if self.redo:
                    self.undo.append(self.expression);self.expression=self.redo.pop()
                return
        before=self.expression;super().event(advance)
        if before!=self.expression:
            self.undo.append(before);self.undo=self.undo[-self.limit:];self.redo.clear()
    def prompt(self):
        return super().prompt()+f" | Undo available: {len(self.undo)}, redo available: {len(self.redo)}"
def main():
    p=argparse.ArgumentParser(description=__doc__);p.parse_args()
    return run(sys.stdin,sys.stdout,sys.stderr,HistorySession)
if __name__=="__main__":raise SystemExit(main())
