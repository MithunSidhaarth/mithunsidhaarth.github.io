from s4 import *
from PIL import Image
import sys
pw,b,p=session((1600,980)); n=sys.argv[1]
p.goto(p.U+'#'+n); p.wait_for_timeout(4500); p.evaluate("__run(2)"); p.wait_for_timeout(2500); p.evaluate("__run(.1)"); p.evaluate("__run(1.2)"); print([e for e in p.errs if '404' not in e and 'Event' not in e][:2], p.evaluate("Object.values(GL.sets).map(s=>s.name+!!s.f).join()")); p.screenshot(path=f'w_{n}.jpg',type='jpeg',quality=92); b.close()
