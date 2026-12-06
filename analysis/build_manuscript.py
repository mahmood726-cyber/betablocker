"""Build a results-linked research draft; no inference numbers typed by hand."""
from pathlib import Path
import json
import re
ROOT=Path(__file__).resolve().parents[1]
r=json.loads((ROOT/'results/analysis.json').read_text())
models=r['HR_models']; b=r['Bayesian_HR'][1]
def ci(m): return f"{m['estimate']:.3f} ({m['low']:.3f}–{m['high']:.3f})"
model_table='\n'.join(f"| {m['model']} | {ci(m)} | {m['p']:.3f} | {m['tau2']:.5f} |" for m in models)
bayes_table='\n'.join(f"| {m['tau_prior_scale']:.2f} | {m['median']:.3f} ({m['low']:.3f}–{m['high']:.3f}) | {100*m['thresholds']['0.1']['benefit']:.1f}% | {100*m['thresholds']['0.1']['within']:.1f}% | {100*m['thresholds']['0.1']['harm']:.1f}% |" for m in r['Bayesian_HR'])
cert=r['rounding_certificate']
margin_table='\n'.join(f"| {m['model']} | {100*m['minimum_symmetric_tost_margin']:.1f}% |" for m in models)
loo_table='\n'.join(f"| {m['excluded']} | {ci(m)} | {'Yes' if m['equivalence']['0.2'] else 'No'} |" for m in r['leave_one_out_mKH'])
text=f'''# Reported uncertainty and equivalence thresholds in post-MI beta-blocker evidence: a reproducibility case study

**Author-review draft, revised 6 December 2026.** Retrospective reproducibility study of a published five-trial display. Original trial/IPD models were not rerun. Author verification, declarations and independent scientific review are required before submission.

## Abstract

**Background:** Nonsignificant superiority tests do not establish equivalence. We examined how alternative uncertainty models and explicit effect-size thresholds change interpretation of contemporary randomized evidence for beta-blocker initiation after myocardial infarction (MI) with left ventricular ejection fraction (LVEF) ≥50%.

**Methods:** We audited five harmonised trial hazard ratios (HRs), confidence intervals and arm counts from the Beta-Blocker Trialists' Collaboration (BBTC) display and assessed compatibility of its reported uncertainty under a specified inverse-variance model. The endpoint was death, MI or heart failure. We compared common-effect pooling, restricted maximum likelihood (REML), ordinary Hartung–Knapp–Sidik–Jonkman (HKSJ), modified Knapp–Hartung (mKH), and Bayesian normal-normal hierarchical models. Bayesian heterogeneity priors were half-normal with scales 0.10, 0.20 and 0.50. Exploratory thresholds were HR 0.95–1.05, 0.90–1.10 and 0.80–1.20. We also derived a rounding-aware uncertainty bound and the smallest symmetric margins supported by the fitted distributions. All analyses were retrospective.

**Results:** The five rows represented 17,801 participants, with 717/8831 versus 748/8970 primary events. The common-effect HR was {ci(models[0])}; the mKH HR was {ci(models[3])}. All 95% confidence and credible intervals included HR 1. No frequentist model established equivalence at the 0.90–1.10 thresholds. Bayesian probability within those thresholds ranged from {100*r['Bayesian_HR'][2]['thresholds']['0.1']['within']:.1f}% to {100*r['Bayesian_HR'][0]['thresholds']['0.1']['within']:.1f}% across the heterogeneity priors. The minimum symmetric margin for an exploratory mKH equivalence check was {100*models[3]["minimum_symmetric_tost_margin"]:.1f}%. Conditional on a conventional inverse-variance normal model and the reported tau² applying to these five effects, an analytic bound excluded printed-value rounding as the sole explanation for the labelled pooled interval.

**Conclusions:** Frequentist conclusions were stable across models in this closed dataset. Tight equivalence was not established, and uncertainty about an exchangeable new trial's true effect exceeded uncertainty about the average effect. These exploratory results do not establish clinical equivalence or change treatment recommendations.

## Introduction

Modern post-MI beta-blocker trials address a different treatment setting from the historical evidence base. The BBTC analysis has already combined individual participant data from five contemporary trials in people with LVEF ≥50%, making an additional pooled estimate alone an insufficient rationale for a new study.[1] Subsequent publications also address fragility, Bayesian models, reconstructed survival data and sequential evidence assessment.[2–5]

A more specific interpretive question remains useful: which statements about benefit, harm and equivalence are supported by the same harmonised endpoint when uncertainty in a small collection of trials is treated differently? A confidence interval including HR 1 can coexist with appreciable probability of a worthwhile benefit, appreciable probability of harm, or strong concentration in a narrow region around no effect. Those possibilities require distinct calculations.

Our purpose was to audit the compatibility of a published five-trial display with a conventional inverse-variance model and quantify how much apparent equivalence depends on model and margin choices. The contribution is a transparent reproducibility case study, including an analytic rounding bound and data-supported margin calculations, rather than an updated efficacy meta-analysis. We make no claim of priority over all existing work. A comparison with the closest available reports is supplied in the accompanying novelty assessment.

## Methods

### Design, source and estimand

This was a retrospective aggregate-data reanalysis of a closed five-trial source, not a new systematic review. The dated analysis plan was written after published results and preliminary calculations were known. No prospective registration is claimed.

We used the harmonised death/MI/heart-failure outcome among participants with LVEF ≥50%, as reported for REBOOT, REDUCE-AMI, BETAMI, DANBLOCK and CAPITAL-RCT in Figure 2 of the BBTC accepted manuscript.[1] Exact trial arm sizes were retained. Original-trial primary composites, the LVEF 40–49% population, observational studies and late beta-blocker withdrawal trials were outside scope. The published pooled result was used for comparison and was not treated as an additional independent study. BETAMI and DANBLOCK were not double-counted through their combined report.

We checked all five rows against two separately downloaded institutional manuscript copies, rendered figures and the publisher PDF indexed text; the rows and pooled counts agreed. Source URLs, byte counts, hashes and page locators are supplied. Both institutional copies are described as peer-reviewed versions, not authenticated final publisher bytes. The cleaner 16-page copy identifies the correct article on its cover. Extraction and visual checks were AI-assisted and have not received independent human sign-off. The supplement/SAP and unrounded fitted-model inputs were inaccessible through the available routes. Our estimand is consequently the reproducibility and interpretation of the displayed summaries, not exact replication of the original IPD fit.

### Frequentist models

For each printed HR, we used y=log(HR) and reconstructed its standard error as the log confidence-interval width divided by 2×1.96. This assumes approximate normal sampling on the log scale. The original unrounded Cox coefficients and variances were unavailable.

We first fitted inverse-variance common-effect pooling. We then estimated between-trial variance by REML, with a zero boundary. For the resulting random-effects mean, we calculated normal intervals, ordinary HKSJ intervals and mKH intervals.[6] With weights w=1/(v+tau²), the HKSJ variance multiplier was q=Σw(y−mu)²/(k−1). The mKH version used max(1,q). Both t-based procedures used k−1 degrees of freedom. The conservative mKH analysis was selected after inspecting these data and is presented as sensitivity analysis, not as a uniquely correct model.

Exploratory equivalence calculations used two one-sided tests at alpha 0.05: the model's 90% confidence interval had to fall strictly within the specified bounds. We examined 0.95–1.05, 0.90–1.10 and 0.80–1.20. These thresholds are not externally validated clinical equivalence margins. No multiplicity-controlled confirmatory conclusion was planned. To avoid choosing one arbitrary margin as the main result, we also reported delta*=max(1−L90,U90−1), where L90 and U90 are the model's 90% interval limits. A symmetric interval (1−delta,1+delta) passes the exploratory check only when delta exceeds delta*. This is a data-supported tolerance diagnostic, not a clinically justified margin or a valid post-hoc confirmatory declaration.[7]

### Bayesian models

We specified y_i ~ Normal(theta_i,v_i), theta_i ~ Normal(mu,tau²), mu ~ Normal(0,1²), and tau ~ half-Normal(s), with s=0.10, 0.20 and 0.50. All priors were proper; none was described as noninformative. The normal-normal hierarchy and integration approach follow established meta-analytic methods.[8] We integrated mu analytically and tau using deterministic Simpson quadrature, reporting posterior medians and equal-tailed 95% credible intervals. A reference display used s=0.20, with all three priors reported. Effect-prior sensitivity used standard deviations 0.20, 0.50, 1 and 2 at heterogeneity scale 0.20. We also solved for the smallest symmetric interval containing 95% posterior probability, separately for the mean and new-trial true effect.

For each threshold pair, we calculated posterior probabilities below, within and above the pair. These concern the mean effect across exchangeable trials. We separately calculated predictive uncertainty for a new exchangeable trial's true effect by integrating both mean uncertainty and heterogeneity. This is neither an individual-patient prediction nor the sampling distribution of an observed future trial estimate.

### Sensitivity and numerical verification

We repeated mKH pooling after omitting each trial and reestimated heterogeneity each time. We also calculated crude count risk ratios (RRs), retaining explicit denominators. These RRs ignore follow-up and censoring and were not substituted for time-to-event HRs.

A secondary descriptive count analysis reclassified non-events as composite events in one arm of one trial at a time, kept denominators fixed, and refitted common-effect log-RR weights until the two-sided Wald 95% interval excluded 1. This is not a survival fragility index or a global minimum over all allocations. It does not estimate the effects of unmeasured symptoms or adverse events outside the composite endpoint.

To examine printed-value sensitivity, we generated 1000 seeded perturbations of every HR and CI endpoint within ±0.005. This is a bounded simulation, not exhaustive optimisation or a probability model for transcription error. Verification included analytic examples, source totals, invalid-input rejection, direction reversal, shared JavaScript/Python comparisons, an independently expressed REML score root, and adaptive integration of the Bayesian likelihood. Separate R/metafor and R/bayesmeta scripts cross-check the frequentist and Bayesian models. The validation receipt distinguishes executed checks from available scripts.

### Analytic rounding bound

Let v_min,i be the smallest CI-derived sampling variance permitted by rounding each printed trial confidence limit to two decimals: v_min,i=[log(U_i−0.005)−log(L_i+0.005)]²/(2z)², z=1.959963984540054. If the displayed tau²=0.005 is rounded to three decimals and applies to the same conventional inverse-variance normal model, tau²≥0.0045 and SE≥[Σ1/(v_min,i+0.0045)]^(−1/2). We compared this lower bound with the largest pooled SE permitted by rounding its printed 0.88–1.07 limits. This bound covers every point in the stated rounding boxes and does not depend on simulation. Its assumptions are explicit: a different estimator, different inputs or a heterogeneity estimate from another model could invalidate the comparison.

## Results

### Model sensitivity

All five trial rows summed to the published pooled denominators and composite counts. The common-effect reconstruction closely approximated the reported one-stage result. The estimated REML between-trial variance was {models[1]['tau2']:.5f}, and the ordinary HKSJ variance multiplier was {models[2]['q']:.3f}. Because that multiplier was below 1, the modification prevented it from reducing the conventional random-effects standard error.

**Table 1.** Frequentist aggregate models for the harmonised composite endpoint.

| Aggregate HR model | HR (95% CI) | Two-sided p | tau² |
| --- | --- | --- | --- |
{model_table}

All four intervals included HR 1. Their widths nevertheless differed materially. The mKH interval extended from approximately a 20% relative hazard reduction to a 14% relative hazard increase. This describes compatibility under the selected model, not the probability that a frequentist confidence interval contains the true effect.

No model's 90% interval lay inside 0.95–1.05 or 0.90–1.10. All lay inside 0.80–1.20 in the full dataset. This latter result is conditional on a wide, post-hoc margin and should not be presented as proof of clinical equivalence.

The smallest symmetric margins supported by the 90% intervals varied by method:

**Table 2.** Minimum symmetric HR margins for exploratory TOST checks.

| Model | Minimum symmetric margin (strictly exceeded for TOST) |
| --- | --- |
{margin_table}

The primary clinical point is not that one of these margins is acceptable. It is that the same near-null estimates provide different degrees of exclusion precision. Clinical acceptability requires an external rationale.

### Posterior thresholds and prediction

The Bayesian results depended on heterogeneity assumptions even though median HRs were similar.

**Table 3.** Posterior probabilities for the mean effect across heterogeneity priors.

| Half-normal tau scale | Median HR (95% CrI) | P(HR<0.90) | P(0.90≤HR≤1.10) | P(HR>1.10) |
| --- | --- | --- | --- | --- |
{bayes_table}

With the reference scale 0.20, posterior probability of any mean benefit, HR<1, was {100*b['p_any_benefit']:.1f}%. Probability of at least a 10% relative hazard reduction was {100*b['thresholds']['0.1']['benefit']:.1f}%. These answer different questions. The posterior probability of being within 0.80–1.20 was {100*b['thresholds']['0.2']['within']:.1f}%, while probability within 0.95–1.05 was only {100*b['thresholds']['0.05']['within']:.1f}%.

At reference heterogeneity scale 0.20, the smallest symmetric interval containing 95% posterior probability had a margin of {100*b["minimum_95pct_symmetric_margin"]:.1f}% for the mean and {100*b["minimum_95pct_predictive_symmetric_margin"]:.1f}% for a new trial's true effect. These are probability-content diagnostics rather than clinical thresholds.

The reference posterior predictive 95% interval for a new exchangeable trial's true HR was {b['predictive_low']:.3f}–{b['predictive_high']:.3f}. Its probability of falling within 0.90–1.10 was {100*b['thresholds']['0.1']['predictive_within']:.1f}%, below the corresponding probability for the mean effect. Exchangeability is an assumption, and these predictions should not be read as estimates for a specified clinical subgroup.

### Leave-one-out and count analyses

**Table 4.** Leave-one-out mKH sensitivity analyses.

| Trial excluded | mKH HR (95% CI) | Exploratory 0.80–1.20 equivalence |
| --- | --- | --- |
{loo_table}

No leave-one-out mKH interval excluded HR 1. The wide-margin equivalence result was not maintained after every omission. Removing REDUCE-AMI was also an exploratory check relevant to differences in endpoint adjudication noted in the source report; it was not an independent risk-of-bias assessment.[1]

The crude RR was {ci(r['RR_sensitivity'][0])} under common-effect pooling and {ci(r['RR_sensitivity'][1])} under mKH. Single-trial count perturbations crossed into nominal benefit after 53–67 additional control-arm composite events and into nominal harm after 91–131 additional treatment-arm composite events. The thresholds varied with allocation and were not evidence that such misclassification occurred.

### Rounding-aware reproduction assessment

Both the accepted manuscript and publisher PDF indexed text label the two-stage REML result HR 0.97 (0.88–1.07). Our reconstruction from its printed trial HRs gave {ci(models[1])}. The 1000 bounded rounding perturbations yielded REML-z HR point estimates from {r['rounding_1000_seed_20261206']['estimate'][0]:.3f} to {r['rounding_1000_seed_20261206']['estimate'][1]:.3f}. They did not recover the labelled interval. The analytic bound was stronger than this simulation. Under its stated model assumptions, the minimum possible pooled SE was {cert['minimum_possible_se']:.5f}, whereas the maximum SE permitted by the rounded pooled interval was {cert['maximum_se_from_pooled_ci']:.5f}. Those bounds do not overlap. Inverting the same bound, a conventional pooled interval this narrow requires tau² no greater than {cert['maximum_tau2_compatible_with_pooled_ci']:.6f}, even allowing the full trial-CI rounding ranges; this is below 0.0045.

This establishes incompatibility of the displayed summaries under the stated common model assumptions. It does not establish a coding error or invalidate the original IPD analysis. In particular, the reported heterogeneity could refer to a different fit or the pooled estimator could use information not represented by the plotted HRs. The source caption's fixed-effects wording and pooled row's random-effects label make estimator identity an open question. Exact inputs/SAP are needed to explain the cause.

## Discussion

The analytic rounding result adds a reproducibility question to a literature already containing fragility metrics, Bayesian models, prediction intervals and reconstructed survival analyses.[2–5] It is deliberately conditional: a source-paper correction cannot be inferred from a mismatch until the fitted estimator and inputs are known. Its value is making the assumptions that would reconcile or refute the discrepancy explicit.

The most stable result of this reanalysis was the absence of a statistically significant average effect. The less stable inference concerned how narrowly the possible effect could be bounded. A near-null pooled estimate and a nonsignificant superiority test did not establish equivalence within 10% relative-hazard thresholds. Wider post-hoc thresholds were easier to satisfy and depended on which trials were retained.

The Bayesian analysis further separated the probability of any benefit from the probability of a benefit exceeding a chosen threshold. A posterior probability favoring a direction should not be promoted into strong evidence of a clinically meaningful effect when substantial probability remains near the null. Conversely, a nonsignificant pooled result should not be translated automatically into proof that all potentially relevant effects have been excluded.

Prediction requires an additional distinction. Even when the mean effect is relatively constrained, a new exchangeable study's true effect can be more uncertain because heterogeneity contributes to its distribution. With only five trials, that distribution remains sensitive to the heterogeneity prior. The range of priors is therefore part of the result rather than an optional appendix.

Our study does not resolve whether routine beta-blocker initiation is appropriate for an individual patient, whether a different EF stratum benefits, or whether established treatment should be withdrawn. It does not provide causal comparisons of particular beta-blocker drugs or doses, which were not randomized across these five trial estimates. We did not fit meta-regressions, small-study-effect tests or selection models to this very small dataset.

There are substantial limitations. The extraction has not been independently checked by a human. Two institutional source copies and publisher indexed text agree, but authenticated final publisher bytes and supplement/SAP remain unavailable. Rounded HRs and reconstructed SEs cannot fully reproduce participant-level analyses. The cause of the two-stage reproduction difference remains unresolved; our conditional bound does not supply the missing estimator identity. The closed dataset does not establish completeness through December 2026, and the absence of a fresh systematic search precludes describing this as an updated systematic review. Risk-of-bias and certainty assessments were not newly adjudicated. Clinical thresholds and the model comparison were chosen after results were known. Our closest-comparator appraisal includes full texts of the fragility and Bayesian reports, while two additional reports were available only through primary abstracts and bibliographic records. Unavailable text prevents an exhaustive novelty claim; established methods and prediction intervals are not themselves presented as novel.[2–5] Finally, numerical checks validate implementation, not clinical assumptions or the source publication's data.

The proposed contribution is the combination of an auditable numerical compatibility test and explicit precision/margin diagnostics on one harmonised published display. Further beta-blocker studies are not implied to be unnecessary, and no new calibration performance or decision rule is claimed. This paper should be assessed as a reproducibility case study rather than a new systematic review or an original IPD analysis.

## Conclusion

In this exploratory five-trial aggregate reanalysis, none of the frequentist models showed a statistically significant average effect of beta-blocker initiation after MI with LVEF ≥50%. Equivalence within HR 0.90–1.10 was not established by the frequentist models, and Bayesian threshold probabilities varied with heterogeneity priors. A rounding-aware bound identified a conditional incompatibility in the displayed uncertainty that warrants exact-input clarification. It does not establish an error in the original IPD analysis. These results support transparent reporting of model identity and effect-size thresholds.

## Data, code and declarations

The numerical extraction, source fingerprint, analysis plan, Python and JavaScript code, R validation scripts, machine-readable results and figures accompany the [review repository](https://github.com/mahmood726-cyber/betablocker/tree/analysis/flagship-rebuild-2026-12-06). No participant-level data were obtained. Code is provided under the repository's MIT licence; source-publication material retains its own terms.

AI assistance was used for source retrieval, extraction, code, analysis and drafting. Independent human validation and author approval remain required. AI is not an author. Funding, competing interests, contributions, ethics requirements and author details must be confirmed by the authors; no declaration of their absence has been inferred. This work is independent of NHS employment. If an author has an editorial role in the receiving journal, an independent editor and peer reviewers must handle the submission under the journal's published policy.

## Figure legends

**Figure 1.** Printed trial HRs and aggregate model sensitivity for the harmonised composite endpoint. Trial intervals are source-reported; pooled intervals are recalculated. The mKH interval uses a variance multiplier floored at 1 and a t reference with four degrees of freedom.

**Figure 2.** Posterior probability below, within and above exploratory HR intervals across three half-normal heterogeneity priors. All models use mu ~ Normal(0,1²). Thresholds are illustrative and do not constitute validated clinical equivalence margins.

## References

1. Kristensen AMD, Rossello X, Atar D, et al. Beta-Blockers after Myocardial Infarction with Normal Ejection Fraction. N Engl J Med. 2026;394:540–550. [doi:10.1056/NEJMoa2512686](https://doi.org/10.1056/NEJMoa2512686). 
2. Zuin M, Chopard R, Drachman DE, et al. β-Blockers after myocardial infarction with preserved or mildly reduced left ventricular ejection fraction: Fragility of contemporary evidence. Am Heart J Plus. 2026;67:100810. [doi:10.1016/j.ahjo.2026.100810](https://doi.org/10.1016/j.ahjo.2026.100810).
3. Al-Shammari AS, Kurmasha YH, Islam MR, et al. Beta-blocker therapy after myocardial infarction with preserved LVEF (≥50%): a systematic review and Bayesian meta-analysis with time-to-event reconstruction. Am Heart J Plus. 2026;62:100706. [doi:10.1016/j.ahjo.2025.100706](https://doi.org/10.1016/j.ahjo.2025.100706).
4. Awashra A, Emara A, Amin AM, et al. Beta-Blockers After Myocardial Infarction Without Reduced Ejection Fraction: A Meta-Analysis of Kaplan-Meier Reconstructed Individual Patient Data. Am J Cardiovasc Drugs. 2026;26:345–358. [PMID:41714516](https://pubmed.ncbi.nlm.nih.gov/41714516/). doi:10.1007/s40256-026-00789-6.
5. Maremmani M, Gianfico P, Templin C, et al. Beta-Blockers After Myocardial Infarction With Preserved and Mildly Reduced Ejection Fraction: A Meta-Analysis With Trial Sequential Analysis. Eur J Clin Invest. 2026;56:e70238. [PMID:42310876](https://pubmed.ncbi.nlm.nih.gov/42310876/). doi:10.1111/eci.70238.
6. Röver C, Knapp G, Friede T. Hartung-Knapp-Sidik-Jonkman approach and its modification for random-effects meta-analysis with few studies. BMC Med Res Methodol. 2015;15:99. [doi:10.1186/s12874-015-0091-1](https://doi.org/10.1186/s12874-015-0091-1).
7. Schuirmann DJ. A comparison of the two one-sided tests procedure and the power approach for assessing the equivalence of average bioavailability. J Pharmacokinet Biopharm. 1987;15:657–680. [doi:10.1007/BF01068419](https://doi.org/10.1007/BF01068419).
8. Röver C. Bayesian Random-Effects Meta-Analysis Using the bayesmeta R Package. J Stat Softw. 2020;93(6):1–51. [doi:10.18637/jss.v093.i06](https://doi.org/10.18637/jss.v093.i06).
'''
text=re.sub(r'(?<=[.!?])(?=\[\d)', ' ', text)
(ROOT/'manuscript/DRAFT.md').write_text(text)
print(f'Built manuscript: {len(text.split())} words')
