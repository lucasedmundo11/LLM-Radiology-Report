# 02 — Referencial teórico e trabalhos correlatos

Chaves BibTeX em `refs/referencias.bib` (40+ entradas obtidas por DOI via Crossref/DataCite). Rankings completos gerados com `feynman rank` (OpenAlex) em `docs/pesquisa/`.

## 1. Qualidade e erro em laudos radiológicos (domínio do problema)
- **Brady (2016)** `Brady_2016` — taxonomia de erro e discrepância em radiologia; erros são inevitáveis, parte deles evitável por processo.
- **Onder et al. (2021)** `Onder_2021` — revisão pictórica de erros, discrepâncias e vieses.
- **Sangwaiya et al. (2009)** `Sangwaiya_2009` — frequência de erros de lateralidade em ~1 milhão de laudos → justifica a categoria "troca de lado".
- **Schwartz et al. (2011)** `Schwartz_2011`; **ESR (2023)** `ESR_2023` — laudos estruturados melhoram completude e clareza → justifica D1 (completude estrutural).
- **Busch et al. (2024)** `Busch_2024` — LLMs para laudo estruturado: passado, presente, futuro.

## 2. LLMs detectando erros em laudos (trabalhos mais próximos)
- **Gertz et al. (2024, Radiology)** `Gertz_2024` — **desenho de referência**: 200 laudos, 150 erros inseridos em 5 categorias (omissão, inserção, ortografia, lado, outros); GPT-4 detectou 82,7% vs. 80–89% dos radiologistas, em 3,5 s/laudo. *Limitação que exploramos*: modelo proprietário → nós usamos modelos abertos e pequenos.
- **MEDIQA-CORE 2026, Task 2** `MEDIQA_CORE_2026` — tarefa compartilhada de avaliação de discrepâncias em laudos.
- **Rao et al. (2024) — ReXErr** `Rao_ReXErr_2024` — síntese de erros clinicamente plausíveis em laudos (base para a injeção).
- **Sorin et al. (2025)** `Sorin_2025` — sensibilidade de LLMs a perturbações de prompt/dados em laudos → motivação para controle de prompt e T=0.

## 3. Métricas de avaliação de laudos (com referência)
- **RadGraph** `Jain_RadGraph_2021`, **RadGraph-XL** `Delbrouck_2024` — entidades/relações clínicas.
- **CheXpert/CheXbert** `Irvin_CheXpert_2019`, `Smit_CheXbert_2020` — rotulagem de 14 achados de RX tórax.
- **RadCliQ** `Yu_2023` — combina métricas e correlaciona com erros anotados por radiologistas.
- **GREEN** `Ostmeier_2024`, **RaTEScore** `Zhao_2024`, **FineRadScore** `Huang_FineRadScore_2024`, **LLM-RadJudge** `Wang_LLMRadJudge_2024`, **CheXprompt** `ZambranoChaves_CheXprompt_2024`.
- **Por que só como taxonomia**: todas exigem laudo de referência; nosso cenário é *sem referência* (avaliar o laudo humano em si).

## 4. LLM-como-juiz
- **G-Eval** `Liu_GEval_2023`; **MT-Bench/Chatbot Arena** `Zheng_LLMJudge_2023`; **Prometheus 2** `Kim_Prometheus2_2024` (juiz aberto com rubrica).
- Vieses e limites: `Chen_2024` (humanos vs. LLM como juiz), `Szymanski_2025` (limitações em domínio especialista), survey `Gu_2026`.
- **Alternative Annotator Test** `Calderon_2025` — teste estatístico para justificar substituir anotador humano por LLM (útil na seção de validação).

## 5. LLMs no domínio clínico / modelos abertos
- `Singhal_2023` (Med-PaLM, conhecimento clínico), `Agrawal_2022` (extração clínica few-shot), `Van_Veen_2024` (LLMs adaptados superam especialistas em sumarização clínica).
- Abertos: **Qwen2.5/Qwen3** `Qwen_Qwen25_2024`, `Qwen_Qwen3_2025`; **Llama 3** `Grattafiori_Llama3_2024`; **Gemma 3** `Gemma_Gemma3_2025`; **MedGemma** `Sellergren_MedGemma_2025`; **BioMistral** `Labrak_2024`.
- Pares do estudo: **Phi-3** `Abdin_Phi3_2024` × **MediPhi** `Corbeil_MediPhi_2025`; Gemma 3 × MedGemma; Qwen3 × **HuatuoGPT-3-Grader** `HuatuoGPT3_2026`; **Med42-v2** `Christophe_Med42v2_2024` (opcional).
- Inferência: **vLLM / PagedAttention** `Kwon_2023`.

## 6. Dados e estatística
- `Johnson_2023` (MIMIC-IV), `Johnson_MIMICIVNote_2023` (MIMIC-IV-Note), `Goldberger_2000` (PhysioNet).
- Estatística: `Cohen_1960` (κ), `McNemar_1947`, `Connor_1987` (tamanho amostral pareado), `Wilson_1927` (IC de proporção), `Hanley_1982` e `DeLong_1988` (AUROC).

## Lacuna que o trabalho ocupa
Trabalhos sobre detecção de erros em laudos usam **modelos proprietários** (GPT-4) e **bases privadas**; as métricas abertas (GREEN, RaTEScore) **exigem referência**. Propomos um pipeline **100% aberto e reprodutível** (MIMIC-IV-Note + LLMs ≤9B no Colab) para avaliação **sem referência** da qualidade de laudos humanos, validado por injeção controlada de erros no protocolo de Gertz et al.
