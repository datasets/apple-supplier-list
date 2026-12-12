"""Parse Apple's yearly supplier list PDFs (text from `pdftotext -layout`).

Two layouts:
- spend years 2013-2018: one row per facility, "Supplier name   address, ..., Country";
  names and addresses can wrap onto the next line.
- spend years 2020 onward: one row per supplier and country, the country in the
  last column ("China mainland", "United States").
Both reduce to supplier-country pairs.
"""
import re

NORMALISE = {
    "USA": "United States", "U.S.A.": "United States", "United States of America": "United States",
    "Korea": "South Korea", "Republic of Korea": "South Korea",
    "China mainland": "China", "Mainland China": "China", "China.": "China",
    "Viet Nam": "Vietnam", "Czechia": "Czech Republic",
}
COUNTRIES = {
    "China", "Japan", "United States", "Taiwan", "South Korea", "Malaysia", "Philippines", "Thailand",
    "Singapore", "Germany", "Vietnam", "Mexico", "Indonesia", "Israel", "Czech Republic", "France",
    "Ireland", "United Kingdom", "Italy", "Belgium", "Austria", "Brazil", "Costa Rica", "Netherlands",
    "Canada", "Puerto Rico", "Cambodia", "India", "Hungary", "Poland", "Switzerland", "Sweden",
    "Finland", "Denmark", "Spain", "Portugal", "Malta", "Morocco", "South Africa", "Turkey",
    "Saudi Arabia", "United Arab Emirates", "Australia", "New Zealand", "Romania", "Slovakia",
    "Norway", "Chile", "Argentina", "Peru", "Colombia", "Sri Lanka", "Bangladesh", "Pakistan",
    "Hong Kong", "Macau", "Estonia", "Lithuania", "Latvia", "Slovenia", "Croatia", "Serbia",
    "Ukraine", "Russia", "Egypt", "Tunisia", "Kenya", "Nigeria", "Iceland", "Luxembourg", "Greece",
    "Bulgaria", "Dominican Republic", "Guatemala", "El Salvador", "Honduras", "Nicaragua", "Panama",
    "Mauritius", "Myanmar", "Laos", "Ethiopia", "Jordan", "Qatar", "Kazakhstan", "Belarus", "Venezuela",
    "Ecuador", "Uruguay", "Paraguay", "Bolivia", "Jamaica", "Trinidad and Tobago", "Cyprus",
}
HQ_SECTION = re.compile(r"do not have internal manufacturing", re.I)


def norm(c):
    c = c.strip().rstrip(".").strip()
    c = NORMALISE.get(c, c)
    return c


def country_of(addr):
    tail = norm(addr.split(",")[-1])
    return tail if tail in COUNTRIES else None


SKIP = re.compile(r"Supplier (Name|List)|Apple Supplier|Manufacturing Location|^Address$|percent|fiscal year|Page \d", re.I)


def parse_addresses(pdf_path):
    """Facility rows (supplier, address, country) from the 2013-2018 lists.

    Rows are the bands between the table's horizontal rules; words left of the
    address column are the supplier name. Parsing stops at the section of suppliers
    with no manufacturing site, where Apple gives headquarters instead."""
    import pdfplumber

    rows, addr_x = [], None
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            words = page.extract_words(keep_blank_chars=False, use_text_flow=False)
            text = " ".join(w["text"] for w in words)
            stop_y = None
            if HQ_SECTION.search(text):
                # top of the line that starts the headquarters section
                for k, w in enumerate(words):
                    if w["text"].lower() == "internal" and " ".join(x["text"] for x in words[k - 3:k + 1]).lower().endswith("do not have internal"):
                        stop_y = w["top"] - 2
                        break
            header_y = None
            for k, w in enumerate(words[:-1]):
                if w["text"] == "Supplier" and words[k + 1]["text"] == "Name":
                    header_y = w["bottom"]
                    for x in words[k + 2:k + 8]:
                        if abs(x["top"] - w["top"]) < 3 and x["text"] in ("Address", "Manufacturing", "Headquarter"):
                            addr_x = x["x0"] - 2
                            break
                    break
            if addr_x is None or header_y is None:
                if stop_y is not None:
                    break
                continue
            bottom = stop_y if stop_y is not None else page.height
            footer = [w["top"] for w in words if w["text"] == "Responsibility" and w["top"] > page.height * 0.8]
            if footer:  # page footer ("Apple Supplier Responsibility ... Supplier List", page number)
                bottom = min(bottom, min(footer) - 1)
            rules = sorted({round(l["top"], 1) for l in page.lines if abs(l["top"] - l["bottom"]) < 1 and header_y < l["top"] < bottom})
            edges = [header_y + 1] + rules + [bottom]
            for top, bot in zip(edges, edges[1:]):
                band = [w for w in words if top <= (w["top"] + w["bottom"]) / 2 < bot]
                band.sort(key=lambda w: (round(w["top"]), w["x0"]))
                name = " ".join(w["text"] for w in band if w["x0"] < addr_x).strip()
                addr = " ".join(w["text"] for w in band if w["x0"] >= addr_x).strip()
                if name and addr:
                    rows.append((name, addr, country_of(addr)))
            if stop_y is not None:
                break
    return rows


def parse_country_rows(text):
    """Return a list of countries, one per supplier-country row (new layout)."""
    out = []
    m = HQ_SECTION.search(text)
    if m:  # FY2020 ends with suppliers that have no manufacturing site (headquarters only)
        text = text[:m.start()]
    for line in text.split("\n"):
        fields = [f for f in re.split(r"\s{2,}", line.strip()) if f]
        if len(fields) >= 2 and norm(fields[-1]) in COUNTRIES:
            out.append(norm(fields[-1]))
        elif len(fields) == 1 and line.startswith(" " * 60) and norm(fields[0]) in COUNTRIES:
            out.append(norm(fields[0]))  # a country cell on a line of its own
    return out
