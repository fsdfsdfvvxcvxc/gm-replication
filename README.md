# Replicating Giuntella & Mazzonna — "Sunset Time and the Economic Effects of Social Jetlag"

Rebuilds the paper's sleep results from raw government data, then extends them to
populations and years the paper never covered.

**Anyone can run this in about 15 minutes.** That is the point. Every number on
savesunshine.org that comes from this analysis should link here, so that a hostile
reader can check it instead of taking your word for it.


---

## Just want to look at the data?

**[`atus_border_sample.csv`](atus_border_sample.csv)** — 48,703 rows, one per respondent.
Opens in Excel. No Python, no setup.

Filter `in_papers_sample = YES` and `year <= 2013`, then pivot `distance_bin` against the
average of `sleep_hours`:

| distance from border | mean sleep |
|---|---|
| (-50, 0]  just WEST, early sunset | **8.491 h** |
| (0, 50]   just EAST, late sunset  | **8.192 h** |

An 18-minute cliff at the line, with no regression involved. Change the year filter to
2014-2024 and watch it disappear. See **[CSV_GUIDE.md](CSV_GUIDE.md)** for the column
definitions and for what a pivot table *cannot* tell you.

**Note that this CSV is an output of the pipeline below, not evidence for it.** Every
choice — how night sleep is separated from naps, how the 4am diary boundary is handled,
how counties are assigned to time zones — is baked in and invisible here. If you want to
check the analysis rather than browse it, read the code.

---

## Setup

**1. Install Python 3.10+ and the packages**

```
pip install -r requirements.txt
```

**2. Download four files from BLS**

From <https://www.bls.gov/tus/data/datafiles-0324.htm>, the 2003–2024 multi-year files:

| file | why |
|---|---|
| **ATUS-CPS** | county of residence. Without it there is no time-zone border and no study. |
| **Respondent** | employment status, interview date, survey weights |
| **Activity** | the time diaries. Sleep episodes with start/stop times. ~77 MB |
| **Roster** | household ages |

Drop all four ZIPs into `data/`. Don't unzip them; the scripts handle it. Filenames
don't matter — a `(1)` suffix from your browser is fine.

**3. Run it**

```
./run_all.sh
```

Results land in `output/`, one text file per stage. Takes ~10-15 min, mostly parsing
the 525 MB activity file.

---

## What each stage does

| script | what it does | key check |
|---|---|---|
| `01_geo.py` | Assigns every US county a time zone, builds the three time-zone borders as real geometry, computes signed distance to the border and NOAA sunset times. | **Reproduces the paper's Figure 4**: the sunset jump at the border should come out ≈ **+0.99 hours** against a theoretical 1.00. If it doesn't, nothing downstream is trustworthy. |
| `02_sleep.py` | Parses 525 MB of time diaries into sleep measures. Night sleep excludes naps, per the paper. Also extracts work episodes and their *location*. | mean night sleep ≈ 8.55 h |
| `03_sample.py` | Merges everything, builds the treatment variable, applies the paper's sample restrictions. | **N = 13,620** employed 18-55 in 2004-2013 |
| `04_replicate.py` | The replication: descriptives vs Table A.1, Tables 1 & 2, the seasonal split (A.11), the period split. | descriptives should match the paper to 2 decimals |
| `05_models.py` | Pre-specified models (see `PRESPEC.md`): seasonal, temporal, mechanism. Plus bandwidth sweep. | |
| `06_extensions.py` | What the paper never did: all adults, retirees, teenagers, parents, work-from-home. | **ANY-work-at-home ≈ 34.6%**, which matches the BLS published figure of 35%. That validates the work/location pipeline. |

## Two things that make this a real replication, not a vibe

**The Figure 4 check** (`01_geo.py`). We rebuild the geography from scratch and confirm
it produces the same 1-hour sunset discontinuity the paper reports. This proves the
backbone is right before any survey data is involved.

**The BLS check** (`06_extensions.py`). Our work-from-home pipeline reproduces a number
BLS publishes independently (35%). This proves we're reading the activity diaries
correctly.

If either check fails, stop. Something is broken.

---

## Known limitations — read these before quoting anything

**1. We cannot use 2003.** The public ATUS-CPS file has *no county code* for 2003 —
verified in the 2003 data dictionary, which lists the county variable `GECO` as being on
the CPS file with "no corresponding variable" on ATUS-CPS. The paper had it, presumably
by merging to the raw monthly CPS files. So our window is 2004-2013 vs their 2003-2013,
and our N is ~18% smaller. Our earliest observable window (2004-2008) gives **-17.2 min**
against their -18.9, so the replication is sound; the pooled gap is the missing year plus
the temporal decay.

**2. The retiree result is a red flag.** Retirees on the late-sunset side sleep ~30 min
MORE, significantly. No circadian mechanism predicts that. Covariate balance is clean, so
it isn't obvious sorting. Either the design is picking up geography rather than sunlight —
which undermines the paper *and* everything here — or there's something real that nobody
has explained. Don't publish it. Don't forget it either.

**3. Almost everything is underpowered except the pooled effect.** The seasonal test has
a standard error of 15-18 minutes on a ~20 minute effect. The mechanism test, likewise.
The teen test can only detect effects above ~55 minutes. Null results here mean "we can't
see," not "there's nothing there."

**4. The temporal decay is the only robust finding** — and even it comes with a warning: a
real circadian effect should not *reverse*, and this one does (significantly positive in
2014-2019). That's more consistent with a fragile design than a fading effect.

---

## What NOT to claim

- **Not** that the effect disappears in winter. The winter point estimate is 17-21 min.
- **Not** that winter is definitively worse either. The seasonal test cannot distinguish.
- **Not** anything about children. The paper excluded them; ATUS can't test them.
- **Not** that "X% of workers no longer wake up early." Work start times have not changed
  since 2004 (34% started after 8:30am then, 35% now). What changed is the *commute*.
