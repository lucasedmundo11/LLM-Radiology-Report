# PaperRank: structured reporting radiology quality

Generated: 2026-12-07T03:26:49.953Z
Source: OpenAlex Works API

## Ranked Papers

| Rank | ReadFirst | Paper | Year | Impact | Graph | Method | Repro |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 73.5 | [Improving Communication of Diagnostic Radiology Findings through Structured Reporting](<https://doi.org/10.1148/radiol.11101913>) | 2011 | 99.2 | 74.5 | 34.0 | 30.0 |
| 2 | 70.0 | [Radiology Report Quality: A cohort study of point-and-click structured reporting versus conventional dictation](<https://doi.org/10.1016/s1076-6332(03)80483-x>) | 2002 | 67.4 | 100.0 | n/a | 0.0 |
| 3 | 65.9 | [Structured Reporting in Radiology](<https://doi.org/10.1016/j.acra.2017.08.005>) | 2017 | 94.7 | 31.9 | n/a | 0.0 |
| 4 | 61.7 | [Large language models for structured reporting in radiology: past, present, and future](<https://doi.org/10.1007/s00330-024-11107-6>) | 2024 | 92.7 | 14.3 | 40.0 | 30.0 |
| 5 | 60.2 | [ESR paper on structured reporting in radiology—update 2023](<https://doi.org/10.1186/s13244-023-01560-0>) | 2023 | 99.5 | 18.4 | 14.0 | 30.0 |
| 6 | 59.3 | [Redefining the structure of structured reporting in radiology](<https://doi.org/10.1186/s13244-019-0831-6>) | 2020 | 97.8 | 43.3 | 21.0 | 30.0 |
| 7 | 58.9 | [Structured Feedback From Referring Physicians: A Novel Approach to Quality Improvement in Radiology Reporting](<https://doi.org/10.2214/ajr.12.10450>) | 2013 | 83.7 | 45.5 | 28.0 | 0.0 |
| 8 | 58.0 | [Creating high-quality radiology reports in foreign languages through multilingual structured reporting](<https://doi.org/10.1007/s00330-019-06206-8>) | 2019 | 76.7 | 19.6 | n/a | 0.0 |
| 9 | 51.4 | [The Value Proposition of Structured Reporting in Interventional Radiology](<https://doi.org/10.2214/ajr.14.13112>) | 2014 | 83.8 | 22.2 | 14.0 | 30.0 |
| 10 | 49.1 | [Structured Reporting in Radiological Settings: Pitfalls and Perspectives](<https://doi.org/10.3390/jpm12081344>) | 2022 | 61.5 | 18.4 | 33.0 | 30.0 |
| 11 | 48.3 | [Post-Structuring Radiology Reports of Breast Cancer Patients for Clinical Quality Assurance](<https://doi.org/10.1109/tcbb.2019.2914678>) | 2019 | 74.4 | 14.3 | 28.0 | 30.0 |
| 12 | 44.1 | [Impact of a structured reporting template on the quality of HRCT radiology reports for interstitial lung disease](<https://doi.org/10.1016/j.clinimag.2023.03.004>) | 2023 | 41.3 | 14.3 | n/a | 0.0 |
| 13 | 41.5 | [Structured Radiology Reporting: Addressing the Communication Quality Gap](<https://doi.org/10.1007/s42399-019-00066-5>) | 2019 | 15.7 | 18.4 | n/a | 0.0 |
| 14 | 37.5 | [Automatic Structuring of Breast Cancer Radiology Reports for Quality Assurance](<https://doi.org/10.1109/icdmw.2018.00111>) | 2018 | 55.6 | 20.4 | 21.0 | 30.0 |
| 15 | 37.3 | [Structured reporting: improving the quality of radiology reports](<https://doi.org/10.1594/ecr2011/a-243>) | 2011 | 0.0 | 14.3 | 14.0 | 30.0 |

## How The Score Works

`ReadFirstScore` is a weighted average over available components: 30% topical relevance, 20% citation impact, 20% graph prestige, 10% citation velocity, 10% methodology quality, and 10% reproducibility.

- Citation impact uses OpenAlex field/year/type/subfield-normalized citation percentile when present; otherwise it falls back to candidate-local log citation count and marks lower confidence.
- Graph prestige uses PageRank-style propagation over local `referenced_works` edges.
- Citation velocity estimates citations per publication-year so old papers do not win only because they had more time to collect citations.
- Methodology quality is a deterministic screening rubric over metadata, abstracts, and enriched full text when available. It is not claim validation.
- Reproducibility screens for open-access, PDF, code, dataset, and artifact signals in metadata, abstracts, URLs, and enriched full text when available.

Graph status: The seed plus citation-neighborhood graph contained citation edges, so graph prestige contributed to the final score.
Citation expansion: requested 0 per seed; seeds 25; expanded papers 0; graph papers 25; edges 25.
Full-text enrichment: requested top 0; attempted 0; available 0; missing 0; errors 0.

## Rank Sensitivity

Sensitivity profiles: Balanced PaperRank, Influence Heavy, Method + Reproducibility Heavy, Frontier Heavy, Topic Heavy.
Stability summary: 2 stable, 5 sensitive, 18 volatile; top paper stable across profiles: yes.

| Base Rank | Paper | Stability | Rank Range | Score Range |
| ---: | --- | --- | ---: | ---: |
| 19 | Implementation of Structured Radiology Reports | volatile | 10 | 13.8 |
| 20 | Impact of structured reporting and targeted educational interventions on the quality of rectal MRI staging reports: A controlled experimental study in radiology residents | volatile | 9 | 23.3 |
| 22 | Quality of the Written Radiology Report: A Review of the Literature | volatile | 9 | 8.5 |
| 21 | Multi-agent AI system for radiology report structuring and quality assurance with independent radiologist evaluation | volatile | 7 | 21.0 |
| 18 | Mexican radiologists' and referring clinicians' preference for a standardized structured radiology report: qualities and content | volatile | 7 | 14.7 |

## Score Calibration

Status: not provided.
The default score weights are transparent and stress-tested, but they have not been empirically calibrated against researcher read-order preferences for this run.
Provide `--preference-file path/to/preferences.json` with `rankedPaperIds` or pairwise `preferences` to evaluate the ranking against researcher choices.

## Reproduction Evidence

Status: not_provided; evaluated notes: 0; ignored notes: 0.
- No reproduction notes were provided, so all ranked papers remain unverified by completed reproduction evidence.
- Fill the reproduction-notes template after inspecting paper text, code, data, artifacts, and commands, then rerun with `--reproduction-notes`.

## Next Research Actions

Status: needs_calibration_and_reproduction; actions: 4; high priority: 4.
Recommended score profile: Balanced PaperRank (default_unverified).
Top action: Read #1: Improving Communication of Diagnostic Radiology Findings through Structured Reporting

| Priority | Type | Action | Paper ID |
| --- | --- | --- | --- |
| high | read | Read #1: Improving Communication of Diagnostic Radiology Findings through Structured Reporting | W2137961864 |
| high | replicate | Start completed reproduction notes for the top ranked papers | n/a |
| high | calibrate | Collect independent read-order preferences | n/a |
| high | compare_weights | Stress-test rank movement for #2: Radiology Report Quality: A cohort study of point-and-click structured reporting versus conventional dictation | W1999711880 |

## Field Map

- Cluster Medicine: 20 seed papers, 0 expanded context papers, 1469 total citations; average ReadFirst 48.3; years 2002-2026.
- Cluster Radiology practices and education: 19 seed papers, 0 expanded context papers, 1284 total citations; average ReadFirst 47.7; years 2002-2026.
- Cluster Quality (philosophy): 6 seed papers, 0 expanded context papers, 35 total citations; average ReadFirst 38.7; years 2011-2026.
- Cluster CLARITY: 5 seed papers, 0 expanded context papers, 801 total citations; average ReadFirst 48.6; years 2011-2026.
- Cluster Medical physics: 5 seed papers, 0 expanded context papers, 57 total citations; average ReadFirst 44.2; years 2002-2022.
- Cluster Computer science: 5 seed papers, 0 expanded context papers, 23 total citations; average ReadFirst 33.6; years 2011-2023.

- #1 Improving Communication of Diagnostic Radiology Findings through Structured Reporting — foundation, bridge in Radiology practices and education. ReadFirst 73.5/100; foundation signal from impact 99.2, graph 74.5, local in-degree 6; bridge signal from 7 local citation edges or multiple field labels.
- #2 Radiology Report Quality: A cohort study of point-and-click structured reporting versus conventional dictation — foundation, bridge in Radiology practices and education. ReadFirst 70.0/100; foundation signal from impact 67.4, graph 100.0, local in-degree 2; bridge signal from 2 local citation edges or multiple field labels.
- #3 Structured Reporting in Radiology — foundation, bridge in Radiology practices and education. ReadFirst 65.9/100; foundation signal from impact 94.7, graph 31.9, local in-degree 3; bridge signal from 4 local citation edges or multiple field labels.
- #4 Large language models for structured reporting in radiology: past, present, and future — foundation, frontier, bridge in Artificial Intelligence in Healthcare and Education. ReadFirst 61.7/100; foundation signal from impact 92.7, graph 14.3, local in-degree 0; frontier signal from year 2024 and velocity 100.0; bridge signal from 3 local citation edges or multiple field labels.
- #5 ESR paper on structured reporting in radiology—update 2023 — foundation, frontier, bridge in Radiology practices and education. ReadFirst 60.2/100; foundation signal from impact 99.5, graph 18.4, local in-degree 1; frontier signal from year 2023 and velocity 79.7; bridge signal from 2 local citation edges or multiple field labels.
- #6 Redefining the structure of structured reporting in radiology — foundation, bridge in Radiology practices and education. ReadFirst 59.3/100; foundation signal from impact 97.8, graph 43.3, local in-degree 4; bridge signal from 4 local citation edges or multiple field labels.

## Methodology And Reproducibility Evidence

- #1 Improving Communication of Diagnostic Radiology Findings through Structured Reporting — methodology marker `compare` in abstract_inverted_index: "PURPOSE: To compare the content, clarity, and clinical usefulness of conventional (ie, fr"
- #1 Improving Communication of Diagnostic Radiology Findings through Structured Reporting — methodology marker `result` in abstract_inverted_index: "ed-effects models were used to test differences between report types. RESULTS: Mean content satisfaction ratings were 7.61 (95% confidence interval"
- #1 Improving Communication of Diagnostic Radiology Findings through Structured Reporting — methodology marker `confidence interval` in abstract_inverted_index: "port types. RESULTS: Mean content satisfaction ratings were 7.61 (95% confidence interval \[CI\]: 7.12, 8.16) for conventional reports and 8.33 (95% CI: 7.82, 8."
- #4 Large language models for structured reporting in radiology: past, present, and future — methodology marker `result` in abstract_inverted_index: "ce of Perplexity and Bing Chat or IT5. All studies reported promising results and acknowledged the potential of LLMs for SR, with six out of ten st"
- #4 Large language models for structured reporting in radiology: past, present, and future — methodology marker `evaluation` in abstract_inverted_index: "ur main areas: documentation, translation and summarization, clinical evaluation, and data mining. In conclusion, this review underscores the transfor"
- #4 Large language models for structured reporting in radiology: past, present, and future — methodology marker `result` in abstract_inverted_index: "rrent literature leveraging LLMs for SR is sparse but shows promising results, including the feasibility of multilingual applications. Clinical rel"
- #4 Large language models for structured reporting in radiology: past, present, and future — methodology marker `limitation` in abstract_inverted_index: "f multilingual applications. Building upon these findings, we discuss limitations, regulatory challenges, and further applications of LLMs in radiology"
- #4 Large language models for structured reporting in radiology: past, present, and future — methodology marker `limitations` in abstract_inverted_index: "f multilingual applications. Building upon these findings, we discuss limitations, regulatory challenges, and further applications of LLMs in radiology"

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

- Papers: `structured-reporting-radiology-quality-papers.jsonl`
- Scores: `structured-reporting-radiology-quality-scores.jsonl`
- Score audit: `structured-reporting-radiology-quality-score-audit.md`
- Rank sensitivity: `structured-reporting-radiology-quality-rank-sensitivity.json`
- Citation graph: `structured-reporting-radiology-quality-citation-graph.json`
- Graph explorer: `structured-reporting-radiology-quality-graph-explorer.html`
- Field map: `structured-reporting-radiology-quality-field-map.json`
- Provenance: `structured-reporting-radiology-quality-rank.provenance.md`
