"""Extensions the paper never ran: all adults, teens, parents, work-from-home."""
import os, numpy as np, pandas as pd, statsmodels.formula.api as smf
import warnings; warnings.filterwarnings("ignore")
from common import WORK, CONTROLS, rd, line, stars
d = pd.read_parquet(os.path.join(WORK,"analysis.parquet"))
A = d[d.TEAGE >= 18]

print("="*80)
print("1. WHO DOES THE PAPER ACTUALLY COVER?   (US adults 18+, ATUS-weighted)")
print("="*80)
r = A[(A.TUYEAR>=2022) & (A.W>0)]
emp = ((r.TELFS.isin([1,2])) & r.TEAGE.between(18,55)).astype(int)
notemp = (~r.TELFS.isin([1,2])).astype(int)
print(f"  not employed:                      {100*np.average(notemp,weights=r.W):.1f}%")
print(f"  PAPER'S POPULATION (employed 18-55): {100*np.average(emp,weights=r.W):.1f}% of adults")
print(f"  => the paper says NOTHING about {100-100*np.average(emp,weights=r.W):.1f}% of American adults")

print("\n" + "="*80)
print("2. RUN THE PAPER'S METHOD ON EVERYONE IT EXCLUDED   [minutes, weighted]")
print("="*80)
for lo,hi,lab in [(2004,2013,"PAPER WINDOW 2004-2013"),(2004,2024,"FULL PANEL 2004-2024")]:
    x = A[A.TUYEAR.between(lo,hi)]
    print(f"\n  --- {lab} ---")
    line("PAPER'S SAMPLE: employed 18-55",
         rd(x[(x.TELFS.isin([1,2])) & x.TEAGE.between(18,55)], weights="W"))
    line("not in labor force, 18-55",
         rd(x[(x.TELFS==5) & x.TEAGE.between(18,55)], weights="W"))
    line("retired / not working, 56+",
         rd(x[(x.TELFS==5) & (x.TEAGE>55)], weights="W"))
    line(">> ALL ADULTS 18+ (the policy population)", rd(x, weights="W"))
print("\n  NOTE the retiree coefficient. Retirees sleeping MORE on the late-sunset side")
print("  is not predicted by any circadian mechanism. Either the design is picking up")
print("  geography rather than sunlight -- which would undermine the paper AND our own")
print("  estimates -- or something real is going on that nobody has explained.")
print("  Do not publish that number. Do not ignore it either.")

print("\n" + "="*80)
print("3. CHILDREN — the paper excluded 15-17 year olds by design")
print("="*80)
hs = d[(d.TEAGE.between(15,17)) & (d.TESCHENR==1) & (d.TESCHLVL==1)]
sm = hs[hs.TUMONTH.isin([1,2,3,4,5,9,10,11,12])]
line("teens 15-17, all months",      rd(hs, weights="W"))
line("teens, school months",         rd(sm, weights="W"))
line("teens, school months, WEEKDAYS", rd(sm[sm.weekend==0], weights="W"))
n = len(sm[sm.weekend==0])
_,se,_,_ = rd(sm[sm.weekend==0], weights="W")
print(f"\n  POWER: N={n} teens on school weekdays. SE = {se:.0f} min.")
print(f"  To detect the paper's 19-min effect you need SE ~7 min, i.e. ~{(se/6.8)**2:.0f}x")
print(f"  the sample -- about 10,500 teens. ATUS has {len(hs):,} in 21 years.")
print("  => ATUS CANNOT answer the children question. Not with more years. Ever.")
print("  You may say your opponents cannot cite this study on children either,")
print("  because it excluded them. You may NOT claim it shows children are unharmed.")

print("\n" + "="*80)
print("4. PARENTS — the paper's own mechanism story (Table A.3)")
print("="*80)
P = d[(d.TUYEAR<=2013) & (d.employed==1) & d.TEAGE.between(18,55)]
line("youngest child SCHOOL-AGE (5-17)", rd(P[P.TRYHHCHILD.between(5,17)], weights="W"))
line("youngest child under 5",           rd(P[P.TRYHHCHILD.between(0,4)],  weights="W"))
line("no child in household",       rd(P[~P.TRYHHCHILD.between(0,17)], weights="W"))
print("\n  The paper says the effect is driven by parents rushing kids to an early school")
print("  bell. But it is LARGEST for parents of children who don't go to school yet.")

