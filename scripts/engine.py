#!/usr/bin/env python3
"""Vedic (Hindu, sidereal Lahiri) calculation engine.
usage: python3 engine.py people.json OUTDIR
Writes OUTDIR/data.json (for the page), OUTDIR/facts.md (read this before writing) and
OUTDIR/content.draft.json (calculated parts filled in, prose left as "TODO: ...")."""
import sys, json, math, random, bisect, os, datetime as D, statistics as st
from collections import defaultdict
from zoneinfo import ZoneInfo
try: import swisseph as s
except ImportError: sys.exit('Run: pip install pyswisseph tzdata --break-system-packages')
s.set_sid_mode(1); F=s.FLG_MOSEPH|s.FLG_SPEED|s.FLG_SIDEREAL
SG='Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces'.split()
LORD='Mars Venus Mercury Moon Sun Mercury Venus Mars Jupiter Saturn Saturn Jupiter'.split()
NK='Ashwini,Bharani,Krittika,Rohini,Mrigashira,Ardra,Punarvasu,Pushya,Ashlesha,Magha,Purva Phalguni,Uttara Phalguni,Hasta,Chitra,Swati,Vishakha,Anuradha,Jyeshtha,Mula,Purva Ashadha,Uttara Ashadha,Shravana,Dhanishta,Shatabhisha,Purva Bhadrapada,Uttara Bhadrapada,Revati'.split(',')
L='Ketu Venus Sun Moon Mars Rahu Jupiter Saturn Mercury'.split(); Y=[7,20,6,10,7,18,16,19,17]
CH=dict(Ketu='Letting go',Venus='Comfort',Sun='Authority',Moon='Care',Mars='Energy',Rahu='Ambition',Jupiter='Growth',Saturn='Discipline',Mercury='Ideas')
G=dict(Sun=0,Moon=1,Mars=4,Mercury=2,Jupiter=5,Venus=3,Saturn=6,Rahu=10); SEV=['Sun','Moon','Mars','Mercury','Jupiter','Venus','Saturn']
HN=['You','Money and speech','Talk and skills','Home','Joy and children','Daily work','Partner','Shared money','Luck and learning','Career','Friends and gains','Far places and rest']
MO='January February March April May June July August September October November December'.split()
def T(x): return [[int(v) for v in r.split(',')] for r in x.split(';')]
BAV=dict( # Ashtakavarga: rows from Sun Moon Mars Mercury Jupiter Venus Saturn Lagna
Sun=T('1,2,4,7,8,9,10,11;3,6,10,11;1,2,4,7,8,9,10,11;3,5,6,9,10,11,12;5,6,9,11;6,7,12;1,2,4,7,8,9,10,11;3,4,6,10,11,12'),
Moon=T('3,6,7,8,10,11;1,3,6,7,10,11;2,3,5,6,9,10,11;1,3,4,5,7,8,10,11;1,4,7,8,10,11,12;3,4,5,7,9,10,11;3,5,6,11;3,6,10,11'),
Mars=T('3,5,6,10,11;3,6,11;1,2,4,7,8,10,11;3,5,6,11;6,10,11,12;6,8,11,12;1,4,7,8,9,10,11;1,3,6,10,11'),
Mercury=T('5,6,9,11,12;2,4,6,8,10,11;1,2,4,7,8,9,10,11;1,3,5,6,9,10,11,12;6,8,11,12;1,2,3,4,5,8,9,11;1,2,4,7,8,9,10,11;1,2,4,6,8,10,11'),
Jupiter=T('1,2,3,4,7,8,9,10,11;2,5,7,9,11;1,2,4,7,8,10,11;1,2,4,5,6,9,10,11;1,2,3,4,7,8,10,11;2,5,6,9,10,11;3,5,6,12;1,2,4,5,6,7,9,10,11'),
Venus=T('8,11,12;1,2,3,4,5,8,9,11,12;3,5,6,9,11,12;3,5,6,9,11;5,8,9,10,11;1,2,3,4,5,8,9,10,11;3,4,5,8,9,10,11;1,2,3,4,5,8,9,11'),
Saturn=T('1,2,4,7,8,10,11;3,6,11;3,5,6,10,11,12;6,8,9,10,11,12;5,6,11,12;6,11,12;3,5,6,11;1,3,4,6,10,11'))
assert [sum(map(len,BAV[p])) for p in SEV]==[48,49,39,54,56,52,39]
GOOD=dict(Sun={3,6,10,11},Moon={1,3,6,7,10,11},Mars={3,6,11},Mercury={2,4,6,8,10,11},Jupiter={2,5,7,9,11},Venus={1,2,3,4,5,8,9,11,12},Saturn={3,6,11},Rahu={3,6,10,11},Ketu={3,6,11})
ASP=dict(Mars=(4,7,8),Jupiter=(5,7,9),Saturn=(3,7,10)); asp=lambda p:ASP.get(p,(7,) if p not in('Rahu','Ketu') else ())
SET1=(['career','love','money','well','growth'],dict(career={10:1,6:.4},love={7:1,5:.4},money={2:.8,11:1},well={1:1,8:.4},growth={9:1,5:.7}),
 dict(career=dict(Sun=.6,Saturn=.8,Mercury=.5),love=dict(Venus=1,Moon=.7,Jupiter=.4),money=dict(Jupiter=1,Venus=.6),well=dict(Moon=1,Sun=.5,Mars=.4,Saturn=.4),growth=dict(Jupiter=1,Mercury=.8,Ketu=.3)))
SET2=(['family','calm','kids','well','clash'],dict(family={4:1,2:.6},calm={4:.5,1:.6,12:.3},kids={5:1},well={1:1,8:.4},clash={6:.6,8:.8,7:.4,3:.3}),
 dict(family=dict(Moon=1,Jupiter=.5,Venus=.3),calm=dict(Moon=1.2,Mercury=.4),kids=dict(Jupiter=1),well=dict(Moon=1,Sun=.5,Mars=.4,Saturn=.4),clash=dict(Mars=.8,Saturn=.4,Rahu=.4)))
AR,AH,KAR=SET1; RUNS=100
WT=dict(Jupiter=1.9,Saturn=1.9,Rahu=1.1,Ketu=.6,Mars=.9,Sun=.7,Venus=.6,Mercury=.5,Moon=.9)
NATURE=dict(Jupiter=1,Venus=.6,Mercury=.35,Moon=.3,Sun=-.25,Mars=-.55,Saturn=-.65,Rahu=-.5,Ketu=-.4)
EX=dict(Sun=0,Moon=1,Mars=9,Mercury=5,Jupiter=3,Venus=11,Saturn=6); OWN={p:[i for i in range(12) if LORD[i]==p] for p in SEV}
nav=lambda x:int(x/(10/3))%12
def dig(p,z):
  if p in('Rahu','Ketu'): return 1
  return 1.35 if z==EX[p] else .6 if z==(EX[p]+6)%12 else 1.2 if z in OWN[p] else 1
