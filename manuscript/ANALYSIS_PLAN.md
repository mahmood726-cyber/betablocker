# Retrospective analysis plan, version 1

Date: 6 December 2026. This plan was written after the source results and preliminary aggregate calculations were known. It is not a prospective protocol or a registered systematic review.

## Question and scope

For five harmonised trials of beta-blocker initiation shortly after MI in patients with LVEF ≥50% and no other indication, how do uncertainty models and explicit effect-size thresholds change the interpretation of a nonsignificant composite endpoint?

Use the closed five-trial dataset in Figure 2 of the BBTC report. Primary endpoint: first death, MI or HF as harmonised by that collaboration. Do not combine original trial primary composites, EF 40–49%, withdrawal trials or observational studies. No new systematic search, IPD acquisition, risk-of-bias adjudication or GRADE assessment is claimed.

## Models

1. Reconstruct log HR = log(printed HR) and SE = [log(upper CI) − log(lower CI)] / [2 × 1.959963984540054].
2. Common-effect inverse-variance pooling is a reproduction comparator.
3. Estimate tau² using the intercept-only REML restricted log likelihood with a boundary at zero. Report normal intervals, ordinary HKSJ t intervals (4 degrees of freedom) and modified Knapp–Hartung (mKH) intervals. Primary conservative sensitivity: mKH, using max(1,q), where q = Σw(y−mu)²/(k−1). This choice was made after seeing these data and is not an externally validated optimal model for this clinical question.
4. Bayesian normal-normal hierarchy: y_i ~ N(theta_i,v_i), theta_i ~ N(mu,tau²), mu ~ N(0,1²), tau ~ half-normal(s), s=0.10, 0.20, 0.50. None is called noninformative. Report all three, with 0.20 used as the display reference. Integrate mu analytically and tau numerically. Use median HR and equal-tailed 95% CrI. Prediction integrates uncertainty in mu and tau for a new exchangeable trial's true effect, not for an individual patient or observed future estimate.

## Thresholds and multiplicity

Report HR below/inside/above 0.95–1.05, 0.90–1.10, 0.80–1.20. These are exploratory interpretive thresholds, not validated minimal important differences. No threshold is selected to manufacture equivalence. Frequentist equivalence uses two one-sided tests at alpha=.05, equivalent to checking whether the 90% model interval lies strictly inside the chosen bounds. No multiplicity-controlled confirmatory claims are made. A 95% probability of HR<1 differs from a 95% probability of clinically important benefit and from demonstrated equivalence.

## Sensitivity and validation

- Leave each trial out in turn, reestimating tau² and mKH uncertainty.
- Reconstruct crude count RRs, with actual arm denominators. These ignore follow-up and censoring and cannot replace HRs.
- Describe single-trial, single-arm non-event-to-composite-event reclassification tipping thresholds under a common-effect log RR Wald 95% interval, reestimating weights each step. These are count perturbations, not a time-to-event fragility index; they provide no information about symptom harms such as fatigue or bradycardia.
- Perturb all printed HR/CI values independently within ±0.005 for 1000 seeded draws. Report as a bounded simulation, not exhaustive optimisation or uncertainty propagation from a measurement model.
- Verify closed-form cases, data dependence, direction reversal, source totals, zero-cell handling, shared JS/Python outputs, REML score equation and Bayesian adaptive quadrature. Independently compare frequentist models with R metafor via `validate_metafor.R`. Report actual execution status.
- Check Bayesian CDF convergence on a denser grid and doubled domain. Do not run MCMC when deterministic integration is available.

## Publication requirements

Resolve source-version and pooled-result reproduction differences, obtain independent human extraction and statistical review, complete a targeted novelty comparison, and justify the chosen scope and clinical relevance. If a full updated systematic review is pursued, first add a new dated protocol amendment, reproducible database/registry searches, screening and outcome-level risk-of-bias assessments. Do not describe this closed-source reanalysis as that review.
