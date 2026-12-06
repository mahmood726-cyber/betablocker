# Validation receipt, 6 December 2026

## Executed scientific checks

- 11 Python test cases passed locally and in GitHub Actions: source totals/deduplication, analytic equal-effect case, t reference for ordinary HKSJ, independent REML score root, arm-direction symmetry, data dependence, count-RR calculations, zero-cell convention, Bayesian adaptive integration, prior/predictive partitions and first-crossing count checks.
- 17 Node tests passed locally and in GitHub Actions, including cross-language common-effect HR/RR agreement and conditional-normal probability references.
- Independent R/metafor 4.8.0 comparison passed for common-effect, REML-z, ordinary HKSJ and modified KH estimates, intervals and tau² (tolerance 1e-5 on log effects/limits and tau²).
- Evidence: [successful workflow run 47622443396](https://github.com/mahmood726-cyber/betablocker/actions/runs/47622443396), commit `2911b3b202fb27afd6342c48cd8b801821e1c38f`. Job completed successfully; all four R comparisons printed PASS.
- A subsequent change halved the Bayesian quadrature step while doubling the domain, and Python/Node checks were rerun locally. No inferential model changed. The completed analysis/manuscript commit `5d15d8b537a089622e0503b1c3834789f87cea77` then passed all Python, Node and R checks in [workflow 47622941576](https://github.com/mahmood726-cyber/betablocker/actions/runs/47622941576). Later source-cross-check wording changes do not alter the numerical models.
- Both generated analysis figures were visually inspected for layout; numerical values are generated from the same machine-readable results.

## Limits

These checks establish numerical implementation and data-binding behaviour, not correct source data or clinical validity. The Bayesian independent calculation uses a separately expressed adaptive integral rather than an independent human statistician. No external scientific review has occurred. No prospective calibration study or simulation claim is made.

The browser rendering smoke test could not run locally: no usable Chromium binary was installed, and the browser download returned HTTP 403. The shared browser engine was executed in Node. Do not claim desktop/mobile visual or end-to-end browser validation has passed.

Source Figure 2 extraction has been visually checked by the same AI assistant and reconciled to source pooled counts, but not independently extracted by a human. The final-version and published REML reproduction questions remain open in the provenance record.

Publisher PDF indexed text was subsequently accessed: all five trial rows, pooled counts and labelled REML result agreed with the accepted-manuscript extraction. Final PDF bytes, supplement/SAP and exact fitted-model inputs remain unverified.
