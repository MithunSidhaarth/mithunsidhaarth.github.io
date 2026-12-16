# assemble the v3 homepage inside the live repo: root index.html + /v3 assets; old home kept at /v2/
import re,os,shutil,glob,json,html
S='/home/claude/site4/'; R='/home/claude/mithunsidhaarth.github.io/'; V=R+'v3/'
shutil.rmtree(V,ignore_errors=True); os.makedirs(V); shutil.copytree(S+'img',V+'img'); shutil.copytree(S+'cor',V+'cor'); shutil.copytree(S+'snd',V+'snd'); shutil.copytree(S+'essays',V+'essays')
for f in('gl.js','rooms.js','sets.js','app.js','style.css','corridor.js','sound.js','pages.js','pages.css'):
    t=open(S+f).read(); t=re.sub(r"(?<![\w/.])img/","/v3/img/",t); t=t.replace("TEXTS = 'essays/'","TEXTS = '/v3/essays/'"); open(V+f,'w').write(t)
if not os.path.exists(R+'v2/index.html'):
    o=open(R+'index.html').read(); assert 'SONIC FEED' in o
    o=o.replace('src="music.mp3"','src="/music.mp3"').replace('"resume.pdf"','"/resume.pdf"').replace('<meta name="robots" content="index, follow">','<meta name="robots" content="noindex, follow">').replace('<link rel="canonical" href="https://mithunsidhaarth.in/">','<link rel="canonical" href="https://mithunsidhaarth.in/v2/">'); os.makedirs(R+'v2',exist_ok=True); open(R+'v2/index.html','w').write(o)
old=open(R+'v2/index.html').read()
meta=[]
for pat in(r'<meta name="google-site-verification"[^>]*>',r'<meta name="msvalidate[^>]*>'): meta+=re.findall(pat,old)
nav=''
for cat,lab in(('projects','Projects'),('blogs','Writing'),('research','Research')):
    li=''
    for d in sorted(glob.glob(R+cat+'/*/index.html')):
        t=re.search(r'<title>(.*?)</title>',open(d).read(),re.S).group(1).split(' — ')[0].strip(); li+=f'<li><a href="/{cat}/{os.path.basename(os.path.dirname(d))}/">{t}</a></li>'
    nav+=f'<h2>{lab}</h2><ul>{li}</ul>'
h=open(S+'index.html').read(); ver=os.environ.get('VER','1')
head='''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Mithun Sidhaarth — AI/ML Engineer &amp; Full-Stack Developer</title>
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="Portfolio of Mithun Sidhaarth, AI/ML engineering student at BMS College of Engineering in Bengaluru, building AI-powered apps and full-stack platforms.">
<link rel="canonical" href="https://mithunsidhaarth.in/">
<meta name="robots" content="index, follow">
<meta name="author" content="Mithun Sidhaarth">
<meta name="theme-color" content="#000000">
<meta property="og:type" content="website">
<meta property="og:title" content="Mithun Sidhaarth — AI/ML Engineer &amp; Full-Stack Developer">
<meta property="og:description" content="AI-powered apps, full-stack platforms, and client websites. See the projects and writing.">
<meta property="og:url" content="https://mithunsidhaarth.in/">
<meta property="og:image" content="https://mithunsidhaarth.in/v3/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="The name Mithun Sidhaarth as giant red sign letters in a flooded hall, with one person sitting in front of them">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Mithun Sidhaarth — AI/ML Engineer &amp; Full-Stack Developer">
<meta name="twitter:description" content="AI-powered apps, full-stack platforms, and client websites. See the projects and writing.">
<meta name="twitter:image" content="https://mithunsidhaarth.in/v3/og.jpg">
'''+'\n'.join(meta)+'''
<link rel="icon" type="image/x-icon" href="/favicon.ico">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="icon" type="image/png" sizes="16x16" href="/favicon-16.png">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
'''+re.search(r'<script type="application/ld\+json">.*?</script>',old,re.S).group(0).replace('"https://mithunsidhaarth.substack.com"','"https://mithunsidhaarth.substack.com",\n    "https://www.instagram.com/mithunsidhaarth/",\n    "https://hashnode.com/@mithunsidhaarth",\n    "https://www.researchgate.net/profile/Mithun-Sidhaarth-Am"')+'\n'
i=h.index('<style>html{background:#000}'); h=head+h[i:].replace("{ base: location.protocol === 'file:' ? '' : '' }","{ base: '/v3/' }")
h=h.replace('href="style.css"',f'href="/v3/style.css?v={ver}"'); h=h.replace('href="pages.css"',f'href="/v3/pages.css?v={ver}"').replace('href="quick/"','href="/quick/"'); h=re.sub(r'src="(sets|gl|rooms|app|corridor|sound|pages)\.js"',lambda m:f'src="/v3/{m[1]}.js?v={ver}"',h)
h=h.replace('<noscript>',f'<nav class="vh" id="index" aria-label="All pages">{nav}</nav>\n<noscript>'); open(R+'index.html','w').write(h)
g=open(R+'scripts/generate-routes.js').read(); g=g.replace('const INDEX_PATH = path.join(ROOT, "index.html");','// v3 has its own homepage at /index.html. Route pages are still built from the v2 app.\nconst INDEX_PATH = path.join(ROOT, "v2", "index.html");'); open(R+'scripts/generate-routes.js','w').write(g)
n=open(R+'404.html').read()
for x,y in(('"/#work">Selected work','"/#products">Products'),('"/#writing">Writing','"/#writings">Writings'),('"/#about">About','"/#projects">Projects')): n=n.replace(x,y)
open(R+'404.html','w').write(n)
from PIL import Image
Image.open('/home/claude/og.jpg').convert('RGB').save(V+'og.jpg',quality=90)
print('meta',meta, 'nav links',nav.count('<li>'))

open(V+'CREDITS.txt','w').write('Sneakers: "Materials Variants Shoe" by Shopify, CC BY 4.0, https://github.com/KhronosGroup/glTF-Sample-Assets (modified)\nBody: MakeHuman base mesh, CC0\n')
# the one-page version, and its line in the sitemap
os.makedirs(R+'quick',exist_ok=True); shutil.copy(S+'quick/index.html',R+'quick/index.html')
sm=open(R+'sitemap.xml').read()
if '/quick/' not in sm: open(R+'sitemap.xml','w').write(sm.replace('</urlset>','  <url>\n    <loc>https://mithunsidhaarth.in/quick/</loc>\n    <priority>0.9</priority>\n  </url>\n</urlset>'))
