# Temporary plan for the paper replication package

**Goal for v1.0.0.** After setup, `python replicate.py` reproduces the paper’s calculations offline from processed inputs. Keep this plan outside the ZIP. Remove it and its README link once the release is documented.

**Current preview [1.0.0-dev.3](package/manifest.json).** Six of eight steps are complete (75 percent, equal weight per step). All [23 calculation groups](RESULT_MAP.md) in the pinned paper run with `python replicate.py` after [setup](package/README.md). This count excludes quoted source facts and future appendix additions. The two open steps are the source review and formal publication.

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
- [ ] **2. Select inputs.** The [source register](package/data/sources.csv) covers the processed inputs for all five exhibits and supporting calculations. Before release, check redistribution terms for each third-party extract and document any access restrictions or required substitutions. Original retrieval timestamps are missing for the IMF payment records and certain publications, historical policy decisions, CPI and survey files. Retain the source hashes and distinguish unknown dates from publication dates. Document [original files](ACQUISITION.md), [annual accounts](R1.md) and [survey extraction](../reports/r5_2026_11_13/README.md#reproduction) separately. Limit survey inputs for Section 3.5 to the relevant 2024 household aggregates.
- [x] **3. Reproduce Table 1.** Select 21 intervention months (January 2025–September 2026), the December 2024 and December 2025 reserve stocks and the 2025 reserve transaction total (row 39 of `bop_bpm6.csv`) from the [episode extracts](../data/derived/episode_2026_11_09/). Add the two [approximate government flows](../reports/r1_2026_11_10/annual_report_observations.csv). Adapt the [accounting routines](../src/r1_accounts.py) to use these 26 records and check all 16 displayed values.
- [x] **4. Generate the remaining exhibits.** The standalone routines use package inputs and freshly calculated results. Benchmarks enter only after calculation.

| Exhibit | Calculations to retain |
|---|---|
| Figure 1 | [Observed and simulated rates](../src/r3_policy_feedback.py), [monthly purchase bounds](../src/r7_synthesis.py) and [plot](plot_lari_paths.py) |
| Figure 2 | [Liquidity](../src/r7_liquidity.py), [monthly shortfalls](../src/r7_frontier.py), [joint stress](audit_study_2026_11_25.py) and [plot](plot_september_coverage.py) |
| Table 2 | [Three purchase schedules](audit_study_2026_11_25.py) ending at USD 5 billion |
| Table 3 | [Financing and insurance](../src/r7_synthesis.py) and [marginal break-even risks](../src/r7_frontier.py) |

- [x] **5. Verify additional text results.** Cover gold valuation, auction matching, regressions and standard errors, the [rejected model](R3_REOPEN.md) (199 refits, seed `20261116`), sensitivity tests, household incidence, historical payments, the IMF comparison and bond pricing. Distinguish observations, accounting identities, estimates, calibrated assumptions and simulations. Flag unidentified quantities.
- [x] **6. Finish the runner.** The default command checks file integrity and dependencies, recalculates results, compares them before manuscript rounding and writes to a new directory. `--check` verifies setup and `--table 1` retains the standard-library accounting run.

## Test and release

- [x] **7. Test the ZIP.** The [archive tests](../tests/test_paper_package.py) exercise the build, all 64 displayed table entries, both figures, the 21 monthly rows, missing benchmarks and changed inputs. Two runs outside the checkout with socket access blocked produced identical copies of all eight output files. The fresh Python 3.12 environment used locally repackaged dependencies. Test installation from the intended distribution channel again at release.
- [ ] **8. Release.** Record the tested environment, runtime and source access limits. Test the final `1.0.0` ZIP, attach it and its SHA-256 checksum to the GitHub release and cite the version in the paper.
