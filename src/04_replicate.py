"""Replicate the paper: descriptives (A.1), Tables 1 & 2, seasonal split (A.11)."""
import os, numpy as np, pandas as pd
from common import WORK, rd, line
d = pd.read_parquet(os.path.join(WORK,"analysis.parquet"))
P = d[(d.employed==1) & d.TEAGE.between(18,55) & (d.TUYEAR<=2013)]   # paper window

print("="*78)
print("DESCRIPTIVES vs paper Table A.1 (employed, 18-55, border sample)")
print("="*78)
print(f"  {'variable':<14}{'ours':>9}{'paper':>9}")
for v,t in [("sleep_h",8.284),("TEAGE",38.543),("female",.506),("white",.826),
            ("black",.104),("married",.559),("weekend",.502),("nkids",1.114)]:
    print(f"  {v:<14}{P[v].mean():>9.3f}{t:>9.3f}")
print(f"  {'sleep sd':<14}{P.sleep_h.std():>9.3f}{1.965:>9.3f}")
print(f"  {'N':<14}{len(P):>9,}{16557:>9,}   <- paper includes 2003; public file cannot")

print("\n" + "="*78)
print("TABLES 1 & 2 — effect of late sunset on sleep [MINUTES]")
print("  treatment = LS_paper (geographic), as the paper defines it")
print("="*78)
line("employed, 250 mi", rd(P, "LS_paper"),                       "paper: -18.9 (4.8)")
line("employed, 100 mi", rd(P[P.dist_mi.abs()<=100], "LS_paper"), "paper: -22.8 (9.5)")
N = d[(d.employed==0) & d.TEAGE.between(18,55) & (d.TUYEAR<=2013)]
line("NON-employed, 250 mi", rd(N, "LS_paper"),                   "paper:  +6.9 (18.6)")

print("\n" + "="*78)
print("TABLE A.11 — the seasonal split (SAMPLE SPLITS, as the paper does it)")
print("="*78)
line("winter (standard time)", rd(P[P.summer==0], "LS_paper"),    "paper: -18.7")
line("summer (DST)",           rd(P[P.summer==1], "LS_paper"),    "paper: -15.3")
print("\n  Same, with treatment CORRECTED for Arizona / pre-2006 Indiana")
print("  (those counties have NO clock gap in summer -- see 03_sample.py):")
line("winter, corrected", rd(P[P.summer==0], "LS_real"))
line("summer, corrected", rd(P[P.summer==1], "LS_real"))
mis = P[(P.late_sunset==1) & (P.LS_real==0)]
print(f"\n  late-sunset diaries with NO real clock gap: {len(mis):,} of "
      f"{int(P.late_sunset.sum()):,} ({100*len(mis)/P.late_sunset.sum():.1f}%) "
      f"-- all AZ + pre-06 IN, all summer")

print("\n" + "="*78)
print("PERIOD SPLIT — is the effect stable? (employed 18-55, 250 mi)")
print("="*78)
E = d[(d.employed==1) & d.TEAGE.between(18,55)]
for lo,hi in [(2004,2008),(2009,2013),(2014,2019),(2020,2024)]:
    line(f"{lo}-{hi}", rd(E[E.TUYEAR.between(lo,hi)], "LS_paper"))
