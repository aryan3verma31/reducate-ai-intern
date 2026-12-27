# University scoring sheet (Part C)

25 private universities in India, scored on how good a fit each is for an AI-enabled
campus. Public data only. One source per row in `source_url`.

## What was actually verified, and what was not

This is the honest state of the sheet:

| feature | coverage | where it came from |
|---|---|---|
| NAAC grade, CGPA and year | 22 / 25 | NAAC's own list of institutions with valid accreditation, as on 14-08-2025, read from a full transcription of it |
| student strength | 13 / 25 | university/ranking pages (Wikipedia infoboxes cite the institutions' own figures; TopUniversities for three) |
| number of campuses | 25 / 25 | university pages |
| UGC recognition | 25 / 25 | all 25 are UGC-recognised private or deemed universities |
| AI/CS programme count | 0 / 25 | **not verified** - left `unknown` |
| existing compute (GPU lab, data centre) | 0 / 25 | **not verified** - left `unknown` |
| fee band | 0 / 25 | **not verified** - left `unknown` |
| public AI announcements | 0 / 25 | **not verified** - left `unknown` |

Three cells are `unknown` for a reason, not by oversight:

- **KL University:** NAAC debarred KLEF from applying for accreditation for five years
  after the 2024 bribery case, so there is no valid grade. Its own site claims 35K+
  students on campus while its NIRF 2025 submission shows 15,441; both are public and
  they disagree, so the sheet shows the site figure and the note says so.
- **Amity University Uttar Pradesh:** the NAAC certificate PDF is on its site but the
  grade and CGPA were not read in this pass.
- **Ashoka University:** not in NAAC's valid-accreditation list as on 14-08-2025.

## The scoring rule

`weighted_score` is on a 0-100 scale and uses only features that were verified for that
row. Missing features are dropped and the remaining weights are renormalised, so each row
carries a `coverage` note saying how much of the weight was actually measured. That is
why a university with fewer verified features can rank above one with more.

| feature | weight | rule (1-5) |
|---|---|---|
| NAAC | 60% | CGPA scaled to the 1-5 band (3.51-4.00 = A++ = 5, 3.26-3.50 = A+ = 4, 3.01-3.25 = A = 3, below = 1-2) |
| students | 25% | 40k+ = 5, 25-40k = 4, 15-25k = 3, 5-15k = 2, under 5k = 1 |
| campuses | 15% | 5+ = 5, 3-4 = 4, 2 = 3, 1 = 2 |

The AI-specific features that a buyer would really care about - how many AI/CS programmes
exist, whether there is a GPU lab already, whether the university has announced AI centres
or MoUs, what it charges - are the ones I could not verify at 25-university scale in this
pass. They are in the sheet as columns and marked `unknown`. Guessing them would have made
the ranking look better and be worth less.

## Why the top five are on top

The leaders combine the highest NAAC grades with large student bases and, where present,
several campuses: NMIMS (A++, 40,000 students, multiple campuses), SRM (A++, five
campuses), Amrita (A++, 30,000 students, ten campuses), JAIN (A++, multiple campuses) and
VIT (A++, 51,720 students). For an AI campus that mix means a quality process already in
place, enough seat volume to justify the hardware, and more than one site to deploy to.
