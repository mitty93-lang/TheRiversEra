import unittest,random
from pathlib import Path
from playwright.sync_api import sync_playwright
from switch_history import HistorySession
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def test_native_browser_sequence(self):
  with sync_playwright() as p:
   browser=p.chromium.launch(executable_path="/usr/bin/chromium",headless=True,args=["--no-sandbox"])
   page=browser.new_page(viewport={"width":360,"height":700});page.goto((H/"switchdraft.html").as_uri());errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
   ref=HistorySession();panel=page.locator("#panel");panel.focus()
   def check():
    self.assertEqual(page.locator("#draft").inner_text(),ref.expression.code())
    if ref.mode not in ("approved","quit"):
     self.assertEqual(page.locator("li.current").inner_text(),ref.items()[ref.index])
     self.assertTrue(page.locator("#approved").is_hidden())
    elif ref.mode=="approved":
     self.assertEqual(page.locator("#result").input_value(),ref.expression.code())
    else:self.assertTrue(page.locator("#approved").is_hidden())
    self.assertEqual(page.locator("#history").inner_text(),f"Undo: {len(ref.undo)} | Redo: {len(ref.redo)}")
   def key(advance,button=False):
    ref.event(advance)
    if button:page.locator("#advance" if advance else "#select").click();panel.focus()
    else:page.keyboard.press("Enter" if advance else "Space")
    check()
   def choose(item):
    while ref.items()[ref.index]!=item:key(True)
    key(False)
   check();choose("left tens");choose("9");choose("left ones");choose("8");choose("operator");choose("*");choose("right ones");choose("7")
   choose("undo last edit");choose("redo edit");choose("review")
   page.keyboard.down("Enter");ref.event(True);check();page.keyboard.down("Enter");check();page.keyboard.up("Enter")
   key(False);self.assertEqual(page.locator("#result").input_value(),"98 * 7")
   # Restart and quit must clear previously approved result.
   page.locator("#restart").click();ref=HistorySession();check();choose("quit")
   page.locator("#restart").click();ref=HistorySession();check()
   rng=random.Random(82);n=0
   for _ in range(120):
    if ref.mode in ("approved","quit"):
     page.locator("#restart").click();ref=HistorySession();check()
    key(rng.random()<.65,button=n%7==0);n+=1
   page.locator("#restart").click();ref=HistorySession();panel.focus();page.keyboard.press("Tab");self.assertEqual(page.locator(":focus").get_attribute("id"),"advance")
   self.assertEqual(page.evaluate("document.documentElement.scrollWidth"),360);self.assertEqual(errors,[])
   browser.close()
   print("Native browser plus independent Python comparison: 120 randomized input events, full approval/quit and two-switch keyboard controls.")
if __name__=="__main__":unittest.main()
