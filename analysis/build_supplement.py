from pathlib import Path
import json,csv
ROOT=Path(__file__).resolve().parents[1]
r=json.loads((ROOT/'results/analysis.json').read_text());s=json.loads((ROOT/'results/source_verification.json').read_text())
rows=list(csv.DictReader((ROOT/'data/trials.csv').open()))
data_table='\n'.join(f"| {x['trial']} | {x['events_tx']}/{x['n_tx']} | {x['events_control']}/{x['n_control']} | {float(x['hr']):.2f} ({float(x['ci_low']):.2f}–{float(x['ci_high']):.2f}) |" for x in rows)
prior_table='\n'.join(f"| {x['mu_prior_sd']:.2f} | {x['median']:.3f} ({x['low']:.3f}–{x['high']:.3f}) | {100*x['thresholds']['0.1']['within']:.1f}% |" for x in r['effect_prior_sensitivity'])
margin_table='\n'.join(f"| {x['tau_prior_scale']:.2f} | {100*x['minimum_95pct_symmetric_margin']:.1f}% | {100*x['minimum_95pct_predictive_symmetric_margin']:.1f}% |" for x in r['Bayesian_HR'])
c=r['rounding_certificate']
text=f'''# Supplementary methods and source verification

Companion to “Reported uncertainty and equivalence thresholds in post-MI beta-blocker evidence: a reproducibility case study”. Author-review version, 6 December 2026.

## S1. Closed dataset and extraction

All rows refer to the harmonised LVEF ≥50% death/MI/HF composite. They must not be substituted with whole-trial populations or original primary composites. The event counts are descriptive and cannot be converted into individual event times.

| Trial | Beta-blocker events/N | Control events/N | Published HR (95% CI) |
| --- | --- | --- | --- |
{data_table}

The pinned [31-page source](https://repisalud.isciii.es/rest/api/core/bitstreams/1af7641c-7ead-4015-8fb5-524b253065b8/content) has SHA256 {s['source_sha256']}. Figure 2 is on PDF page 30. A separately expressed script reads PDF word coordinates, identifies each horizontal trial row and compares its seven numerical fields with the canonical CSV. All {s['numerical_fields_checked']} fields agree. The receipt includes per-trial source values and the CSV fingerprint.

A [second institutional manuscript](https://repisalud.isciii.es/rest/api/core/bitstreams/b046651e-f47e-4f4a-b065-ab25ca4b480c/content), 16 pages and 680,529 bytes, has SHA256 203ea0f28180369b29e27de20ea199eeeb9f441111a63ac58f39221fdbca6638. Its correct article cover and Figure 2 on PDF page 10 were visually inspected; the numerical rows agree. Publisher PDF indexed text agrees as well. Both institutional copies are described as peer-reviewed manuscripts. No authenticated final publisher bytes, original IPD, unrounded model inputs or supplement/SAP were obtained.

These are automated extraction and AI visual checks, not independent human extraction. The original cover mismatch is documented rather than hidden. The first source remains the canonical numerical extraction because its vector text can be checked mechanically.

## S2. Analytic rounding bound

Assume that all trial 95% confidence intervals are conventional normal intervals on the log-HR scale and their printed limits are rounded to the nearest 0.01. For trial i, let L_i,U_i denote those printed limits and z=1.959963984540054. Every compatible standard error must satisfy:

SE_i ≥ [log(U_i−0.005)−log(L_i+0.005)]/(2z).

Define the square of this lower bound as v_min,i. If a common between-trial variance used for the displayed conventional inverse-variance pooling rounds to tau²=0.005 at three decimals, it must satisfy tau²≥0.0045. Each weight then satisfies w_i≤1/(v_min,i+0.0045). Consequently:

SE_pool = [Σw_i]^(−1/2) ≥ [Σ1/(v_min,i+0.0045)]^(−1/2).

This is an inequality over every point of the stated rounding boxes. It does not depend on a random search or on the printed point estimates.

The printed pooled limits 0.88 and 1.07 permit at most:

SE_pool ≤ [log(1.075)−log(0.875)]/(2z).

For these data the lower bound is {c['minimum_possible_se']:.8f}, and the upper bound from the pooled interval is {c['maximum_se_from_pooled_ci']:.8f}. They do not overlap. Solving the same monotone inequality for tau² gives an upper compatible value of {c['maximum_tau2_compatible_with_pooled_ci']:.8f}. This is below 0.0045.

Interpretation is conditional. The bound does not show that the original IPD analysis was wrong. A heterogeneity estimate from another model, a different CI construction, different trial-level inputs or additional information used in pooling could break an assumption. The source label and caption do not fully identify the implementation. This case study makes that information requirement explicit.

## S3. Data-supported margin diagnostics

For a specified frequentist model, with 90% interval (L90,U90), let delta*=max(1−L90,U90−1). An exploratory symmetric-interval TOST check at alpha 0.05 passes only when its margin delta is strictly greater than delta*. Selecting delta after seeing data cannot create a prespecified clinical-equivalence conclusion. delta* measures exclusion precision, not a minimal important clinical difference.

For each Bayesian model we instead solve P(1−delta<HR<1+delta)=0.95, once for the mean effect and once for the true effect of a new exchangeable trial. These are posterior-content diagnostics, not frequentist tests.

| Half-normal tau scale | Mean-effect 95% symmetric margin | New-trial true-effect 95% symmetric margin |
| --- | --- | --- |
{margin_table}

Prediction here concerns a true study effect and does not include the sampling error of a new observed estimate. It is not a prediction for an individual patient.

## S4. Effect-prior sensitivity

Heterogeneity prior scale is fixed at 0.20 for this table. The effect prior remains centred at log-HR 0. A more concentrated prior changes inference and is not described as noninformative.

| SD of prior on mean log-HR | Median HR (95% CrI) | P(0.90≤HR≤1.10) |
| --- | --- | --- |
{prior_table}

## S5. Reproduction and validation

The Python pipeline computes common-effect pooling, boundary-constrained REML, ordinary HKSJ and modified KH. The ordinary and modified variants both use a t reference with k−1 degrees of freedom. The modification floors the HKSJ variance multiplier at 1. A separately expressed REML score root checks the optimiser.

The Bayesian pipeline integrates the mean analytically and heterogeneity numerically. For every heterogeneity prior scale, the domain is doubled and the step halved; posterior and predictive CDFs are compared. A separately expressed adaptive QUADPACK integral checks selected probabilities. R/metafor independently checks frequentist outputs; R/bayesmeta independently checks Bayesian central quantiles, directional probability and prediction. The validation receipt records actual execution outcomes.

The exploratory one-trial count perturbations reclassify non-events into primary-composite events in one arm, keep denominators fixed and refit common-effect RRs at every step. They do not reproduce survival-model fragility or measure fatigue, bradycardia or other outcomes absent from this endpoint.

Reproduction commands and pinned Python dependencies are in README.md. Source verification additionally requires PyMuPDF. All statistical outputs and manuscript tables are regenerated from the canonical data. Source PDFs are not redistributed.

## S6. Scope and closest prior work

The accompanying novelty matrix compares BBTC, the Zuin fragility study, the Al-Shammari Bayesian study, and the Awashra and Maremmani reports. Full methods/results were available for the closest fragility and Bayesian comparators; the latter two reports were abstract-only through available primary routes. Existing work already covers Bayesian modelling, prediction and fragility metrics. This manuscript claims neither universal priority nor a new general statistical method. Its proposed contribution is the conditional compatibility bound and explicit precision/margin diagnostics on this particular published display.

## S7. Source enquiries and human review

An unsent technical enquiry asks for the exact trial coefficients/SEs, pooling estimator, CI method and identity of the reported heterogeneity fit. No author has been contacted. Missing source inputs remain relevant to explaining the cause of the compatibility finding; they are not silently imputed.

Author verification, independent statistical/clinical assessment, declarations and the receiving journal's editorial process remain separate from software validation. No signatures, review outcomes or author declarations have been invented.
'''
(ROOT/'manuscript/SUPPLEMENT.md').write_text(text)
print('Built supplement',len(text.split()),'words')
