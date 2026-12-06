# Validation receipt, 6 December 2026

## Executed checks

The complete suite passed at commit `9187024278cdb396bc6ad0a65a66b0012d1afa91` in [GitHub Actions run 47625906310](https://github.com/mahmood726-cyber/betablocker/actions/runs/47625906310), job `146007172197`. Later document-editing and packaging changes do not change the inferential models.

| Check | Executed result | Scope |
| --- | --- | --- |
| Python tests | 15 passed locally and in Actions | Analytic reference case; source totals/deduplication; t-reference HKSJ; independently expressed REML score root; direction/permutation; data dependence; count-RR/zero-cell convention; adaptive Bayesian integration; prior and predictive partitions; all heterogeneity-prior grid convergence; minimum margins; invalid finite/shape inputs; rounding inequality over admissible draws; count first-crossing and arm preservation |
| JavaScript tests | 17 passed locally and in Actions | Exact denominators, validation/rejection paths, HR/RR separation, cross-language common-effect agreement, conditional normal probabilities, data/tau/selection dependence |
| R/metafor 4.8.0 | All four models passed | Common-effect, REML-z, ordinary HKSJ and modified KH points, intervals and tau²; tolerance 1e-5 on log effects/limits and tau² |
| R/bayesmeta 3.5 | All six unique prior combinations passed | Heterogeneity scales 0.10/0.20/0.50 with mean-prior SD 1; mean-prior SD 0.20/0.50/2 at heterogeneity scale 0.20. Median, central 95% credible interval, P(HR<1), P(0.90<HR<1.10), minimum symmetric mean-effect 95% margin and central 95% new-trial true-effect prediction; tolerance 1e-4 on log quantiles or absolute probabilities/margins |
| Headless Chromium / Playwright 1.62.0 | Smoke checks passed in Actions | HR/RR selector, tau change, empty selection, restoration, width 390 overflow, loaded image and absence of JavaScript errors; local-file explorer, no personal browser session |
| Pinned source PDF verification | All 35 numerical fields agree | Separate PDF-coordinate extraction script, exact source hash, five rows × seven fields; receipt in source_verification.json |

The Bayesian reference package is a separately maintained implementation. It is independent of the custom Python quadrature, but these checks are not independent human statistical review. Domain/step convergence and adaptive quadrature provide additional numerical checks.

Both analysis figures were visually inspected. The Word manuscript and supplement were rendered to PDF; every page was inspected, including tables, mathematical notation, figures, references and page boundaries. The artifact manifest records file fingerprints.

## Infrastructure history

Earlier follow-up runs failed during R dependency installation or workflow configuration. Those failures were corrected with a writable R user library and the packaged mvtnorm dependency, then superseded by the complete successful run above. The browser download failed locally, but the actual headless browser checks subsequently passed in Actions. Local browser execution and manual browser visual review are not claimed.

The initial rebuilt suite had 11 Python tests plus 17 JavaScript tests and R/metafor agreement. The completed suite above adds the rounding/margin/input tests, six-prior R/bayesmeta comparisons and browser execution; it supersedes the earlier receipt.

## Scientific limits

Numerical validation does not establish clinical validity, completeness of a systematic search or an original-paper error. Source checks used two institutional manuscript copies and publisher PDF indexed text; all five numerical rows agreed. The canonical PDF wrapper mismatch is documented. No authenticated final publisher PDF bytes, supplement/SAP, original IPD or unrounded fitted-model inputs were obtained.

No independent human extraction sign-off, external scientific peer review or author approval has occurred. The conditional rounding bound does not identify the source estimator or explain the cause of the reproduction difference. Clinical thresholds were chosen retrospectively and are not validated clinical equivalence margins. These limits remain explicit in the manuscript and author-review record.
