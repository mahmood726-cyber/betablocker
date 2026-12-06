# Beta-blocker post-MI reanalysis

**Publication status: exploratory research draft; HOLD for submission.**

This project now uses five harmonised trial rows for beta-blocker initiation after MI in patients with LVEF ≥50%. The input is Figure 2 of the BBTC accepted manuscript, DOI [10.1056/NEJMoa2512686](https://doi.org/10.1056/NEJMoa2512686). It is an aggregate reanalysis of that published dataset, not a new IPD analysis or an updated systematic review.

The original placeholder defaults, trial-independent fragility curve, HR/RR mislabelling and hard-coded probability snapping are retired. The former tests passed while those scientific problems remained. Passing tests is not source verification or clinical validation.

## Read first

- [Research manuscript draft](manuscript/DRAFT.md)
- [Ranked submission blockers and novelty appraisal](manuscript/READINESS.md)
- [Source provenance, endpoint definitions and unresolved reproduction difference](data/PROVENANCE.md)
- [Retrospective analysis plan](manuscript/ANALYSIS_PLAN.md)
- [Machine-readable results](results/analysis.json)

## Reproduce

Python 3.12 and Node 22+:

```sh
python -m pip install -r requirements.txt
python analysis/reanalyse.py
python analysis/build_manuscript.py
python -m unittest discover -s tests -v
node tests.js
```

Independent frequentist package comparison, when R and metafor are installed:

```sh
Rscript analysis/validate_metafor.R
```

CI reproduces the analysis and executes Python, Node and R/metafor checks. Check the actual workflow conclusion before claiming validation passed. Fixed model outputs should agree within numerical tolerances; the receipt records software versions and the input SHA256. Figure PDF metadata can differ between builds even when plotted values agree.

## Analysis

Time-to-event HRs are the primary effect measure. The pipeline estimates common-effect and REML models, ordinary HKSJ and modified Knapp–Hartung intervals, and Bayesian normal-normal models integrating uncertainty in heterogeneity. It reports exploratory threshold probabilities, equivalence checks, predictive uncertainty, leave-one-out results, crude-RR sensitivity, bounded printed-value perturbations and one-trial count reclassification thresholds.

The latter are descriptive RR perturbations, not a survival fragility index. They cannot turn bradycardia or fatigue into death/MI/HF events. No clinical equivalence margin has been validated and no confirmatory claim is made.

## Browser explorer

Open `index.html` locally with `engine.js`, `data.js` and `results/` alongside it. No install or network is required for calculation. Links to publications require network access. The explorer pools the selected published HRs or crude RRs conditional on a user-selected fixed tau. It explicitly excludes heterogeneity uncertainty; use the Python pipeline for manuscript models. The browser and Node tests use the same engine functions; there is no separate worker implementation.

`data/trials.csv` is the canonical extraction. `data.js` is generated from it by the Python script and is not edited by hand. Exact arm denominators are required; no 1:1 split is inferred.

## What still prevents submission

The accepted-manuscript wrapper and the labelled two-stage REML output require reconciliation against the final source and exact inputs. Independent human extraction, clinical interpretation of thresholds, full novelty review and external statistical review remain open. See the ranked readiness record. This project should not be described as a completed flagship paper or as guaranteeing PMC journal selection.

MIT applies to this repository's code. Source articles retain their own terms; no third-party full-text PDFs or figure screenshots are redistributed here.

## December follow-up

The paper is now a reproducibility case study, with an analytic rounding certificate and minimum-margin diagnostics. See the retrospective amendment, closest-comparator appraisal and author-review record in `manuscript/`. `analysis/verify_source.py --pdf /path/to/source.pdf` (PyMuPDF required) checks all 35 numerical fields directly against the pinned source. Bayesian cross-package validation is available through `Rscript analysis/validate_bayesmeta.R`; CI installs bayesmeta in a writable user library. The browser smoke script runs in CI against a local file and does not use a personal browser session.
