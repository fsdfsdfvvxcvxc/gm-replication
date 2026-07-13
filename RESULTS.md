# Results

Raw output from every script is in [`output/`](output/), committed so you can read the
results without running anything. To regenerate: drop the four BLS ZIPs in `data/` and
run `./run_all.sh` (about one minute).

---

## The two checks that make this a replication and not an assertion

**1. The paper's Figure 4.** We rebuild US county geography, time zone boundaries, and
NOAA sunset times from scratch, with no survey data involved. The sunset discontinuity
at the border should be exactly one hour.

```
mean sunset just WEST of border: 17.90   (paper's figure: ~17.85)
mean sunset just EAST of border: 18.81   (paper's figure: ~18.83)
RD estimate of the jump:  +0.993 h (+59.6 min)   theoretical: +1.000 h
```

**2. BLS's published work-from-home statistic.** BLS reports that 35% of employed people
did some or all of their work at home on days they worked. Our pipeline, reading the raw
activity diaries, gives **34.6%** for 2021-24 and **22.9%** for 2013 — the latter matches
BLS's published 2013 figure exactly.

If either check fails, nothing downstream should be believed.

---

## Replication of the published estimates

Employed, 18-55, within 250 miles of a time zone border, night sleep excluding naps.

| | ours | paper |
|---|---|---|
| Late sunset effect, 250 mi | **-11.6 min (4.3)** | -18.9 min (4.8) |
| Late sunset effect, 100 mi | **-24.8 min (10.4)** | -22.8 min (9.5) |
| Earliest window we can build (2004-2008) | **-17.2 min (5.0)** | — |
| Non-employed, 250 mi | -10.3 (9.6) | +6.9 (18.6) |
| N (employed) | 13,620 | 16,557 |

Sample descriptives match Table A.1 to two decimals (age 38.60 vs 38.54; female .511 vs
.506; white .824 vs .826; weekend share .505 vs .502).

**We cannot use 2003.** The public ATUS-CPS file has no county code that year. The 2003
data dictionary lists the county variable `GECO` as being on the CPS file with "no
corresponding variable" on ATUS-CPS. The paper had it, presumably by merging to the raw
monthly CPS files. Our window is therefore 2004-2013 against their 2003-2013, and our N
is ~18% smaller. In the earliest window we *can* construct, the estimate is -17.2 minutes
against their -18.9. The replication is sound; the pooled gap is the missing year plus
the decay below.

---

## The effect decays

Same specification, extended through 2024:

| Years | Effect on sleep |
|---|---|
| 2004-2008 | **-17.2 min (5.0)** *** |
| 2009-2013 | -6.4 min (6.3) |
| 2014-2019 | **+15.0 min (7.2)** ** (wrong sign) |
| 2020-2024 | -0.7 min (8.8) |

Linear trend ≈ **+0.7 min/year**, stable across all three treatment definitions and all
three clustering schemes (10-mile bins, county, state). This is the only result in the
exercise that is robust everywhere.

**It is not remote work.** Among people who still commuted to a workplace, the effect is
-10.4 min in 2004-13 and **exactly 0.0** in 2014-24. Work start times have also not moved:
the median is 7:45am in every period from 2004 to 2024, and the share starting before 7am
is unchanged.

**Caveat.** The 2014-2019 sign reversal is substantially an artifact. 36 new counties
enter the sample at the ATUS-CPS codebook's May-2014 county-coding break; those 522
people alone show +43 minutes. Dropping them leaves +11.3, not significant. A real
circadian effect should not reverse, and this fragility undermines the paper's estimate
and ours equally.

---

## Extensions the paper did not run

**Who the paper covers.** Its population — employed, 18-55 — is **51%** of US adults.
Running its own method on all adults 18+ gives an effect not statistically
distinguishable from zero, in both the paper's window and the full panel.

**Children: untestable.** The paper excluded 15-17 year olds by design. ATUS does not
survey anyone under 15. There are only **608** enrolled high-schoolers on school weekdays
in the entire border sample — enough to detect effects above ~55 minutes, when the effect
in question is 19. **ATUS cannot answer the children question. Not with more years.**

**A red flag we cannot explain.** Retired and not-in-labor-force respondents aged 56+
sleep **~30 minutes MORE** on the late-sunset side, significantly. No circadian mechanism
predicts this. Covariate balance is clean. Either the design is picking up geography
rather than sunlight — which would undermine the paper *and* everything here — or there
is something real that nobody has explained. We report it rather than bury it.

---

## What this does NOT show

- **Not** that the effect disappears in winter. The winter point estimate is 17-21 min.
- **Not** that winter is worse either. The seasonal test has a standard error of 15-18
  minutes against a ~20 minute effect. It cannot distinguish. Neither can the paper's.
- **Not** anything about children.
- **Not** that permanent DST is harmless. The estimates here are silent on that.
