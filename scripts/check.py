#!/usr/bin/env python3
"""usage: python3 check.py index.html [SHOTDIR] [--draft]
Opens every page at 1360, 760, 375 and 320 px. Reports script errors, sideways overflow, undefined text, dead links and missing tabs.
Needs: pip install playwright --break-system-packages, plus Chrome or Chromium."""
import sys, os, json, re, shutil
from playwright.sync_api import sync_playwright
A=[x for x in sys.argv[1:] if x!='--draft']; draft=len(A)<len(sys.argv)-1; f=os.path.abspath(A[0]); shots=A[1] if len(A)>1 else None; bad=[]
if shots: os.makedirs(shots,exist_ok=True)
exe=next((p for p in(shutil.which(x) for x in('google-chrome','chromium','chromium-browser')) if p),None)
with sync_playwright() as p:
  b=p.chromium.launch(executable_path=exe,args=['--no-sandbox']) if exe else p.chromium.launch(args=['--no-sandbox'])
  for w in(1360,760,375,320):
    g=b.new_context(viewport=dict(width=w,height=800),is_mobile=w<700,has_touch=w<700,reduced_motion='reduce').new_page(); er=[]
    g.on('pageerror',lambda e:er.append(str(e))); g.route(re.compile('^https?:'),lambda r:r.abort()); g.goto('file://'+f); g.wait_for_timeout(200)
    top=g.eval_on_selector_all('#top a','e=>e.map(x=>x.getAttribute("href").slice(1).split("-")[0])'); pages=[]
    for t in top:
      g.evaluate(f"location.hash='{t}-today'"); g.wait_for_timeout(60); pages+=g.eval_on_selector_all('#sub a','e=>e.map(x=>x.getAttribute("href").slice(1))')
    for r in pages+['dates','about']:
      g.evaluate(f"location.hash='{r}'"); g.wait_for_timeout(60); sw=g.evaluate('document.documentElement.scrollWidth'); tx=g.inner_text('main')
      if sw>w: bad.append(f'{w}px {r}: page is {sw}px wide')
      if re.search(r'undefined|NaN|Invalid Date|\[object|\$\{',tx) or (not draft and 'TODO' in tx): bad.append(f'{w}px {r}: broken or unfinished text')
      for m in g.evaluate('''()=>[...document.querySelectorAll('main .pan *,main .ra *,main .pf *,main .fate *')].filter(e=>!e.closest('svg,.rib,#want,.bars,.fl')&&e.getBoundingClientRect().width>0).map(e=>{const c=e.closest('.pan,.ra,.pf,.fate').getBoundingClientRect(),r=e.getBoundingClientRect();return r.right>c.right+2?e.className+': '+e.textContent.trim().slice(0,30):''}).filter(Boolean).slice(0,3)'''): bad.append(f'{w}px {r}: sticks out of its card: {m}')
      if len(tx)<200: bad.append(f'{w}px {r}: almost empty')
      if shots and w in(1360,375): g.screenshot(path=f'{shots}/{w}-{r}.png',full_page=True)
    bad+=[f'{w}px script error: {e}' for e in er]
    if w==1360: print('tabs:',g.eval_on_selector_all('#top a','e=>e.map(x=>x.textContent)'),'| pages:',len(pages)+2)
print('\n'.join(dict.fromkeys(bad)) or 'OK: no problems found'); sys.exit(bool(bad))
