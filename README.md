# Beta-blocker evidence: reproducibility and equivalence thresholds

**Status: author-review research draft, revised 6 December 2026.**

This reproducibility case study audits a closed, harmonised five-trial display for beta-blocker initiation after MI with LVEF ≥50%. It uses Figure 2 of the BBTC manuscript, DOI [10.1056/NEJMoa2512686](https://doi.org/10.1056/NEJMoa2512686). It does not claim a new systematic search, original IPD access or exact replication of the original participant-level fit.

The contribution combines a conditional analytic bound on rounded reported uncertainty with explicit precision/margin diagnostics. The full validation receipt distinguishes implementation checks, source checks and human scientific review.

## Paper and review records

- [Main manuscript](manuscript/DRAFT.md) and [supplement](manuscript/SUPPLEMENT.md)
- [Word manuscript](artifacts/Beta_Blocker_Manuscript_2026-12-06.docx) and [PDF manuscript](artifacts/Beta_Blocker_Manuscript_2026-12-06.pdf)
- [Word supplement](artifacts/Beta_Blocker_Supplement_2026-12-06.docx) and [PDF supplement](artifacts/Beta_Blocker_Supplement_2026-12-06.pdf)
- [Source provenance](data/PROVENANCE.md) and [35-field extraction receipt](results/source_verification.json)
- [Original retrospective plan](manuscript/ANALYSIS_PLAN.md) and [retrospective amendment 2](manuscript/ANALYSIS_PLAN_AMENDMENT_2.md)
- [Closest-comparator appraisal](manuscript/NOVELTY.md), [readiness assessment](manuscript/READINESS.md) and [author-review record](manuscript/AUTHOR_REVIEW.md)
- [Validation receipt](results/VALIDATION.md) and [machine-readable results](results/analysis.json)

## Reproduce the analysis

Python 3.12 and Node 22+:

```sh
python -m pip install -r requirements.txt
python analysis/reanalyse.py
python analysis/build_manuscript.py
python analysis/build_supplement.py
python -m unittest discover -s tests -v
node tests.js
```

The canonical extraction is `data/trials.csv`. The analysis generates `data.js`, all result tables and both figures. No inferred 1:1 arm split is used. Changes to PDF creation-date metadata may occur between otherwise identical figure builds.

Independent package comparisons require R, metafor and bayesmeta:

```sh
Rscript analysis/validate_metafor.R
Rscript analysis/validate_bayesmeta.R
```

The GitHub Actions workflow installs those packages, reproduces the calculations and executes the Python, JavaScript, R and browser checks. The validation receipt links actual successful runs; script presence alone is not evidence of execution. The R checks compare frequentist estimates/intervals/heterogeneity and Bayesian quantiles, probabilities, mean-effect minimum margins and prediction across the reported prior combinations.

Optional source verification requires PyMuPDF 1.26.6 and a separately downloaded source PDF matching the pinned SHA256:

```sh
python analysis/verify_source.py --pdf /path/to/NEJMoa2512686_accepted.pdf
```

Optional document export requires python-docx 1.2.0:

```sh
python analysis/export_documents.py
```

The Word files use editable text/tables, native sub/superscripts and external hyperlinks. PDFs can be exported from Word or LibreOffice. Rendered pages were inspected before inclusion in this review package.

## Models and interpretation

Primary effects are reported time-to-event HRs. The pipeline fits common-effect and REML models, ordinary HKSJ and modified Knapp–Hartung intervals, and Bayesian normal-normal models integrating uncertainty in heterogeneity. It reports leave-one-out results, threshold probabilities, predictive uncertainty, prior sensitivity and minimum symmetric margins supported by each fitted distribution.

The 5%, 10% and 20% HR thresholds are illustrative, retrospective and not validated clinical-equivalence margins. The minimum supported margins measure precision; they do not determine what clinicians should accept. Prediction concerns a new exchangeable trial's true effect, not an individual patient's outcome.

Crude count RRs and one-trial count reclassification thresholds are secondary descriptive calculations. They ignore censoring and are not survival fragility indices. They do not estimate symptoms or adverse events outside the harmonised composite.

The analytic rounding bound is conditional on a conventional inverse-variance normal model and the reported heterogeneity applying to the same five effects. It identifies an incompatibility under those assumptions. Exact source estimator/inputs/SAP are needed to establish the cause; no coding error in the original IPD analysis is asserted.

## Browser explorer

Open `index.html` with `engine.js`, `data.js` and `results/` alongside it. Calculation is local and needs no network. Publication links require network access. The explorer pools selected published HRs or crude RRs conditional on user-selected fixed tau; it does not integrate heterogeneity uncertainty. Use the Python pipeline for manuscript models.

The former placeholder data, trial-independent fragility curve, HR/RR mislabelling, arbitrary fixed-tau MCMC and probability snapping were removed. The browser and Node tests share one calculation engine. Headless CI smoke checks exercise HR/RR selection, tau changes, empty selection/restoration, mobile overflow, image loading and JavaScript errors.

## Author review and rights

Independent human extraction sign-off, statistical/clinical review, author details/declarations and independent editorial handling remain necessary. Two comparator reports were accessible only through primary abstracts, so no universal novelty claim is made. This review draft does not certify a flagship article or guarantee PMC journal selection.

MIT applies to this repository's code. Source publications retain their own terms; third-party full-text PDFs and figure screenshots are not redistributed.
