# PaperRank: radiology report generation evaluation metric clinical efficacy

Generated: 2026-12-07T03:25:05.685Z
Source: OpenAlex Works API

## Ranked Papers

| Rank | ReadFirst | Paper | Year | Impact | Graph | Method | Repro |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 73.9 | [Cross-modal Memory Networks for Radiology Report Generation](<https://doi.org/10.18653/v1/2021.acl-long.459>) | 2021 | 98.8 | 100.0 | 35.0 | 37.0 |
| 2 | 66.7 | [RaTEScore: A Metric for Radiology Report Generation](<https://doi.org/10.18653/v1/2024.emnlp-main.836>) | 2024 | 98.0 | 23.7 | 48.0 | 37.0 |
| 3 | 65.0 | [Interactive and Explainable Region-guided Radiology Report Generation](<https://doi.org/10.1109/cvpr52729.2023.00718>) | 2023 | 99.4 | 31.4 | 21.0 | 81.0 |
| 4 | 63.0 | [Radiology report generation with a learned knowledge base and multi-modal alignment](<https://doi.org/10.1016/j.media.2023.102798>) | 2023 | 99.7 | 30.6 | 35.0 | 81.0 |
| 5 | 59.2 | [Reinforced Cross-modal Alignment for Radiology Report Generation](<https://doi.org/10.18653/v1/2022.findings-acl.38>) | 2022 | 98.3 | 24.3 | 35.0 | 37.0 |
| 6 | 56.9 | [RaTEScore: A Metric for Radiology Report Generation](<https://doi.org/10.1101/2024.06.24.24309405>) | 2024 | 67.5 | 12.8 | 48.0 | 37.0 |
| 7 | 56.6 | [KiUT: Knowledge-injected U-Transformer for Radiology Report Generation](<https://doi.org/10.1109/cvpr52729.2023.01897>) | 2023 | 98.8 | 27.2 | 35.0 | 37.0 |
| 8 | 56.2 | [R2GenGPT: Radiology Report Generation with frozen LLMs](<https://doi.org/10.1016/j.metrad.2023.100033>) | 2023 | 99.8 | 17.1 | 14.0 | 74.0 |
| 9 | 55.4 | [METransformer: Radiology Report Generation by Transformer with Multiple Learnable Expert Tokens](<https://doi.org/10.1109/cvpr52729.2023.01112>) | 2023 | 99.2 | 32.4 | 35.0 | 30.0 |
| 10 | 54.6 | [Cross-modal Memory Networks for Radiology Report Generation](<http://arxiv.org/abs/2204.13258>) | 2022 | 82.9 | 38.3 | 35.0 | 37.0 |
| 11 | 53.4 | [Bootstrapping Large Language Models for Radiology Report Generation](<https://doi.org/10.1609/aaai.v38i17.29826>) | 2024 | 99.1 | 18.3 | 28.0 | 37.0 |
| 12 | 53.4 | [Automated Radiology Report Generation: A Review of Recent Advances](<https://doi.org/10.1109/rbme.2024.3408456>) | 2024 | 92.6 | 14.6 | 42.0 | 37.0 |
| 13 | 52.1 | [Advancements in Radiology Report Generation: A Comprehensive Analysis](<https://doi.org/10.3390/bioengineering12070693>) | 2025 | 78.3 | 12.8 | 54.0 | 37.0 |
| 14 | 51.1 | [Deep learning approaches to automatic radiology report generation: A systematic review](<https://doi.org/10.1016/j.imu.2023.101273>) | 2023 | 61.7 | 16.2 | 35.0 | 37.0 |
| 15 | 49.3 | [A Clinically-Informed Framework for Evaluating Vision-Language Models in Radiology Report Generation: Taxonomy of Errors and Risk-Aware Metric](<https://doi.org/10.1101/2025.07.13.25331222>) | 2025 | 37.0 | 12.8 | 35.0 | 74.0 |

## How The Score Works

`ReadFirstScore` is a weighted average over available components: 30% topical relevance, 20% citation impact, 20% graph prestige, 10% citation velocity, 10% methodology quality, and 10% reproducibility.

- Citation impact uses OpenAlex field/year/type/subfield-normalized citation percentile when present; otherwise it falls back to candidate-local log citation count and marks lower confidence.
- Graph prestige uses PageRank-style propagation over local `referenced_works` edges.
- Citation velocity estimates citations per publication-year so old papers do not win only because they had more time to collect citations.
- Methodology quality is a deterministic screening rubric over metadata, abstracts, and enriched full text when available. It is not claim validation.
- Reproducibility screens for open-access, PDF, code, dataset, and artifact signals in metadata, abstracts, URLs, and enriched full text when available.

Graph status: The seed plus citation-neighborhood graph contained citation edges, so graph prestige contributed to the final score.
Citation expansion: requested 0 per seed; seeds 25; expanded papers 0; graph papers 25; edges 66.
Full-text enrichment: requested top 0; attempted 0; available 0; missing 0; errors 0.

## Rank Sensitivity

Sensitivity profiles: Balanced PaperRank, Influence Heavy, Method + Reproducibility Heavy, Frontier Heavy, Topic Heavy.
Stability summary: 0 stable, 2 sensitive, 23 volatile; top paper stable across profiles: no.

| Base Rank | Paper | Stability | Rank Range | Score Range |
| ---: | --- | --- | ---: | ---: |
| 21 | ReportQA: QA-Based Radiology Report Evaluation | volatile | 19 | 19.7 |
| 18 | Radiology-Aware Model-Based Evaluation Metric for Report Generation | volatile | 17 | 15.5 |
| 15 | A Clinically-Informed Framework for Evaluating Vision-Language Models in Radiology Report Generation: Taxonomy of Errors and Risk-Aware Metric | volatile | 15 | 18.0 |
| 9 | METransformer: Radiology Report Generation by Transformer with Multiple Learnable Expert Tokens | volatile | 12 | 13.3 |
| 16 | Progressive Transformer-Based Generation of Radiology Reports | volatile | 10 | 12.1 |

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
Top action: Read #1: Cross-modal Memory Networks for Radiology Report Generation

| Priority | Type | Action | Paper ID |
| --- | --- | --- | --- |
| high | read | Read #1: Cross-modal Memory Networks for Radiology Report Generation | W3173688449 |
| high | replicate | Start completed reproduction notes for the top ranked papers | n/a |
| high | calibrate | Collect independent read-order preferences | n/a |
| medium | compare_weights | Stress-test rank movement for #1: Cross-modal Memory Networks for Radiology Report Generation | W3173688449 |

## Field Map

- Cluster Multimodal Machine Learning Applications: 25 seed papers, 0 expanded context papers, 3640 total citations; average ReadFirst 52.5; years 2021-2026.
- Cluster Computer science: 21 seed papers, 0 expanded context papers, 3500 total citations; average ReadFirst 53.4; years 2021-2026.
- Cluster Artificial Intelligence in Healthcare and Education: 7 seed papers, 0 expanded context papers, 367 total citations; average ReadFirst 49.4; years 2023-2026.
- Cluster Medical physics: 3 seed papers, 0 expanded context papers, 618 total citations; average ReadFirst 54.8; years 2023-2026.
- Cluster Metric (unit): 3 seed papers, 0 expanded context papers, 198 total citations; average ReadFirst 57.1; years 2023-2024.
- Cluster Modal: 2 seed papers, 0 expanded context papers, 740 total citations; average ReadFirst 66.5; years 2021-2022.

- #1 Cross-modal Memory Networks for Radiology Report Generation — foundation, bridge in Multimodal Machine Learning Applications. ReadFirst 73.9/100; foundation signal from impact 98.8, graph 100.0, local in-degree 13; bridge signal from 13 local citation edges or multiple field labels.
- #2 RaTEScore: A Metric for Radiology Report Generation — foundation, frontier, bridge in Topic Modeling. ReadFirst 66.7/100; foundation signal from impact 98.0, graph 23.7, local in-degree 1; frontier signal from year 2024 and velocity 79.2; bridge signal from 1 local citation edges or multiple field labels.
- #3 Interactive and Explainable Region-guided Radiology Report Generation — foundation, frontier, bridge, reproducibility_anchor in Multimodal Machine Learning Applications. ReadFirst 65.0/100; foundation signal from impact 99.4, graph 31.4, local in-degree 8; frontier signal from year 2023 and velocity 100.0; bridge signal from 10 local citation edges or multiple field labels; reproducibility 81.0.
- #4 Radiology report generation with a learned knowledge base and multi-modal alignment — foundation, frontier, bridge, reproducibility_anchor in Multimodal Machine Learning Applications. ReadFirst 63.0/100; foundation signal from impact 99.7, graph 30.6, local in-degree 5; frontier signal from year 2023 and velocity 91.9; bridge signal from 5 local citation edges or multiple field labels; reproducibility 81.0.
- #5 Reinforced Cross-modal Alignment for Radiology Report Generation — foundation, bridge in Multimodal Machine Learning Applications. ReadFirst 59.2/100; foundation signal from impact 98.3, graph 24.3, local in-degree 5; bridge signal from 6 local citation edges or multiple field labels.
- #6 RaTEScore: A Metric for Radiology Report Generation — frontier, bridge in Multimodal Machine Learning Applications. ReadFirst 56.9/100; frontier signal from year 2024 and velocity 66.8; bridge signal from 0 local citation edges or multiple field labels.

## Methodology And Reproducibility Evidence

- #1 Cross-modal Memory Networks for Radiology Report Generation — methodology marker `result` in abstract_inverted_index: "litate the interaction and generation across modalities. Experimental results illustrate the effectiveness of our proposed model, where state-of-th"
- #1 Cross-modal Memory Networks for Radiology Report Generation — methodology marker `benchmark` in abstract_inverted_index: "el, where state-of-the-art performance is achieved on two widely used benchmark datasets, i.e., IU X-Ray and MIMIC-CXR. Further analyses also prove t"
- #1 Cross-modal Memory Networks for Radiology Report Generation — methodology marker `dataset` in abstract_inverted_index: "state-of-the-art performance is achieved on two widely used benchmark datasets, i.e., IU X-Ray and MIMIC-CXR. Further analyses also prove that our m"
- #1 Cross-modal Memory Networks for Radiology Report Generation — reproducibility marker `dataset` in abstract_inverted_index: "state-of-the-art performance is achieved on two widely used benchmark datasets, i.e., IU X-Ray and MIMIC-CXR. Further analyses also prove that our m"
- #2 RaTEScore: A Metric for Radiology Report Generation — methodology marker `metric` in display_name: "RaTEScore: A Metric for Radiology Report Generation"
- #2 RaTEScore: A Metric for Radiology Report Generation — methodology marker `metric` in abstract_inverted_index: "This paper introduces a novel, entity-aware metric, termed as Radiological Report (Text) Evaluation (RaTEScore), to asse"
- #2 RaTEScore: A Metric for Radiology Report Generation — methodology marker `evaluation` in abstract_inverted_index: "es a novel, entity-aware metric, termed as Radiological Report (Text) Evaluation (RaTEScore), to assess the quality of medical reports generated by AI"
- #2 RaTEScore: A Metric for Radiology Report Generation — methodology marker `dataset` in abstract_inverted_index: "on expressions. Technically, we developed a comprehensive medical NER dataset, RaTE-NER, and trained an NER model specifically for this purpose. Th"
- #2 RaTEScore: A Metric for Radiology Report Generation — methodology marker `metric` in abstract_inverted_index: "f complex radiological reports into constituent medical entities. The metric itself is derived by comparing the similarity of entity embeddings, o"
- #3 Interactive and Explainable Region-guided Radiology Report Generation — methodology marker `experiment` in abstract_inverted_index: "duces a high degree of transparency and explainability. Comprehensive experiments demonstrate our method's effectiveness in report generation, outperfo"
- #3 Interactive and Explainable Region-guided Radiology Report Generation — reproducibility marker `code` in abstract_inverted_index: "te-of-the-art models, and highlight its interactive capabilities. The code and checkpoints are available at https://github.com/ttanida/rgrg."
- #3 Interactive and Explainable Region-guided Radiology Report Generation — reproducibility marker `checkpoint` in abstract_inverted_index: "-art models, and highlight its interactive capabilities. The code and checkpoints are available at https://github.com/ttanida/rgrg."
- #3 Interactive and Explainable Region-guided Radiology Report Generation — reproducibility marker `github` in abstract_inverted_index: "ctive capabilities. The code and checkpoints are available at https://github.com/ttanida/rgrg."
- #4 Radiology report generation with a learned knowledge base and multi-modal alignment — methodology marker `metric` in abstract_inverted_index: "eature space. We evaluate the performance of the proposed model using metrics from both natural language generation and clinic efficacy on the publ"
- #4 Radiology report generation with a learned knowledge base and multi-modal alignment — methodology marker `dataset` in abstract_inverted_index: "ge generation and clinic efficacy on the public IU-Xray and MIMIC-CXR datasets. Our ablation study shows that each module contributes to improving t"
- #4 Radiology report generation with a learned knowledge base and multi-modal alignment — methodology marker `ablation` in abstract_inverted_index: "and clinic efficacy on the public IU-Xray and MIMIC-CXR datasets. Our ablation study shows that each module contributes to improving the quality of"
- #4 Radiology report generation with a learned knowledge base and multi-modal alignment — methodology marker `metric` in abstract_inverted_index: "our approach outperforms state-of-the-art methods over almost all the metrics. Code is available at https://github.com/LX-doctorAI1/M2KT."
- #4 Radiology report generation with a learned knowledge base and multi-modal alignment — reproducibility marker `dataset` in abstract_inverted_index: "ge generation and clinic efficacy on the public IU-Xray and MIMIC-CXR datasets. Our ablation study shows that each module contributes to improving t"
- #5 Reinforced Cross-modal Alignment for Radiology Report Generation — methodology marker `result` in abstract_inverted_index: "not directly related to how images and texts are mapped. Experimental results on two English radiology report datasets, i.e., IU X-Ray and MIMIC-CX"
- #5 Reinforced Cross-modal Alignment for Radiology Report Generation — methodology marker `dataset` in abstract_inverted_index: "exts are mapped. Experimental results on two English radiology report datasets, i.e., IU X-Ray and MIMIC-CXR, show the effectiveness of our approach"
- #5 Reinforced Cross-modal Alignment for Radiology Report Generation — methodology marker `result` in abstract_inverted_index: "R, show the effectiveness of our approach, where the state-of-the-art results are achieved. We further conduct human evaluation and case study whic"
- #5 Reinforced Cross-modal Alignment for Radiology Report Generation — methodology marker `evaluation` in abstract_inverted_index: "e the state-of-the-art results are achieved. We further conduct human evaluation and case study which confirm the validity of the reinforced algorithm"
- #5 Reinforced Cross-modal Alignment for Radiology Report Generation — reproducibility marker `dataset` in abstract_inverted_index: "exts are mapped. Experimental results on two English radiology report datasets, i.e., IU X-Ray and MIMIC-CXR, show the effectiveness of our approach"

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

- Papers: `radiology-report-generation-evaluation-metric-papers.jsonl`
- Scores: `radiology-report-generation-evaluation-metric-scores.jsonl`
- Score audit: `radiology-report-generation-evaluation-metric-score-audit.md`
- Rank sensitivity: `radiology-report-generation-evaluation-metric-rank-sensitivity.json`
- Citation graph: `radiology-report-generation-evaluation-metric-citation-graph.json`
- Graph explorer: `radiology-report-generation-evaluation-metric-graph-explorer.html`
- Field map: `radiology-report-generation-evaluation-metric-field-map.json`
- Provenance: `radiology-report-generation-evaluation-metric-rank.provenance.md`
