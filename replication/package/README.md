# Replication package

**The Economics of Reserve Accumulation in Georgia: An Independent Assessment of Costs, Benefits, and Optimal Reserve Adequacy**

Nikoloz Oniani

**Development version.** This package checks the local environment. The processed data, analysis routines and reference results are pending. The [manifest](manifest.json) records the version and file list.

## Set up the environment

Use Python 3.12. From this directory, run the following commands on macOS or Linux.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python replicate.py --check
```

On Windows, create the environment with `py -3.12 -m venv .venv` and use `.venv\Scripts\python.exe` for the last two commands.

The check verifies the package layout, Python version and [initial dependencies](requirements.txt). It performs no numerical replication.

## Package contents

| Component | Purpose |
|---|---|
| [Data](data/sources.csv) | Register of processed inputs, source vintages and access instructions |
| [Code](code/README.md) | Calculation and comparison procedures |
| [Output](output/exhibits.csv) | Inventory of the three tables and two figures in the paper |
