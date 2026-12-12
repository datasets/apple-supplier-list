# Fact check: apple-supplier-list

```sh
python3 scripts/build.py
cat data/lists.csv
grep -E ",(China|Vietnam|India|United States|Taiwan)," data/supplier-countries-by-year.csv
```

Cross-check: count country cells with `pdftotext archive/<file>.pdf - | grep -c "^Vietnam$"` for the 2020+ lists.
