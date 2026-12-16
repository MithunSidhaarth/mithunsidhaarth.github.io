from s4 import *
from PIL import Image
import sys
pw,b,p=session((1440,900)); out=[]
for i,r in enumerate(['ravel','adyu','aeris','neuraspace','console','outreachos']):
    p.goto(p.U+'#'+r) if i==0 else p.evaluate(f"location.hash='{r}'")
    p.wait_for_timeout(2500)
    for _ in range(10): p.evaluate("__run(1,false)"); p.wait_for_timeout(250)
    p.evaluate("__run(.5)")
    p.evaluate("(()=>{const e=document.querySelector('#room');const s=[e,...e.querySelectorAll('*')].find(x=>x.scrollHeight>x.clientHeight+40&&/auto|scroll/.test(getComputedStyle(x).overflowY));window.SC=s;if(s)s.scrollTop=document.querySelector('#story').offsetTop-20})()"); p.wait_for_timeout(900); p.screenshot(path='rs.png'); out.append(Image.open('rs.png').convert('RGB').resize((960,600),Image.LANCZOS)); print(r,p.evaluate("[location.hash,window.SC&&SC.className,window.SC&&SC.scrollTop,SC&&SC.scrollHeight]"),p.errs[-2:])
S=Image.new('RGB',(1920,1800)); [S.paste(x,((k%2)*960,(k//2)*600)) for k,x in enumerate(out)]; S.save('rs.jpg',quality=90); b.close()
