# Replication package

**The Economics of Reserve Accumulation in Georgia: An Independent Assessment of Costs, Benefits, and Optimal Reserve Adequacy**

Nikoloz Oniani

**Release candidate 1.0.0-rc.2** · [Paper](https://github.com/NikolozOniani/GeorgianNationalBank/blob/8050e98692cc615292c9120b056d9c662badd1cc/manuscript/PAPER.md) · [Exhibit coverage](output/exhibits.csv)

This candidate covers the three tables, two figures and supporting calculations in Sections 1–6 of the 12 December 2026 working paper. Appendices A–D are pending and outside this version’s coverage.

## Setup and run

Verify the ZIP against its accompanying SHA-256 file before extraction. On Linux, run `sha256sum -c replication-package-1.0.0-rc.2.zip.sha256` in the download folder. Use a clean Python 3.12 virtual environment in the extracted package directory. Review the [source terms](#source-access-and-attribution) below before requesting data.

```sh
python -m pip install -r requirements.txt
python replicate.py --prepare
python replicate.py --check
python replicate.py
```

Only installation and the explicit `--prepare` request need a connection. Setup reads two files from their providers and saves verified monthly means in `local-inputs/monthly.json`. Keep that file local. The final two commands run offline. `--check` verifies package files, Python, dependencies and local inputs. For Table 1 alone, `python replicate.py --table 1` needs only the standard library and no local inputs.

For offline data preparation, supply authorized local copies of the [Cboe CSV](https://cdn-api.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv) and [New York Fed JSON](https://markets.newyorkfed.org/api/rates/secured/sofr/search.json?startDate=2020-01-01&endDate=2026-11-09) in that order.

```sh
python replicate.py --prepare VIX_History.csv sofr.json
```

[Setup](code/local_series.py) checks 1,728 daily closes from January 2020 through September 2026 and 436 daily rates by effective date from January 2025 through September 2026. It accepts file updates outside these windows. It rejects missing, duplicate or revised observations within them. If a check fails, use a copy with the original observations. The full run cannot proceed without both verified series.

## Results and checks

Each successful full run creates a new `results/paper-*/` directory. It contains three Markdown tables, two SVG figures, exact accounting amounts in `table1.csv`, the monthly series in `monthly.csv` and estimates, diagnostics and conditional results in `calculations.json`. For units, methods and parameter sources see the [calculation notes](code/README.md).

The runner compares results with [accounting amounts](output/table1.csv), [monthly benchmarks](output/paths.csv) and [other numerical checks](output/checks.json) before display rounding. Table 1 uses exact decimals. The absolute tolerances are 1e−7 per monthly series and 1e−6 for other floating-point values, in the reported units. Dates and the sequence of 199 model classifications must match exactly. Missing files, altered inputs and failed comparisons return a nonzero exit status. The benchmarks never enter the calculations.

The Linux x86-64 test used Python 3.12.16 and the [pinned dependencies](requirements.txt) installed from PyPI. A full offline run took about 3–5 seconds with one OpenBLAS thread. The repository tests compare all 64 table entries and both rendered figures to the paper. SVG bytes can vary with font or rendering libraries.

## Source access and attribution

The [source register](data/sources.csv) lists provider URLs, observation periods, original file hashes and available retrieval dates. `extract` denotes processed data in the ZIP, `parameter` denotes a cited numerical input, and `local` identifies a series prepared separately. For the latter, the daily and monthly SHA-256 checks cover sorted ISO date and value pairs, comma-separated with LF endings and respectively two and nine decimal places. The [manifest](manifest.json) hashes the distributed files. Blank retrieval dates indicate that the original timestamp was not retained. Dates of publication and later checks are separate.

| Source | Use and source conditions |
|---|---|
| Cboe | Local VIX monthly averages enter the rejected model only. Consult [Cboe’s terms, section 2](https://www.cboe.com/terms/) before downloading or reusing the series. No VIX series is distributed. |
| Federal Reserve Bank of New York | The author uses monthly means of daily SOFR as a yield assumption. The series is prepared locally. Follow the [reference-rate terms](https://www.newyorkfed.org/privacy/termsofuse), including their required notice and disclaimer, before presenting or distributing rate data. |
| National Bank of Georgia | The register identifies the source of each selected Georgian monetary, reserve and external statistic. Retain attribution under Georgia’s [Law on Official Statistics, arts. 6 and 43(6)](https://matsne.gov.ge/en/document/view/5814124). The author calculated the adjustments and simulations. |
| Geostat | National CPI relatives and the author’s weighted 2024 household spending and transfer means. Credit Geostat under its [terms of use](https://www.geostat.ge/index.php/en/page/monacemta-gamoyenebis-pirobebi). The ZIP contains no individual responses. |
| International Monetary Fund | Member Financial Data provide scheduled and paid principal for seven three-month windows. The author selected principal, excluded receipts and expressed totals in SDR millions. Preserve IMF attribution, links and transformation notes. See [IMF data terms](https://www.imf.org/en/about/copyright-and-terms) for commercial reuse. |
| World Bank | [World Development Indicators](https://data.worldbank.org/indicator/NY.GDP.MKTP.CD?locations=GE), current USD GDP, and [Quarterly External Debt Statistics SDDS](https://datacatalog.worldbank.org/search/dataset/0037740/quarterly-external-debt-statistics-sdds), total principal less direct investment. Retain source credit and the [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and [World Bank terms](https://data.worldbank.org/summary-terms-of-use) with adapted data. |
| Federal Reserve Board | The author calculated log changes in monthly averages of the H.10 broad dollar index. Cite the Board under its [website policy](https://www.federalreserve.gov/disclaimer.htm). |
| Ministry of Finance of Georgia and cited studies | The [notes](code/README.md) and paper identify bond terms, GDP figures and calibration parameters. The package includes numerical facts and the author’s calculations. No prospectus, publication or provider workbook is included. |

The run starts with processed observations and weighted survey aggregates. Repeating source acquisition, workbook extraction or household weighting requires separate access to the original vintages. See [acquisition](https://github.com/NikolozOniani/GeorgianNationalBank/blob/8050e98692cc615292c9120b056d9c662badd1cc/replication/ACQUISITION.md), [annual accounts](https://github.com/NikolozOniani/GeorgianNationalBank/blob/8050e98692cc615292c9120b056d9c662badd1cc/replication/R1.md) and [survey extraction](https://github.com/NikolozOniani/GeorgianNationalBank/blob/8050e98692cc615292c9120b056d9c662badd1cc/reports/r5_2026_11_13/README.md#reproduction). The package excludes raw files and household microdata. Third-party terms apply. The reproducibility checks do not establish redistribution rights or causal identification.
