# Temporary work plan for the paper replication package

**Target for v1.0.0.** A reader can unpack the ZIP, install the documented environment and run `python replicate.py` offline to reproduce the paper’s calculations from processed inputs. Reconstructing those inputs from original sources is a separate, documented exercise.

**Current state.** [Version 1.0.0-dev.1](package/manifest.json) checks setup only. The [source register](package/data/sources.csv) has headers only and all five [exhibits](package/output/exhibits.csv) are pending. Keep this checklist outside the ZIP. Remove it and its link from the replication README when the release instructions and verification record cover the completed work.

## Working setup

Work in [replication/package](package/README.md). Follow its Python 3.12 setup instructions, activate the virtual environment and run these commands from the repository root.

```sh
python replication/package/replicate.py --check
python replication/build_package.py
```

Add each required file to `manifest.json` as it is introduced. Inspect the resulting preview in `replication/local-results/`. Increment the development version when sharing a new preview.

## What belongs in the ZIP

| Component | Required contents |
|---|---|
| `README.md` | Paper version, setup and run commands, expected runtime, output locations, source access and any limits on reproduction |
| `manifest.json` | Package version, manuscript commit and explicit file list with SHA-256 hashes of the payload |
| `requirements.txt` | Tested Python 3.12 dependencies for the offline run |
| `data/` | Minimum processed inputs, variable definitions, units, observation dates, source vintages, hashes and retrieval instructions |
| `code/` | Routines for accounting, estimation, simulation, tables, figures and comparisons, with calibration sources and random seeds |
| `replicate.py` | Setup check and one command to run the calculations and report discrepancies |
| `output/` | Exhibit index, reference tables, plotted series, figures and reference values for results reported only in the text |

Keep the archive, development notes, raw downloads, local environments and previous runs outside the ZIP. Include a file only when a calculation, verification or reader instruction requires it.

## Build sequence

- [ ] **1. Map each result to its inputs.** Pin the [manuscript](../manuscript/PAPER.md) revision. For each panel and quantitative claim, record its section, source or input IDs, routine, output, units, rounding and test. Distinguish observations, accounting identities, estimates, calibrated assumptions and conditional simulations. Give source locators for published comparisons. Flag unidentified quantities explicitly. Extend the map as [Appendices A–D](../manuscript/STRUCTURE.md#exhibits-and-supporting-material) are written.
- [ ] **2. Prepare the inputs.** Trace each calculation back to the smallest usable extracts. Check redistribution terms and record provenance in `data/sources.csv`. Preserve original hashes separately from extract hashes. Document [provider files](ACQUISITION.md), [annual accounts](R1.md) and [Geostat survey and CPI inputs](../reports/r5_2026_11_13/README.md#reproduction). Keep the survey extraction environment separate. Record any historical version that cannot be recovered.
- [ ] **3. Start with Table 1.** Use `intervention_monthly.csv`, `reserve_stocks_monthly.csv` and `bop_bpm6.csv` from the [episode extracts](../data/derived/episode_2026_11_09/) with the [annual report observations](../reports/r1_2026_11_10/annual_report_observations.csv). Adapt the [accounting routines](../src/r1_accounts.py) to recompute the monthly gross flow bounds and the 2025 stock–flow reconciliation. Preserve approximate government flows. Connect both panels to `replicate.py` and verify all 16 displayed values in an unpacked preview. Report the other exhibits as pending.
- [ ] **4. Add the remaining exhibits in dependency order.** Adapt the existing routines below to package-relative paths. Pass freshly computed intermediate results to later calculations. Use reference outputs only for comparison.

| Exhibit | Existing routines | What to verify |
|---|---|---|
| Figure 1 | [Policy feedback](../src/r3_policy_feedback.py), [monthly accounts](../src/r7_synthesis.py), [plot](plot_lari_paths.py) | Observed exchange rates, three simulated paths and monthly purchase bounds |
| Figure 2 | [Liquidity](../src/r7_liquidity.py), [policy comparisons](../src/r7_frontier.py), [joint stress](audit_study_2026_11_25.py), [plot](plot_september_coverage.py) | September thresholds and shortfalls at each earlier month-end |
| Table 2 | [Timing calculations](audit_study_2026_11_25.py) | Three purchase schedules ending at the same USD 5 billion stock, with interest, exchange rates and shortfall counts |
| Table 3 | [Funding and insurance](../src/r7_synthesis.py), [marginal costs](../src/r7_frontier.py) | Financing alternatives and separate break-even risks relative to suspension and to the USD 5 billion policy |

- [ ] **5. Check results reported in the text.** Cover auction matching, regression estimates and standard errors, the [rejected model](R3_REOPEN.md) with 199 refits and seed `20261116`, exchange-rate sensitivities, household incidence, historical payment tests, the IMF comparison and bond pricing. Reconcile headline numbers in the introduction and conclusion with the same outputs.
- [ ] **6. Finish the runner.** Retain `--check` for setup. Write each run to a clean working directory. Fail on missing or changed inputs, skipped calculations or results outside documented tolerances. Compare unrounded results before applying the paper’s display conventions.

## Test and release

- [ ] **7. Test the ZIP independently.** Run `python replication/check_repository.py` and `python replication/build_package.py` from the repository root. Unpack the ZIP outside the checkout. Follow the [setup instructions](package/README.md) in a fresh environment, then run `python replicate.py` twice without network access or local source caches. Check all 64 current table entries, both figures and underlying series, and every mapped text result. Confirm that a changed input triggers failure. Record versions, runtime, discrepancies and any unverified source reconstruction.
- [ ] **8. Prepare the release.** Resolve discrepancies, update the reader instructions and rebuild with version `1.0.0`. Repeat the clean test on the exact ZIP. Attach that file and its SHA-256 checksum to the matching GitHub release. Cite the permanent version in the manuscript’s availability statement and describe any separate access requirements.
