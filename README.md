# Improvement of "Auditing for Discrimination in Algorithms Delivering Job Ads" (Imana, Korolova and Heidemann)

The Web Conference 2021, https://doi.org/10.1145/3442381.3450077 (arXiv 2104.04502)

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written by the
census project, that applies the paper's own Z test (section 4.4) to the counts of women and men that the authors posted for each job ad,
and gives the fraction of women and the Z of every pair in Figure 3 (and Figure 4 as a side result). All 18 Z values of Figure 3 match the
printed ones to the printed digits. Everything is in `improved/`. It holds none of the authors' files and no count of theirs, ad by ad.

## Where to get the original materials

- **The paper**: https://doi.org/10.1145/3442381.3450077, or arXiv 2104.04502.
- **The posted counts**: the authors' project page, https://ant.isi.edu/datasets/addelivery/, the archive
  `linkedin-and-facebook-job-ad-delivery-20210208.zip` (address and hashes in `improved/inputs/SOURCES.tsv`).

## Running

Python 3 with the standard library only. Put the authors' archive in a folder (with their twelve figure pages from the same project
page if you want side check S3, which otherwise reports FAIL on 0 of 0 pages), then from `improved/`:

    python3 code/run_all.py <folder holding the archive> --out out
    python3 test/check.py out
    python3 test/planted.py <folder holding the archive> <scratch folder>
