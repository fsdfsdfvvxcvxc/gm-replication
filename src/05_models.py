"""Pre-specified models. See PRESPEC.md. Every cell reported, nothing dropped."""
import os, numpy as np, pandas as pd, statsmodels.formula.api as smf
import warnings; warnings.filterwarnings("ignore")
from common import WORK, CONTROLS, stars
d = pd.read_parquet(os.path.join(WORK,"analysis.parquet"))
d = d[(d.employed==1) & d.TEAGE.between(18,55)]
d["yr_c"] = d.TUYEAR - 2004
d["clu_cty"] = pd.factorize(d.fips)[0]
d["clu_st"]  = pd.factorize(d.GESTFIPS)[0]

def fit(dat, model, terms, w=None, cl="clu"):
    dat = dat.dropna(subset=["LS"]);  dat = dat[dat.W>0] if w else dat
    m = (smf.wls(f"sleep_h ~ {model}{CONTROLS}", dat, weights=dat.W) if w
         else smf.ols(f"sleep_h ~ {model}{CONTROLS}", dat)).fit(
         cov_type="cluster", cov_kwds={"groups":dat[cl]}, use_t=True)
    return {t:(m.params[t]*60, m.bse[t]*60, m.pvalues[t]) for t in terms}, int(m.nobs)

def show(r, t, lab):
    b,s,p = r[t];  print(f"    {lab:<26} {b:+7.1f} ({s:5.1f}){stars(p)} p={p:.3f}")

# FULLY INTERACTED: the RD slopes must be free to differ across the moderator.
# Constraining them (as a naive interaction does) is NOT a valid RD and gives
# misleading answers. This is the correct specification.
SEA = "summer*LS + summer*dist_mi + summer*dist_x_ls"
WKD = "weekend*LS + weekend*dist_mi + weekend*dist_x_ls"
P = d[d.TUYEAR<=2013]

print("="*78)
print("H1 SEASONAL — is the effect concentrated in summer, as the campaign assumed?")
print("   LS = WINTER effect | summer:LS = summer MINUS winter")
print("   paper window 2004-2013, primary spec (AZ + pre-06 IN dropped)")
print("="*78)
for lab,w in [("unweighted",None),("ATUS-weighted (average calendar day)",1)]:
    r,n = fit(P, SEA, ["LS","summer:LS"], w=w); print(f"  {lab}  (N={n:,})")
    show(r,"LS","winter effect"); show(r,"summer:LS","summer - winter")
print("\n  => the SE on the seasonal difference is 15-18 min against a ~20 min effect.")
print("     The sign even flips with weighting. This test has NO POWER.")
print("     Nobody -- not the paper, not us -- can answer the seasonal question.")

print("\n" + "="*78)
print("H2 TEMPORAL — is the effect stable over time?   [3 clusterings]")
print("="*78)
for cl,nm in [("clu","10-mile bins (paper)"),("clu_cty","county"),("clu_st","state")]:
    r,n = fit(d, "LS + LS:yr_c", ["LS","LS:yr_c"], cl=cl)
    print(f"  cluster: {nm}")
    show(r,"LS","effect in 2004"); show(r,"LS:yr_c","change per year")
print("\n  => robust everywhere. The effect shrinks ~0.7 min/yr and is gone by the 2020s.")

print("\n" + "="*78)
print("H3 MECHANISM — is the effect weekday-only? (rigid morning schedules)")
print("   paper window, fully interacted")
print("="*78)
for lab,w in [("unweighted",None),("ATUS-weighted",1)]:
    r,n = fit(P, WKD, ["LS","weekend:LS"], w=w); print(f"  {lab}  (N={n:,})")
    show(r,"LS","weekday effect"); show(r,"weekend:LS","weekend - weekday")
print("\n  => point estimates lean weekday-only, but p=0.2-0.8. Also underpowered.")

print("\n" + "="*78)
print("BANDWIDTH SWEEP — 250 mi is very wide for a discontinuity design")
print("="*78)
print(f"  {'bw':>5}  {'winter effect':>20}  {'N':>7}")
for bw in [50,75,100,150,200,250,280]:
    s = P[P.dist_mi.abs()<=bw]
    try:
        r,n = fit(s[s.summer==0], "LS", ["LS"])
        b,se,p = r["LS"]
        print(f"  {bw:>5}  {b:+9.1f} ({se:5.1f}){stars(p)}  {n:>7,}")
    except Exception:
        print(f"  {bw:>5}  (failed - too few obs)")
print("\n  => tightening toward a credible local comparison makes the effect BIGGER,")
print("     not smaller. This is a real weakness of the paper, but it does not")
print("     run in the campaign's favour.")
