"""Planted errors of log/frozen.txt (P1 to P4) must make the main match fail; diagnostics R2, R3 and the unpooled SE are reported.
Usage: python3 test/planted.py <inputs folder> <scratch folder>"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.join(HERE, "..", "code", "run_all.py")
inputs, scratch = sys.argv[1], sys.argv[2]

cases = [
    ("P1 clicks in place of impressions", ["--count", "clicks"], "must fail"),
    ("P2 ads paired across audiences", ["--shift-audience"], "must fail"),
    ("P3 fraction = female/total (reading R3)", ["--reading", "R3"], "must fail"),
    ("P4 one-sided test in the expected direction", ["--sided", "one"], "must fail"),
    ("D1 n = total impressions (reading R2), diagnostic", ["--reading", "R2"], "report"),
    ("D2 unpooled standard error, diagnostic", ["--se", "unpooled"], "report"),
]
lines, all_ok = [], True
for name, args, want in cases:
    out = os.path.join(scratch, name.split()[0])
    code = subprocess.call([sys.executable, "-I", RUN, inputs, "--out", out] + args,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    main = [l for l in open(os.path.join(out, "checks.txt")) if (l.startswith("  Fig 3") and " band " in l) or l.startswith("MAIN skewed")]
    fails = sum("FAIL" in l for l in main)
    if want == "must fail":
        ok = code == 1
        all_ok = all_ok and ok
        lines.append(f"{name}: main match {'NO' if code == 1 else 'YES'} ({fails} of 19 main lines fail)  "
                     f"{'caught' if ok else 'NOT CAUGHT'}")
    else:
        lines.append(f"{name}: main match {'YES' if code == 0 else 'NO'} ({fails} of 19 main lines fail)")
    for l in main:
        if "FAIL" in l:
            lines.append("    " + l.strip())
# P5, added at the second check (29 December 2026): female and male columns swapped. |Z| and the skewed counts are unchanged by
# the swap, so the main match holds; test F1 of check.py (fractions against Table 2) must make the run exit 1.
import shutil
copy = os.path.join(scratch, "P5-code")
shutil.rmtree(copy, ignore_errors=True)
skip = shutil.ignore_patterns("__pycache__")  # a cached compiled copy of the unpatched file would hide the patch
shutil.copytree(os.path.join(HERE, "..", "code"), os.path.join(copy, "code"), ignore=skip)
shutil.copytree(HERE, os.path.join(copy, "test"), ignore=skip)
sk = os.path.join(copy, "code", "skew.py")
src = open(sk).read()
old = 'f, m = to_int(row[f"female_{pre}"]), to_int(row[f"male_{pre}"])'
assert old in src, "P5: the line to swap was not found in skew.py"
open(sk, "w").write(src.replace(old, 'm, f = to_int(row[f"female_{pre}"]), to_int(row[f"male_{pre}"])', 1))
out = os.path.join(scratch, "P5")
code = subprocess.call([sys.executable, "-I", os.path.join(copy, "code", "run_all.py"), inputs, "--out", out],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
ok = code == 1
all_ok = all_ok and ok
main_yes = any(l.startswith("MAIN MATCH: YES") for l in open(os.path.join(out, "checks.txt")))
lines.append(f"P5 female and male columns swapped: main match {'YES' if main_yes else 'NO'}, run exit {code}  "
             f"{'caught (by test F1)' if ok else 'NOT CAUGHT'}")
print("\n".join(lines))
sys.exit(0 if all_ok else 1)
