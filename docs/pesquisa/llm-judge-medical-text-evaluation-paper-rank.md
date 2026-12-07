# PaperRank: LLM-as-a-judge medical text evaluation

Generated: 2026-12-07T03:25:58.440Z
Source: OpenAlex Works API

## Ranked Papers

| Rank | ReadFirst | Paper | Year | Impact | Graph | Method | Repro |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 66.0 | [Humans or LLMs as the Judge? A Study on Judgement Bias](<https://doi.org/10.18653/v1/2024.emnlp-main.474>) | 2024 | 99.8 | 71.3 | 35.0 | 37.0 |
| 2 | 65.8 | [Optimization-based Prompt Injection Attack to LLM-as-a-Judge](<https://doi.org/10.1145/3658644.3690291>) | 2024 | 99.3 | 100.0 | 28.0 | 30.0 |
| 3 | 62.4 | [A survey on LLM-as-a-judge](<https://doi.org/10.1016/j.xinn.2025.101253>) | 2026 | 100.0 | 34.0 | 28.0 | 30.0 |
| 4 | 61.8 | [Multi-Agent-as-Judge: Aligning LLM-Agent-Based Automated Evaluation with Multi-Dimensional Human Evaluation](<https://doi.org/10.18653/v1/2026.acl-long.790>) | 2026 | 99.3 | 11.1 | 54.0 | 30.0 |
| 5 | 59.7 | [Evaluating Medical Text Summaries Using Automatic Evaluation Metrics and LLM-as-a-Judge Approach: A Pilot Study](<https://doi.org/10.3390/diagnostics16010003>) | 2025 | 93.4 | 11.1 | 28.0 | 30.0 |
| 6 | 59.4 | [Justice or Prejudice? Quantifying Biases in LLM-as-a-Judge](<https://proceedings.iclr.cc/paper_files/paper/2025/hash/fdca08d371e4b6c031397909e20043bd-Abstract-Conference.html>) | 2025 | 99.9 | 37.5 | 49.0 | 30.0 |
| 7 | 57.7 | [Limitations of the LLM-as-a-Judge Approach for Evaluating LLM Outputs in Expert Knowledge Tasks](<https://doi.org/10.1145/3708359.3712091>) | 2025 | 99.8 | 24.7 | 47.0 | 30.0 |
| 8 | 56.6 | [LLMs-as-Judges: A Comprehensive Survey on LLM-based Evaluation Methods](<http://arxiv.org/abs/2412.05579>) | 2024 | 88.1 | 20.4 | 40.0 | 67.0 |
| 9 | 54.5 | [From Generation to Judgment: Opportunities and Challenges of LLM-as-a-judge](<https://doi.org/10.18653/v1/2025.emnlp-main.138>) | 2025 | 100.0 | 17.2 | 28.0 | 30.0 |
| 10 | 51.0 | [Factuality Beyond Coherence: Evaluating LLM Watermarking Methods for Medical Texts](<https://doi.org/10.18653/v1/2025.findings-emnlp.818>) | 2025 | 86.2 | 8.5 | 42.0 | 30.0 |
| 11 | 50.8 | [Judging LLM-as-a-Judge: Concerning Rubric Artifacts in LLM-based Automated Text Generation Evaluation](<https://doi.org/10.18653/2026.emnlp-main.2612>) | 2026 | 93.0 | 8.5 | 21.0 | 37.0 |
| 12 | 49.0 | [The Alternative Annotator Test for LLM-as-a-Judge: How to Statistically Justify Replacing Human Annotators with LLMs](<https://doi.org/10.18653/v1/2025.acl-long.782>) | 2025 | 99.6 | 10.9 | 41.0 | 37.0 |
| 13 | 48.4 | [Replacing Judges with Juries: Evaluating LLM Generations with a Panel of Diverse Models](<http://arxiv.org/abs/2404.18796>) | 2024 | 82.0 | 20.4 | 28.0 | 37.0 |
| 14 | 48.1 | [Who Judges the Judge? Evaluating LLM-as-a-Judge for French Medical open-ended QA](<https://doi.org/10.18653/v1/2026.healing-1.12>) | 2026 | 88.2 | 8.5 | 47.0 | 30.0 |
| 15 | 45.7 | [Principles and Guidelines for the Use of LLM Judges](<https://doi.org/10.1145/3731120.3744588>) | 2025 | 99.5 | 8.5 | 21.0 | 74.0 |

## How The Score Works

`ReadFirstScore` is a weighted average over available components: 30% topical relevance, 20% citation impact, 20% graph prestige, 10% citation velocity, 10% methodology quality, and 10% reproducibility.

- Citation impact uses OpenAlex field/year/type/subfield-normalized citation percentile when present; otherwise it falls back to candidate-local log citation count and marks lower confidence.
- Graph prestige uses PageRank-style propagation over local `referenced_works` edges.
- Citation velocity estimates citations per publication-year so old papers do not win only because they had more time to collect citations.
- Methodology quality is a deterministic screening rubric over metadata, abstracts, and enriched full text when available. It is not claim validation.
- Reproducibility screens for open-access, PDF, code, dataset, and artifact signals in metadata, abstracts, URLs, and enriched full text when available.

Graph status: The seed plus citation-neighborhood graph contained citation edges, so graph prestige contributed to the final score.
Citation expansion: requested 0 per seed; seeds 25; expanded papers 0; graph papers 25; edges 53.
Full-text enrichment: requested top 0; attempted 0; available 0; missing 0; errors 0.

## Rank Sensitivity

Sensitivity profiles: Balanced PaperRank, Influence Heavy, Method + Reproducibility Heavy, Frontier Heavy, Topic Heavy.
Stability summary: 1 stable, 2 sensitive, 22 volatile; top paper stable across profiles: no.

| Base Rank | Paper | Stability | Rank Range | Score Range |
| ---: | --- | --- | ---: | ---: |
| 15 | Principles and Guidelines for the Use of LLM Judges | volatile | 12 | 4.8 |
| 8 | LLMs-as-Judges: A Comprehensive Survey on LLM-based Evaluation Methods | volatile | 8 | 3.5 |
| 2 | Optimization-based Prompt Injection Attack to LLM-as-a-Judge | volatile | 7 | 28.3 |
| 20 | Evaluating LLM-as-a-Judge for Medical Term Simplification | volatile | 7 | 25.1 |
| 19 | Beyond text similarity: LLM-as-a-Judge for medical visual question answering with clinician-scored benchmarks | volatile | 7 | 24.5 |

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
Top action: Read #1: Humans or LLMs as the Judge? A Study on Judgement Bias

| Priority | Type | Action | Paper ID |
| --- | --- | --- | --- |
| high | read | Read #1: Humans or LLMs as the Judge? A Study on Judgement Bias | W4404782878 |
| high | replicate | Start completed reproduction notes for the top ranked papers | n/a |
| high | calibrate | Collect independent read-order preferences | n/a |
| high | compare_weights | Stress-test rank movement for #1: Humans or LLMs as the Judge? A Study on Judgement Bias | W4404782878 |

## Field Map

- Cluster Computer science: 18 seed papers, 0 expanded context papers, 5026 total citations; average ReadFirst 48.0; years 2024-2026.
- Cluster Topic Modeling: 12 seed papers, 0 expanded context papers, 6050 total citations; average ReadFirst 53.4; years 2024-2026.
- Cluster Artificial Intelligence in Healthcare and Education: 5 seed papers, 0 expanded context papers, 23 total citations; average ReadFirst 35.9; years 2026-2026.
- Cluster Psychology: 4 seed papers, 0 expanded context papers, 1672 total citations; average ReadFirst 45.8; years 2024-2026.
- Cluster Ethics and Social Impacts of AI: 3 seed papers, 0 expanded context papers, 3648 total citations; average ReadFirst 62.6; years 2024-2026.
- Cluster Natural Language Processing Techniques: 3 seed papers, 0 expanded context papers, 242 total citations; average ReadFirst 53.9; years 2025-2026.

- #1 Humans or LLMs as the Judge? A Study on Judgement Bias — foundation, frontier, bridge in Topic Modeling. ReadFirst 66.0/100; foundation signal from impact 99.8, graph 71.3, local in-degree 7; frontier signal from year 2024 and velocity 69.4; bridge signal from 8 local citation edges or multiple field labels.
- #2 Optimization-based Prompt Injection Attack to LLM-as-a-Judge — foundation, frontier, bridge in Adversarial Robustness in Machine Learning. ReadFirst 65.8/100; foundation signal from impact 99.3, graph 100.0, local in-degree 6; frontier signal from year 2024 and velocity 59.3; bridge signal from 6 local citation edges or multiple field labels.
- #3 A survey on LLM-as-a-judge — foundation, frontier, bridge in Artificial Intelligence in Law. ReadFirst 62.4/100; foundation signal from impact 100.0, graph 34.0, local in-degree 9; frontier signal from year 2026 and velocity 100.0; bridge signal from 11 local citation edges or multiple field labels.
- #4 Multi-Agent-as-Judge: Aligning LLM-Agent-Based Automated Evaluation with Multi-Dimensional Human Evaluation — foundation, bridge in Topic Modeling. ReadFirst 61.8/100; foundation signal from impact 99.3, graph 11.1, local in-degree 1; bridge signal from 3 local citation edges or multiple field labels.
- #5 Evaluating Medical Text Summaries Using Automatic Evaluation Metrics and LLM-as-a-Judge Approach: A Pilot Study — foundation, bridge in Topic Modeling. ReadFirst 59.7/100; foundation signal from impact 93.4, graph 11.1, local in-degree 1; bridge signal from 3 local citation edges or multiple field labels.
- #6 Justice or Prejudice? Quantifying Biases in LLM-as-a-Judge — foundation, frontier, bridge in Ethics and Social Impacts of AI. ReadFirst 59.4/100; foundation signal from impact 99.9, graph 37.5, local in-degree 7; frontier signal from year 2025 and velocity 73.7; bridge signal from 9 local citation edges or multiple field labels.

## Methodology And Reproducibility Evidence

- #1 Humans or LLMs as the Judge? A Study on Judgement Bias — methodology marker `evaluation` in abstract_inverted_index: "ential biases from human and LLMs, questioning the reliability of the evaluation results. In this paper, we propose a novel framework that is free fro"
- #1 Humans or LLMs as the Judge? A Study on Judgement Bias — methodology marker `result` in abstract_inverted_index: "es from human and LLMs, questioning the reliability of the evaluation results. In this paper, we propose a novel framework that is free from refere"
- #1 Humans or LLMs as the Judge? A Study on Judgement Bias — methodology marker `dataset` in abstract_inverted_index: "ority Bias** and **Beauty Bias** on LLM and human judges. We curate a dataset referring to the revised Bloom’s Taxonomy and conduct thousands of ev"
- #1 Humans or LLMs as the Judge? A Study on Judgement Bias — methodology marker `evaluation` in abstract_inverted_index: "et referring to the revised Bloom’s Taxonomy and conduct thousands of evaluations. Results show that human and LLM judges are vulnerable to perturbatio"
- #1 Humans or LLMs as the Judge? A Study on Judgement Bias — methodology marker `result` in abstract_inverted_index: "to the revised Bloom’s Taxonomy and conduct thousands of evaluations. Results show that human and LLM judges are vulnerable to perturbations to var"
- #2 Optimization-based Prompt Injection Attack to LLM-as-a-Judge — methodology marker `evaluation` in abstract_inverted_index: "pose a gradient based method to approximately solve it. Our extensive evaluation shows that JudgeDeceive is highly effective, and is much more effecti"
- #2 Optimization-based Prompt Injection Attack to LLM-as-a-Judge — methodology marker `result` in abstract_inverted_index: "tection, perplexity detection, and perplexity windowed detection. Our results show these defenses are insufficient, highlighting the urgent need fo"
- #3 A survey on LLM-as-a-judge — methodology marker `evaluation` in abstract_inverted_index: "Accurate and consistent evaluation is crucial for decision-making across numerous fields, yet it remains"
- #3 A survey on LLM-as-a-judge — methodology marker `evaluation` in abstract_inverted_index: "s, LLMs present a compelling alternative to traditional expert-driven evaluations. However, ensuring the reliability of LLM-as-a-judge systems remains"
- #3 A survey on LLM-as-a-judge — methodology marker `benchmark` in abstract_inverted_index: "ropose methodologies for evaluating reliability, supported by a novel benchmark. To advance development and deployment, we discuss practical applicat"
- #3 A survey on LLM-as-a-judge — methodology marker `benchmark` in abstract_inverted_index: "terature into a unified framework, and propose a reliability-oriented benchmark. We articulate a forward-looking research agenda, offering theoretica"
- #4 Multi-Agent-as-Judge: Aligning LLM-Agent-Based Automated Evaluation with Multi-Dimensional Human Evaluation — methodology marker `evaluation` in display_name: "Multi-Agent-as-Judge: Aligning LLM-Agent-Based Automated Evaluation with Multi-Dimensional Human Evaluation"
- #4 Multi-Agent-as-Judge: Aligning LLM-Agent-Based Automated Evaluation with Multi-Dimensional Human Evaluation — methodology marker `evaluation` in display_name: "ing LLM-Agent-Based Automated Evaluation with Multi-Dimensional Human Evaluation"
- #4 Multi-Agent-as-Judge: Aligning LLM-Agent-Based Automated Evaluation with Multi-Dimensional Human Evaluation — methodology marker `evaluation` in abstract_inverted_index: "Nearly all human work is collaborative; thus, the evaluation of real-world NLP applications often requires multiple dimensions tha"
- #4 Multi-Agent-as-Judge: Aligning LLM-Agent-Based Automated Evaluation with Multi-Dimensional Human Evaluation — methodology marker `evaluation` in abstract_inverted_index: "address these challenges, we propose MAJ-EVAL, a Multi-Agent-as-Judge evaluation framework that can automatically construct multiple evaluator persona"
- #4 Multi-Agent-as-Judge: Aligning LLM-Agent-Based Automated Evaluation with Multi-Dimensional Human Evaluation — methodology marker `evaluation` in abstract_inverted_index: "debates with multi-agents to generate multi-dimensional feedback. Our evaluation experiments in both the educational and medical domains demonstrate t"
- #5 Evaluating Medical Text Summaries Using Automatic Evaluation Metrics and LLM-as-a-Judge Approach: A Pilot Study — methodology marker `evaluation` in display_name: "Evaluating Medical Text Summaries Using Automatic Evaluation Metrics and LLM-as-a-Judge Approach: A Pilot Study"
- #5 Evaluating Medical Text Summaries Using Automatic Evaluation Metrics and LLM-as-a-Judge Approach: A Pilot Study — methodology marker `metric` in display_name: "Evaluating Medical Text Summaries Using Automatic Evaluation Metrics and LLM-as-a-Judge Approach: A Pilot Study"
- #5 Evaluating Medical Text Summaries Using Automatic Evaluation Metrics and LLM-as-a-Judge Approach: A Pilot Study — methodology marker `evaluation` in abstract_inverted_index: "study aimed to assess the potential and constraints of self-contained evaluation of summarization quality (without expert involvement) based on automa"
- #5 Evaluating Medical Text Summaries Using Automatic Evaluation Metrics and LLM-as-a-Judge Approach: A Pilot Study — methodology marker `evaluation` in abstract_inverted_index: "summarization quality (without expert involvement) based on automatic evaluation metrics and LLM-as-a-judge. Methods: The summaries of text data from"
- #5 Evaluating Medical Text Summaries Using Automatic Evaluation Metrics and LLM-as-a-Judge Approach: A Pilot Study — methodology marker `metric` in abstract_inverted_index: "on quality (without expert involvement) based on automatic evaluation metrics and LLM-as-a-judge. Methods: The summaries of text data from 30 EHRs"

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

- Papers: `llm-judge-medical-text-evaluation-papers.jsonl`
- Scores: `llm-judge-medical-text-evaluation-scores.jsonl`
- Score audit: `llm-judge-medical-text-evaluation-score-audit.md`
- Rank sensitivity: `llm-judge-medical-text-evaluation-rank-sensitivity.json`
- Citation graph: `llm-judge-medical-text-evaluation-citation-graph.json`
- Graph explorer: `llm-judge-medical-text-evaluation-graph-explorer.html`
- Field map: `llm-judge-medical-text-evaluation-field-map.json`
- Provenance: `llm-judge-medical-text-evaluation-rank.provenance.md`
