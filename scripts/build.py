#!/usr/bin/env python3
"""usage: python3 build.py OUTDIR/data.json content.json OUTDIR/index.html [--draft]
Checks the content, then writes the page. --draft allows unfinished "TODO" text for a layout test only."""
import sys, json, re, os
a=[x for x in sys.argv[1:] if not x.startswith('--')]; draft='--draft' in sys.argv
if len(a)!=3: sys.exit(__doc__)
D=json.load(open(a[0])); C=json.load(open(a[1])); cfg=D['cfg']; E=[]; P=[p['id'] for p in cfg['people']]; Y0=cfg['y0']; YN=cfg.get('n',5); MN=YN*12; SL=sorted({YN*2,YN*4,12+(YN-1)*4,MN})
ICONS=set(re.findall(r'<symbol id="i-([a-z0-9-]+)"',open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../assets/template.html')).read()))
def need(ok,msg):
  if not ok: E.append(msg)
def walk(x,path=''):
  if isinstance(x,dict): [walk(v,f'{path}.{k}') for k,v in x.items()]
  elif isinstance(x,list): [walk(v,f'{path}[{i}]') for i,v in enumerate(x)]
  elif isinstance(x,str):
    need(draft or 'TODO' not in x,f'{path}: still TODO'); need('\u2014' not in x,f'{path}: em dash')
    need(not re.search(r'<(?!/?(a|b|strong|em|br)\b)',x),f'{path}: only a, b, strong, em and br tags are allowed')
for k in 'YR STORY BIO CAREER WEALTH LIFE GUIDE LCH PAST RISKS HELP'.split(): need(k in C,f'missing {k}')
if E: sys.exit('\n'.join(E))
if 'OLD' not in C: C['OLD']={}
for p in P:
  for k in 'YR STORY BIO CAREER WEALTH LIFE GUIDE LCH PAST RISKS'.split(): need(p in C[k],f'{k}.{p} missing')
  if E: continue
  need(len(C['YR'][p])==YN,f'YR.{p} needs {YN} label(s), one per year'); need(len(C['STORY'][p]) in SL,f'STORY.{p} has {len(C["STORY"][p])} entries. For {YN} year(s) use {YN*2} (half-years), {YN*4} (quarters), {12+(YN-1)*4} (first year monthly, then quarters) or {MN} (months)')
  need(all(len(x)==4 for x in C['STORY'][p]),f'STORY.{p}: each entry is [title, text, do, go easy on]')
  for k in('CAREER','WEALTH'): need(len(C[k][p]['y'])==YN and all(len(x)==4 for x in C[k][p]['y']),f'{k}.{p}.y needs {YN} row(s) of 4')
  need(len(C['BIO'][p]['big'])==3,f'BIO.{p}.big needs 3 rows'); need(all(len(x)==5 for x in C['BIO'][p]['car']+C['BIO'][p]['wea']),f'BIO.{p}.car and wea rows need 5 items')
  need(C['LCH'][p] and all(len(x)==4 for x in C['LCH'][p]),f'LCH.{p} rows need 4 items'); need(all(len(x)==4 for x in C['PAST'][p]),f'PAST.{p} rows need 4 items')
  R=C['RISKS'][p]; need(set(R['area'])=={'money','well','love','family','career','calm','clash'},f'RISKS.{p}.area needs the 7 areas')
  for q,v in R['area'].items():
    for f in('l','s','g','look','h','p','r'): need(f in v,f'RISKS.{p}.area.{q}.{f} missing')
    need(len(v.get('r',[]))==4,f'RISKS.{p}.area.{q}.r is [planet, mantra, weekday, what to do]')
for x in C['HELP']: need(len(x)==3 and (draft or x[0] in ICONS),f'HELP row needs [icon, title, text]; unknown icon {x[0]}')
if cfg['couple']:
  T=C.get('TOG') or sys.exit('couple is true, so TOG is needed'); need(len(C['YR'].get('t',[]))==YN,f'YR.t needs {YN} label(s)')
  for f in 'title head fate match koota guna mars toA toM both key plan'.split(): need(f in T,f'TOG.{f} missing')
  if not E:
    need(all(len(k)==7 for k in T['key']),'TOG.key rows are [dates, title, text, best move, turn|up|down, first index, last index]')
    for i,k in enumerate(T['key']):
      if draft and not isinstance(k[5],int): k[5],k[6],k[4]=i*MN//8,max(i*MN//8,(i+1)*MN//8-1),'turn'
      need(isinstance(k[5],int) and isinstance(k[6],int) and 0<=k[5]<=k[6]<MN and k[4] in('turn','up','down'),f'TOG.key[{i}]: bad index or type')
else: C.pop('TOG',None); C['YR'].pop('t',None)
walk(C)
if E: sys.exit(f'{len(E)} problem(s):\n'+'\n'.join(E[:25])+('\n...' if len(E)>25 else ''))
j=lambda x:json.dumps(x,separators=(',',':'),ensure_ascii=False).replace('</','<\\/')
t=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../assets/template.html')).read()
names=[p['name'] for p in cfg['people']]; search=f"Private Hindu Vedic astrology dashboard for {' and '.join(names)}, {Y0} to {Y0+YN-1}: birth charts, timeline, career, money, risks and how to get help{', and compatibility as a couple' if cfg['couple'] else ''}."
for m,v in(('/*CFG*/',j(dict(y0=Y0,n=YN,couple=cfg['couple'],people=cfg['people'],places=cfg['places']))),('/*CONTENT*/',j(C)),('/*DATA*/',j(D['data'])),('/*TITLE*/',cfg['title'].replace('<','')),('/*SEARCH*/',search.replace('"',''))):
  assert t.count(m)==1,m; t=t.replace(m,v)
open(a[2],'w').write(t); print('wrote',a[2],len(t)//1024,'KB', 'DRAFT, do not deliver' if draft else '')
