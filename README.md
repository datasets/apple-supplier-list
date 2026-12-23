Is Apple moving its suppliers out of China? Its own supplier lists show China holding steady: about 150 of Apple's top suppliers had a manufacturing site there in 2023, the same as a decade earlier. What changed is everywhere else. Vietnam went from 7 suppliers to 35, and India from none to 14. The latest list here is for 2023. This dataset counts, for each year Apple published a list, how many of its listed suppliers have a manufacturing location in each country (from 2022, Apple also includes sites supporting manufacturing). It counts suppliers with a site, not how much they make there.

## What stands out

- **China holds at about 150.** 157 listed suppliers had a manufacturing location in China in 2013 and 157 in 2023. China's share of all supplier-country pairs slipped from 39% to 33%, because the other countries grew.
- **Vietnam is up five times.** 7 suppliers had a location there in 2013, 14 in 2018 and 35 in 2023, more than South Korea (33) or the United States (26).
- **India from nothing to 14.** No listed supplier had an Indian manufacturing address in 2013 or 2014; 3 did in 2016, 7 in 2018 and 14 in 2022 and 2023.
- **Taiwan up, the US flat.** Taiwan rose from 30 suppliers to 48. The United States had 27 in 2013 and 26 in 2023.

## Data

- `data/supplier-countries-by-year.csv`: for each year and country, how many listed suppliers have at least one manufacturing location for Apple there, and that number as a share of all supplier-country pairs that year.
- `data/lists.csv`: the nine lists used, their edition, how many suppliers and manufacturing addresses they name (where the layout allows) and where each PDF came from.
- `data/facilities-2013-2018.csv`: every manufacturing address on the lists for 2013 to 2018, with supplier and country (3,870 rows).

Years are the year whose spending the list covers. No list was found for 2015 or 2019.

## Method

- **Two kinds of list.** Up to the 2018 list, Apple named its top 200 suppliers (at least 97 or 98% of its spending on materials, manufacturing and assembly) with every manufacturing address; we count each supplier once per country it has an address in. From the 2020 list on, Apple names the suppliers making up 98% of its direct spending with one row per supplier and country ("primary locations where manufacturing for Apple occurs"; from 2022, also sites supporting manufacturing); we count those rows, once per supplier and country (the 2021 list prints three rows twice). Both measure suppliers with a location in a country, but the lists are drawn up differently, so compare years within each kind of list with more confidence than across the 2018-2020 break. Vietnam and India rise within both.
- **Headquarters left out.** Each list up to 2020 ends with about ten suppliers that have no manufacturing site for Apple, giving their headquarters instead; they are not counted.
- **Countries as Apple labels them**, normalised ("China mainland" as China, USA as United States, Korea as South Korea). The 2013 list files two Hong Kong addresses under China. In the 2021 list four rows print a country that does not match their regions (Fujikura, Henkel, Nissha, ON Semiconductor); Apple's labels are kept. A few older addresses have similar slips (a 2017 Hirose address combines Aomori, Japan with Jiangsu, China) and are kept as printed.
- **Years.** From the 2018 list Apple says the list covers its fiscal year; earlier lists say spending "in 2013" and so on.
- **Parsing.** The older lists are read row by row from the table rules in the PDF (`pdfplumber`); the newer ones from the country column of `pdftotext -layout`. The 2013 and 2018 counts and the newer-list country counts were checked independently against the PDFs.

## Source and licence

Apple, Supplier List, published yearly: the fiscal 2023 list from [Apple's investor site](https://s203.q4cdn.com/367071867/files/doc_downloads/2024/04/Apple-Supplier-List.pdf); earlier lists from apple.com via the [Internet Archive](https://web.archive.org/) (exact URLs in `data/lists.csv`), retrieved 12 December 2026. Checksums in `archive/PROVENANCE.md`; the PDFs themselves are not in this repository.

Licence: [CC0](https://creativecommons.org/publicdomain/zero/1.0/) for DataHub's compilation, the CSV files. The supplier names, countries and addresses are facts from Apple's published lists; Apple's documents are not included or relicensed. This is not an Apple product and Apple has not reviewed it. Please credit: Apple Supplier List (various years), compiled by DataHub.

This is a frozen snapshot. Apple publishes a new list each year.
