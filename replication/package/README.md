# Replication package

**The Economics of Reserve Accumulation in Georgia: An Independent Assessment of Costs, Benefits, and Optimal Reserve Adequacy**

Nikoloz Oniani

**Development preview 1.0.0-dev.3** · [Paper](https://github.com/NikolozOniani/GeorgianNationalBank/blob/8050e98692cc615292c9120b056d9c662badd1cc/manuscript/PAPER.md) · [Exhibit coverage](output/exhibits.csv)

Run the three tables, two figures and supporting calculations from processed data. This preview covers the linked manuscript revision. Redistribution review and formal release remain open.

## Setup and run

Use Python 3.12 in a fresh virtual environment. From the unpacked directory, install the packages once. The last two commands run offline.

```sh
python -m pip install -r requirements.txt
python replicate.py --check
python replicate.py
```

`--check` verifies the file list, SHA-256 hashes, Python version and direct dependency versions without running the analysis. For Table 1 alone, `python replicate.py --table 1` needs only Python 3.12 and its standard library.

Each successful full run creates a new `results/paper-*/` directory. It contains three Markdown tables, two SVG figures, exact accounting amounts in `table1.csv`, the monthly series in `monthly.csv` and estimates, diagnostics and conditional results in `calculations.json`. For units, methods and parameter sources see the [calculation notes](code/README.md).

The runner compares results with [accounting amounts](output/table1.csv), [monthly benchmarks](output/paths.csv) and [other numerical checks](output/checks.json) before display rounding. Table 1 uses exact decimals. The absolute tolerances are 1e−7 per monthly series and 1e−6 for other floating-point values, in the reported units. Dates and the sequence of 199 model classifications must match exactly. Missing files, altered inputs and failed comparisons return a nonzero exit status. The benchmarks never enter the calculations.

The tested Linux x86-64 environment used Python 3.12.16 and the versions in [requirements.txt](requirements.txt). A full run took about 3–4 seconds with one OpenBLAS thread. Two offline runs used a fresh environment installed from locally repackaged distributions. The repository tests compare all 64 table entries and the two rendered figures with the paper. Different font or rendering libraries can change SVG bytes.

## Source access and scope

The [source register](data/sources.csv) identifies source versions by provider, locator, observation period and original file hash. Blank retrieval dates indicate missing timestamps in the retained records, including historical IMF records, some published calibrations, policy decisions, CPI and survey files. Retrieval and first publication can differ. The package manifest hashes the packaged extracts separately.

The run starts with processed observations and weighted survey aggregates. Repeating source acquisition, workbook extraction or household weighting requires separate access to the original vintages. See [acquisition](https://github.com/NikolozOniani/GeorgianNationalBank/blob/8050e98692cc615292c9120b056d9c662badd1cc/replication/ACQUISITION.md), [annual accounts](https://github.com/NikolozOniani/GeorgianNationalBank/blob/8050e98692cc615292c9120b056d9c662badd1cc/replication/R1.md) and [survey extraction](https://github.com/NikolozOniani/GeorgianNationalBank/blob/8050e98692cc615292c9120b056d9c662badd1cc/reports/r5_2026_11_13/README.md#reproduction). This preview excludes raw files and household microdata. Third-party terms apply. The reproducibility checks do not establish redistribution rights or causal identification.
