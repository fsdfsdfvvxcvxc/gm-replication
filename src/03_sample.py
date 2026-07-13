"""Merge ATUS person files + geography -> the analysis sample."""
import os, numpy as np, pandas as pd
from datetime import datetime
from zoneinfo import ZoneInfo
from common import atus, WORK, add_controls

cps = pd.read_csv(atus("cps"), dtype={"TUCASEID":"int64"},
        usecols=["TUCASEID","TRATUSR","GESTFIPS","GTCO","PEEDUCA","PEMARITL",
                 "PENATVTY","PRINUYER","PTDTRACE"])
cps = cps[cps.TRATUSR == 1].drop(columns="TRATUSR")      # the ATUS respondent's row
resp = pd.read_csv(atus("resp"), dtype={"TUCASEID":"int64"},
        usecols=["TUCASEID","TUDIARYDATE","TUDIARYDAY","TUYEAR","TUMONTH","TELFS",
                 "TRHOLIDAY","TUFNWGTP","TRCHILDNUM","TRYHHCHILD","TESCHENR","TESCHLVL"])
rost = pd.read_csv(atus("rost"), dtype={"TUCASEID":"int64"},
        usecols=["TUCASEID","TULINENO","TEAGE","TESEX"])
rost = rost[rost.TULINENO == 1][["TUCASEID","TEAGE","TESEX"]]
diary = pd.read_parquet(os.path.join(WORK,"diary.parquet")).reset_index()

d = (resp.merge(cps, on="TUCASEID", how="left", validate="1:1")
         .merge(rost, on="TUCASEID", how="left", validate="1:1")
         .merge(diary, on="TUCASEID", how="left", validate="1:1"))
d["fips"] = np.where(d.GTCO.fillna(0) > 0,
                     d.GESTFIPS*1000 + d.GTCO.fillna(0), 0).astype(int)

print("county identified (GTCO>0) by year — note 2003 and early 2004 are ZERO:")
cov = d.groupby("TUYEAR").agg(n=("TUCASEID","size"),
                              matched=("fips", lambda s:(s>0).sum()))
cov["pct"] = (100*cov.matched/cov.n).round(1)
print(cov.to_string())
print("\n  ATUS-CPS gained the county code (GTCO) only in May 2004.")
print("  The paper used 2003-2013 and reports a 44% match rate; we get "
      f"{100*cov.matched.sum()/cov.n.sum():.1f}% over 2003-2024 because 2003 is lost.")
print("  Verified in the 2003 ATUS-CPS data dictionary: the county variable GECO")
print("  is on the CPS file but has 'no corresponding variable' on ATUS-CPS.\n")

geo = pd.read_csv(os.path.join(WORK,"county_geo.csv"), dtype={"fips":str})
geo["fips"] = geo.fips.astype(int)
d = d.merge(geo, on="fips", how="inner")

# DST in force on the diary date (calendar rule)
dt = pd.to_datetime(d.TUDIARYDATE, format="%Y%m%d").dt.date
dstmap = {x: int(datetime(x.year,x.month,x.day,12,
          tzinfo=ZoneInfo("America/Chicago")).dst().total_seconds() > 0)
          for x in dt.unique()}
d["dst_cal"] = dt.map(dstmap)

# TREATMENT, corrected: did a >=1h clock gap ACTUALLY exist on this date?
WEST = {"MP":"America/Los_Angeles","CM":"America/Denver","CE":"America/Chicago"}
off = lambda tz,x: datetime(x.year,x.month,x.day,12,
        tzinfo=ZoneInfo(tz)).utcoffset().total_seconds()/3600
pairs = {(t,b,x): off(t,x)-off(WEST[b],x)
         for t,b,x in set(zip(d.iana_tz, d.border, dt))}
d["real_gap"] = [pairs[(t,b,x)] for t,b,x in zip(d.iana_tz, d.border, dt)]
d["LS_real"]  = ((d.late_sunset==1) & (d.real_gap >= 1)).astype(int)

d = d[d.sleep_h.between(2,16) & (d.dist_mi.abs() <= 250)]
d = add_controls(d)
d.to_parquet(os.path.join(WORK,"analysis.parquet"))
print(f"analysis sample (all ages, within 250 mi, sleep 2-16h): {len(d):,}")
e = d[(d.employed==1) & d.TEAGE.between(18,55) & (d.TUYEAR<=2013)]
print(f"  paper-comparable (employed 18-55, 2004-2013):        {len(e):,}"
      f"   [paper: 16,557, incl. 2003]")
