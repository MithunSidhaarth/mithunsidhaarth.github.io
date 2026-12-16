from s4 import *
from t4s import sheet
import sys
pw,b,p=session((390,844),True); n=[]
W=(sys.argv[1].split(',') if len(sys.argv)>1 else ['home','products','projects','writings','contributions','skills','contact'])
for w in W:
    p.goto('about:blank'); p.goto(p.U+('' if w=='home' else '#'+w)); p.wait_for_timeout(2500); p.evaluate("__run(%s)"%('7.5' if w=='home' else '2.5')); p.wait_for_timeout(2500); p.evaluate('__run(.1)'); p.evaluate('__run(1.2)'); shot(p,'m_'+w); n.append('m_'+w)
for i,w in enumerate(W): print(w,p.evaluate("document.documentElement.scrollWidth"))
sheet(n,'phone',7 if len(n)>4 else len(n)); print(p.errs[:4]); b.close()
