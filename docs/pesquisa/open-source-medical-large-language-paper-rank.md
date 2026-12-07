# PaperRank: open-source medical large language models clinical notes

Generated: 2026-12-07T03:27:19.257Z
Source: OpenAlex Works API

## Ranked Papers

| Rank | ReadFirst | Paper | Year | Impact | Graph | Method | Repro |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 74.2 | [Large language models encode clinical knowledge](<https://doi.org/10.1038/s41586-023-06291-2>) | 2023 | 100.0 | 87.3 | 47.0 | 37.0 |
| 2 | 72.3 | [Large language models are few-shot clinical information extractors](<https://doi.org/10.18653/v1/2022.emnlp-main.130>) | 2022 | 99.8 | 100.0 | 28.0 | 37.0 |
| 3 | 63.8 | [PMC-LLaMA: toward building open-source language models for medicine](<https://doi.org/10.1093/jamia/ocae045>) | 2024 | 99.9 | 22.5 | 42.0 | 74.0 |
| 4 | 62.9 | [Publicly Shareable Clinical Large Language Model Built on Synthetic Clinical Notes](<https://doi.org/10.18653/v1/2024.findings-acl.305>) | 2024 | 98.2 | 8.6 | 35.0 | 67.0 |
| 5 | 62.3 | [Medical foundation large language models for comprehensive text analysis and beyond](<https://doi.org/10.1038/s41746-025-01533-1>) | 2025 | 99.6 | 8.6 | 35.0 | 30.0 |
| 6 | 61.7 | [MEDITRON-70B: Scaling Medical Pretraining for Large Language Models](<http://arxiv.org/abs/2311.16079>) | 2023 | 76.4 | 34.7 | 35.0 | 67.0 |
| 7 | 60.9 | [BioMistral: A Collection of Open-Source Pretrained Large Language Models for Medical Domains](<https://doi.org/10.18653/v1/2024.findings-acl.348>) | 2024 | 99.9 | 14.8 | 42.0 | 37.0 |
| 8 | 58.9 | [Adapted large language models can outperform medical experts in clinical text summarization](<https://doi.org/10.1038/s41591-024-02855-5>) | 2024 | 100.0 | 14.2 | 42.0 | 37.0 |
| 9 | 57.3 | [Enhancing medical coding efficiency through domain-specific fine-tuned large language models](<https://doi.org/10.1038/s44401-025-00018-3>) | 2025 | 99.4 | 8.6 | 21.0 | 67.0 |
| 10 | 56.3 | [Large Language Models in Healthcare and Medical Domain: A Review](<https://doi.org/10.3390/informatics11030057>) | 2024 | 99.5 | 8.6 | 46.0 | 30.0 |
| 11 | 55.2 | [Understanding contraceptive switching rationales from real world clinical notes using large language models](<https://doi.org/10.1038/s41746-025-01615-0>) | 2025 | 90.8 | 8.6 | 21.0 | 37.0 |
| 12 | 55.2 | [Medical large language models are vulnerable to data-poisoning attacks](<https://doi.org/10.1038/s41591-024-03445-1>) | 2025 | 99.9 | 8.6 | 42.0 | 37.0 |
| 13 | 54.2 | [Publicly Shareable Clinical Large Language Model Built on Synthetic Clinical Notes](<http://arxiv.org/abs/2309.00237>) | 2023 | 47.7 | 8.6 | 35.0 | 74.0 |
| 14 | 52.4 | [Clinical Camel: An Open Expert-Level Medical Language Model with Dialogue-Based Knowledge Encoding](<http://arxiv.org/abs/2305.12031>) | 2023 | 62.4 | 36.8 | 35.0 | 30.0 |
| 15 | 51.6 | [Investigating Stigmatizing Language in Clinical Documentation with Open-Source Large Language Models](<https://doi.org/10.18653/v1/2026.bionlp-1.39>) | 2026 | 69.2 | 8.6 | 35.0 | 30.0 |

## How The Score Works

`ReadFirstScore` is a weighted average over available components: 30% topical relevance, 20% citation impact, 20% graph prestige, 10% citation velocity, 10% methodology quality, and 10% reproducibility.

- Citation impact uses OpenAlex field/year/type/subfield-normalized citation percentile when present; otherwise it falls back to candidate-local log citation count and marks lower confidence.
- Graph prestige uses PageRank-style propagation over local `referenced_works` edges.
- Citation velocity estimates citations per publication-year so old papers do not win only because they had more time to collect citations.
- Methodology quality is a deterministic screening rubric over metadata, abstracts, and enriched full text when available. It is not claim validation.
- Reproducibility screens for open-access, PDF, code, dataset, and artifact signals in metadata, abstracts, URLs, and enriched full text when available.

Graph status: The seed plus citation-neighborhood graph contained citation edges, so graph prestige contributed to the final score.
Citation expansion: requested 0 per seed; seeds 25; expanded papers 0; graph papers 25; edges 40.
Full-text enrichment: requested top 0; attempted 0; available 0; missing 0; errors 0.

## Rank Sensitivity

Sensitivity profiles: Balanced PaperRank, Influence Heavy, Method + Reproducibility Heavy, Frontier Heavy, Topic Heavy.
Stability summary: 0 stable, 5 sensitive, 20 volatile; top paper stable across profiles: no.

| Base Rank | Paper | Stability | Rank Range | Score Range |
| ---: | --- | --- | ---: | ---: |
| 13 | Publicly Shareable Clinical Large Language Model Built on Synthetic Clinical Notes | volatile | 13 | 20.1 |
| 17 | Me-LLaMA: Foundation Large Language Models for Medical Applications | volatile | 13 | 14.0 |
| 15 | Investigating Stigmatizing Language in Clinical Documentation with Open-Source Large Language Models | volatile | 10 | 19.0 |
| 11 | Understanding contraceptive switching rationales from real world clinical notes using large language models | volatile | 10 | 17.8 |
| 5 | Medical foundation large language models for comprehensive text analysis and beyond | volatile | 9 | 19.0 |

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
Top action: Read #1: Large language models encode clinical knowledge

| Priority | Type | Action | Paper ID |
| --- | --- | --- | --- |
| high | read | Read #1: Large language models encode clinical knowledge | W4384071683 |
| high | replicate | Start completed reproduction notes for the top ranked papers | n/a |
| high | calibrate | Collect independent read-order preferences | n/a |
| medium | compare_weights | Stress-test rank movement for #1: Large language models encode clinical knowledge | W4384071683 |

## Field Map

- Cluster Computer science: 20 seed papers, 0 expanded context papers, 14587 total citations; average ReadFirst 55.5; years 2022-2026.
- Cluster Artificial Intelligence in Healthcare and Education: 13 seed papers, 0 expanded context papers, 11411 total citations; average ReadFirst 55.2; years 2023-2026.
- Cluster Topic Modeling: 9 seed papers, 0 expanded context papers, 4704 total citations; average ReadFirst 56.3; years 2022-2026.
- Cluster Machine Learning in Healthcare: 8 seed papers, 0 expanded context papers, 2631 total citations; average ReadFirst 53.9; years 2022-2026.
- Cluster Natural language processing: 5 seed papers, 0 expanded context papers, 1825 total citations; average ReadFirst 54.1; years 2024-2026.
- Cluster Benchmark (surveying): 4 seed papers, 0 expanded context papers, 8938 total citations; average ReadFirst 58.6; years 2023-2024.

- #1 Large language models encode clinical knowledge — foundation, frontier, bridge in Artificial Intelligence in Healthcare and Education. ReadFirst 74.2/100; foundation signal from impact 100.0, graph 87.3, local in-degree 14; frontier signal from year 2023 and velocity 100.0; bridge signal from 15 local citation edges or multiple field labels.
- #2 Large language models are few-shot clinical information extractors — foundation, bridge in Topic Modeling. ReadFirst 72.3/100; foundation signal from impact 99.8, graph 100.0, local in-degree 6; bridge signal from 6 local citation edges or multiple field labels.
- #3 PMC-LLaMA: toward building open-source language models for medicine — foundation, frontier, bridge, reproducibility_anchor in Topic Modeling. ReadFirst 63.8/100; foundation signal from impact 99.9, graph 22.5, local in-degree 5; frontier signal from year 2024 and velocity 75.4; bridge signal from 7 local citation edges or multiple field labels; reproducibility 74.0.
- #4 Publicly Shareable Clinical Large Language Model Built on Synthetic Clinical Notes — foundation, frontier, bridge, reproducibility_anchor in Artificial Intelligence in Healthcare and Education. ReadFirst 62.9/100; foundation signal from impact 98.2, graph 8.6, local in-degree 0; frontier signal from year 2024 and velocity 40.6; bridge signal from 2 local citation edges or multiple field labels; reproducibility 67.0.
- #5 Medical foundation large language models for comprehensive text analysis and beyond — foundation, frontier, bridge in Artificial Intelligence in Healthcare and Education. ReadFirst 62.3/100; foundation signal from impact 99.6, graph 8.6, local in-degree 0; frontier signal from year 2025 and velocity 56.5; bridge signal from 3 local citation edges or multiple field labels.
- #6 MEDITRON-70B: Scaling Medical Pretraining for Large Language Models — foundation, frontier, bridge, reproducibility_anchor in Artificial Intelligence in Healthcare and Education. ReadFirst 61.7/100; foundation signal from impact 76.4, graph 34.7, local in-degree 6; frontier signal from year 2023 and velocity 72.2; bridge signal from 8 local citation edges or multiple field labels; reproducibility 67.0.

## Methodology And Reproducibility Evidence

- #1 Large language models encode clinical knowledge — methodology marker `evaluation` in abstract_inverted_index: "o assess the clinical knowledge of models typically rely on automated evaluations based on limited benchmarks. Here, to address these limitations, we p"
- #1 Large language models encode clinical knowledge — methodology marker `benchmark` in abstract_inverted_index: "ge of models typically rely on automated evaluations based on limited benchmarks. Here, to address these limitations, we present MultiMedQA, a benchma"
- #1 Large language models encode clinical knowledge — methodology marker `benchmark` in abstract_inverted_index: "chmarks. Here, to address these limitations, we present MultiMedQA, a benchmark combining six existing medical question answering datasets spanning p"
- #1 Large language models encode clinical knowledge — methodology marker `dataset` in abstract_inverted_index: "iMedQA, a benchmark combining six existing medical question answering datasets spanning professional medicine, research and consumer queries and a n"
- #1 Large language models encode clinical knowledge — methodology marker `dataset` in abstract_inverted_index: "anning professional medicine, research and consumer queries and a new dataset of medical questions searched online, HealthSearchQA. We propose a hu"
- #2 Large language models are few-shot clinical information extractors — methodology marker `dataset` in abstract_inverted_index: "ariables trapped in clinical notes. However, roadblocks have included dataset shift from the general domain and a lack of public clinical corpora a"
- #2 Large language models are few-shot clinical information extractors — methodology marker `dataset` in abstract_inverted_index: "dearth of available data to evaluate these systems, we introduce new datasets for benchmarking few-shot clinical information extraction based on a"
- #2 Large language models are few-shot clinical information extractors — methodology marker `dataset` in abstract_inverted_index: "al information extraction based on a manual re-annotation of the CASI dataset (Moon et al., 2014) for new tasks. On the clinical extraction tasks w"
- #2 Large language models are few-shot clinical information extractors — methodology marker `baseline` in abstract_inverted_index: "he GPT-3 systems significantly outperform existing zero- and few-shot baselines."
- #2 Large language models are few-shot clinical information extractors — reproducibility marker `dataset` in abstract_inverted_index: "ariables trapped in clinical notes. However, roadblocks have included dataset shift from the general domain and a lack of public clinical corpora a"
- #3 PMC-LLaMA: toward building open-source language models for medicine — methodology marker `result` in abstract_inverted_index: "tionale for reasoning, and conversational dialogues with 202M tokens. RESULTS: While evaluating various public medical QA benchmarks and manual rat"
- #3 PMC-LLaMA: toward building open-source language models for medicine — methodology marker `benchmark` in abstract_inverted_index: "with 202M tokens. RESULTS: While evaluating various public medical QA benchmarks and manual rating, our lightweight PMC-LLaMA, which consists of only"
- #3 PMC-LLaMA: toward building open-source language models for medicine — methodology marker `dataset` in abstract_inverted_index: "superior performance, even surpassing ChatGPT. All models, codes, and datasets for instruction tuning will be released to the research community. DI"
- #3 PMC-LLaMA: toward building open-source language models for medicine — methodology marker `ablation` in abstract_inverted_index: "trainable basic generative language backbone; (2) we conduct thorough ablation studies to demonstrate the effectiveness of each proposed component,"
- #3 PMC-LLaMA: toward building open-source language models for medicine — methodology marker `dataset` in abstract_inverted_index: "s affect medical LLMs; (3) we contribute a large-scale, comprehensive dataset for instruction tuning. CONCLUSION: In this article, we systematicall"
- #4 Publicly Shareable Clinical Large Language Model Built on Synthetic Clinical Notes — methodology marker `benchmark` in abstract_inverted_index: "eal-world applications by evaluating it using real clinical notes. We benchmark Asclepius against several other large language models, including GPT-"
- #4 Publicly Shareable Clinical Large Language Model Built on Synthetic Clinical Notes — methodology marker `compare` in abstract_inverted_index: "ives. To further validate our approach using synthetic notes, we also compare Asclepius with its variants trained on real clinical notes. Our findi"
- #4 Publicly Shareable Clinical Large Language Model Built on Synthetic Clinical Notes — methodology marker `evaluation` in abstract_inverted_index: "ng clinical language models. This conclusion is supported by detailed evaluations conducted by both GPT-4 and medical professionals. All resources—incl"
- #4 Publicly Shareable Clinical Large Language Model Built on Synthetic Clinical Notes — reproducibility marker `code` in abstract_inverted_index: "oth GPT-4 and medical professionals. All resources—including weights, codes, and data—used in the development of Asclepius will be made publicly"
- #5 Medical foundation large language models for comprehensive text analysis and beyond — methodology marker `analysis` in display_name: "Medical foundation large language models for comprehensive text analysis and beyond"
- #5 Medical foundation large language models for comprehensive text analysis and beyond — methodology marker `analysis` in abstract_inverted_index: "cal literature and clinical notes). We evaluated Me-LLaMA on six text analysis tasks using 12 benchmarks (e.g., PubMedQA and MIMIC-CXR) and assessed"
- #5 Medical foundation large language models for comprehensive text analysis and beyond — methodology marker `benchmark` in abstract_inverted_index: "cal notes). We evaluated Me-LLaMA on six text analysis tasks using 12 benchmarks (e.g., PubMedQA and MIMIC-CXR) and assessed its clinical utility in c"
- #5 Medical foundation large language models for comprehensive text analysis and beyond — methodology marker `evaluation` in abstract_inverted_index: "linical utility in complex case diagnosis through automatic and human evaluations. Me-LLaMA outperforms existing open medical LLMs in zero-shot and sup"
- #5 Medical foundation large language models for comprehensive text analysis and beyond — methodology marker `analysis` in abstract_inverted_index: "hatGPT and GPT-4 after task-specific instruction tuning for most text analysis tasks. Its performance is also comparable to ChatGPT and GPT-4 for di"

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

- Papers: `open-source-medical-large-language-papers.jsonl`
- Scores: `open-source-medical-large-language-scores.jsonl`
- Score audit: `open-source-medical-large-language-score-audit.md`
- Rank sensitivity: `open-source-medical-large-language-rank-sensitivity.json`
- Citation graph: `open-source-medical-large-language-citation-graph.json`
- Graph explorer: `open-source-medical-large-language-graph-explorer.html`
- Field map: `open-source-medical-large-language-field-map.json`
- Provenance: `open-source-medical-large-language-rank.provenance.md`
