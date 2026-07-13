# atus_border_sample.csv — what it is and how to use it

48,703 rows. One row = one person, one day, one time diary.
These are the actual survey respondents the whole argument is about.

Everyone here lives within 250 miles of a US time zone border, reported 2–16 hours of
sleep, and could be matched to a county. Source: American Time Use Survey 2004–2024
(BLS), merged to county geography.

---

## THE ONE PIVOT THAT MATTERS

1. Filter: `in_papers_sample` = **YES**   (employed, 18–55 — the paper's population)
2. Filter: `year` **≤ 2013**              (the paper's window)
3. Pivot: rows = `distance_bin`, values = **average of `sleep_hours`**

Look at the two bins either side of zero:

| distance from border | mean sleep |
|---|---|
| (-50, 0]  — just WEST, early sunset | **8.491 h** |
| (0, 50]   — just EAST, late sunset  | **8.192 h** |

**That gap is 18 minutes.** That is the paper's finding, sitting in a pivot table, with
no regression involved. The clock jumps an hour at that line and sleep falls off a cliff.

Now change the year filter to **2014–2024** and watch it go away.

---

## Columns

| column | meaning |
|---|---|
| `side_of_border` | **THE TREATMENT.** "LATE sunset (east side)" = clocks run an hour ahead, sun sets an hour later. This is the group the paper says sleeps less. |
| `miles_from_border` | Signed distance. **Positive = east = late sunset side.** Negative = west. |
| `distance_bin` | Pre-binned in 50-mile groups. Use this for pivots. |
| `sleep_hours` / `sleep_minutes` | **THE OUTCOME.** Night sleep, naps excluded, exactly as the paper defines it. |
| `in_papers_sample` | YES = employed, aged 18–55. The paper studied ONLY these people. They are 47% of the file. |
| `season` | Winter = standard time. Summer = DST in effect. |
| `day_type` | Weekday / Weekend. Note ATUS deliberately oversamples weekends — half the file. |
| `employment` | Employed / Unemployed / Not in labor force |
| `az_or_early_indiana` | **Flagged for exclusion.** Arizona never observes DST, and Indiana didn't until 2006. In summer those counties have the SAME clock as their neighbours across the border — no treatment at all — yet the paper codes them as treated. Filter these out. |
| `real_1hr_clock_gap` | "NO" means the clocks on both sides were identical that day. Should always be "yes" for a valid comparison. |
| `survey_weight` | ATUS weight. Needed to make the sample representative — weekends are oversampled. Ignore for a quick look; matters for real estimates. |
| `awake_at_7am` | 1 = was awake at 7am. The paper's measure of morning compensation. |

---

## Things a pivot CANNOT do, so don't over-read it

**A pivot is not the regression.** The published estimate fits a separate trend line on
each side of the border and reads the jump at the cutoff, controlling for latitude, age,
education, race, month, year, and which border you're near. A raw average over ±250
miles ignores all of that. It happens to land close here (raw −10 min vs regression
−12 min), but that's luck, not method.

**No standard errors.** A pivot can't tell you whether a gap is real or noise. The
(0, 50] bin has only 318 people. Small bins bounce around.

**Don't try to answer the seasonal question with this.** Splitting by season halves an
already-small sample. The proper test has a margin of error of ±15–18 minutes on a
20-minute effect — it cannot distinguish winter from summer, and neither can your pivot.
If you slice by season and see a pattern, you are looking at noise.

## What you SHOULD convince yourself of

1. The 18-minute cliff at the border is real and visible. It isn't a statistical artifact.
2. It's there in 2004–2013 and gone in 2014–2024.
3. It only shows up for `in_papers_sample = YES`. Try the pivot on retirees.
4. Filtering out Arizona/Indiana barely changes it in winter and changes summer a lot.

Those four facts are the whole story, and you can see all of them in Excel in ten minutes.
