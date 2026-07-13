"""Shared config + helpers. Imported by every other script.

Locates the ATUS files wherever they are (raw .dat, or still zipped, and
regardless of any "__1_" suffix your browser added).
"""
import glob, os, zipfile, sys
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
WORK = os.path.join(ROOT, "work")
OUT  = os.path.join(ROOT, "output")
for p in (WORK, OUT):
    os.makedirs(p, exist_ok=True)


def atus(kind):
    """kind in {act, resp, rost, cps}. Returns path to the .dat, unzipping if needed."""
    hits = glob.glob(os.path.join(WORK, f"atus{kind}*.dat"))
    if hits:
        return hits[0]
    for z in glob.glob(os.path.join(DATA, f"atus{kind}*.zip")):
        with zipfile.ZipFile(z) as zf:
            for n in zf.namelist():
                if n.endswith(".dat"):
                    zf.extract(n, WORK)
        hits = glob.glob(os.path.join(WORK, f"atus{kind}*.dat"))
        if hits:
            return hits[0]
    sys.exit(
        f"\nERROR: could not find the ATUS '{kind}' file.\n"
        f"Put the four ATUS 2003-2024 multi-year ZIPs in:  {DATA}\n"
        f"Download them from https://www.bls.gov/tus/data/datafiles-0324.htm\n"
        f"  ATUS-CPS  ->  atuscps-0324.zip   (county of residence -- essential)\n"
        f"  Respondent->  atusresp-0324.zip\n"
        f"  Activity  ->  atusact-0324.zip\n"
        f"  Roster    ->  atusrost-0324.zip\n")


# ---------------------------------------------------------------- model spec
# The paper's equation (1). Defined ONCE so every script uses the same controls.
CONTROLS = (
    " + dist_mi + dist_x_ls"                      # RD: running var + slope change
    " + C(TEAGE) + female + white + black"        # demographics
    " + hs + somecol + college + married + native + C(immyr) + nkids"
    " + C(cell) + lat + large_cty"                # geography: 9 cells, latitude, big county
    " + C(TUYEAR) + C(TUMONTH) + holiday + weekend"   # interview characteristics
)

def stars(p):
    return "***" if p < .01 else "** " if p < .05 else "*  " if p < .1 else "   "


def rd(dat, treat="LS", extra="", dep="sleep_h", weights=None,
       cluster="clu", scale=60):
    """Fit the RD. Returns (coef, se, p, n) with coef/se in MINUTES by default."""
    import statsmodels.formula.api as smf
    dat = dat.dropna(subset=[dep, treat]).copy()
    if weights:
        dat = dat[dat[weights] > 0]
    if len(dat) < 200:
        return (np.nan, np.nan, np.nan, len(dat))
    f = f"{dep} ~ {treat}{extra}{CONTROLS}"
    m = (smf.wls(f, dat, weights=dat[weights]) if weights else smf.ols(f, dat)).fit(
        cov_type="cluster", cov_kwds={"groups": dat[cluster]}, use_t=True)
    return (m.params[treat]*scale, m.bse[treat]*scale, m.pvalues[treat], int(m.nobs))


def line(label, r, target="", width=42):
    b, s, p, n = r
    if np.isnan(b):
        print(f"  {label:<{width}} (N={n} — too small to estimate)")
        return
    print(f"  {label:<{width}} {b:+7.1f} ({s:5.1f}){stars(p)} N={n:>6,}  {target}")


def add_controls(d):
    """Attach every control variable the spec needs. Idempotent."""
    d = d.copy()
    d["female"]  = (d.TESEX == 2).astype(int)
    d["white"]   = (d.PTDTRACE == 1).astype(int)
    d["black"]   = (d.PTDTRACE == 2).astype(int)
    d["hs"]      = (d.PEEDUCA == 39).astype(int)
    d["somecol"] = d.PEEDUCA.between(40, 42).astype(int)
    d["college"] = (d.PEEDUCA >= 43).astype(int)
    d["married"] = d.PEMARITL.isin([1, 2]).astype(int)
    d["native"]  = (d.PENATVTY == 57).astype(int)
    d["immyr"]   = d.PRINUYER.fillna(-1).astype(int)
    d["nkids"]   = d.TRCHILDNUM.fillna(0)
    d["weekend"] = d.TUDIARYDAY.isin([1, 7]).astype(int)
    d["holiday"] = d.TRHOLIDAY.fillna(0).astype(int)
    d["band"]    = np.where(d.lat < 34, "S", np.where(d.lat < 40, "C", "N"))
    d["cell"]    = d.border + "_" + d.band
    d["large_cty"] = (d.county_area > 5000).astype(int)
    d["dist_x_ls"] = d.dist_mi * d.late_sunset
    d["clu"]     = pd.factorize((d.dist_mi / 10).round())[0]
    d["employed"] = d.TELFS.isin([1, 2]).astype(int)
    d["summer"]  = d.dst_cal
    d["W"]       = d.TUFNWGTP.clip(lower=0)
    # SPEC B (primary): Arizona never observes DST; Indiana didn't until 2006.
    # In summer those counties have NO clock gap with their neighbours, so the
    # paper's geographic treatment codes them as treated when they are not.
    az_in = (d.GESTFIPS == 4) | ((d.GESTFIPS == 18) & (d.TUYEAR <= 2005))
    d["az_in"] = az_in.astype(int)
    d["LS"]    = np.where(az_in, np.nan, d.late_sunset)   # primary treatment
    d["LS_paper"] = d.late_sunset                          # the paper's treatment
    return d
