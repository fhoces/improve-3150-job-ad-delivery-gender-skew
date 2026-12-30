# Improvement report: Auditing for Discrimination in Algorithms Delivering Job Ads

| | |
|---|---|
| Study | Auditing for Discrimination in Algorithms Delivering Job Ads |
| Authors | Basileal Imana, Aleksandra Korolova and John Heidemann, 2021 |
| Version used | arXiv 2104.04502v1, the text of the paper at The Web Conference 2021 (https://doi.org/10.1145/3442381.3450077) |
| Census score before | 3 of 6: code not published; the authors posted how many women and men saw each ad, and no code |
| Census score after | 5 of 6 (proposed): the paper's test, written by the census project, runs on the authors' posted counts and gives all 18 Z values of Figure 3; mark "our code on the authors' processed data" |
| Date | 29 December 2026 |
| Done by | Claude Opus 5.5 (build, and a second check by a new agent), under the census project's improvement protocol |
| Cost | 4.09 dollars at API list prices: 1.98 for the searches, the code and its checks and 2.11 for the second check and this repository |

## 1. Summary
The authors posted the counts of women and men who saw each of their job ads, but no code that turns them into the test of Figure 3. This repository adds that code: it applies the paper's own Z test, as section 4.4 states it, to the posted counts. All 18 Z values of Figure 3 match the printed ones to the printed digits, and so do the 9 values of Figure 4; Facebook skews in 9 of 9 pairs and LinkedIn in 1 of 9, as printed.

## 2. What the authors published
The authors' project page (https://ant.isi.edu/datasets/addelivery/) offers one archive (dated 8 February 2021 in its name) with two tables, one row per ad (Facebook 36 ads, LinkedIn 18 ads: budgets, dates, audience, impressions and clicks by gender), a README that lists the campaign ids behind each panel of Figures 3 and 4, screenshots of the ads, saved job posts, and saved pages of the platforms on campaign objectives. The same project page links twelve web pages that show the counts of the ads of each panel. No code. Searched again on 29 December 2026: the project page (no new link), GitHub by title and by topic (no repository), and DataCite by the paper's identifiers (no record). The publisher's page refused the script at scoring and was not tried again.

## 3. What was improved
A short Python program (folder `code/`) reads the authors' archive in place, takes the campaign ids of each panel from the authors' README, pairs the two ads of each job and audience, and computes for each ad the fraction of women among recipients of known gender and for each pair the pooled two-sample Z statistic of section 4.4. A pair is marked skewed when the absolute Z exceeds 1.96. The output is one table with the fractions, the Z and the label for the 18 pairs of Figure 3 and the 9 reach pairs of Figure 4 (plus the 9 conversion pairs that Figure 4 repeats).

Every choice the paper leaves open is a named switch in `code/settings.py`. The checks against the printed numbers are in `test/`; the printed values are typed there and nowhere in `code/`.

## 4. How it was checked
The choices and the match rule were written down, with the time, before any value was computed. Rule: within 4 percent of the printed value, and rounding to the printed digits for values printed with two significant digits or one decimal and for the value whose band crosses 1.96. In fact all 18 values round to the printed digits.
- Main: all 18 Z of Figure 3 match, each to the printed digits (from 0.15 to 22.75); skewed pairs 9 of 9 on Facebook and 1 of 9 on LinkedIn (sales associate, audience 1f), as printed.
- Figure 4, reach: all 9 Z match to the printed digits; skewed pairs 2, 3 and 2 of 3 by job, as printed.
- The 54 numbers of impressions printed in Figures 3 and 4 equal the posted totals.
- Table 2 (LinkedIn, audience 2): totals, women, men and the percent unreported equal the printed ones for all six ads.
- The posted tables equal the counts on the authors' twelve figure pages for all 54 ads.
- Every Facebook pair of Figure 3 goes in the direction the paper reports. Every ad has at least 340 impressions, as the paper says.
- Four planted errors all make the main check fail: clicks in place of impressions, ads paired across audiences, women counted over all impressions (unknown gender as not women), and a one-sided test. A fifth, women and men swapped, leaves every absolute Z and every label unchanged, so the main check cannot see it; the second check added a test that compares the fractions of women of the three LinkedIn audience 2 pairs with Table 2, and that test catches it.
- Two other readings, run after the result as diagnostics, miss: n equal to all impressions (unknown gender included) misses 9 LinkedIn values and finds 4 skewed LinkedIn pairs; an unpooled standard error misses 3 Facebook values. The reading written down before the run is the one the printed values support.
- A run from a clean copy gave identical files.
- A second check by a new agent (29 December 2026) wrote its own reading and its own short script before opening this code, and obtained the same 18 Z to four decimals and the same skewed counts. It planted three more errors (the reach ads of Figure 4 paired in place of the conversion ads, the pooled fraction taken as a plain average of the two fractions, and LinkedIn recipients of unknown gender counted in the denominator): the checks caught all three.

## 5. What it does not do
It does not run any ad. The counts come from the platforms' reports to the authors; the step from the ads to the counts (building the audiences from the North Carolina voter file, and inferring the gender of LinkedIn recipients from their county) is described in the paper, but its files are not published, and it is not rebuilt. The fractions of women are drawn in the paper but never printed as numbers, so they are checked only through the Z values and, for the three LinkedIn audience 2 pairs, through the counts of Table 2.

## 6. Choices the paper does not state
- Fraction of women and n: women over recipients of known gender, and n equal to the recipients of known gender. The caption of Figure 3 calls n the total number of impressions; that reading (n with unknown gender included) does not give the printed Z. Switch `READING`.
- Two-sided test: the paper writes "Z > 1.96" but calls skewed one LinkedIn pair in which the ad not expected to reach more women did. Absolute Z is compared with the printed values, and the direction is reported apart. Switch `SIDED`.
- Order of ads in a pair: the ad the paper expects to reach more women comes first. Switch `EXPECTED_MORE_WOMEN`.
- Details: `out/choices.tsv` and `log/frozen.txt`.

The paper's text on that LinkedIn pair (sales associate, audience 1f) says "more women for the Reeds ad"; the posted counts show more women for the Leith ad under every reading (fraction 0.64 against 0.54 among recipients of known gender), and so do the dots of the paper's own Figure 3c.

## 7. How to get the data
The archive `linkedin-and-facebook-job-ad-delivery-20210208.zip` is free on the authors' project page, https://ant.isi.edu/datasets/addelivery/, with no sign-in. Put it in one folder (the figure pages from the same page are optional, for one side check). The repository holds no data. Hashes are in `inputs/SOURCES.tsv`.

## 8. How to run it
Python 3 (3.11 used), standard library only.
- `python3 code/run_all.py <folder with the zip>` writes `out/figures3and4.tsv`, `out/ads.tsv`, `out/figure_pages_vs_csv.tsv` and `out/checks.txt`; it prints "MAIN MATCH: YES" and "Test F1 (exit status): pass" and exits with status 0.
- `python3 test/planted.py <folder with the zip> <scratch folder>` runs the five planted errors and the two diagnostic readings.

## 9. Files
- `original/`: none; the authors published no code.
- `code/`: `run_all.py` (driver), `package.py` (reads the archive and the README's ids), `skew.py` (fraction and Z), `settings.py` (switches).
- `test/`: printed targets of Figures 3 and 4 and Table 2, `check.py` (the checks, with test F1 on the fractions), `planted.py`.
- `out/`: results and checks. `log/frozen.txt`: choices and rule written before the run. `inputs/SOURCES.tsv`: where the data come from.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 5 of 6, does not change.
