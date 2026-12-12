"""Build data/ from the archived Apple supplier list PDFs (needs pdftotext and pdfplumber).

Run: pip install pdfplumber; python3 scripts/build.py
"""
import collections
import csv
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
from parse import parse_addresses, parse_country_rows

ROOT = os.path.join(os.path.dirname(__file__), "..")
A = os.path.join(ROOT, "archive")
WB = "https://web.archive.org/web/{}id_/{}"
OLD = "https://www.apple.com/supplier-responsibility/pdf/"
# spend year (Apple fiscal year the list covers): file, published, layout, URL
LISTS = [
    (2013, "apple-supplier-list-2014.pdf", "2014", "facilities", WB.format("20140628034146", OLD + "Apple_Supplier_List_2014.pdf")),
    (2014, "apple-supplier-list-2015.pdf", "2015", "facilities", WB.format("20150402173808", OLD + "Apple_Supplier_List_2015.pdf")),
    (2016, "apple-supplier-list-2017-02.pdf", "2017-02", "facilities", WB.format("20170327222645", "http://images.apple.com/supplier-responsibility/pdf/Apple-Supplier-List.pdf")),
    (2017, "apple-supplier-list-2018-02.pdf", "2018-02", "facilities", WB.format("20180412230419", OLD + "Apple-Supplier-List.pdf")),
    (2018, "apple-supplier-list-2019.pdf", "2019", "facilities", WB.format("20190315115545", OLD + "Apple-Supplier-List.pdf")),
    (2020, "apple-supplier-list-fy2020.pdf", "2021", "countries", WB.format("20210602061142", OLD + "Apple-Supplier-List.pdf")),
    (2021, "apple-supplier-list-fy2021.pdf", "2022", "countries", WB.format("20221003035226", OLD + "Apple-FY21-Supplier-List.pdf")),
    (2022, "apple-supplier-list-fy2022.pdf", "2023", "countries", WB.format("20230519163116", OLD + "Apple-Supplier-List.pdf")),
    (2023, "apple-supplier-list-fy2023.pdf", "2024", "countries", "https://s203.q4cdn.com/367071867/files/doc_downloads/2024/04/Apple-Supplier-List.pdf"),
]


# Rows the 2021 list prints twice for the same supplier and country (Henkel / Puerto Rico,
# p7; Nissha / Japan, p14; ON Semiconductor / Singapore, p15), so each counts once.
REPEATED_ROWS = {2021: {"Puerto Rico": 1, "Japan": 1, "Singapore": 1}}


def fetch(fn, url):
    """Apple's PDFs are not kept in this repo; download each once from its source URL."""
    path = os.path.join(A, fn)
    if not os.path.exists(path):
        subprocess.run(["curl", "-sfL", "-A", "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)", "-o", path, url], check=True)
    return path


def text(fn):
    return subprocess.run(["pdftotext", "-layout", os.path.join(A, fn), "-"], capture_output=True, text=True, check=True).stdout


def write(name, header, rows):
    with open(os.path.join(ROOT, "data", name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows))


counts, lists, facilities = [], [], []
for year, fn, published, layout, url in LISTS:
    fetch(fn, url)
    t = text(fn)
    if layout == "facilities":
        rows = parse_addresses(os.path.join(A, fn))
        assert all(c for _, _, c in rows), [r for r in rows if not r[2]][:3]
        facilities += [(year, s, a, c) for s, a, c in rows]
        pairs = collections.Counter(c for _, c in {(s, c) for s, _, c in rows})
        suppliers, n_fac = len({s for s, _, _ in rows}), len(rows)
    else:
        pairs = collections.Counter(parse_country_rows(t))
        pairs.subtract(REPEATED_ROWS.get(year, {}))
        pairs = +pairs
        suppliers = n_fac = ""
    total = sum(pairs.values())
    lists.append([year, published, layout, suppliers, n_fac, total, len(pairs), url])
    counts += [[year, c, n, f"{100 * n / total:.1f}"] for c, n in sorted(pairs.items(), key=lambda kv: (-kv[1], kv[0]))]

write("supplier-countries-by-year.csv", ["year", "country", "suppliers", "share_pct"], counts)
write("lists.csv", ["year", "published", "layout", "suppliers", "facilities", "supplier_country_pairs", "countries", "source_url"], lists)
write("facilities-2013-2018.csv", ["year", "supplier", "address", "country"], facilities)
