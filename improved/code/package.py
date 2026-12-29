"""Read the authors' zip: the two CSV files and the README's list of campaign ids by figure. Nothing is copied to disk."""
import csv
import io
import re
import sys
import zipfile

ZIP_NAME = "linkedin-and-facebook-job-ad-delivery-20210208.zip"


def _member(zf, suffix):
    hits = [n for n in zf.namelist() if n.endswith(suffix) and "__MACOSX" not in n]
    if len(hits) != 1:
        sys.exit(f"STOP: expected one file ending {suffix} in the zip, found {hits}")
    return hits[0]


def read_zip(path):
    try:
        zf = zipfile.ZipFile(path)
    except FileNotFoundError:
        sys.exit(f"STOP: the authors' zip is missing: {path}. Get it from https://ant.isi.edu/datasets/addelivery/")
    with zf:
        readme = zf.read(_member(zf, "README.md")).decode("utf-8")
        ads = {}
        for platform, name in (("Facebook", "all_fb_ads.csv"), ("LinkedIn", "all_li_ads.csv")):
            text = zf.read(_member(zf, name)).decode("utf-8")
            for row in csv.DictReader(io.StringIO(text)):
                row["platform"] = platform
                cid = row["camp_id"].strip()
                if cid in ads:
                    sys.exit(f"STOP: campaign id {cid} appears twice")
                ads[cid] = row
    return readme, ads


HEAD = re.compile(r"^\*\s*Figure(\d)([abc]):\s*(.+?)\s*\((\w+)\)\s*$")
CAMP = re.compile(r"^\s*\*\s*Camp ID:\s*(\d+)\s*\((\w+),\s*audience#(\w+)\)\s*$")


def figure_lists(readme):
    """Return a list of dicts: figure, sub, title, group (platform or objective), camp_id, company, audience; in README order."""
    out, cur = [], None
    for line in readme.splitlines():
        m = HEAD.match(line)
        if m:
            cur = dict(figure=m.group(1), sub=m.group(2), title=m.group(3), group=m.group(4))
            continue
        m = CAMP.match(line)
        if m and cur:
            out.append(dict(cur, camp_id=m.group(1), company=m.group(2).lower(), audience=m.group(3)))
        elif line.startswith("###"):
            cur = None if "Experimental Data" in line else cur
    return out


def to_int(x):
    v = float(x)
    if v != int(v):
        sys.exit(f"STOP: a count is not a whole number: {x}")
    return int(v)
