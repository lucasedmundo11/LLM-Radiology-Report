# PaperRank: RadGraph entity relation extraction radiology reports

Generated: 2026-12-07T03:25:32.283Z
Source: OpenAlex Works API

## Ranked Papers

| Rank | ReadFirst | Paper | Year | Impact | Graph | Method | Repro |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 81.5 | [RadGraph: Extracting Clinical Entities and Relations from Radiology Reports](<http://arxiv.org/abs/2106.14463>) | 2021 | 100.0 | 100.0 | 28.0 | 37.0 |
| 2 | 67.0 | [RadGraph-XL: A Large-Scale Expert-Annotated Dataset for Entity and Relation Extraction from Radiology Reports](<https://doi.org/10.18653/v1/2024.findings-acl.765>) | 2024 | 98.8 | 9.2 | 42.0 | 37.0 |
| 3 | 58.6 | [RadGraph2: Modeling Disease Progression in Radiology Reports via Hierarchical Information Extraction](<https://proceedings.mlr.press/v219/khanna23a.html>) | 2023 | 95.3 | 10.1 | 21.0 | 37.0 |
| 4 | 55.8 | [Improving the Factual Correctness of Radiology Report Generation with Semantic Rewards](<https://doi.org/10.18653/v1/2022.findings-emnlp.319>) | 2022 | 96.8 | 22.4 | 47.0 | 37.0 |
| 5 | 54.7 | [Evaluating progress in automatic chest X-ray radiology report generation](<https://doi.org/10.1016/j.patter.2023.100802>) | 2023 | 99.2 | 27.0 | 40.0 | 30.0 |
| 6 | 51.1 | [HeadCT-ONE: Enabling Granular and Controllable Automated Evaluation of Head CT Radiology Report Generation](<https://proceedings.mlr.press/v287/acosta25a.html>) | 2025 | 81.2 | 6.3 | 49.0 | 30.0 |
| 7 | 50.9 | [Multimodal Generation of Radiology Reports using Knowledge-Grounded Extraction of Entities and Relations](<https://doi.org/10.18653/v1/2022.aacl-main.47>) | 2022 | 88.2 | 7.9 | 42.0 | 37.0 |
| 8 | 50.7 | [HARE: an entity and relation centric evaluation framework for histopathology reports](<https://doi.org/10.18653/v1/2025.findings-emnlp.490>) | 2025 | 59.4 | 6.3 | 42.0 | 74.0 |
| 9 | 49.5 | [RaTEScore: A Metric for Radiology Report Generation](<https://doi.org/10.18653/v1/2024.emnlp-main.836>) | 2024 | 98.0 | 6.3 | 48.0 | 37.0 |
| 10 | 48.5 | [CheXpert Plus: Augmenting a Large Chest X-ray Dataset with Text Radiology Reports, Patient Demographics and Additional Image Formats](<http://arxiv.org/abs/2405.19538>) | 2024 | 84.8 | 6.3 | 21.0 | 74.0 |
| 11 | 47.7 | [Style-Aware Radiology Report Generation with RadGraph and Few-Shot Prompting](<https://doi.org/10.18653/v1/2023.findings-emnlp.977>) | 2023 | 93.9 | 8.9 | 21.0 | 30.0 |
| 12 | 45.5 | [Knowledge-enhanced visual-language pre-training on chest radiology images](<https://doi.org/10.1038/s41467-023-40260-7>) | 2023 | 99.8 | 7.9 | 33.0 | 37.0 |
| 13 | 44.3 | [Information extraction from German radiological reports for general clinical text and language understanding](<https://doi.org/10.1038/s41598-023-29323-3>) | 2023 | 79.9 | 7.9 | 21.0 | 30.0 |
| 14 | 43.8 | [Automated Radiology Report Generation: A Review of Recent Advances](<https://doi.org/10.1109/rbme.2024.3408456>) | 2024 | 92.6 | 7.7 | 42.0 | 37.0 |
| 15 | 41.5 | [RaTEScore: A Metric for Radiology Report Generation](<https://doi.org/10.1101/2024.06.24.24309405>) | 2024 | 67.4 | 9.4 | 48.0 | 37.0 |

## How The Score Works

`ReadFirstScore` is a weighted average over available components: 30% topical relevance, 20% citation impact, 20% graph prestige, 10% citation velocity, 10% methodology quality, and 10% reproducibility.

- Citation impact uses OpenAlex field/year/type/subfield-normalized citation percentile when present; otherwise it falls back to candidate-local log citation count and marks lower confidence.
- Graph prestige uses PageRank-style propagation over local `referenced_works` edges.
- Citation velocity estimates citations per publication-year so old papers do not win only because they had more time to collect citations.
- Methodology quality is a deterministic screening rubric over metadata, abstracts, and enriched full text when available. It is not claim validation.
- Reproducibility screens for open-access, PDF, code, dataset, and artifact signals in metadata, abstracts, URLs, and enriched full text when available.

Graph status: The seed plus citation-neighborhood graph contained citation edges, so graph prestige contributed to the final score.
Citation expansion: requested 0 per seed; seeds 25; expanded papers 0; graph papers 25; edges 39.
Full-text enrichment: requested top 0; attempted 0; available 0; missing 0; errors 0.

## Rank Sensitivity

Sensitivity profiles: Balanced PaperRank, Influence Heavy, Method + Reproducibility Heavy, Frontier Heavy, Topic Heavy.
Stability summary: 2 stable, 1 sensitive, 22 volatile; top paper stable across profiles: yes.

| Base Rank | Paper | Stability | Rank Range | Score Range |
| ---: | --- | --- | ---: | ---: |
| 14 | Automated Radiology Report Generation: A Review of Recent Advances | volatile | 12 | 10.5 |
| 8 | HARE: an entity and relation centric evaluation framework for histopathology reports | volatile | 11 | 16.5 |
| 12 | Knowledge-enhanced visual-language pre-training on chest radiology images | volatile | 11 | 11.8 |
| 19 | RadGraph-XL | volatile | 9 | 24.8 |
| 6 | HeadCT-ONE: Enabling Granular and Controllable Automated Evaluation of Head CT Radiology Report Generation | volatile | 8 | 13.5 |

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
Top action: Read #1: RadGraph: Extracting Clinical Entities and Relations from Radiology Reports

| Priority | Type | Action | Paper ID |
| --- | --- | --- | --- |
| high | read | Read #1: RadGraph: Extracting Clinical Entities and Relations from Radiology Reports | W3188252230 |
| high | replicate | Start completed reproduction notes for the top ranked papers | n/a |
| high | calibrate | Collect independent read-order preferences | n/a |
| high | compare_weights | Stress-test rank movement for #3: RadGraph2: Modeling Disease Progression in Radiology Reports via Hierarchical Information Extraction | W4385750370 |

## Field Map

- Cluster Computer science: 21 seed papers, 0 expanded context papers, 2162 total citations; average ReadFirst 46.7; years 2021-2026.
- Cluster Biomedical Text Mining and Ontologies: 14 seed papers, 0 expanded context papers, 681 total citations; average ReadFirst 44.8; years 2021-2026.
- Cluster Multimodal Machine Learning Applications: 10 seed papers, 0 expanded context papers, 1609 total citations; average ReadFirst 47.2; years 2022-2024.
- Cluster Artificial Intelligence in Healthcare and Education: 6 seed papers, 0 expanded context papers, 931 total citations; average ReadFirst 45.1; years 2023-2024.
- Cluster Topic Modeling: 5 seed papers, 0 expanded context papers, 191 total citations; average ReadFirst 42.6; years 2024-2026.
- Cluster Radiology: 4 seed papers, 0 expanded context papers, 712 total citations; average ReadFirst 53.4; years 2021-2026.

- #1 RadGraph: Extracting Clinical Entities and Relations from Radiology Reports — foundation, bridge in Biomedical Text Mining and Ontologies. ReadFirst 81.5/100; foundation signal from impact 100.0, graph 100.0, local in-degree 16; bridge signal from 16 local citation edges or multiple field labels.
- #2 RadGraph-XL: A Large-Scale Expert-Annotated Dataset for Entity and Relation Extraction from Radiology Reports — foundation, frontier, bridge in Biomedical Text Mining and Ontologies. ReadFirst 67.0/100; foundation signal from impact 98.8, graph 9.2, local in-degree 2; frontier signal from year 2024 and velocity 74.8; bridge signal from 7 local citation edges or multiple field labels.
- #3 RadGraph2: Modeling Disease Progression in Radiology Reports via Hierarchical Information Extraction — foundation, bridge in Biomedical Text Mining and Ontologies. ReadFirst 58.6/100; foundation signal from impact 95.3, graph 10.1, local in-degree 2; bridge signal from 4 local citation edges or multiple field labels.
- #4 Improving the Factual Correctness of Radiology Report Generation with Semantic Rewards — foundation, bridge in Multimodal Machine Learning Applications. ReadFirst 55.8/100; foundation signal from impact 96.8, graph 22.4, local in-degree 6; bridge signal from 7 local citation edges or multiple field labels.
- #5 Evaluating progress in automatic chest X-ray radiology report generation — foundation, frontier, bridge in Artificial Intelligence in Healthcare and Education. ReadFirst 54.7/100; foundation signal from impact 99.2, graph 27.0, local in-degree 5; frontier signal from year 2023 and velocity 100.0; bridge signal from 6 local citation edges or multiple field labels.
- #6 HeadCT-ONE: Enabling Granular and Controllable Automated Evaluation of Head CT Radiology Report Generation — foundation, bridge in Biomedical Text Mining and Ontologies. ReadFirst 51.1/100; foundation signal from impact 81.2, graph 6.3, local in-degree 0; bridge signal from 4 local citation edges or multiple field labels.

## Methodology And Reproducibility Evidence

- #1 RadGraph: Extracting Clinical Entities and Relations from Radiology Reports — methodology marker `dataset` in abstract_inverted_index: "critical healthcare applications. In our work, we present RadGraph, a dataset of entities and relations in full-text chest X-ray radiology reports"
- #1 RadGraph: Extracting Clinical Entities and Relations from Radiology Reports — methodology marker `dataset` in abstract_inverted_index: "we designed to structure radiology reports. We release a development dataset, which contains board-certified radiologist annotations for 500 radio"
- #1 RadGraph: Extracting Clinical Entities and Relations from Radiology Reports — methodology marker `dataset` in abstract_inverted_index: "radiologist annotations for 500 radiology reports from the MIMIC-CXR dataset (14,579 entities and 10,889 relations), and a test dataset, which con"
- #1 RadGraph: Extracting Clinical Entities and Relations from Radiology Reports — methodology marker `dataset` in abstract_inverted_index: "MIMIC-CXR dataset (14,579 entities and 10,889 relations), and a test dataset, which contains two independent sets of board-certified radiologist a"
- #1 RadGraph: Extracting Clinical Entities and Relations from Radiology Reports — methodology marker `dataset` in abstract_inverted_index: "100 radiology reports split equally across the MIMIC-CXR and CheXpert datasets. Using these datasets, we train and test a deep learning model, RadGr"
- #2 RadGraph-XL: A Large-Scale Expert-Annotated Dataset for Entity and Relation Extraction from Radiology Reports — methodology marker `dataset` in display_name: "RadGraph-XL: A Large-Scale Expert-Annotated Dataset for Entity and Relation Extraction from Radiology Reports"
- #2 RadGraph-XL: A Large-Scale Expert-Annotated Dataset for Entity and Relation Extraction from Radiology Reports — methodology marker `dataset` in abstract_inverted_index: "gy reports, we introduce RadGraph-XL, a large-scale, expert-annotated dataset for clinical entity and relation extraction. RadGraph-XL consists of"
- #2 RadGraph-XL: A Large-Scale Expert-Annotated Dataset for Entity and Relation Extraction from Radiology Reports — methodology marker `evaluation` in abstract_inverted_index: "sformer-based models for clinical entity and relation extraction. Our evaluations include comprehensive ablation studies as well as an expert reader st"
- #2 RadGraph-XL: A Large-Scale Expert-Annotated Dataset for Entity and Relation Extraction from Radiology Reports — methodology marker `ablation` in abstract_inverted_index: "entity and relation extraction. Our evaluations include comprehensive ablation studies as well as an expert reader study that evaluates trained mode"
- #2 RadGraph-XL: A Large-Scale Expert-Annotated Dataset for Entity and Relation Extraction from Radiology Reports — methodology marker `result` in abstract_inverted_index: "ert reader study that evaluates trained models on out-of-domain data. Results demonstrate that our model surpasses the performance of previous meth"
- #3 RadGraph2: Modeling Disease Progression in Radiology Reports via Hierarchical Information Extraction — methodology marker `dataset` in abstract_inverted_index: "We present RadGraph2, a novel dataset for extracting information from radiology reports that focuses on cap"
- #3 RadGraph2: Modeling Disease Progression in Radiology Reports via Hierarchical Information Extraction — methodology marker `dataset` in abstract_inverted_index: "elation extraction compared to those trained on the original RadGraph dataset. Our work provides the foundation for developing automated systems th"
- #3 RadGraph2: Modeling Disease Progression in Radiology Reports via Hierarchical Information Extraction — reproducibility marker `dataset` in abstract_inverted_index: "We present RadGraph2, a novel dataset for extracting information from radiology reports that focuses on cap"
- #3 RadGraph2: Modeling Disease Progression in Radiology Reports via Hierarchical Information Extraction — reproducibility marker `dataset` in abstract_inverted_index: "elation extraction compared to those trained on the original RadGraph dataset. Our work provides the foundation for developing automated systems th"
- #4 Improving the Factual Correctness of Radiology Report Generation with Semantic Rewards — methodology marker `metric` in abstract_inverted_index: "ms have achieved promising performance as measured by widely used NLG metrics such as BLEU and CIDEr. However, the current systems face important l"
- #4 Improving the Factual Correctness of Radiology Report Generation with Semantic Rewards — methodology marker `metric` in abstract_inverted_index: "plexity in architecture that offers only marginal improvements on NLG metrics. Secondly, these systems that achieve high performance on these metri"
- #4 Improving the Factual Correctness of Radiology Report Generation with Semantic Rewards — methodology marker `metric` in abstract_inverted_index: "trics. Secondly, these systems that achieve high performance on these metrics are not always factually complete or consistent due to both inadequat"
- #4 Improving the Factual Correctness of Radiology Report Generation with Semantic Rewards — methodology marker `evaluation` in abstract_inverted_index: "factually complete or consistent due to both inadequate training and evaluation. Recent studies have shown the systems can be substantially improved"
- #4 Improving the Factual Correctness of Radiology Report Generation with Semantic Rewards — methodology marker `dataset` in abstract_inverted_index: "generated radiology reports. More precisely, we leverage the RadGraph dataset containing annotated chest X-ray reports with entities and relations"
- #5 Evaluating progress in automatic chest X-ray radiology report generation — methodology marker `metric` in abstract_inverted_index: "ogists. However, evaluating the correctness of these reports requires metrics that can capture clinically pertinent differences. In this study, we"
- #5 Evaluating progress in automatic chest X-ray radiology report generation — methodology marker `metric` in abstract_inverted_index: "rences. In this study, we investigate the alignment between automated metrics and radiologists' scoring of errors in report generation. We address"
- #5 Evaluating progress in automatic chest X-ray radiology report generation — methodology marker `metric` in abstract_inverted_index: "f errors in report generation. We address the limitations of existing metrics by proposing new metrics, RadGraph F1 and RadCliQ, which demonstrate"
- #5 Evaluating progress in automatic chest X-ray radiology report generation — methodology marker `metric` in abstract_inverted_index: "tion. We address the limitations of existing metrics by proposing new metrics, RadGraph F1 and RadCliQ, which demonstrate stronger correlation with"
- #5 Evaluating progress in automatic chest X-ray radiology report generation — methodology marker `evaluation` in abstract_inverted_index: "nd RadCliQ, which demonstrate stronger correlation with radiologists' evaluations. In addition, we analyze the failure modes of the metrics to understa"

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

- Papers: `radgraph-entity-relation-extraction-radiology-papers.jsonl`
- Scores: `radgraph-entity-relation-extraction-radiology-scores.jsonl`
- Score audit: `radgraph-entity-relation-extraction-radiology-score-audit.md`
- Rank sensitivity: `radgraph-entity-relation-extraction-radiology-rank-sensitivity.json`
- Citation graph: `radgraph-entity-relation-extraction-radiology-citation-graph.json`
- Graph explorer: `radgraph-entity-relation-extraction-radiology-graph-explorer.html`
- Field map: `radgraph-entity-relation-extraction-radiology-field-map.json`
- Provenance: `radgraph-entity-relation-extraction-radiology-rank.provenance.md`
