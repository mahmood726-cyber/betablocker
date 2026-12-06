# Retrospective plan amendment 2

6 December 2026. Added after preliminary model outputs and the reported REML reproduction difference were known. The original retrospective plan remains available unchanged.

The study is now framed as a reproducibility case study of one published display, rather than an additional efficacy meta-analysis. Primary technical questions are compatibility of displayed uncertainty under stated model assumptions and sensitivity of exclusion precision to model/margin choices.

Added analyses:

1. An analytic bound allowing each printed trial CI endpoint to vary throughout its nearest-0.01 rounding interval. Assuming the reported tau² rounds to 0.005 and applies to the same conventional inverse-variance normal model, derive the smallest possible pooled SE and compare it with the largest SE permitted by the rounded pooled CI. Also solve for the largest tau² compatible with that CI. This is a conditional model-compatibility result, not proof of an original-paper error.
2. Calculate delta*=max(1−L90,U90−1) for each frequentist model, with strict containment for exploratory TOST. These data-supported margins are diagnostics and are not clinically validated or confirmatory margins.
3. Solve for the smallest symmetric interval containing 95% Bayesian posterior probability, separately for the mean and new-trial true effect. Do not equate these diagnostics with frequentist tests or clinical acceptability.
4. Add effect-prior SD sensitivity (0.20, 0.50, 1, 2) at tau-prior scale 0.20; double the integration domain and halve the step for all three heterogeneity priors.
5. Compare Bayesian quantiles, directional probability and prediction with the established R/bayesmeta package. Verify all 35 extraction fields directly against word coordinates in the pinned source PDF using a separate script, and add a browser smoke test in CI.

These additions were motivated by the observed data and reproducibility question. They must not be relabelled as prespecified before results were known. Original study-code or participant data access is not claimed.
