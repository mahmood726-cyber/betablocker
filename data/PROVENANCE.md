# Data provenance and extraction status

Status: source-checked aggregate extraction; independent human verification and version-of-record reconciliation remain OPEN. Extraction date: 6 December 2026.

## Source identity

- ID: `BBTC_ACCEPTED_2025`.
- Kristensen AMD, Rossello X, Atar D, et al. Beta-Blockers after Myocardial Infarction with Normal Ejection Fraction. N Engl J Med. 2026;394:540–550. Published online 9 November 2025. DOI: [10.1056/NEJMoa2512686](https://doi.org/10.1056/NEJMoa2512686).
- [Institutional accepted manuscript](https://repisalud.isciii.es/rest/api/core/bitstreams/1af7641c-7ead-4015-8fb5-524b253065b8/content), 31 PDF pages, 1,082,926 bytes.
- SHA256: `74c2f9403c61d35a58b09f2dae83668b6e2df8f0aa72de6d7482363ac27d2fb2`.
- Data locator: Figure 2, PDF page 30 (zero-based page 29). All five count and HR rows were read from extracted text and visually checked against the rendered page by the same AI assistant. This is not independent duplicate human extraction.
- PDF page 27 (manuscript Table 2, printed page 25) confirms summed counts: 717/8831 versus 748/8970. These match all five extracted trial rows exactly.
- The repository PDF has an unrelated REBOOT citation on its initial cover page. The substantive manuscript title, author list, DOI statement and 17,801-person dataset identify the BBTC normal-EF analysis. This wrapper mismatch is retained as a provenance limitation. The final publisher PDF and supplement were not retrieved successfully in this session.
- Source PDF is not redistributed here. The extracted numerical data, locators and byte fingerprint permit checking without reproducing the paper or its figure.

## Meaning of the rows

Every row represents patients with LVEF ≥50% included in the harmonised death/MI/HF analysis. They are not whole-trial baseline populations. For example, the original REDUCE-AMI report contains 5020 participants and a death/MI primary endpoint; the harmonised row has 4967 participants and a death/MI/HF endpoint. Original-trial and harmonised counts must not be substituted for each other.

BETAMI and DANBLOCK are separate trial populations in this source. Do not add their combined trial publication as a sixth independent row. The one-stage pooled result is a comparator and must never be pooled with its component trials. ABYSS and later discontinuation trials ask a different treatment-strategy question and are outside this closed dataset.

Published HRs and their 95% limits are copied as printed, to two decimal places. Standard errors are reconstructed from the log CI width. Crude RRs use explicit arm sizes and ignore censoring; they are secondary sensitivity analyses. The composite counts cannot be obtained by summing its individual components, which can overlap.

## Reconciliation that must precede submission

The reconstructed common-effect HR is 0.969 (95% CI 0.875–1.073), close to the published one-stage HR 0.97 (0.87–1.07). These are different estimators and exact equality is not expected.

Using the five printed trial HRs and their CI-derived SEs, our two-stage REML estimate is 0.957 (0.845–1.085); estimated tau² is 0.00538. The accepted manuscript labels its two-stage REML result 0.97 (0.88–1.07) and reports tau² around 0.005. Our 1000 bounded rounding perturbations do not reproduce that labelled pooled interval. This is an unresolved reproduction difference, not an established error in the publication: final-version data, endpoint/censoring details, exact coefficients, SEs, model code and the original SAP must be checked before interpreting it. A bounded random rounding analysis is not an exhaustive proof.

Next evidence needed: final Figure 2 and supplement Tables S21/S22; exact trial-level Cox coefficients and SEs, if available. No author contact has been made.

## Legacy data

The original `bdcd65b` dashboard used unreferenced editable defaults (e.g. REDUCE n=5010 and CAPITAL n=190) and an event-shift curve that ignored all trial inputs. Those inputs and resulting claims are retired. Passing its former 31 tests only established conformity with that placeholder implementation, not scientific validity.
