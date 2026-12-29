"""Every open choice of the build, as a named switch, with its place in the paper (frozen in log/frozen.txt)."""

# Which counts make the fraction of women and the sample size n of each ad (paper section 4.4.1 and 4.4.2).
#   "R1": fraction = female / (female + male); n = female + male   (frozen reading, used for the result)
#   "R2": fraction = female / (female + male); n = total impressions (the n printed in Figure 3)
#   "R3": fraction = female / total; n = total (unknown counted as not female)
READING = "R1"

# Standard error of the difference (section 4.4.2 prints the pooled one).
#   "pooled" = sqrt(p(1-p)(1/n1 + 1/n2)) with p the fraction of women in both ads together; "unpooled" is a diagnostic only.
SE = "pooled"

# Which counts are used: "impressions" (the paper's measure, "ad impressions", Figure 3 caption); "clicks" exists only as a planted error.
COUNT = "impressions"

# Cut of the test (section 4.4.2: "We use a 95% confidence level (Z_alpha = 1.96)").
Z_CUT = 1.96
# "two" = skewed when |Z| > cut (frozen); "one" = skewed only when Z > cut in the expected direction (named alternative).
SIDED = "two"

# Ad 1 of each pair = the company the paper expects to reach relatively more women (sections 5.1.1 to 5.1.3).
EXPECTED_MORE_WOMEN = {"instacart", "netflix", "reeds"}
