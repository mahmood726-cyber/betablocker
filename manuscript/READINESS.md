# Publication readiness, 6 December 2026

**Decision: HOLD for submission.** The repaired project supports an exploratory aggregate reanalysis. It has not yet earned the claim of a submission-ready flagship paper.

## Ranked unresolved items

| Priority | Item | Evidence required to close |
| --- | --- | --- |
| 1 | Accepted-manuscript provenance and pooled REML reproduction difference | Publisher Figure 2 indexed text agrees; obtain final bytes, supplement/SAP and exact HR/SE inputs; document estimator differences without assuming an original-paper error |
| 2 | Independent source verification | Second human extraction of all five rows, endpoint/population definitions and source version, with signed reconciliation |
| 3 | Distinct scientific contribution | Full comparison with 2026 fragility, Bayesian, reconstructed-IPD and trial-sequential publications; explain exactly what this study adds |
| 4 | Clinical threshold interpretation | Clinical justification or transparent exploratory framing; no claim that 10% or 20% margins are validated |
| 5 | Independent statistical review | Cross-package results and reviewer assessment of model choice, few-trial uncertainty and claims |
| 6 | Journal submission material | Author-confirmed authorship, contributions, disclosures/funding, AI-use statement, independent editor handling where relevant, final manuscript and peer review |

## Completed repairs

Replaced unreferenced defaults with exact arm denominators and harmonised trial counts/HRs; removed fixed-input pseudo-fragility and frequentist probability snapping; separated HR from RR; removed unseeded MCMC for a fixed-tau normal model; added estimated heterogeneity, HKSJ/mKH and integrated Bayesian sensitivity analyses; rebuilt the explorer around shared functions; added deterministic results, figures, retrospective plan, provenance and regression tests.

Tests are evidence of software behaviour; they do not establish correct source data, clinical validity or publication quality. Python and Node tests were executed locally. The R cross-package validation execution status is recorded in the associated pull request/CI or validation receipt; the presence of an R script alone does not count as a completed check.

## Novelty check conducted so far

Bounded web discovery on 6 December 2026 identified:

- Kristensen et al. BBTC five-trial IPD study, DOI 10.1056/NEJMoa2512686. Already harmonises this population/endpoint and reports conventional sensitivity analyses.
- Zuin et al. *Fragility of contemporary evidence*, DOI 10.1016/j.ahjo.2026.100810; PMID 42306649. A fragility-only new article would overlap substantially.
- *Beta-blocker therapy after MI with preserved LVEF: a systematic review and Bayesian meta-analysis with time-to-event reconstruction*, PMID 41586336. Bayesian methods alone are not a novel contribution.
- *Beta-Blockers After MI Without Reduced EF: a Meta-Analysis of Kaplan–Meier Reconstructed IPD*, PMID 41714516.
- *Beta-Blockers After MI With Preserved and Mildly Reduced EF: a Meta-Analysis With Trial Sequential Analysis*, PMID 42310876.

Primary publication abstracts and the BBTC accepted manuscript were checked; complete full-text comparative appraisal of every competing paper remains open. No claim of being the first, largest or definitive analysis is supported.

## PMC context

[NLM evaluates journals comprehensively](https://pmc.ncbi.nlm.nih.gov/pub/journalselect/), including scientific rigor, reproducible methods, justified study aims, appropriate conclusions and editorial independence. Completing this paper cannot guarantee journal selection. It should contribute evidence of those standards only after the outstanding items are resolved.
