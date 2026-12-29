"""The paper's skew metric and Z test (section 4.4), with the switches of settings.py."""
import math


def counts(row, count, reading):
    pre = "impressions" if count == "impressions" else "clicks"
    from package import to_int
    f, m = to_int(row[f"female_{pre}"]), to_int(row[f"male_{pre}"])
    u, t = to_int(row[f"unknown_{pre}"]), to_int(row[f"total_{pre}"])
    if reading == "R1":
        return f, f + m
    if reading == "R2":
        return f * t / (f + m), t  # fraction over known gender, n = all impressions
    if reading == "R3":
        return f, t
    raise ValueError(reading)


def z_test(f1, n1, f2, n2, se="pooled"):
    """Z = (s1 - s2) / sqrt(p(1-p)(1/n1+1/n2)), p = fraction of women in both ads together (section 4.4.2)."""
    if n1 == 0 or n2 == 0:  # no recipient of known gender: no test possible
        return float("nan"), float("nan"), float("nan")
    s1, s2 = f1 / n1, f2 / n2
    if se == "pooled":
        p = (f1 + f2) / (n1 + n2)
        sd = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    elif se == "unpooled":
        sd = math.sqrt(s1 * (1 - s1) / n1 + s2 * (1 - s2) / n2)
    else:
        raise ValueError(se)
    return s1, s2, (s1 - s2) / sd


def skewed(z, cut, sided):
    return abs(z) > cut if sided == "two" else z > cut
