# Temporary plan for the paper replication package

**Goal for v1.0.0.** After setup, `python replicate.py` reproduces the paper’s calculations offline from processed inputs. Keep this plan outside the ZIP. Remove it and its README link once the release is documented.

**[Release candidate 1.0.0-rc.2](package/manifest.json)** · 14 December 2026. Seven of eight steps are complete (87.5 percent, equal weight per step). The [23 calculation groups](RESULT_MAP.md) cover Sections 1–6 of the pinned paper. **Hold publication until Appendices A–D are complete.** The candidate covers no appendix results.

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
- [x] **2. Select inputs.** The [register](package/data/sources.csv) maps 40 source IDs to 48 uses. The [source review](package/README.md#source-access-and-attribution) distinguishes processed extracts, cited parameters and two locally prepared series. The ZIP excludes VIX, SOFR and household records. Section 3.5 uses corrected 2024 group means. Nineteen source IDs lack original retrieval timestamps. Keep their hashes and leave the dates blank. See [acquisition](ACQUISITION.md), [annual accounts](R1.md) and [survey extraction](../reports/r5_2026_11_13/README.md#reproduction).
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

- [x] **7. Test the ZIP.** A fresh Python 3.12.16 environment installed the pinned dependencies from PyPI. Both provider downloads and saved-file setup matched the original 1,728 closes and 436 rates. Two offline runs from the extracted ZIP reproduced all eight outputs byte for byte. The [archive tests](../tests/test_paper_package.py) cover all 64 table entries, both figures, 21 monthly rows, changed inputs and missing benchmarks.
- [ ] **8. Release.** Publication and the manuscript citation are on hold by the author’s instruction. The [archive verifier](verify_package.py) checks the candidate against the pinned paper.

  1. Complete Appendices A–D. Use the [appendix coverage map](RESULT_MAP.md#planned-appendix-coverage) to identify additional results, inputs and tests. Recheck source terms for additions.
  2. Pin the completed manuscript revision, update the version and rebuild. Repeat [repository and archive checks](README.md#working-paper-package) on the exact 1.0.0 files.
  3. Attach the ZIP and its SHA-256 file to the GitHub release. Verify the downloaded files against the release checkout. Cite the public version in the paper, then remove this temporary plan and its links.
