from s4 import *
from PIL import Image
out=[]
for sz,t in(((1440,900),False),((390,844),True)):
    pw,b,p=session(sz,t)
    p.goto(p.U+'#writings/on-lighthouses'); p.wait_for_timeout(4000)
    for _ in range(12): p.evaluate("__run(1,false)"); p.wait_for_timeout(250)
    p.evaluate("__run(.5)"); p.wait_for_timeout(1500); p.screenshot(path='rd.png'); out.append(Image.open('rd.png').convert('RGB')); print(sz,p.errs[-2:])
    p.goto(p.U+'quick/'); p.wait_for_timeout(1200); p.screenshot(path='rd.png'); out.append(Image.open('rd.png').convert('RGB')); print(p.evaluate("document.documentElement.scrollWidth"))
    if t:
        p.goto(p.U+'#skills'); p.wait_for_timeout(4000); [(p.evaluate("__run(1,false)"),p.wait_for_timeout(300)) for _ in range(10)]; p.wait_for_timeout(3000); p.evaluate("__run(1)"); p.screenshot(path='rd.png'); out.append(Image.open('rd.png').convert('RGB'))
    b.close(); pw.stop()
S=Image.new('RGB',(1900,1250)); S.paste(out[0].resize((1000,625)),(0,0)); S.paste(out[1].resize((1000,625)),(0,625)); x=1000
for i in out[2:]: i=i.resize((300,649)); S.paste(i,(x,0)); x+=300
S.save('rd.jpg',quality=92)
