# Analysis plan — written BEFORE running the models below

## Honest status of this document
This is NOT a true pre-registration. Exploratory sample splits have already been run
and their results seen. What this document does is fix the specification, enumerate
every model to be estimated, and commit in advance to reporting all of them. Its
purpose is to prevent selective reporting from here forward, not to pretend the
hypotheses were generated blind. Any p-value below should be read as exploratory.

## Sample (fixed)
ATUS 2004-2024. Employed (TELFS 1-2), age 18-55, in labor force, county matched,
|distance to nearest tz border| <= 250 mi, night sleep (naps excluded) in [2,16] h.
2003 excluded: the public ATUS-CPS file carries no county code for that year.

## Treatment definitions — all three reported, none dropped
  A. GEOGRAPHIC  (the paper's): late_sunset = 1 if county is east of the border.
                 Miscodes Arizona and pre-2006 Indiana as treated in summer, when
                 no clock gap exists.
  B. DROP        (primary): same as A, but Arizona and pre-2006 Indiana removed
                 entirely. Cleanest: no miscoded treatment, no contaminated control.
  C. RECODE      treat = 1 only if a >=1h clock gap actually existed on the diary
                 date. Keeps everyone but puts AZ-summer into the control group,
                 which is not obviously a clean control.
Primary = B. A is reported for comparability with the paper.

## Hypotheses
H1 SEASONAL.  Model: sleep ~ LS + LS x summer + summer + controls
   Coefficient on LS      = winter (standard-time) effect
   Coefficient on LS:summer = summer minus winter
   Campaign's theory predicts LS:summer < 0 (summer is the bad season).
   Morning-light theory predicts LS:summer > 0 (winter is the bad season).
   This is the hypothesis the savesunshine page turns on.

H2 TEMPORAL.  Model: sleep ~ LS + LS x (year-2004) + controls
   Tests whether the effect is stable. A significant positive interaction means
   the effect shrinks over time. Also reported with period dummies.

H3 MECHANISM. Model: sleep ~ LS + LS x weekend + weekend + controls
   Never tested in the paper. The whole causal story is rigid morning schedules.
   If true, LS should be large on weekdays and ~0 on weekend diary days.
   If LS is equally large on weekends, the rigid-schedule mechanism is wrong
   and something else is driving the result.

## Inference — all three reported
  (i)   cluster on 10-mile signed distance bins  (the paper's choice, ~50 clusters)
  (ii)  cluster on county                        (natural unit of treatment)
  (iii) cluster on state                         (conservative; few clusters)
Few-cluster concern is real at (i) and (iii). Where the three disagree, that
disagreement IS the finding and will be stated as such.

## Weighting
Reported both unweighted (what the paper appears to do) and ATUS-weighted
(TUFNWGTP; corrects the ~50% weekend oversample and makes the estimate
representative of an average calendar day). These answer different questions and
both are reported.

## Robustness
Bandwidth swept 50-280 mi for every primary coefficient. The 250-mi baseline is
very wide for a discontinuity design and the paper's own Figure A.3 shows
instability below ~100 mi.

## Commitments
1. Every model listed above is reported, whatever it says.
2. No specification is added after seeing results without labelling it post hoc.
3. Multiple testing: 3 hypotheses x 3 treatments x 3 clustering schemes. Nominal
   p-values overstate significance. Treat p > 0.01 as weak.
4. If H1 shows winter worse than summer, that is a finding against the campaign
   and will be reported as such.
