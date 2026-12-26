#!/usr/bin/env python3
"""Regression checks with made-up people. Run from anywhere: python3 evals/regress.py [--no-browser]"""
import sys, os, json, subprocess, tempfile, types
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/scripts'); import engine as E
fails=0
def ok(c,m):
  global fails
  print('ok  ' if c else 'FAIL',m); fails+=not c
nina=dict(name='Nina',full='Nina Example',pronoun='she',date='1992-03-03',time='21:15',place='Leeds, UK',lat=53.80,lon=-1.55,tz='Europe/London')
marco=dict(name='Marco',full='Marco Example',pronoun='he',date='1990-07-19',time='03:40',place='New York, USA',lat=40.71,lon=-74.01,tz='America/New_York')
rosa=dict(name='Rosa',full='Rosa Example',pronoun='she',date='1958-11-02',time='12:05',place='Sydney, Australia',lat=-33.87,lon=151.21,tz='Australia/Sydney')
li=dict(name='Li',full='Li Example',pronoun='they',date='2001-12-25',time='00:10',place='Singapore',lat=1.35,lon=103.82,tz='Asia/Singapore')
def run(n,ppl,couple=False):
  d=tempfile.mkdtemp(); json.dump(dict(people=ppl,couple=couple,today='2026-12-26',places=[dict(name='London',lat=51.5074,lon=-.1278)]),open(d+'/p.json','w'))
  r=subprocess.run([sys.executable,R+'/scripts/engine.py',d+'/p.json',d+'/out'],capture_output=True,text=True); return d,r
# charts and time zones
jd,_=E.birth(marco); c=E.Chart(jd,40.71,-74.01); ok(abs((jd-.5)%1*24-7.6667)<.01,'New York summer time: 3:40am is 07:40 UTC'); ok((E.SG[c.lag],E.SG[c.ms])==('Gemini','Taurus'),'Marco: Gemini rising, Taurus Moon')
jd,_=E.birth(nina); c=E.Chart(jd,53.8,-1.55); ok((E.SG[c.lag],E.SG[c.ms],E.SG[c.z['Sun']])==('Virgo','Aquarius','Aquarius'),'Nina: Virgo rising, Aquarius Moon and Sun'); ok(sum(c.sav)==337,'Ashtakavarga totals 337')
ok(abs(E.s.get_ayanamsa_ut(2451545.0)-23.857)<.01,'Lahiri ayanamsa at J2000')
# marriage score, Rohini in Taurus with Shatabhisha in Aquarius
m=lambda z,lon,nk:types.SimpleNamespace(z={'Moon':z},c={'Moon':(lon,)},nk=nk); K=E.koota(m(1,50.8,3),m(10,317.8,23)); ok(sum(x[1] for x in K)==26.5 and sum(x[2] for x in K)==36,'Guna Milan: Rohini with Shatabhisha is 26.5 of 36')
# no guessing
d,r=run('t',[dict(nina,time=None)]); ok(r.returncode!=0 and 'no birth time' in r.stderr,'refuses a missing birth time')
d,r=run('t',[nina,marco,rosa],True); ok(r.returncode!=0,'refuses a couple of three')
for n,ppl,cp,tabs in(('one person',[nina],False,1),('couple',[nina,marco],True,3),('mother and daughter, not a couple',[rosa,nina],False,2),('family of four',[rosa,nina,marco,li],False,4)):
  d,r=run(n,ppl,cp); ok(r.returncode==0,f'{n}: engine runs'); 
  if r.returncode: print(r.stderr[-600:]); continue
  f=open(d+'/out/facts.md').read(); ok(('## Together' in f)==cp,f"{n}: {'has' if cp else 'has no'} joint section")
  if n=='one person': ok('enters Aries' in f and '2027-06-0' in f and '2028-02-23 Saturn' in f,'Saturn enters Aries in early June 2027 and on 23 February 2028')
  b=[sys.executable,R+'/scripts/build.py',d+'/out/data.json',d+'/out/content.draft.json',d+'/out/index.html']
  ok(subprocess.run(b,capture_output=True).returncode!=0,f'{n}: refuses unfinished text'); ok(subprocess.run(b+['--draft'],capture_output=True).returncode==0,f'{n}: draft page builds')
  if '--no-browser' not in sys.argv:
    t=subprocess.run([sys.executable,R+'/scripts/check.py',d+'/out/index.html','--draft'],capture_output=True,text=True); ok(t.returncode==0,f'{n}: pages open at four sizes'); ok(t.stdout.count("'",0,t.stdout.find(']'))//2==tabs,f'{n}: {tabs} tab(s)')
    if t.returncode: print(t.stdout[-800:],t.stderr[-400:])
sys.exit(bool(fails))