def positions(jd,lat,lon):
  a=(s.houses(jd,lat,lon,b'P')[1][0]-s.get_ayanamsa_ut(jd))%360; o={'Asc':(a,False)}
  for k,v in G.items():
    r=s.calc_ut(jd,v,F)[0]; o[k]=(r[0],r[3]<0)
  o['Ketu']=((o['Rahu'][0]+180)%360,True); return o
class Chart:
  def __init__(o,jd,la,lo):
    o.jd=jd; o.c=positions(jd,la,lo); o.z={p:int(v[0]//30) for p,v in o.c.items()}; o.lag=o.z['Asc']; o.ms=o.z['Moon']; o.nk=int(o.c['Moon'][0]/(40/3))
    o.H={p:(z-o.lag)%12+1 for p,z in o.z.items()}; o.own={p:[(i-o.lag)%12+1 for i in OWN[p]] for p in SEV}
    ref=[o.z[p] for p in SEV]+[o.lag]; o.bav={p:[0]*12 for p in SEV}
    for p in SEV:
      for r,hs in zip(ref,BAV[p]):
        for h in hs: o.bav[p][(r+h-1)%12]+=1
    o.sav=[sum(o.bav[p][i] for p in SEV) for i in range(12)]
    o.vec={p:o.lord(p) for p in L}; o.das=o.periods(); o.st=[x[0] for x in o.das]
  def lord(o,p): # what a period lord gives each area, from houses owned, occupied and aspected
    owned=o.own.get(p,[]); sit=o.H[p]; see={(sit+a-2)%12+1 for a in asp(p)}
    fq=sum({1:1,5:1,9:1,10:.6,4:.3,7:.2,2:.3,11:.3,3:-.4,6:-.5,8:-.9,12:-.6}[h] for h in owned)/max(1,len(owned)) if owned else {3:.5,6:.5,10:.6,11:.9,7:-.2,1:-.3,9:.3}.get(sit,-.3)
    pl={1:.3,2:.2,4:.3,5:.4,7:.2,9:.5,10:.5,11:.6,3:0,6:-.3,8:-.7,12:-.6}[sit]; d=dig(p,o.z[p]); out=[]
    for a in AR:
      link=sum(w*((h in owned)*1+(h==sit)*.8+(h in see)*.35) for h,w in AH[a].items())
      base=.45*(fq+pl)*d; out.append(base+link*(.75*d if fq+pl>-.5 else .25)+(KAR[a].get(p,0)*.25*d))
    if sit in(6,8,12) or 8 in owned: out[3]-=.45
    return out
  def periods(o):
    m=o.c['Moon'][0]; x=m/(40/3); n=int(x)%9; t=o.jd-(x%1)*Y[n]*365.25; R=[]
    for i in range(9):
      a=(n+i)%9; ta=t
      for j in range(9):
        b=(a+j)%9; lb=Y[a]*Y[b]/120*365.25; tb=ta
        for k in range(9):
          c=(b+k)%9; R.append((tb,L[a],L[b],L[c])); tb+=lb*Y[c]/120
        ta+=lb
      t+=Y[a]*365.25
    return R
  def at(o,j): return o.das[max(0,bisect.bisect_right(o.st,j)-1)]
  def score(o,j,pos):
    sc=dict.fromkeys(AR,0.); why=defaultdict(float); _,a,b,c=o.at(j)
    for p,w in((a,.55),(b,1.15),(c,.75)):
      for ar,v in zip(AR,o.vec[p]): sc[ar]+=w*v*1.25
    for p in WT:
      lon=pos[p]; z=int(lon//30); hm=(z-o.ms)%12+1; h=(z-o.lag)%12+1
      v=(.6 if hm in GOOD[p] else -.5)
      if p in SEV: v=.55*v+.45*max(-1.2,min(1.2,(o.bav[p][z]-4)/2.2))
      v*=WT[p]; why[(p,h)]+=v; see={(h+x-2)%12+1 for x in asp(p)}
      for ar in AR:
        sc[ar]+=v*(.22+KAR[ar].get(p,0)*.5); k=NATURE[p]*WT[p]*.55
        for hh,w in AH[ar].items():
          if h==hh:
            kk=abs(k)*.7 if p in('Saturn','Mars','Rahu','Sun','Ketu') and hh in(6,10,11) else k
            sc[ar]+=w*kk; why[(p,h)]+=w*kk*.4
          if hh in see: sc[ar]+=w*k*.5
    hs=(int(pos['Saturn']//30)-o.ms)%12+1
    for hh,q in((12,(-.1,-.25,-.25,-.55,-.05)),(1,(-.3,-.5,-.3,-.9,-.1)),(2,(-.1,-.3,-.45,-.4,-.05)),(8,(-.45,-.3,-.35,-.7,-.2)),(4,(-.3,-.4,-.1,-.5,-.1))):
      if hs==hh:
        for ar,v in zip(AR,q): sc[ar]+=v*1.1
    t=(int(pos['Moon']/(40/3))-o.nk)%9+1; tb={2:.35,4:.35,6:.45,8:.35,9:.4,1:0,3:-.45,5:-.35,7:-.55}[t]
    if (int(pos['Moon']//30)-o.ms)%12+1==8: tb-=.5
    for ar in AR: sc[ar]+=tb
    return [sc[x] for x in AR],why
def sky(j):
  r={k:s.calc_ut(j,v,F)[0][0] for k,v in G.items()}; r['Ketu']=(r['Rahu']+180)%360; return r
B='0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-_'; e2=lambda n:B[n//64]+B[n%64]; e3=lambda n:B[n>>12&63]+B[n>>6&63]+B[n&63]
dt=lambda j:'%d-%02d-%02d'%s.revjul(j)[:3]
nice=lambda i:(lambda y,m,d:f'{int(d)} {MO[int(m)-1]} {y}')(*i.split('-'))

def birth(p):
  """local birth time -> Julian day (UT), using the historical time zone rules for that date"""
  if not p.get('time'): sys.exit(f"{p['name']}: no birth time. The rising sign, houses and birth-time dates cannot be worked out. Ask for it.")
  loc=D.datetime.fromisoformat(p['date']+'T'+p['time']); z=ZoneInfo(p['tz']); a=loc.replace(tzinfo=z,fold=0); b=loc.replace(tzinfo=z,fold=1)
  note=''
  if a.utcoffset()!=b.utcoffset(): note=' WARNING: the clocks changed that night, so this time is doubtful. Ask.'
  u=a.astimezone(D.timezone.utc)
  if not(-90<=p['lat']<=90 and -180<=p['lon']<=180): sys.exit(p['name']+': check lat and lon')
  off=a.utcoffset().total_seconds()/3600
  if abs(off-p['lon']/15)>3.5: note+=f" WARNING: the UTC offset {off:+.2f} does not suit longitude {p['lon']}. Check tz and the sign of lon."
  return s.julday(u.year,u.month,u.day,u.hour+u.minute/60+u.second/3600), f'UTC offset {off:+.2f}h.{note}'

# ---- Ashtakoota Guna Milan, compared from the two Moons ----
YO='Horse Elephant Sheep Serpent Dog Cat Rat Cow Buffalo Tiger Deer Monkey Mongoose Lion'.split()
YN=[0,1,2,3,3,4,5,2,5,6,6,7,8,9,8,9,10,10,4,11,12,11,13,0,13,7,1]
YM=['42232221013321','24332222312320','23421213312031','33242111122202','22124212210211','22212402213321','22111042222212','12312224303221','03312223412221','11121120141121','32220323214221','33022322212432','22301212222342','10121121111224']
GA='DMRMDMDDRRMMDRDRDRRMMDRRMMD'; NA=[0,1,2,2,1,0]
FR=dict(Sun=('Moon Mars Jupiter','Venus Saturn'),Moon=('Sun Mercury',''),Mars=('Sun Moon Jupiter','Mercury'),Mercury=('Sun Venus','Moon'),Jupiter=('Sun Moon Mars','Mercury Venus'),Venus=('Mercury Saturn','Sun Moon'),Saturn=('Mercury Venus','Sun Moon Mars'))
def koota(g,b):
  gz,bz,gn,bn=g.z['Moon'],b.z['Moon'],g.nk,b.nk; va=lambda z:{3:4,7:4,11:4,0:3,4:3,8:3,1:2,5:2,9:2}.get(z,1)
  def vg(c):
    z=c.z['Moon'];d=c.c['Moon'][0]%30
    return 0 if z in(0,1) or z==8 and d>=15 or z==9 and d<15 else 2 if z in(3,11,9) else 3 if z==4 else 4 if z==7 else 1
  VS=[[2,1,1,.5,1],[1,2,.5,0,1],[1,.5,2,1,1],[.5,0,1,2,0],[1,1,1,0,2]]
  ta=lambda x,y:1.5 if ((y-x)%27)%9+1 not in(3,5,7) else 0
  rel=lambda x,y:'F' if y in FR[x][0].split() else 'E' if y in FR[x][1].split() else 'N'
  gl,bl=LORD[gz],LORD[bz]; fm=5 if gl==bl else {'FF':5,'FN':4,'NF':4,'NN':3,'FE':1,'EF':1,'NE':.5,'EN':.5,'EE':0}[rel(gl,bl)+rel(bl,gl)]
  ga=GA[gn]+GA[bn]; gp=6 if ga in('DD','MM','RR','MD') else 5 if ga=='DM' else 1 if ga=='DR' else 0 # ga is groom then bride
  bh=(bz-gz)%12+1; nd=0 if NA[gn%6]==NA[bn%6] else 8
  return [['Health and family line',nd,8,'Nadi'],['Prosperity and family life',0 if bh in(2,12,5,9,6,8) else 7,7,'Bhakoot'],['Temperament',gp,6,'Gana'],['Friendship',fm,5,'Graha Maitri'],['Physical closeness',int(YM[YN[gn]][YN[bn]]),4,'Yoni'],['Luck for each other',ta(gn,bn)+ta(bn,gn),3,'Tara'],['Mutual pull',VS[vg(g)][vg(b)],2,'Vashya'],['Outlook',1 if va(gz)>=va(bz) else 0,1,'Varna']]

# ---- warning signs and protections, by rule, in plain words ----
AREAS=[('money','savings',[2,11],['Venus','Jupiter']),('well','body',[1],['Moon']),('love','marriage',[7],['Venus']),('family','home',[4,2],['Moon']),('career','career',[10],['Sun']),('calm','mind',[],['Moon']),('clash','sudden events',[8],['Mars'])]
COMB=dict(Moon=12,Mars=17,Mercury=14,Jupiter=11,Venus=10,Saturn=15)
def natal(o):
  lon={p:v[0] for p,v in o.c.items()}; r={}
  for p in L:
    x=abs((lon[p]-lon['Sun']+180)%360-180); d9=nav(lon[p])
    r[p]=dict(comb=p in COMB and x<COMB[p],exalt=p in EX and o.z[p]==EX[p],deb=p in EX and o.z[p]==(EX[p]+6)%12,own=p in EX and o.z[p] in OWN[p],d9=('strong' if p in EX and (d9==EX[p] or d9 in OWN[p]) else 'weak' if p in EX and d9==(EX[p]+6)%12 else ''),
      seen=[q for q in L if q!=p and (o.z[p]-o.z[q])%12+1 in asp(q)],with_=[q for q in L if q!=p and o.z[q]==o.z[p]])
  return r
def signs(o,N):
  hl=lambda h:LORD[(o.lag+h-1)%12]; bad={6:'work, debt and worry',8:'sudden change',12:'loss and rest'}; out={}
  for k,word,hs,kar in AREAS:
    a=[];g=[]
    def state(p,role):
      n=N[p]
      if n['comb'] and p!='Moon': a.append(f'{p}, {role}, is hidden by the Sun.')
      if n['deb']: a.append(f'{p}, {role}, is at its weakest.')
      if n['d9']=='weak': a.append(f'{p} is weak in the inner chart.')
      pr=[q for q in('Saturn','Mars','Rahu') if q!=p and q not in role and q in n['seen']+n['with_']]
      if pr: a.append(f"{p}, {role}, is pressed by {' and '.join(pr)}.")
      if n['exalt'] or n['own']: g.append(f"{p}, {role}, is {'at its strongest' if n['exalt'] else 'in its own sign'}.")
      elif n['d9']=='strong': g.append(f'{p} is strong in the inner chart.')
    done=set()
    for i,h in enumerate(hs):
      p=hl(h); pts=o.sav[(o.lag+h-1)%12]; hn=HN[h-1]
      if p not in done:
        done.add(p); role='which rules sudden events' if k=='clash' else f'which rules your {word if i==0 else hn.lower()}'
        if o.H[p] in bad and k!='clash': a.append(f'{p}, {role}, sits in the area of {bad[o.H[p]]}.')
        elif o.H[p] in(1,4,5,9,10,11): g.append(f'{p}, {role}, is well placed in {HN[o.H[p]-1]}.')
        state(p,role)
      if pts<=24: a.append(f'Your {hn} area has few strength points, {pts} against an average of 28.')
      if pts>=30: g.append(f'Your {hn} area is strong, with {pts} points.')
      be=[q for q in('Mercury','Venus') if o.H[q]==h and k!='clash' and not N[q]['deb']]
      if be: g.append(f"{' and '.join(be)} sit{'s' if len(be)==1 else ''} in your {hn} area.")
      if i==0 and k!='clash':
        oc=[q for q in('Saturn','Mars','Rahu','Ketu') if o.H[q]==h and not(h in(10,) and q in('Saturn','Mars'))]
        if oc: a.append(f"{' and '.join(oc)} sit{'s' if len(oc)==1 else ''} in your {hn} area.")
        se=[q for q in('Saturn','Mars') if h in {(o.H[q]+x-2)%12+1 for x in asp(q)} and p!=q]
        if se: a.append(f"{' and '.join(se)} look{'s' if len(se)==1 else ''} at your {hn} area.")
        if o.H['Jupiter']==h: g.append(f'Jupiter sits in your {hn} area and protects it.')
        elif h in {(o.H['Jupiter']+x-2)%12+1 for x in asp('Jupiter')}: g.append(f'Jupiter looks kindly at your {hn} area.')
    for p in kar[:1]:
      if p not in done: state(p,dict(Venus='the planet of love and comfort',Moon='which stands for your mind and comfort',Sun='which stands for authority',Mars='which stands for haste and anger')[p])
    if k=='well':
      if o.H['Moon'] in bad: a.append(f"The Moon sits in the area of {bad[o.H['Moon']]}.")
      if o.H['Mars'] in(6,8,12): a.append(f"Mars sits in the area of {bad[o.H['Mars']]}, a sign of heat, accidents or poor sleep.")
    if k=='calm':
      if o.H['Moon'] in bad: a.append(f"The Moon sits in the area of {bad[o.H['Moon']]}.")
      for q in('Ketu','Saturn','Rahu'):
        if o.H[q]==1: a.append(f'{q} sits in your You area.')
      if o.H['Jupiter'] in(1,4) or 'Jupiter' in N['Moon']['seen']+N['Moon']['with_']: g.append('Jupiter supports your mind.')
    if k=='clash':
      if o.sav[(o.lag+5)%12]>=30: g.append(f'Your area for beating rivals is strong, with {o.sav[(o.lag+5)%12]} points.')
      for q in('Mars','Saturn','Rahu'):
        if o.H[q] in(8,12): a.append(f"{q} sits in your {HN[o.H[q]-1]} area.")
    dd=lambda z:list(dict.fromkeys('The '+x if x.startswith(('Moon,','Sun,','Moon is','Sun is')) else x for x in z))
    out[k]=(dd(a)[:6],dd(g)[:6])
  return out

def main(cfgf,outd):
  global AR,AH,KAR
  random.seed(7); cfg=json.load(open(cfgf)); ppl=cfg['people']; couple=bool(cfg.get('couple'))
  if couple and len(ppl)!=2: sys.exit('"couple": true needs exactly two people')
  if not 1<=len(ppl)<=4: sys.exit('One to four people per dashboard')
  os.makedirs(outd,exist_ok=True); td=D.date.fromisoformat(cfg['today']) if cfg.get('today') else D.date.today()
  Y0=cfg.get('start_year') or td.year+(td.month==12)
  if cfg.get('end_year') and cfg.get('years'): sys.exit('Give years or end_year, not both')
  YN=cfg['end_year']-Y0+1 if cfg.get('end_year') else cfg.get('years',5)
  if not isinstance(YN,int) or isinstance(YN,bool) or not 1<=YN<=10: sys.exit(f'The timeline can be 1 to 10 whole years, not {YN}')
  if not D.date(Y0-1,12,1)<=td<=D.date(Y0+YN-1,12,31): sys.exit(f'The Today page needs today ({td}) inside the timeline, which is {Y0} to {Y0+YN-1}. Start this year or earlier and use end_year to reach further')
  # scores always use the same five-year baseline, so a month reads the same on a 1-year and a 10-year page
  MN=YN*12; SP=max(YN,5); BM=60; BT=f'{Y0} to {Y0+4}'; PER=f'{Y0} to {Y0+YN-1}' if YN>1 else str(Y0)
  d0=D.date(Y0-1,12,1); nd=(D.date(Y0+SP-1,12,31)-d0).days+1; ndo=(D.date(Y0+YN-1,12,31)-d0).days+1; ndb=(D.date(Y0+4,12,31)-d0).days+1; J=s.julday(Y0-1,12,1,12); SK=[sky(J+i) for i in range(nd)]
  ecl=[]
  for fn in(s.sol_eclipse_when_glob,s.lun_eclipse_when):
    q=s.julday(Y0,1,1)
    while 1:
      r,tm=fn(q,s.FLG_MOSEPH); y,mo,dd,_=s.revjul(tm[0])
      if y>Y0+YN-1: break
      ecl.append(str(D.date(y,mo,dd))); q=tm[0]+5
  mids=[sky(s.julday(Y0+i//12,i%12+1,15,12)) for i in range(MN)]
  OUT=dict(ecl=sorted(ecl),pos=[[round(x[p],1) for p in('Mars','Jupiter','Saturn','Rahu')] for x in mids],P={},risk={})
  OUT['sky']=''.join(e3(round(x['Sun']*100)%36000)+e3(round(x['Moon']*100)%36000)+''.join(e2(int(x[p]*10)%3600) for p in('Mercury','Venus','Mars','Jupiter','Saturn','Rahu')) for x in SK[:ndo])
  nm=lambda i:f'{MO[i%12]} {Y0+i//12}'; FA=[]; W=FA.append; W(f'# Facts, {PER}\nScores: 50 is that person\'s own average for {BT}, whatever the length of the timeline. Everything here is calculated. Do not state a date or placement that is not in this file.\n')
  ids='amcd'; C={}; CF=[]; MM={}; DR=dict(YR={},STORY={},BIO={},CAREER={},WEALTH={},LIFE={},GUIDE={},LCH={},PAST={},RISKS={})
  ing=[];last={}
  for i in range(ndo):
    for p in('Jupiter','Saturn','Rahu'):
      z=int(SK[i][p]//30)
      if last.get(p) not in(None,z): # exact moment of the sign change, by bisection
        x0,x1=J+i-1,J+i
        for _ in range(24):
          xm=(x0+x1)/2
          if int(sky(xm)[p]//30)==last[p]: x0=xm
          else: x1=xm
        ing.append((D.date(*map(int,dt(x1).split('-'))),p,z))
      last[p]=z
  for k,pp in zip(ids,ppl):
    jd,tzn=birth(pp); la,lo=pp['lat'],pp['lon']; AR,AH,KAR=SET1; o=Chart(jd,la,lo); C[k]=o; N=natal(o); by,bm,bd=map(int,pp['date'].split('-'))
    if td.year-by-((td.month,td.day)<(bm,bd))<18: print(f"NOTE {pp['name']} is under 18. See the children section in SKILL.md.")
    R=[o.score(J+i,x) for i,x in enumerate(SK)]; mainr=[r[0] for r in R[31:ndb]]
    mn=[st.mean(r[q] for r in mainr) for q in range(5)]; sd=st.pstdev([r[q]-mn[q] for r in mainr for q in range(5)]); g=lambda v,q:round(50+45*math.tanh((v-mn[q])/(1.45*sd)))
    code=lambda w,n,slow=None:['%s|%s|%d'%(p,'g' if v>0 else 'b',h) for (p,h),v in sorted(w.items(),key=lambda i:-abs(i[1])) if not slow or p in slow][:n]
    dc=[code(r[1],3) for r in R[:ndo]]; IC=sorted({x for c in dc for x in c})
    rows=[''.join(e2(g(v,q)) for q,v in enumerate(r[0]))+e2(round((x['Moon']-x['Sun'])%360)%360)+'0'+''.join(e2(IC.index(z)) for z in c) for x,r,c in zip(SK,R,dc)]
    mon=defaultdict(list); mw=defaultdict(lambda:defaultdict(float))
    for i,r in enumerate(R):
      d=d0+D.timedelta(i)
      if d.year>=Y0:
        mon[d.year,d.month].append([g(v,q) for q,v in enumerate(r[0])])
        for a,v in r[1].items(): mw[d.year,d.month][a]+=v
    M=[[round(st.mean(x[q] for x in v)) for q in range(5)] for v in mon.values()][:MN]; MM[k]=M; slow=('Jupiter','Saturn','Rahu','Ketu','Mars')
    pb=max(1950,by+1); pm=defaultdict(list); pw=defaultdict(lambda:defaultdict(float)); d=D.date(pb,1,1)
    while d<d0:
      j=s.julday(d.year,d.month,d.day,12); r=o.score(j,sky(j)); pm[d.year,d.month].append([g(v,q) for q,v in enumerate(r[0])])
      for a,v in r[1].items(): pw[d.year,d.month][a]+=v
      d+=D.timedelta(3)
    ad=[]; pd=[]
    for t,a,b,c in o.das:
      if not ad or ad[-1][1:]!=[a,b]: ad.append([dt(t),a,b])
      if f'{Y0-1}-06-01'<dt(t)<f'{Y0+YN}-01-01': pd.append([dt(t),a,b,c])
    md=[x for i,x in enumerate(ad) if not i or x[1]!=ad[i-1][1]]; yr=lambda q:int(q[:4])+(int(q[5:7])-1)/12
    # birth time sensitivity
    def edge(f,sgn):
      base=f(positions(jd,la,lo)['Asc'][0])
      return next((i for i in range(1,61) if f(positions(jd+sgn*i/1440,la,lo)['Asc'][0])!=base),None)
    li=lambda x:int(x//30); e1,l1,e2_,l2=edge(li,-1),edge(li,1),edge(nav,-1),edge(nav,1); mv=o.c['Moon'][0]; per=(positions(jd+1/1440,la,lo)['Moon'][0]-mv)/(40/3)*Y[o.nk%9]*365.25
    mt=lambda v,w:[f'{v} minute{"s" if v>1 else ""} {w}'] if v else []; word=lambda a,b:' or '.join(mt(a,'earlier')+mt(b,'later')) or 'more than an hour either way'
    sens=(f'Main chart changes {word(e1,l1)}, so check the birth time. ' if min(e1 or 99,l1 or 99)<=15 else 'Main chart safe. ')+(f'Inner chart changes {word(e2_,l2)}. ' if e2_ or l2 else '')+f'Each minute moves chapter dates by about {max(1,round(per))} day{"s" if round(per)>1 else ""}.'
    OUT['P'][k]=dict(days=''.join(rows),ic=IC,months=M,inf=[code(w,4,slow) for w in mw.values()][:MN],sid={p:[round(v[0],1),int(v[0]//30),nav(v[0]),int(v[1])] for p,v in o.c.items()},pm=''.join(e2(round(st.mean(x[q] for x in v))) for v in pm.values() for q in range(5)),pb=pb,
      pi=[code(w,3,('Jupiter','Saturn','Rahu','Ketu')) for w in pw.values()],ad=[x for x in ad if x[0]<f'{Y0+YN+18}'],pd=pd,sav=[o.sav[(o.lag+i)%12] for i in range(12)],ch=[[yr(x[0]),CH[x[1]]] for x in md],sens=sens)
    # risk windows: 100 runs with birth time and rule weights shaken
    HIT={}; dd=[i for i in range(31,nd,3)]
    global WT,NATURE; W0,N0=WT,NATURE
    for S_ in(SET1,SET2):
      AR,AH,KAR=S_; tot=[[0]*MN for _ in range(5)]
      for _ in range(RUNS):
        jt=jd+random.gauss(0,3)/1440; WT={p:v*random.uniform(.7,1.3) for p,v in W0.items()}; NATURE={p:v*random.uniform(.7,1.3) for p,v in N0.items()}; c=Chart(jt,la,lo); w=random.uniform(.7,1.3); c.vec={p:[x*w for x in v] for p,v in c.vec.items()}; mm=defaultdict(list)
        for i in dd: q=d0+D.timedelta(i); mm[(q.year-Y0)*12+q.month-1].append(c.score(J+i,SK[i])[0])
        for q in range(5):
          m=[st.mean(v[q] for v in mm[i]) for i in range(SP*12)]; cut=sorted(m[:BM])[14] # hardest quarter of the baseline
          for i in range(MN):
            if m[i]<=cut: tot[q][i]+=100/RUNS
      for q,a in enumerate(AR):
        if a not in('growth','kids') and a not in HIT: HIT[a]=[round(x) for x in tot[q]]
    WT,NATURE=W0,N0; AR,AH,KAR=SET2; o2=Chart(jd,la,lo); R2=[o2.score(J+i,SK[i])[0] for i in range(31,nd)]
    RB=R2[:ndb-31]; m2=[st.mean(v[q] for v in RB) for q in range(5)]; s2=st.pstdev([v[q]-m2[q] for v in RB for q in range(5)]); q2=defaultdict(list)
    for i,v in enumerate(R2): q=d0+D.timedelta(31+i); q2[(q.year-Y0)*12+q.month-1].append(v)
    XS={a:[round(st.mean(50+45*math.tanh((v[q]-m2[q])/(1.45*s2)) for v in q2[i])) for i in range(MN)] for q,a in enumerate(SET2[0]) if a in('family','calm','clash')}; OUT['P'][k]['x']=XS
    SCO={**{a:[v[q] for v in M] for q,a in enumerate(SET1[0])},**XS}
    AR,AH,KAR=SET1; OUT['risk'][k]={a:HIT[a] for a,*_ in AREAS}
    SI=signs(o,N)
    # ---- facts ----
    n=pp['name']; now=next(x for x in reversed(ad) if x[0]<=str(td)); 
    W(f"\n## {n} ({'he' if pp.get('pronoun')=='he' else 'she' if pp.get('pronoun')=='she' else pp.get('pronoun','they')})\nBorn {nice(pp['date'])}, {pp['time']}, {pp['place']}. {tzn} Age {td.year-by-((td.month,td.day)<(bm,bd))}. Turns {', '.join(f'{y-by} in {MO[bm-1]} {y}' for y in range(Y0,Y0+YN))}.\nBirth time check: {sens}\n")
    W(f"Rising {SG[o.lag]}, Moon {SG[o.ms]} (star {NK[o.nk]}, part {int(mv/(10/3))%4+1}), Sun {SG[o.z['Sun']]}. Inner chart (Navamsa) rising {SG[nav(o.c['Asc'][0])]}.\n\n| Planet | Sign | Area it sits in | Areas it rules | State | Inner chart |\n|---|---|---|---|---|---|")
    for p in SEV+['Rahu','Ketu']:
      q=N[p]; W(f"| {p} | {SG[o.z[p]]} | {o.H[p]} {HN[o.H[p]-1]} | {', '.join(f'{h} {HN[h-1]}' for h in sorted(o.own.get(p,[]))) or '-'} | {', '.join([x for x,b in(('at its strongest',q['exalt']),('at its weakest',q['deb']),('own sign',q['own']),('hidden by Sun',q['comb'])) if b]+(['with '+' '.join(q['with_'])] if q['with_'] else [])+(['seen by '+' '.join(q['seen'])] if q['seen'] else [])) or '-'} | {SG[nav(o.c[p][0])]} {q['d9']} |")
    W('\nStrength points by area (28 is average): '+', '.join(f'{h+1} {HN[h]} {o.sav[(o.lag+h)%12]}' for h in range(12)))
    W('\nLife chapters: '+'; '.join(f'{x[1]} "{CH[x[1]]}" from {x[0]}' for x in md)+f'. Now: {now[1]} chapter, {now[2]} phase.')
    W('Phases in range: '+'; '.join(f'{x[2]} from {x[0]}' for x in ad if f'{Y0-2}'<x[0]<f'{Y0+YN}'))
    W('Sub-phases: '+'; '.join(f'{x[0]} {x[2]}/{x[3]}' for x in pd))
    on=(int(SK[0]['Saturn']//30)-o.ms)%12+1 in(12,1,2); ss=[f"{'inside it' if on else 'outside it'} on {d0}"]
    for d,p,z in ing:
      if p=='Saturn':
        v=(z-o.ms)%12+1 in(12,1,2)
        if v!=on: on=v; ss.append(f"{'starts' if v else 'ends'} {d}")
    W('Sade Sati (seven-and-a-half-year Saturn cycle): '+', '.join(ss))
    W('Sign changes: '+'; '.join(f'{d} {p} enters {SG[z]}, area {(z-o.lag)%12+1} {HN[(z-o.lag)%12]}, {(z-o.ms)%12+1} from Moon' for d,p,z in ing))
    W('\nMonthly scores. Under 25 is severe, under 40 is hard. family, calm and clash are used on the Risks page.\n\n| Month | career | love | money | wellbeing | growth | all | family | calm | clash | phase |\n|---|---|---|---|---|---|---|---|---|---|---|')
    for i,v in enumerate(M): W(f"| {nm(i)} | {' | '.join(map(str,v))} | {round(st.mean(v))} | {XS['family'][i]} | {XS['calm'][i]} | {XS['clash'][i]} | {'/'.join(o.at(s.julday(Y0+i//12,i%12+1,15))[1:])} |")
    TOP={}
    for q,a in enumerate(SET1[0]):
      z=sorted(range(MN),key=lambda i:-M[i][q]); tn=max(3,min(6,MN//8)); TOP[a]=(sorted(z[:tn]),sorted(z[-tn:])); W(f"\n{a}: best {', '.join(map(nm,TOP[a][0]))}. Lowest {', '.join(map(nm,TOP[a][1]))}. Year averages {', '.join(f'{Y0+y} {round(st.mean(m[q] for m in M[y*12:y*12+12]))}' for y in range(YN))}.")
    PMV=[[round(st.mean(x[q] for x in v)) for q in range(5)] for v in pm.values()]; PK=list(pm); adult=max(0,(by+16-pb)*12)
    def runs(sc,n,low):
      z=sorted((sum(sc[i:i+4])/4*(1 if low else -1),i) for i in range(adult,len(sc)-3)); u=[]
      for v,i in z:
        if all(abs(i-j)>9 for _,j in u): u.append((round(abs(v)),i))
        if len(u)==n: break
      return u
    pn=lambda i:f'{MO[PK[i][1]-1]} {PK[i][0]}'; pa=lambda i:', '.join(f'{a} {round(st.mean(PMV[i+x][q] for x in range(4)))}' for q,a in enumerate(SET1[0])); PT={}
    if len(PMV)>adult+8:
      al=[st.mean(v) for v in PMV]; W('\nPast, four-month stretches since age 16. High: '+'; '.join(f'{pn(i)} ({v}: {pa(i)})' for v,i in runs(al,6,0))+'.\nLow: '+'; '.join(f'{pn(i)} ({v}: {pa(i)})' for v,i in runs(al,6,1)))
      for q,a in((0,'career'),(1,'love'),(2,'money'),(3,'well')): u=runs([v[q] for v in PMV],3,1); PT[a]=[pn(i) for _,i in u]; W(f"Past low for {a}: "+', '.join(f'{pn(i)} ({v})' for v,i in u))
    W('\nRisk windows (percent of 100 shaken runs in which the month stayed in that area\'s hardest quarter, 65 or more, plus any month scoring under 25):')
    for a,*_ in AREAS:
      h=HIT[a]; w=[]; i=0
      while i<MN:
        if h[i]>=65 or SCO[a][i]<25:
          j=i
          while j<MN-1 and (h[j+1]>=65 or SCO[a][j+1]<25): j+=1
          w.append(f"{nm(i)}{' to '+nm(j) if j>i else ''} (steady {round(st.mean(h[i:j+1]))}, lowest score {min(SCO[a][i:j+1])}{' SEVERE' if min(SCO[a][i:j+1])<25 else ''})"); i=j
        i+=1
      lv=len(SI[a][0])-len(SI[a][1]); W(f"- {a}: birth chart level {'High' if lv>1 else 'Medium' if lv==1 else 'Low'} ({len(SI[a][0])} warning signs, {len(SI[a][1])} protections), months scoring under 25: {sum(x<25 for x in SCO[a])}. {'; '.join(w)}")
    ov=[(sum(HIT[a][i]>=80 for a,*_ in AREAS),i) for i in range(MN)]; W('Months with 3 or more areas under pressure: '+', '.join(f"{nm(i)} ({', '.join(a for a,*_ in AREAS if HIT[a][i]>=80)})" for c,i in ov if c>=3))
    # ---- people config for the page ----
    h,mi=map(int,pp['time'].split(':')[:2]); t12=f"{h%12 or 12}:{mi:02d}{'am' if h<12 else 'pm'}"; cm=next(i for i in reversed(range(len(md))) if md[i][0]<=str(td)); ce=md[cm+1][0][:4] if cm+1<len(md) else ''
    CF.append(dict(id=k,name=n,ini=''.join(w[0] for w in pp['full'].split())[:3].upper(),d=nice(pp['date']),t=t12,pl=pp['place'],b=[by,bm-1,bd],st=f'{NK[o.nk]}, part {int(mv/(10/3))%4+1}',ch=f'{CH[md[cm][1]]}, {md[cm][0][:4]} to {ce}'))
    # ---- draft ----
    td_=lambda x:'TODO: '+x; hl=lambda h_:LORD[(o.lag+h_-1)%12]; IN=lambda p:'In '+HN[o.H[p]-1]
    def row(p,role): return [p,role,IN(p),td_(f'one or two sentences on what {p} does here'),td_('two to four words, such as Strong, needs care')]
    DR['YR'][k]=[td_(f'2 to 4 words for {Y0+y}') for y in range(YN)]
    sg=3 if YN<=7 else 6 # quarters, or half-years on long timelines
    DR['STORY'][k]=[[td_(f'title, {nm(q*sg)} to {nm(q*sg+sg-1)}, scores {[round(st.mean(M[i][x] for i in range(q*sg,q*sg+sg))) for x in range(5)]}'),td_('what it feels like, with real dates'),td_('do this'),td_('go easy on')] for q in range(MN//sg)]
    ph=[x for i,x in enumerate(ad) if x[0]<f'{Y0+YN}' and (i+1==len(ad) or ad[i+1][0]>str(td))]
    DR['BIO'][k]=dict(full=pp['full'],born=f"{nice(pp['date'])}, {t12}, {pp['place']}",lead=td_(f'{PER} in one or two short sentences'),big=[['Rising sign',SG[o.lag],td_('How you meet the world: ...')],['Moon sign',SG[o.ms],td_('How you feel: ...')],['Sun sign',SG[o.z['Sun']],td_('What drives you: ...')]],rashi=td_('main chart in two or three sentences'),nav=td_('inner chart in two or three sentences'),
      sens='This inner chart changes if the real birth time was '+word(e2_,l2)+('. The main chart would not.' if min(e1 or 99,l1 or 99)>max(e2_ or 0,l2 or 0) else '.'),
      car=[row(hl(10),'Rules your career'),row(*(('Saturn','Effort and staying power') if hl(10)!='Saturn' else ('Mercury','Skill and speech'))),row(*(('Sun','Authority') if hl(10)!='Sun' else ('Mars','Drive')))],
      wea=[row(hl(2),'Rules savings'),row(*((hl(11),'Rules income and gains') if hl(11)!=hl(2) else ('Venus','Comfort and spending'))),row(*(('Jupiter','Growth and wealth') if 'Jupiter' not in(hl(2),hl(11)) else ('Moon','Flow of cash')))],
      ph=[[('Until '+nice(ph[1][0]) if not i and len(ph)>1 else f"{nice(x[0])} to {nice(ph[i+1][0])}" if i+1<len(ph) else 'From '+nice(x[0])),td_(f'{x[1]} chapter, {x[2]} phase, in plain words'),td_('what it brings')] for i,x in enumerate(ph)],now=td_(f'You are in a chapter ruled by {now[1]}, inside a smaller phase ruled by {now[2]}, which ends on ...'))
    for key,a,tail in(('CAREER','career',dict(fit=[td_('kind of work')]*4,how=td_('how to play it'))),('WEALTH','money',dict(wind=td_('unexpected money, from area 8 and 11'),rem=[td_('simple habit or remedy')]*4))):
      q=SET1[0].index(a); DR[key][k]=dict(sum=td_(f"best windows from: {', '.join(map(nm,TOP[a][0]))}; careful: {', '.join(map(nm,TOP[a][1]))}"),y=[[td_(f'title for {Y0+y}'),td_(f'body, monthly {a} scores {[M[i][q] for i in range(y*12,y*12+12)]}'),td_('best months'),td_('watch')] for y in range(YN)],**tail)
    DR['LIFE'][k]=[['Health',td_('body areas by tradition, careful months, strong months')],['Love and family',td_('gentle months, warm months')],[td_('a theme special to this chart'),td_('text')],['Inner life',td_('Sade Sati or other inner theme')]]
    gl=hl(1); DR['GUIDE'][k]=dict(wear=f"Tradition says to wear {gl}'s stone for the first time on a {dict(Sun='Sunday',Moon='Monday',Mars='Tuesday',Mercury='Wednesday',Jupiter='Thursday',Venus='Friday',Saturn='Saturday')[gl]}.",gem=[[td_('stone, see references/interpretation.md'),'Your main stone',td_('why')],[td_('stone'),'Optional',td_('why')],['Usually avoided',td_('stones'),td_('why')]],man=[[td_('mantra'),td_('for which planet and why, and the weekday')]]*3,act=[td_('dated action')]*6)
    DR['LCH'][k]=[[max(by,int(x[0][:4])),int(md[i+1][0][:4]),CH[x[1]],td_(f'{x[1]} chapter, {x[0]} to {md[i+1][0]}')] for i,x in enumerate(md[:-1]) if md[i+1][0]>pp['date'] and int(x[0][:4])<by+90]
    DR['PAST'][k]=[[PK[i][0]*100+PK[i][1],'Around '+pn(i),td_(f'claim, overall {v} of 100, a {"good" if t else "hard"} stretch: {pa(i)}'),x] for x,(t,(v,i)) in enumerate([(1,u) for u in runs([st.mean(v) for v in PMV],5,0)]+[(0,u) for u in runs([st.mean(v) for v in PMV],5,1)])] if len(PMV)>adult+8 else []
    REM=dict(Sun='Om Suryaya Namah|Sundays',Moon='Om Som Somaya Namah|Mondays',Mars='Om Angarakaya Namah|Tuesdays',Mercury='Om Bum Budhaya Namah|Wednesdays',Jupiter='Om Gurave Namah|Thursdays',Venus='Om Shum Shukraya Namah|Fridays',Saturn='Om Sham Shanicharaya Namah|Saturdays')
    lead=dict(money=hl(2),well=hl(1),love=hl(7),family=hl(4),career=hl(10),calm='Moon',clash='Mars')
    DR['HELP']=[['TODO: icon name','TODO: when','TODO: who to call, checked today for their country']]*5
    DR['RISKS'][k]=dict(sum=td_('the two to four hardest stretches, the most sensitive areas, the safest area'),top=[[td_('dates'),td_('title'),td_('what and why'),td_('one protective step')]]*3,area={a:dict(l=td_('one line'),s=SI[a][0],g=SI[a][1],look=td_('what it can look like, plainly'),h=td_('the point at which to get professional help, and from whom'),p=[td_('practical step')]*4,r=[lead[a],*REM[lead[a]].split('|'),td_('what to do or give')],**({'past':' and '.join([', '.join(PT[a][:2]),PT[a][2]])} if len(PT.get(a,[]))==3 else {})) for a,*_ in AREAS})
  if couple:
    a,b=C['a'],C['m']; swap=ppl[0].get('koota_role',{'she':'bride'}.get(ppl[0].get('pronoun')) if ppl[1].get('pronoun')=='he' else '')=='bride'; K=koota(*((b,a) if swap else (a,b))); tot=sum(x[1] for x in K); beams=[];cl=[]
    for x,y,X,Yy,flip in((a,b,ppl[0]['name'],ppl[1]['name'],0),(b,a,ppl[1]['name'],ppl[0]['name'],1)):
      for p in('Jupiter','Venus','Saturn','Mars'):
        for q in('Moon','Venus','Mercury','Sun'):
          h=(y.z[q]-x.z[p])%12+1; j=h==1; e=h in asp(p)
          if j or e:
            good=p in('Jupiter','Venus'); cl.append(f"{X}'s {p} {'sits with' if j else 'looks at'} {Yy}'s {q} ({'kind' if good else 'heat' if p=='Mars' else 'pressure'})")
            if len([z for z in beams if z[2]==good])<(4 if good else 2) and q in('Moon','Venus','Mercury'): beams.append([q,p,good] if flip else [p,q,good])
    OUT['beams']=beams; W(f"\n## Together\nGuna Milan {tot:g} of 36, counted with {(ppl[1] if swap else ppl[0])['name']} in the groom's place: "+', '.join(f'{x[3]} {x[1]:g}/{x[2]}' for x in K)+'. Published tables differ slightly for Vashya and Gana.')
    mg=lambda c:c.H['Mars'] in(1,2,4,7,8,12); W(f"Mangal (Mars in 1, 2, 4, 7, 8 or 12 from rising): {ppl[0]['name']} {mg(a)}, {ppl[1]['name']} {mg(b)}. Both the same is traditionally balanced.")
    W('Links: '+'; '.join(cl)); 
    for x,y,X,Yy in((b,a,ppl[1]['name'],ppl[0]['name']),(a,b,ppl[0]['name'],ppl[1]['name'])): W(f"{X}'s planets in {Yy}'s areas: "+', '.join(f"{p} in {(x.z[p]-y.lag)%12+1} {HN[(x.z[p]-y.lag)%12]}" for p in SEV+['Rahu','Ketu']))
    A_,B_=MM['a'],MM['m']; W('\n| Month | '+ppl[0]['name']+' | '+ppl[1]['name']+' | joint |\n|---|---|---|---|'); jn=[]
    for i in range(MN): x,y=st.mean(A_[i]),st.mean(B_[i]); jn.append((x+y)/2); W(f'| {nm(i)} | {x:.0f} | {y:.0f} | {(x+y)/2:.0f} |')
    z=sorted(range(MN),key=lambda i:-jn[i]); lo=[i for i in range(MN) if st.mean(A_[i])<42]; lm=[i for i in range(MN) if st.mean(B_[i])<42]
    W(f"\nBest joint: {', '.join(map(nm,z[:max(3,min(6,MN//8))]))}. Lowest joint: {', '.join(map(nm,z[-max(3,min(6,MN//8)):]))}. When {ppl[0]['name']} is low, {ppl[1]['name']} is higher in {sum(st.mean(B_[i])>st.mean(A_[i]) for i in lo)} of {len(lo)} months. The other way round: {sum(st.mean(A_[i])>st.mean(B_[i]) for i in lm)} of {len(lm)}.")
    t=lambda x:'TODO: '+x
    DR['YR']['t']=[t(f'2 to 4 words for {Y0+y} as a couple') for y in range(YN)]
    DR['TOG']=dict(title=t('one sentence on how the two timelines fit, only if the facts show it'),head=t(f'verdict on {tot:g} of 36'),fate=dict(title=t('their story in 3 to 6 words'),text=t('three or four sentences on their shared path'),hold=t('what holds you together, 3 to 6 words'),work=t('what to work on, 3 to 6 words')),match=[[t('title'),t('text from Links'),3]]*6,koota=[[x[0],x[1],x[2],t(f'{x[3]}, one sentence')] for x in K],guna=t('what this score is and is not'),mars=t('Mangal, calmly'),toA=[[t('area'),t(f"what {ppl[1]['name']} changes for {ppl[0]['name']}, written to {ppl[0]['name']} as you")]]*4,toM=[[t('area'),t(f"what {ppl[0]['name']} changes for {ppl[1]['name']}, written to {ppl[1]['name']} as you")]]*4,both=[t('what they create together')]*4,
      key=[[t('dates in words'),t('title'),t('what happens'),t('best move'),'turn',f'first month index 0 to {MN-1}','last month index']]*8,plan=[t('habit')]*6)
  pl={}
  for p in cfg.get('places',[])+[dict(name=p['place'].split(',')[0],lat=p['lat'],lon=p['lon']) for p in ppl]: pl.setdefault(''.join(ch for ch in p['name'].lower() if ch.isalnum()),[p['name'],p['lat'],p['lon']])
  json.dump(dict(cfg=dict(y0=Y0,n=YN,couple=couple,people=CF,places=pl,title=cfg.get('title') or ('Our' if len(ppl)>1 else f"{ppl[0]['name']}'s")+f' sky, {PER}'),data=OUT),open(outd+'/data.json','w'),separators=(',',':'))
  json.dump(DR,open(outd+'/content.draft.json','w'),indent=1,ensure_ascii=False); open(outd+'/facts.md','w').write('\n'.join(FA)); print('wrote',outd,'facts.md, data.json, content.draft.json')
if __name__=='__main__':
  if len(sys.argv)!=3: sys.exit(__doc__)
  main(*sys.argv[1:])
