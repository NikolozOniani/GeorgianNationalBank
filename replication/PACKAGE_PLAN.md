# Temporary plan for the paper replication package

**Goal for v1.0.0.** After setup, `python replicate.py` reproduces the paper’s calculations offline from processed inputs. Keep this plan outside the ZIP. Remove it and its README link once the release is documented.

**Current preview [1.0.0-dev.2](package/manifest.json).** The [result map](RESULT_MAP.md) covers the current manuscript. Only Table 1 has been packaged. Run `python replicate.py --table 1` from the unpacked ZIP. The next calculation is Figure 1, beginning with its remaining inputs in step 2.

## What to include

| Component | Contents |
|---|---|
| `README.md` | Setup, run command, runtime, output locations and limits on reproduction |
| `manifest.json` | Package version, manuscript commit, file list and file hashes |
| `requirements.txt` | Dependencies used by the offline run |
| `data/` | Shared input extracts, definitions, units and [source register](package/data/sources.csv) |
| `code/` | Calculations, plots and tests, including calibration sources and random seeds |
| `replicate.py` | Setup check and single command to regenerate and compare results |
| `output/` | [Exhibit index](package/output/exhibits.csv) and compact numerical benchmarks for tables, plotted series and text |

Include a file only if a reported result, verification step or setup instruction requires it. Store each input and benchmark once. Generate formatted tables, figures and intermediate files during the run. Exclude raw downloads, extraction tools, unrelated analyses, archived reports and past runs.

## Build sequence

- [x] **1. Map results.** Pin the [paper](../manuscript/PAPER.md) revision. Map each distinct calculation to its inputs, routine, output and test. Reuse results cited in several sections. For numbers quoted from other studies, give the source locator. Add appendix calculations as they enter the paper.
- [ ] **2. Select inputs.** [Table 1 inputs](package/data/sources.csv) are complete for the processed-data run. Other inputs remain open. Keep only rows and fields used by a mapped calculation or check, including required lags, estimation samples and validation periods. Check redistribution rights. Record source IDs, dates, vintages, source hashes and access limits. Document [original files](ACQUISITION.md), [annual accounts](R1.md) and [survey extraction](../reports/r5_2026_11_13/README.md#reproduction) separately. Limit survey inputs for Section 3.5 to the relevant 2024 household aggregates.
- [x] **3. Reproduce Table 1.** Select 21 intervention months (January 2025–September 2026), the December 2024 and December 2025 reserve stocks and the 2025 reserve transaction total (row 39 of `bop_bpm6.csv`) from the [episode extracts](../data/derived/episode_2026_11_09/). Add the two [approximate government flows](../reports/r1_2026_11_10/annual_report_observations.csv). Adapt the [accounting routines](../src/r1_accounts.py) to use these 26 records and check all 16 displayed values.
- [ ] **4. Generate the remaining exhibits.** Adapt the routines below to use package files and freshly calculated results. Use benchmarks only for comparison.

| Exhibit | Calculations to retain |
|---|---|
| Figure 1 | [Observed and simulated rates](../src/r3_policy_feedback.py), [monthly purchase bounds](../src/r7_synthesis.py) and [plot](plot_lari_paths.py) |
| Figure 2 | [Liquidity](../src/r7_liquidity.py), [monthly shortfalls](../src/r7_frontier.py), [joint stress](audit_study_2026_11_25.py) and [plot](plot_september_coverage.py) |
| Table 2 | [Three purchase schedules](audit_study_2026_11_25.py) ending at USD 5 billion |
| Table 3 | [Financing and insurance](../src/r7_synthesis.py) and [marginal break-even risks](../src/r7_frontier.py) |

- [ ] **5. Verify additional text results.** Cover gold valuation, auction matching, regressions and standard errors, the [rejected model](R3_REOPEN.md) (199 refits, seed `20261116`), sensitivity tests, household incidence, historical payments, the IMF comparison and bond pricing. Distinguish observations, accounting identities, estimates, calibrated assumptions and simulations. Flag unidentified quantities.
- [ ] **6. Finish the runner.** File integrity checks and exact comparisons are active for Table 1. List required files in `manifest.json`. Retain `--check` for setup. Fail on missing or altered inputs, skipped results or discrepancies beyond documented tolerances. Compare before rounding. Write generated files to a clean directory.

## Test and release

- [ ] **7. Test the ZIP.** From the repository root run `python replication/check_repository.py` and `python replication/build_package.py`. Unpack the preview outside the checkout. Follow the [setup instructions](package/README.md) in a fresh environment. Run `python replicate.py` offline without source caches. Verify all 64 table entries, both figures and their data, and the mapped text results. Confirm that changing an input causes failure.
- [ ] **8. Release.** Record the tested environment, runtime and source access limits. Test the final `1.0.0` ZIP, attach it and its SHA-256 checksum to the GitHub release and cite the version in the paper.
