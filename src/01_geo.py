"""County/timezone/sunset backbone. Validates against the paper's Figure 4."""
import json, os, urllib.request
import numpy as np, pandas as pd
from shapely.geometry import shape
from shapely.ops import unary_union, transform
from timezonefinder import TimezoneFinder
from pyproj import Transformer
from common import WORK

GEOJSON = os.path.join(WORK, "counties.geojson")
if not os.path.exists(GEOJSON):
    print("downloading US county polygons...")
    urllib.request.urlretrieve(
        "https://raw.githubusercontent.com/plotly/datasets/master/"
        "geojson-counties-fips.json", GEOJSON)

DROP = {"02","15","60","66","69","72","78"}          # AK, HI, territories
ZONE_OF = {
 "America/New_York":"E","America/Detroit":"E","America/Kentucky/Louisville":"E",
 "America/Kentucky/Monticello":"E","America/Indiana/Indianapolis":"E",
 "America/Indiana/Marengo":"E","America/Indiana/Vincennes":"E",
 "America/Indiana/Winamac":"E","America/Indiana/Vevay":"E",
 "America/Chicago":"C","America/Indiana/Knox":"C","America/Indiana/Tell_City":"C",
 "America/Menominee":"C","America/North_Dakota/Center":"C",
 "America/North_Dakota/New_Salem":"C","America/North_Dakota/Beulah":"C",
 "America/Denver":"M","America/Boise":"M","America/Phoenix":"M",
 "America/Los_Angeles":"P"}
ORDER = {"P":0,"M":1,"C":2,"E":3}
BORDERS = {"MP":("P","M"), "CM":("M","C"), "CE":("C","E")}   # (west zone, east zone)

tf = TimezoneFinder()
to_albers = Transformer.from_crs("EPSG:4326","EPSG:5070",always_xy=True).transform
rows, polys = [], {}
for f in json.load(open(GEOJSON))["features"]:
    p = f["properties"]
    if p["STATE"] in DROP: continue
    g = shape(f["geometry"]); c = g.centroid
    iana = tf.timezone_at(lat=c.y, lng=c.x)
    if iana not in ZONE_OF: continue
    fips = p["STATE"] + p["COUNTY"]
    rows.append(dict(fips=fips, state=p["STATE"], name=p["NAME"], lat=c.y, lon=c.x,
                     iana_tz=iana, zone=ZONE_OF[iana], county_area=p["CENSUSAREA"]))
    polys[fips] = g
cty = pd.DataFrame(rows)
print(f"counties (contiguous US): {len(cty)}")

# time zone borders = shared boundary between dissolved zone regions
region = {z: unary_union([polys[f] for f in cty.loc[cty.zone==z,"fips"]])
          for z in "PMCE"}
bline = {}
for b,(w,e) in BORDERS.items():
    sh = region[w].buffer(1e-7).intersection(region[e].buffer(1e-7))
    bline[b] = transform(to_albers, sh.boundary if not sh.is_empty else sh)

MI = 1609.344
pts = {f: transform(to_albers, polys[f].centroid) for f in cty.fips}
rec = []
for r in cty.itertuples():
    pt = pts[r.fips]
    b = min(BORDERS, key=lambda k: pt.distance(bline[k]))
    d = pt.distance(bline[b]) / MI
    w,e = BORDERS[b]
    side = np.sign(ORDER[r.zone] - (ORDER[w]+ORDER[e])/2.0)   # +1 = east = LATE SUNSET
    rec.append((r.fips, b, side*d))
cty = cty.merge(pd.DataFrame(rec, columns=["fips","border","dist_mi"]), on="fips")
cty["late_sunset"] = (cty.dist_mi > 0).astype(int)

# ---- NOAA sunset, annual mean, local STANDARD time
def sunset_utc_h(lat, lon, doy):
    g = 2*np.pi/365.0*(doy-1+0.5)
    eq = 229.18*(0.000075 + 0.001868*np.cos(g) - 0.032077*np.sin(g)
                 - 0.014615*np.cos(2*g) - 0.040849*np.sin(2*g))
    dec = (0.006918 - 0.399912*np.cos(g) + 0.070257*np.sin(g)
           - 0.006758*np.cos(2*g) + 0.000907*np.sin(2*g)
           - 0.002697*np.cos(3*g) + 0.00148*np.sin(3*g))
    la = np.radians(lat)
    cha = np.clip(np.cos(np.radians(90.833))/(np.cos(la)*np.cos(dec))
                  - np.tan(la)*np.tan(dec), -1, 1)
    ha = np.degrees(np.arccos(cha))
    return (720 + 4*(-lon + ha) - eq)/60.0
STD = {"E":-5,"C":-6,"M":-7,"P":-8}
DOY = np.arange(1,366)
cty["sunset_std"] = [sunset_utc_h(r.lat, r.lon, DOY).mean() + STD[r.zone]
                     for r in cty.itertuples()]
cty.to_csv(os.path.join(WORK,"county_geo.csv"), index=False)

# ---- VALIDATION vs paper Figure 4
import statsmodels.api as sm
b = cty[cty.dist_mi.abs() <= 250]
X = sm.add_constant(pd.DataFrame({"late_sunset":b.late_sunset,"dist":b.dist_mi,
        "dx":b.dist_mi*b.late_sunset,"lat":b.lat}))
jump = sm.OLS(b.sunset_std, X).fit().params["late_sunset"]
print("\n=== VALIDATION: paper Figure 4 (sunset discontinuity) ===")
w = b[b.dist_mi.between(-50,0)].sunset_std.mean()
e = b[b.dist_mi.between(0,50)].sunset_std.mean()
print(f"  mean sunset just WEST of border: {w:.2f}   paper's figure: ~17.85")
print(f"  mean sunset just EAST of border: {e:.2f}   paper's figure: ~18.83")
print(f"  RD estimate of the jump:  {jump:+.3f} h ({jump*60:+.1f} min)")
print(f"  theoretical value:        +1.000 h (+60.0 min)")
print(f"  => backbone reproduces the paper's first stage." if abs(jump-1)<.05
      else "  => WARNING: jump is off, check the backbone")