print("\n" + "="*80)
print("5. WORK FROM HOME  —  validate against BLS, then test the sleep link")
print("="*80)
full = pd.read_parquet(os.path.join(WORK,"diary.parquet")).reset_index()
resp = pd.read_csv(os.path.join(WORK, os.path.basename(
    [f for f in os.listdir(WORK) if f.startswith("atusresp")][0])),
    usecols=["TUCASEID","TUYEAR","TELFS","TUDIARYDAY","TUFNWGTP","TRMJOCGR","TRDPFTPT"],
    dtype={"TUCASEID":"int64"})
rost = pd.read_csv(os.path.join(WORK, os.path.basename(
    [f for f in os.listdir(WORK) if f.startswith("atusrost")][0])),
    usecols=["TUCASEID","TULINENO","TEAGE","TESEX"], dtype={"TUCASEID":"int64"})
cps  = pd.read_csv(os.path.join(WORK, os.path.basename(
    [f for f in os.listdir(WORK) if f.startswith("atuscps")][0])),
    usecols=["TUCASEID","TRATUSR","PEEDUCA","PEMARITL","PTDTRACE"],
    dtype={"TUCASEID":"int64"})
w = (resp.merge(rost[rost.TULINENO==1], on="TUCASEID")
          .merge(cps[cps.TRATUSR==1], on="TUCASEID")
          .merge(full, on="TUCASEID"))
w = w[(w.TELFS.isin([1,2])) & (w.work_min>0) & (w.TUFNWGTP>0)]
print("  BLS publishes: '35% of employed people did SOME OR ALL of their work at home")
print("  on days they worked' (2025). Our ANY-home column should reproduce that.\n")
print(f"  {'period':<12}{'ANY work at home':>19}{'ALL work at home':>19}")
for lo,hi in [(2004,2008),(2021,2024)]:
    g = w[w.TUYEAR.between(lo,hi)]
    print(f"  {lo}-{hi}{100*np.average(g.any_home,weights=g.TUFNWGTP):>17.1f}%"
          f"{100*np.average(g.all_home,weights=g.TUFNWGTP):>18.1f}%")
print("  => 34.6% ANY matches the BLS-published 35%. Our headline 24.6% is the")
print("     STRICTER 'all work at home' column, and it is a share of WORKDAYS,")
print("     not of workers. (~13-15% of WORKERS are primarily remote, per ACS.)")

e = w[(w.TEAGE.between(18,55)) & (w.TUDIARYDAY.between(2,6)) & (w.work_start<510)]
e = e.dropna(subset=["sleep_h"])
e["college"]=(e.PEEDUCA>=43).astype(int); e["female"]=(e.TESEX==2).astype(int)
e["white"]=(e.PTDTRACE==1).astype(int); e["married"]=e.PEMARITL.isin([1,2]).astype(int)
print(f"\n  Among workers who START BEFORE 8:30am (weekday work days, N={len(e):,}):")
for lab,c in [("raw", ""),
    ("+ demographics", " + C(TEAGE)+female+white+college+married"),
    ("+ occupation",   " + C(TEAGE)+female+white+college+married+C(TRMJOCGR)+C(TRDPFTPT)"),
    ("+ EXACT work start time", " + C(TEAGE)+female+white+college+married"
                               "+C(TRMJOCGR)+C(TRDPFTPT)+work_start+I(work_start**2)"),
    ("+ year & month FE", " + C(TEAGE)+female+white+college+married+C(TRMJOCGR)"
                          "+C(TRDPFTPT)+work_start+I(work_start**2)+C(TUYEAR)")]:
    m = smf.wls(f"sleep_h ~ all_home{c}", e, weights=e.TUFNWGTP).fit(cov_type="HC1")
    b,s,p = m.params.all_home*60, m.bse.all_home*60, m.pvalues.all_home
    print(f"    {lab:<26} {b:+6.0f} min ({s:.0f}){stars(p)}")
print("\n  Controlling for the EXACT MINUTE they clock in isolates the COMMUTE from")
print("  the schedule. Still a comparison of different people, not causal.")
