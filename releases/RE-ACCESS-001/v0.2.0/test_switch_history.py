import unittest,random,subprocess,sys
from pathlib import Path
from switch_history import HistorySession
from switchcode import Expression
class HistoryTest(unittest.TestCase):
 def driver(self,s):
    events=[]
    def choose(x):
        while s.items()[s.index]!=x:s.event(True);events.append("\n")
        s.event(False);events.append(" \n")
    return choose,events
 def test_native_undo_redo(self):
    s=HistorySession();choose,events=self.driver(s)
    choose("left tens");choose("9");choose("left ones");choose("8");choose("undo last edit");self.assertEqual(s.expression.code(),"90 + 0")
    choose("redo edit");self.assertEqual(s.expression.code(),"98 + 0")
    choose("undo last edit");choose("right ones");choose("7");choose("redo edit");self.assertEqual(s.expression.code(),"90 + 7");self.assertFalse(s.redo)
    choose("review");choose("return to editing");choose("review");choose("approve visible text")
    p=subprocess.run([sys.executable,"-B",str(Path(__file__).with_name("switch_history.py"))],input="".join(events),capture_output=True,text=True,timeout=10)
    self.assertEqual(p.returncode,0,p.stderr);self.assertEqual(p.stdout,"90 + 7\n");self.assertIn("Undo available:",p.stderr)
 def test_independent_history_paths(self):
    rng=random.Random(1920);s=HistorySession();choose,_=self.driver(s);states=[Expression()];pos=0;n=0
    for _ in range(2000):
        op=rng.randrange(5)
        if op<3:
            field=rng.choice(["left tens","left ones","right tens","right ones","operator","reset"]);old=states[pos]
            choose(field)
            if field=="reset":new=Expression()
            elif field=="operator":
                x=rng.choice(["+","-","*"]);choose(x);new=Expression(old.left,x,old.right)
            else:
                operand,place=field.split();digit=rng.randrange(10);choose(str(digit));v=getattr(old,operand)
                v=digit*10+v%10 if place=="tens" else v//10*10+digit
                new=Expression(v if operand=="left" else old.left,old.operator,v if operand=="right" else old.right)
            if new!=old:
                states=states[:pos+1]+[new];states=states[-65:];pos=len(states)-1
        elif op==3:
            choose("undo last edit");pos=max(0,pos-1)
        else:
            choose("redo edit");pos=min(pos+1,len(states)-1)
        self.assertEqual(s.expression,states[pos]);self.assertEqual(len(s.undo),pos);self.assertEqual(len(s.redo),len(states)-1-pos);n+=1
    print("Independent history sequence events:",n)
 def test_cancelled_digit_is_not_edit(self):
    s=HistorySession();choose,_=self.driver(s);choose("left tens");choose("cancel");self.assertFalse(s.undo);self.assertFalse(s.redo)
