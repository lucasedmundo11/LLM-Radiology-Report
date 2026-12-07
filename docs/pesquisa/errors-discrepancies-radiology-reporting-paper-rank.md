# PaperRank: errors and discrepancies in radiology reporting

Generated: 2026-12-07T03:26:24.385Z
Source: OpenAlex Works API

## Ranked Papers

| Rank | ReadFirst | Paper | Year | Impact | Graph | Method | Repro |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 76.8 | [Discrepancy and error in radiology: concepts, causes and consequences.](<https://pmc.ncbi.nlm.nih.gov/articles/PMC3609674/>) | 2012 | 91.8 | 100.0 | 20.0 | 30.0 |
| 2 | 70.2 | [Error and discrepancy in radiology: inevitable or avoidable?](<https://doi.org/10.1007/s13244-016-0534-1>) | 2016 | 97.4 | 48.6 | 14.0 | 30.0 |
| 3 | 63.8 | [Errare Humanum Est: Frequency of Laterality Errors in Radiology Reports](<https://doi.org/10.2214/ajr.08.1778>) | 2009 | 78.7 | 83.4 | 27.0 | 0.0 |
| 4 | 63.4 | [Potential of GPT-4 for Detecting Errors in Radiology Reports: Implications for Reporting Accuracy](<https://doi.org/10.1148/radiol.232714>) | 2024 | 99.2 | 23.9 | 21.0 | 0.0 |
| 5 | 56.5 | [Errors, discrepancies and underlying bias in radiology with case examples: a pictorial review](<https://doi.org/10.1186/s13244-021-00986-8>) | 2021 | 96.9 | 34.1 | 14.0 | 30.0 |
| 6 | 52.5 | [Overview of the MEDIQA-CORE 2026 Task 2 on Radiology Report Discrepancy Assessment](<https://ceur-ws.org/Vol-4283/paper233.pdf>) | 2026 | 88.0 | 23.9 | 49.0 | 37.0 |
| 7 | 51.4 | [Spectrum of diagnostic errors in radiology](<https://doi.org/10.4329/wjr.v2.i10.377>) | 2010 | 96.3 | 44.2 | 14.0 | 30.0 |
| 8 | 51.1 | [Process improvement for reducing side discrepancies in radiology reports](<https://doi.org/10.1177/2058460118794727>) | 2018 | 57.4 | 23.9 | 34.0 | 30.0 |
| 9 | 49.5 | [GREEN: Generative Radiology Report Evaluation and Error Notation](<https://doi.org/10.18653/v1/2024.findings-emnlp.21>) | 2024 | 99.8 | 23.9 | 21.0 | 30.0 |
| 10 | 49.3 | [Work overload and diagnostic errors in radiology](<https://doi.org/10.1016/j.ejrad.2023.111032>) | 2023 | 99.0 | 23.9 | 27.0 | 30.0 |
| 11 | 45.6 | [Veterinary radiologic error rate as determined by necropsy](<https://doi.org/10.1111/vru.13259>) | 2023 | 87.1 | 23.9 | 33.0 | 30.0 |
| 12 | 45.2 | [Improving Radiology Report Quality by Rapidly Notifying Radiologist of Report Errors](<https://doi.org/10.1007/s10278-015-9781-9>) | 2015 | 67.6 | 23.9 | n/a | 30.0 |
| 13 | 44.9 | [Detection and Correction of Laterality Errors in Radiology Reports](<https://doi.org/10.1007/s10278-015-9772-x>) | 2015 | 58.8 | 34.1 | n/a | 30.0 |
| 14 | 44.4 | [Radiological error--an early assessment of departmental radiology discrepancy meetings.](<https://pubmed.ncbi.nlm.nih.gov/22973653>) | 2012 | 63.1 | 23.9 | 14.0 | 30.0 |
| 15 | 40.7 | [Online Error Reporting for Managing Quality Control Within Radiology](<https://doi.org/10.1007/s10278-015-9820-6>) | 2015 | 67.6 | 23.9 | n/a | 30.0 |

## How The Score Works

`ReadFirstScore` is a weighted average over available components: 30% topical relevance, 20% citation impact, 20% graph prestige, 10% citation velocity, 10% methodology quality, and 10% reproducibility.

- Citation impact uses OpenAlex field/year/type/subfield-normalized citation percentile when present; otherwise it falls back to candidate-local log citation count and marks lower confidence.
- Graph prestige uses PageRank-style propagation over local `referenced_works` edges.
- Citation velocity estimates citations per publication-year so old papers do not win only because they had more time to collect citations.
- Methodology quality is a deterministic screening rubric over metadata, abstracts, and enriched full text when available. It is not claim validation.
- Reproducibility screens for open-access, PDF, code, dataset, and artifact signals in metadata, abstracts, URLs, and enriched full text when available.

Graph status: The seed plus citation-neighborhood graph contained citation edges, so graph prestige contributed to the final score.
Citation expansion: requested 0 per seed; seeds 25; expanded papers 0; graph papers 25; edges 11.
Full-text enrichment: requested top 0; attempted 0; available 0; missing 0; errors 0.

## Rank Sensitivity

Sensitivity profiles: Balanced PaperRank, Influence Heavy, Method + Reproducibility Heavy, Frontier Heavy, Topic Heavy.
Stability summary: 1 stable, 7 sensitive, 17 volatile; top paper stable across profiles: no.

| Base Rank | Paper | Stability | Rank Range | Score Range |
| ---: | --- | --- | ---: | ---: |
| 16 | Errors or Discrepancies in Radiology Reports | volatile | 11 | 21.8 |
| 9 | GREEN: Generative Radiology Report Evaluation and Error Notation | volatile | 10 | 15.0 |
| 7 | Spectrum of diagnostic errors in radiology | volatile | 6 | 19.3 |
| 8 | Process improvement for reducing side discrepancies in radiology reports | volatile | 6 | 15.5 |
| 14 | Radiological error--an early assessment of departmental radiology discrepancy meetings. | volatile | 6 | 14.8 |

## Score Calibration

Status: not provided.
The default score weights are transparent and stress-tested, but they have not been empirically calibrated against researcher read-order preferences for this run.
Provide `--preference-file path/to/preferences.json` with `rankedPaperIds` or pairwise `preferences` to evaluate the ranking against researcher choices.

## Reproduction Evidence

Status: not_provided; evaluated notes: 0; ignored notes: 0.
- No reproduction notes were provided, so all ranked papers remain unverified by completed reproduction evidence.
- Fill the reproduction-notes template after inspecting paper text, code, data, artifacts, and commands, then rerun with `--reproduction-notes`.

## Next Research Actions

Status: needs_calibration_and_reproduction; actions: 4; high priority: 3.
Recommended score profile: Balanced PaperRank (default_unverified).
Top action: Read #1: Discrepancy and error in radiology: concepts, causes and consequences.

| Priority | Type | Action | Paper ID |
| --- | --- | --- | --- |
| high | read | Read #1: Discrepancy and error in radiology: concepts, causes and consequences. | W1664251743 |
| high | replicate | Start completed reproduction notes for the top ranked papers | n/a |
| high | calibrate | Collect independent read-order preferences | n/a |
| medium | compare_weights | Stress-test rank movement for #1: Discrepancy and error in radiology: concepts, causes and consequences. | W1664251743 |

## Field Map

- Cluster Radiology practices and education: 21 seed papers, 0 expanded context papers, 1622 total citations; average ReadFirst 43.4; years 2005-2025.
- Cluster Medicine: 18 seed papers, 0 expanded context papers, 1725 total citations; average ReadFirst 45.6; years 2009-2025.
- Cluster Medical physics: 9 seed papers, 0 expanded context papers, 452 total citations; average ReadFirst 44.9; years 2012-2026.
- Cluster Radiology: 7 seed papers, 0 expanded context papers, 185 total citations; average ReadFirst 44.6; years 2009-2025.
- Cluster Artificial Intelligence in Healthcare and Education: 3 seed papers, 0 expanded context papers, 484 total citations; average ReadFirst 48.6; years 2024-2024.
- Cluster Computer science: 3 seed papers, 0 expanded context papers, 323 total citations; average ReadFirst 49.0; years 2015-2026.

- #1 Discrepancy and error in radiology: concepts, causes and consequences. — foundation, bridge in Radiology practices and education. ReadFirst 76.8/100; foundation signal from impact 91.8, graph 100.0, local in-degree 3; bridge signal from 3 local citation edges or multiple field labels.
- #2 Error and discrepancy in radiology: inevitable or avoidable? — foundation, bridge in Radiology practices and education. ReadFirst 70.2/100; foundation signal from impact 97.4, graph 48.6, local in-degree 2; bridge signal from 3 local citation edges or multiple field labels.
- #3 Errare Humanum Est: Frequency of Laterality Errors in Radiology Reports — foundation, bridge in Radiology practices and education. ReadFirst 63.8/100; foundation signal from impact 78.7, graph 83.4, local in-degree 3; bridge signal from 3 local citation edges or multiple field labels.
- #4 Potential of GPT-4 for Detecting Errors in Radiology Reports: Implications for Reporting Accuracy — foundation, frontier, bridge in Artificial Intelligence in Healthcare and Education. ReadFirst 63.4/100; foundation signal from impact 99.2, graph 23.9, local in-degree 0; frontier signal from year 2024 and velocity 89.7; bridge signal from 0 local citation edges or multiple field labels.
- #5 Errors, discrepancies and underlying bias in radiology with case examples: a pictorial review — foundation, bridge in Radiology practices and education. ReadFirst 56.5/100; foundation signal from impact 96.9, graph 34.1, local in-degree 1; bridge signal from 3 local citation edges or multiple field labels.
- #6 Overview of the MEDIQA-CORE 2026 Task 2 on Radiology Report Discrepancy Assessment — foundation, bridge in Multimodal Machine Learning Applications. ReadFirst 52.5/100; foundation signal from impact 88.0, graph 23.9, local in-degree 0; bridge signal from 0 local citation edges or multiple field labels.

## Methodology And Reproducibility Evidence

- #1 Discrepancy and error in radiology: concepts, causes and consequences. — methodology marker `significance` in abstract_inverted_index: "experience in radiology suggests that many errors are of little or no significance to the patient, and some significant errors remain undiscovered. Erro"
- #3 Errare Humanum Est: Frequency of Laterality Errors in Radiology Reports — methodology marker `result` in abstract_inverted_index: "rrect side of the lesion and the clinical significance of the errors. RESULTS: Of the 1,065,322 reports, 88 side discrepancies were reported in add"
- #3 Errare Humanum Est: Frequency of Laterality Errors in Radiology Reports — methodology marker `significance` in abstract_inverted_index: "reviewed to determine the correct side of the lesion and the clinical significance of the errors. RESULTS: Of the 1,065,322 reports, 88 side discrepanci"
- #4 Potential of GPT-4 for Detecting Errors in Radiology Reports: Implications for Reporting Accuracy — methodology marker `result` in abstract_inverted_index: "ing time were assessed using Wald χ2 tests and paired-sample t tests. Results GPT-4 (detection rate, 82.7%;124 of 150; 95% CI: 75.8, 87.9) matched"

## Section Rubric Findings

No section-aware rubric findings were available. Use `--full-text-top N` to enable full-text section extraction for arXiv candidates.

## Research Critique

No research critique was generated. Use `--critique-top N` to produce span-grounded strengths, concerns, and follow-up questions.

## Model Synthesis Handoff

Model synthesis status: not requested.
Use `--synthesize` to ask the configured model to write a synthesis from the bounded evidence packet.

## Scientific Basis

- [OpenAlex Works API](https://developers.openalex.org/api-reference/works) — Defines Works as scholarly documents and documents the search/list surface used by feynman rank.
- [OpenAlex work object](https://github.com/ourresearch/openalex-docs/blob/main/api-entities/works/work-object/README.md) — Documents cited_by_count, citation_normalized_percentile, and referenced_works.
- [OpenAlex work citation filters](https://github.com/ourresearch/openalex-docs/blob/main/api-entities/works/filter-works.md) — Documents cited_by/cites filters used to expand the local citation neighborhood.
- [The Eigenfactor Metrics: A Network Approach to Assessing Scholarly Journals](https://crl.acrl.org/index.php/crl/article/view/16080) — Supports PageRank-like citation-network prestige as a bibliometric signal.
- [A Bias-Free Time-Aware PageRank Algorithm for Paper Ranking in Dynamic Citation Networks](https://www.scirp.org/journal/paperinformation?paperid=115348) — Motivates keeping citation velocity separate from lifetime citation count.
- [NeurIPS Paper Checklist Guidelines](https://neurips.cc/public/guides/PaperChecklist) — Grounds methodology and reproducibility screening in explicit ML-paper quality dimensions.

## Artifacts

- Papers: `errors-discrepancies-radiology-reporting-papers.jsonl`
- Scores: `errors-discrepancies-radiology-reporting-scores.jsonl`
- Score audit: `errors-discrepancies-radiology-reporting-score-audit.md`
- Rank sensitivity: `errors-discrepancies-radiology-reporting-rank-sensitivity.json`
- Citation graph: `errors-discrepancies-radiology-reporting-citation-graph.json`
- Graph explorer: `errors-discrepancies-radiology-reporting-graph-explorer.html`
- Field map: `errors-discrepancies-radiology-reporting-field-map.json`
- Provenance: `errors-discrepancies-radiology-reporting-rank.provenance.md`
