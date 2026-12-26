#!/usr/bin/env python3
"""usage: python3 claims.py OUTDIR/data.json content.json [--all]
Puts every sentence that says severe, hard, worst, lowest, best or strong about dated months next to the real scores.
FAIL: a month called severe scores 25 or more in every area the sentence names. LOOK: the sentence mixes claims, so check it by eye. --all lists everything."""
import sys, json, re
A=[x for x in sys.argv[1:] if not x.startswith('--')]
if len(A)!=2: sys.exit(__doc__)
D=json.load(open(A[0])); C=json.load(open(A[1])); Y0=D['cfg']['y0']; MN=D['cfg'].get('n',5)*12; MO='January February March April May June July August September October November December'.split(); MR='|'.join(MO)
KEY=dict(career=r'career|work\b|job',love=r'\blove|marriage|partner|relationship',money=r'money|saving|income|cost',well=r'health|energy|body',family=r'family|home',calm=r'peace of mind|\bmind\b|mood',clash=r'dispute|accident|argument')
NAME=dict(well='health',calm='peace of mind',clash='disputes'); Q=dict(career=0,love=1,money=2,well=3)
def sc(p,k): return [m[Q[k]] for m in D['data']['P'][p]['months']] if k in Q else D['data']['P'][p]['x'][k]
def months(t):
  """months named in a sentence; a year carries back to earlier months that lack one"""
  tk=[(m.group(1),m.group(2),m.start(),m.end()) for m in re.finditer(rf'\b({MR})\b(?:\s+(\d{{4}}))?',t)]; yr=None; r=[]
  for n,y,a,b in reversed(tk):
    yr=int(y) if y else yr
    if yr: r.append(((yr-Y0)*12+MO.index(n),a,b))
  r=r[::-1]; o=set(); i=0
  while i<len(r):
    if i+1<len(r) and re.fullmatch(r'\s*to\s*',t[r[i][2]:r[i+1][1]]):
      a,b=r[i][0],r[i+1][0]; a-=12*(a>b); o|=set(range(a,b+1)); i+=2
    else: o.add(r[i][0]); i+=1
  return sorted(x for x in o if 0<=x<MN)
fails=n=0
def walk(x,path,p,area):
  global fails,n
  if isinstance(x,dict): [walk(v,path+[str(k)],k if k in D['data']['P'] and len(path)==1 else p,k if k in KEY and 'area' in path else area) for k,v in x.items()]
  elif isinstance(x,list): [walk(v,path+[str(i)],p,area) for i,v in enumerate(x)]
  elif isinstance(x,str) and p and path[0]!='PAST':
    if path[-1]=='s' or path[-2:-1] in(['s'],['g'],['h']): return
    for s in re.split(r'(?<=[.!?])\s+',re.sub(r'<[^>]+>','',x)):
      w=re.search(r'severe|hard(?:est)?\b|worst|lowest|best\b|strong',s,re.I); ms=months(s)
      if not w or not ms: continue
      ks=[k for k,r in KEY.items() if re.search(r,s,re.I)] or ([area] if area else {'CAREER':['career'],'WEALTH':['money']}.get(path[0],list(KEY)))
      T={k:[sc(p,k)[i] for i in ms] for k in ks}; bad=[ms[i] for i in range(len(ms)) if all(v[i]>=25 for v in T.values())] if re.search('severe',s,re.I) else []
      mixed=bool(re.search(r'\bhard\b|good|\bclose|before|after|\bthen\b|low\b|strong|best',s,re.I)); n+=1; fails+=bool(bad) and not mixed
      if bad or '--all' in sys.argv:
        print(f"{'FAIL' if bad and not mixed else 'LOOK'} {'.'.join(path)}\n  {s}\n  months: {', '.join(MO[i%12][:3]+' '+str(Y0+i//12) for i in ms)}"); [print(f'  {NAME.get(k,k)}: {v}') for k,v in T.items()]
        if bad: print('  not severe in any named area:',', '.join(MO[i%12]+' '+str(Y0+i//12) for i in bad))
for k,v in C.items():
  if k not in('LCH','OLD','HELP','TOG'): walk(v,[k],None,None)
print(f'{n} dated claims checked, {fails} FAIL. Together text is not checked: compare it with the joint table in facts.md.'); sys.exit(bool(fails))
