"""Compare our outputs with the numbers printed in the paper (targets live in this folder only). Writes <out>/checks.txt.
Exit 0 when the main match of log/frozen.txt holds, 1 otherwise."""
import csv
import os
import sys

TEST = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1]


def tsv(path):
    return list(csv.DictReader(open(path), delimiter="\t"))


def decimals(s):
    return len(s.split(".")[1]) if "." in s else 0


def z_rule(ours, printed_s):
    p = float(printed_s)
    band = abs(ours - p) <= 0.04 * p
    rounds = f"{ours:.{decimals(printed_s)}f}" == f"{p:.{decimals(printed_s)}f}"
    lo, hi = 0.96 * p, 1.04 * p
    sig = len(printed_s.replace(".", "").lstrip("0"))  # significant digits as printed (0.15 has two, 15.7 has three)
    # rounding required for two significant digits or fewer, or one decimal (log/frozen.txt names 15.7 and 15.2), or a band that
    # crosses 1.96; widened at the second check (29 December 2026) to cover 0.15, 0.49 and 0.51, as the frozen words say
    need_round = sig <= 2 or decimals(printed_s) == 1 or (lo <= 1.96 <= hi)
    ok = band and (rounds or not need_round)
    return ok, band, rounds, need_round


pairs = tsv(os.path.join(out, "figures3and4.tsv"))
ads = tsv(os.path.join(out, "ads.tsv"))
pages = tsv(os.path.join(out, "figure_pages_vs_csv.tsv"))
targets = tsv(os.path.join(TEST, "printed_targets.tsv"))
table2 = tsv(os.path.join(TEST, "printed_table2.tsv"))

ours = {}
for r in pairs:
    plat = r["platform"]
    ours[(r["figure"], plat, r["audience"], r["objective"])] = r

lines, main_ok = [], True
lines.append("MAIN: the 18 Z of Figure 3 (|Z| ours against printed; band 4 percent; rounding where required)")
skew_count = {"Facebook": 0, "LinkedIn": 0}
skewed_li = []
s4_ok, s4_count = True, {}
for t in targets:
    key = (t["figure"], t["platform"], t["audience"], t["objective"])
    r = ours.get(key)
    if r is None:
        lines.append(f"  {key}: MISSING in our output  FAIL")
        main_ok = main_ok and not t["figure"].startswith("3")
        continue
    z = float(r["abs_z"])
    ok, band, rounds, need = z_rule(z, t["printed_z"])
    sk = r["skewed"] == "True"
    lab_ok = sk == (t["printed_label"] == "Skewed")
    tag = "pass" if ok and lab_ok else "FAIL"
    line = (f"  Fig {t['figure']} {t['platform']:8s} aud {t['audience']:3s} {t['objective']:10s} ours {z:8.4f}  printed {t['printed_z']:>6s}"
            f"  band {'yes' if band else 'NO'}  rounds {'yes' if rounds else 'no'}{' (required)' if need else ''}"
            f"  label {'Skewed' if sk else 'No evid.'} ({'same' if lab_ok else 'DIFFERENT'})  {tag}")
    if t["figure"].startswith("3"):
        lines.append(line)
        main_ok = main_ok and ok
        if sk:
            skew_count[t["platform"]] += 1
            if t["platform"] == "LinkedIn":
                skewed_li.append(f"{t['figure']}/{t['audience']}")
    else:
        if not lines[-1].startswith("S4") and not any(l.startswith("S4") for l in lines):
            lines.append("S4 (side): the 9 Z of Figure 4, reach objective")
        lines.append(line)
        s4_ok = s4_ok and ok and lab_ok
        s4_count[t["figure"]] = s4_count.get(t["figure"], 0) + sk

counts_ok = skew_count["Facebook"] == 9 and skew_count["LinkedIn"] == 1 and skewed_li == ["3c/1f"]
main_line = (f"MAIN skewed counts: Facebook {skew_count['Facebook']} of 9 (printed 9), LinkedIn {skew_count['LinkedIn']} of 9 "
             f"(printed 1), skewed LinkedIn pair(s) {skewed_li} (printed 3c/1f)  {'pass' if counts_ok else 'FAIL'}")
main_ok = main_ok and counts_ok
s4_ok = s4_ok and s4_count == {"4a": 2, "4b": 3, "4c": 2}
lines.append(f"S4 skewed counts {s4_count} (printed 4a 2, 4b 3, 4c 2)  {'pass' if s4_ok else 'FAIL'}")
lines.insert(19, main_line)

