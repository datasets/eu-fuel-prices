EU pump prices hit records in 2022 and again in 2026. In the week of 28 September 2026 petrol averaged €2.10 a litre across the EU and diesel €2.24, above the peaks of June 2022 (€2.03 for both); by mid-December they had fallen back to €1.74 and €1.90. This dataset gives the weekly price of petrol, diesel, heating oil, LPG and heavy fuel oil in every EU country since 2005, with and without taxes, from the European Commission's Weekly Oil Bulletin.

## What stands out

- **Taxes are about half the price of petrol**: in mid-December 2026 the EU average was €1.74 a litre, of which €0.86 was duty and VAT. For diesel taxes were about 40% of the price.
- **A litre of petrol cost €2.08 in the Netherlands but €1.30 in Poland** in the week of 14 December 2026. Before tax the two prices were almost the same (€0.87 and €0.86): the gap is tax.
- **Diesel has cost more than petrol since July 2026**, as it did in spring 2026 and through much of 2022; for most of the time since 2005 it was the cheaper fuel.

## Data

- `data/fuel-prices.csv`: one row per country per week, from the week of 3 January 2005: the price of Euro-super 95 petrol, diesel, heating oil and LPG in euros per litre, and of heavy fuel oil (low and high sulphur) in euros per tonne, each including and before duties and taxes. The EU and euro-area rows are averages weighted by each country's consumption.

Prices are those most often charged, reported by each country for the Monday of the week. Prices in countries outside the euro area are converted to euros by the Commission at that week's exchange rate. Prices are in current euros, not adjusted for inflation. Countries appear while they are in the bulletin: Bulgaria and Romania from 2008, Croatia from July 2013, the United Kingdom until 2020. Not every country reports every product, and the bulletin skipped some weeks, mostly at Christmas and, until 2022, Easter. For heavy fuel oil the taxed price excludes VAT, and in some weeks (most of 2026 for the EU high-sulphur average) the source gives a taxed price below the untaxed one; the figures are kept as published.

## Source and licence

European Commission, Directorate-General for Energy, [Weekly Oil Bulletin](https://energy.ec.europa.eu/data-and-analysis/weekly-oil-bulletin_en), price history workbook. The Commission authorises reproduction provided the source is acknowledged; this package is published under CC BY 4.0 on that basis. Please credit the European Commission Weekly Oil Bulletin.

## Upkeep

Updated weekly. A GitHub Actions job downloads the bulletin's price history every Friday, rebuilds the file with `python3 scripts/build.py` (it needs openpyxl), runs a data check (no empty, shrunken or reshaped files) and commits to the main branch if it passes. The Commission may revise recent weeks and its EU averages when final consumption weights arrive.
