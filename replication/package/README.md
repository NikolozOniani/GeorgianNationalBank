# Replication package

**The Economics of Reserve Accumulation in Georgia: An Independent Assessment of Costs, Benefits, and Optimal Reserve Adequacy**

Nikoloz Oniani

**Development preview 1.0.0-dev.2** · [Paper](https://github.com/NikolozOniani/GeorgianNationalBank/blob/8050e98692cc615292c9120b056d9c662badd1cc/manuscript/PAPER.md) · [Exhibit coverage](output/exhibits.csv)

This preview reproduces both panels of Table 1 from 26 processed observations. The remaining tables, figures and text results are pending.

## Run offline

Use Python 3.12. This preview needs no third-party packages. From the unpacked directory run

```sh
python replicate.py --check
python replicate.py --table 1
```

The first command checks the environment and file hashes. The second repeats those checks, recomputes Table 1 and checks the unrounded amounts against the [accounting benchmarks](output/table1.csv). The 2025 net flow appears in both panels, so 15 distinct comparisons cover 16 entries.

Each successful run creates a separate directory under `results/` with `table1.md` and unrounded `table1.csv`. A failed comparison returns a nonzero exit status. The command without arguments is reserved for full replication. Each of two offline tests took under one second on Python 3.12.16.

## Data and scope

The [calculation notes](code/README.md) define the inputs and accounting conventions. The [source register](data/sources.csv) gives National Bank of Georgia source locations, retrieval times and SHA-256 hashes of the original files. Retrieval times identify the versions used in the paper. They need not coincide with the first publication dates.

This run uses processed observations. To check the original workbooks and annual report separately, obtain the versions matching the source hashes and follow the [source instructions](https://github.com/NikolozOniani/GeorgianNationalBank/blob/8050e98692cc615292c9120b056d9c662badd1cc/replication/R1.md). The ZIP excludes the original files. A provider may have revised a file since retrieval.
