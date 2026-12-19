"""Build weekly consumer prices of petrol, diesel and other oil products in EU countries since 2005 from the
European Commission's Weekly Oil Bulletin price history workbook:
https://energy.ec.europa.eu/data-and-analysis/weekly-oil-bulletin_en
Prices are in euros (non-euro countries converted by the Commission at the week's exchange rate); liquids per litre,
heavy fuel oil per tonne. Writes data/fuel-prices.csv. Needs openpyxl. Run: python3 scripts/build.py [workbook.xlsx]
"""
import csv
import io
import re
import sys
import urllib.request
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
URL = ("https://energy.ec.europa.eu/document/download/906e60ca-8b6a-44e7-8589-652854d2fd3f_en"
       "?filename=Weekly_Oil_Bulletin_Prices_History_maticni_4web.xlsx")
COUNTRIES = {
    "EU": "European Union", "EUR": "Euro area", "AT": "Austria", "BE": "Belgium", "BG": "Bulgaria", "CY": "Cyprus",
    "CZ": "Czechia", "DE": "Germany", "DK": "Denmark", "EE": "Estonia", "ES": "Spain", "FI": "Finland", "FR": "France",
    "GR": "Greece", "HR": "Croatia", "HU": "Hungary", "IE": "Ireland", "IT": "Italy", "LT": "Lithuania", "LU": "Luxembourg",
    "LV": "Latvia", "MT": "Malta", "NL": "Netherlands", "PL": "Poland", "PT": "Portugal", "RO": "Romania", "SE": "Sweden",
    "SI": "Slovenia", "SK": "Slovakia", "UK": "United Kingdom",
}
# source product suffix -> (output name, divisor to get the output unit)
PRODUCTS = {"euro95": ("petrol", 1000), "diesel": ("diesel", 1000), "heating_oil": ("heating_oil", 1000),
            "LPG": ("lpg", 1000), "fuel_oil_1": ("fuel_oil_low_sulphur", 1), "fuel_oil_2": ("fuel_oil_high_sulphur", 1)}
SHEETS = {"Prices with taxes": "with_tax", "Prices wo taxes": "without_tax"}


def read(wb, sheet, tag):
    rows = list(wb[sheet].iter_rows(values_only=True))
    head, units = rows[0], rows[2]
    cols = {}
    for i, h in enumerate(head):
        m = re.fullmatch(rf"([A-Z]+)_price_{tag}_(\w+)", str(h or ""))
        if m:
            cc, prod = m.groups()
            assert cc in COUNTRIES and prod in PRODUCTS, h
            assert str(units[i]).strip() == ("t" if PRODUCTS[prod][1] == 1 else "1000 l"), (h, units[i])
            cols[(cc, prod)] = i
    assert len(cols) == len(COUNTRIES) * len(PRODUCTS), len(cols)
    out = {}
    for r in rows[3:]:
        if not hasattr(r[0], "year"):
            continue
        d = r[0].date().isoformat()
        for (cc, prod), i in cols.items():
            if isinstance(r[i], (int, float)) and r[i] != 0:  # a few source cells are 0 for missing
                out[(d, cc, prod)] = r[i] / PRODUCTS[prod][1]
    return out


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else None
    data = open(src, "rb").read() if src else urllib.request.urlopen(
        urllib.request.Request(URL, headers={"User-Agent": UA}), timeout=180).read()
    wb = openpyxl.load_workbook(io.BytesIO(data), data_only=True)
    vals = {tag: read(wb, sheet, tag.replace("without", "wo")) for sheet, tag in SHEETS.items()}
    keys = sorted({(d, cc) for t in vals.values() for (d, cc, _) in t}, key=lambda k: (k[0], k[1]), reverse=False)
    order = list(COUNTRIES)
    keys.sort(key=lambda k: (k[0], order.index(k[1])))
    names = [p for p, _ in PRODUCTS.values()]
    header = ["date", "country_code", "country"] + [f"{p}_{t}" for t in ("with_tax", "without_tax") for p in names]
    n = 0
    with open(ROOT / "data" / "fuel-prices.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        for d, cc in keys:
            row = [d, cc, COUNTRIES[cc]]
            for t in ("with_tax", "without_tax"):
                for prod, (p, div) in PRODUCTS.items():
                    v = vals[t].get((d, cc, prod))
                    row.append("" if v is None else (f"{v:.3f}" if div == 1000 else f"{v:.2f}"))
            if any(row[3:]):
                w.writerow(row)
                n += 1
    assert keys[0][0] <= "2005-01-03" and n > 30000, (keys[0], n)
    print(f"{n} rows, {keys[0][0]} to {keys[-1][0]}")


if __name__ == "__main__":
    main()