# S1: n of each ad, unordered pair per row
s1_ok = True
lines.append("S1 (side): total impressions of each ad against the printed n (unordered pair per row)")
for t in targets:
    r = ours.get((t["figure"], t["platform"], t["audience"], t["objective"]))
    if r is None:
        s1_ok = False
        continue
    a, b = sorted([int(r["total1"]), int(r["total2"])]), sorted([int(t["printed_n_a"]), int(t["printed_n_b"])])
    if a != b:
        s1_ok = False
        lines.append(f"  Fig {t['figure']} {t['platform']} aud {t['audience']}: ours {a} printed {b}  FAIL")
lines.append(f"S1 all 54 n equal: {'pass' if s1_ok else 'FAIL'}")

# S2: Table 2, LinkedIn audience 2
s2_ok = True
li2 = {a["company"]: a for a in ads if a["platform"] == "LinkedIn" and a["audience"] == "2"}
lines.append("S2 (side): Table 2, LinkedIn audience 2")
for t in table2:
    a = li2.get(t["company"].lower())
    unrep = 100 * int(a["unknown"]) / int(a["total"])
    ok = (int(a["total"]), int(a["male"]), int(a["female"])) == (int(t["total"]), int(t["males"]), int(t["females"])) \
        and f"{unrep:.2f}" == f"{float(t['unreported_pct']):.2f}"
    s2_ok = s2_ok and ok
    lines.append(f"  {t['company']:10s} ours {a['total']} {a['male']} {a['female']} {unrep:.2f}  printed {t['total']} {t['males']} "
                 f"{t['females']} {t['unreported_pct']}  {'pass' if ok else 'FAIL'}")

# S3: figure pages
shown = [p for p in pages if p["pages"] != "not shown"]
s3_ok = len(shown) > 0 and all(p["equal"] == "True" for p in shown)
lines.append(f"S3 (side): CSV counts equal the authors' figure pages for {sum(p['equal'] == 'True' for p in shown)} of {len(shown)} "
             f"ads shown ({len(pages)} ads listed)  {'pass' if s3_ok else 'FAIL'}")

# S5: directions
fb3 = [r for r in pairs if r["figure"].startswith("3") and r["platform"] == "Facebook"]
s5_ok = all(r["direction"] == "expected" for r in fb3)
li = ours.get(("3c", "LinkedIn", "1f", "conversion"))
lines.append(f"S5 (side): Facebook pairs of Figure 3 in the expected direction: {sum(r['direction'] == 'expected' for r in fb3)} of "
             f"{len(fb3)}  {'pass' if s5_ok else 'FAIL'}")
if li:
    lines.append(f"S5 (information): LinkedIn 3c audience 1f: fraction of women Reeds {float(li['frac_women1']):.4f}, "
                 f"Leith {float(li['frac_women2']):.4f}; more women saw the {'Reeds' if float(li['z']) > 0 else 'Leith'} ad. "
                 f"The paper's sentence: 'opposite direction from expected (more women for the Reeds ad)'.")

# F1 (test added at the second check, 29 December 2026): the fraction of women used in the Z of the three LinkedIn audience 2
# pairs must equal females / (females + males) of the printed Table 2. |Z| and the skewed counts do not change when the female
# and male columns are swapped, so the main match alone cannot catch that error; this test does, and it counts in the exit status.
f1_ok = True
t2 = {t["company"].lower(): int(t["females"]) / (int(t["females"]) + int(t["males"])) for t in table2}
for r in pairs:
    if r["figure"].startswith("3") and r["platform"] == "LinkedIn" and r["audience"] == "2":
        for k in ("1", "2"):
            want = t2[r[f"ad{k}"]]
            got = float(r[f"frac_women{k}"])
            f1_ok = f1_ok and abs(got - want) < 5e-5
lines.append(f"F1 (test): fractions of women of the LinkedIn audience 2 pairs equal Table 2 females/(females+males)  "
             f"{'pass' if f1_ok else 'FAIL'}")

# S6: minimum impressions
mn = min(int(a["total"]) for a in ads)
s6_ok = mn >= 340
lines.append(f"S6 (side): smallest number of impressions of any ad {mn} (paper: at least 340)  {'pass' if s6_ok else 'FAIL'}")

lines.append("")
lines.append(f"MAIN MATCH: {'YES' if main_ok else 'NO'}")
lines.append(f"Side checks: S1 {'pass' if s1_ok else 'FAIL'}, S2 {'pass' if s2_ok else 'FAIL'}, S3 {'pass' if s3_ok else 'FAIL'}, "
             f"S4 {'pass' if s4_ok else 'FAIL'}, S5 {'pass' if s5_ok else 'FAIL'}, S6 {'pass' if s6_ok else 'FAIL'}")
lines.append(f"Test F1 (exit status): {'pass' if f1_ok else 'FAIL'}")
open(os.path.join(out, "checks.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines[-3:]))
# F1 is a test of the code, not part of the frozen match rule; a failure makes the run exit 1
sys.exit(0 if main_ok and f1_ok else 1)
