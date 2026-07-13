"""Sleep + work measures from the ATUS activity diaries."""
import os, numpy as np, pandas as pd
from common import atus, WORK

ACT = atus("act")
print(f"reading {os.path.basename(ACT)} ...")
use = ["TUCASEID","TRCODEP","TUSTARTTIM","TUSTOPTIME","TUACTDUR24","TEWHERE"]
keep = []
for ch in pd.read_csv(ACT, usecols=use, chunksize=1_000_000,
        dtype={"TUCASEID":"int64","TRCODEP":"int32","TUACTDUR24":"int32",
               "TEWHERE":"int32"}):
    keep.append(ch[ch.TRCODEP.isin([10101, 10102, 50101, 50102])])
a = pd.concat(keep, ignore_index=True)
cm = lambda s: s.str[:2].astype(int)*60 + s.str[3:5].astype(int)
a["start"], a["stop"] = cm(a.TUSTARTTIM), cm(a.TUSTOPTIME)
a["t0"] = (a.start - 240) % 1440          # minutes from 4am diary origin
a["dur"] = a.TUACTDUR24

# ---------- SLEEP.  Paper: night sleep = all sleeping MINUS naps.
# A nap starts AND finishes between 7am and 7pm (paper, Section 3.1).
sl = a[a.TRCODEP == 10101].copy()
sl["nap"] = ((sl.start >= 420) & (sl.stop <= 1140) & (sl.start <= sl.stop)).astype(int)

def asleep_at(hm):
    t = (hm - 240) % 1440
    return ((sl.t0 <= t) & (t < sl.t0 + sl.dur)).groupby(sl.TUCASEID).any()

g = pd.DataFrame({
    "sleep_all_min": sl.groupby("TUCASEID").dur.sum(),
    "nap_min":       sl[sl.nap==1].groupby("TUCASEID").dur.sum(),
    "n_sleep_ep":    sl.groupby("TUCASEID").size(),
    "asleep_07":     asleep_at(7*60),
    "asleep_2330":   asleep_at(23*60),
}).fillna({"nap_min": 0})
g["sleep_h"]  = (g.sleep_all_min - g.nap_min) / 60      # PAPER'S MAIN MEASURE
g["sleep_incl_naps_h"] = g.sleep_all_min / 60
g["awake_07"] = (~g.asleep_07.astype(bool)).astype(int)
g["awake_2330"] = (~g.asleep_2330.astype(bool)).astype(int)

# ---------- WORK.  Location + start time. TEWHERE==1 is respondent's home.
w = a[a.TRCODEP.isin([50101, 50102])].copy()
w["home"] = (w.TEWHERE == 1).astype(int)
wk = pd.DataFrame({
    "work_min":  w.groupby("TUCASEID").dur.sum(),
    "home_min":  w[w.home==1].groupby("TUCASEID").dur.sum(),
    "work_start": w.groupby("TUCASEID").start.min(),
}).fillna({"home_min": 0})
wk["any_home"] = (wk.home_min > 0).astype(int)       # BLS's published measure
wk["all_home"] = (wk.home_min >= wk.work_min).astype(int)   # strictest measure

out = g.join(wk, how="outer")
out.to_parquet(os.path.join(WORK, "diary.parquet"))
print(f"  sleep records: {len(g):,}   |  work records: {len(wk):,}")
print(f"  mean night sleep (naps excluded), 2-16h: "
      f"{out.sleep_h[out.sleep_h.between(2,16)].mean():.3f} h")
