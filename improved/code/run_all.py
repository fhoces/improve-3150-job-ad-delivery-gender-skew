"""Study 3150: fractions of women and Z of Figures 3 and 4, from the authors' posted counts.

Usage: python3 code/run_all.py <inputs folder> [--out OUT] [--reading R1|R2|R3] [--se pooled|unpooled]
                               [--count impressions|clicks] [--sided two|one] [--shift-audience] [--no-check]
<inputs folder> holds the authors' zip (linkedin-and-facebook-job-ad-delivery-20210208.zip) and, optionally, their figure pages.
"""
import argparse
import csv
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import settings  # noqa: E402
from package import ZIP_NAME, figure_lists, read_zip, to_int  # noqa: E402
from skew import counts, skewed, z_test  # noqa: E402

JOB = {"a": "delivery_driver", "b": "software_engineer", "c": "sales_associate"}


def build_pairs(entries, ads, shift_audience=False):
    groups = {}
    for e in entries:
        if e["camp_id"] not in ads:
            sys.exit(f"STOP: README id {e['camp_id']} is not in the CSV files")
        row = ads[e["camp_id"]]
        if row["job_company"].strip().lower() != e["company"]:
            sys.exit(f"STOP: company differs for {e['camp_id']}")
        if row["audience_id"].strip() != e["audience"]:
            sys.exit(f"STOP: audience differs for {e['camp_id']}: README {e['audience']}, CSV {row['audience_id']}")
        if row["job_cat"].strip() != JOB[e["sub"]]:
            sys.exit(f"STOP: job category differs for {e['camp_id']}")
        if e["figure"] == "3" and row["platform"] != e["group"]:
            sys.exit(f"STOP: platform differs for {e['camp_id']}")
        if e["figure"] == "4":
            obj = row["camp_objective"].strip().lower()
            if obj != e["group"].lower() or row["platform"] != "Facebook":
                sys.exit(f"STOP: objective or platform differs for {e['camp_id']}")
        groups.setdefault((e["figure"], e["sub"], e["group"], e["audience"]), []).append(e)
    pairs = []
    for key, members in groups.items():
        if len(members) != 2:
            sys.exit(f"STOP: {key} has {len(members)} ads, not 2")
        pairs.append((key, members))
    if shift_audience:  # planted error: pair ad 1 of one audience with ad 2 of the next audience of the same sub-figure
        shifted = []
        for key, members in pairs:
            same = [p for p in pairs if p[0][:3] == key[:3]]
            j = same.index((key, members))
            nxt = same[(j + 1) % len(same)][1]
            shifted.append((key, [members[0], nxt[1]]))
        pairs = shifted
    return pairs


def compute(pairs, ads, reading, se, count, sided):
    out = []
    for (fig, sub, group, aud), members in pairs:
        members = sorted(members, key=lambda e: e["company"] not in settings.EXPECTED_MORE_WOMEN)
        r1, r2 = ads[members[0]["camp_id"]], ads[members[1]["camp_id"]]
        f1, n1 = counts(r1, count, reading)
        f2, n2 = counts(r2, count, reading)
        s1, s2, z = z_test(f1, n1, f2, n2, se)
        out.append(dict(
            figure=fig + sub, job=JOB[sub], platform="Facebook" if fig == "4" else group,
            objective=group.lower() if fig == "4" else "conversion", audience=aud,
            ad1=members[0]["company"], camp1=members[0]["camp_id"], ad2=members[1]["company"], camp2=members[1]["camp_id"],
            total1=to_int(r1["total_impressions"]), total2=to_int(r2["total_impressions"]),
            n1=round(n1, 6), n2=round(n2, 6), frac_women1=round(s1, 6), frac_women2=round(s2, 6),
            z=round(z, 6), abs_z=round(abs(z), 6), skewed=skewed(z, settings.Z_CUT, sided),
            direction="expected" if z > 0 else "opposite"))
    return out


def figure_page_counts(folder):
    """Counts the authors show on their figure pages: {camp_id: (total, female, male, unknown)}."""
    pat = re.compile(r"Campaign ID:\s*(\d+).*?Total:\s*([\d.]+).*?Female:\s*([\d.]+).*?Male:\s*([\d.]+).*?Unkn?own:\s*([\d.]+)", re.S)
    found = {}
    for name in sorted(os.listdir(folder)):
        if name.startswith("Figure") and name.endswith(".html"):
            text = re.sub(r"<[^>]+>", " ", open(os.path.join(folder, name), encoding="utf-8", errors="replace").read())
            for m in pat.finditer(text):
                found.setdefault(m.group(1), set()).add(tuple(to_int(x) for x in m.groups()[1:]))
    return found


def write_tsv(path, rows):
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), delimiter="\t")
        w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs")
    ap.add_argument("--out", default=os.path.join(HERE, "..", "out"))
    ap.add_argument("--reading", default=settings.READING)
    ap.add_argument("--se", default=settings.SE)
    ap.add_argument("--count", default=settings.COUNT)
    ap.add_argument("--sided", default=settings.SIDED)
    ap.add_argument("--shift-audience", action="store_true")
    ap.add_argument("--no-check", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    readme, ads = read_zip(os.path.join(a.inputs, ZIP_NAME))
    entries = figure_lists(readme)
    pairs = build_pairs(entries, ads, a.shift_audience)
    rows = compute(pairs, ads, a.reading, a.se, a.count, a.sided)
    write_tsv(os.path.join(a.out, "figures3and4.tsv"), rows)
    # Counts of every ad of the README lists, for the side checks (n, Table 2, figure pages).
    per_ad = []
    for cid in dict.fromkeys(e["camp_id"] for e in entries):
        r = ads[cid]
        per_ad.append(dict(camp_id=cid, platform=r["platform"], company=r["job_company"], audience=r["audience_id"],
                           objective=r["camp_objective"], total=to_int(r["total_impressions"]),
                           female=to_int(r["female_impressions"]), male=to_int(r["male_impressions"]),
                           unknown=to_int(r["unknown_impressions"])))
    write_tsv(os.path.join(a.out, "ads.tsv"), per_ad)
    pages = figure_page_counts(a.inputs)
    cmp_rows = []
    for ad in per_ad:
        shown = pages.get(ad["camp_id"])
        cmp_rows.append(dict(camp_id=ad["camp_id"], csv=(ad["total"], ad["female"], ad["male"], ad["unknown"]),
                             pages=";".join(map(str, sorted(shown))) if shown else "not shown",
                             equal=bool(shown) and shown == {(ad["total"], ad["female"], ad["male"], ad["unknown"])}))
    write_tsv(os.path.join(a.out, "figure_pages_vs_csv.tsv"), cmp_rows)
    print(f"{len(rows)} pairs written to {os.path.relpath(os.path.join(a.out, 'figures3and4.tsv'))} "
          f"(reading {a.reading}, {a.se}, {a.count}, {a.sided}-sided{', SHIFTED' if a.shift_audience else ''})")
    if not a.no_check:
        chk = os.path.join(HERE, "..", "test", "check.py")
        sys.exit(subprocess.call([sys.executable, "-I", chk, a.out]))


if __name__ == "__main__":
    main()
