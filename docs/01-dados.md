# 01 — Dados: MIMIC-IV-Note (laudos radiológicos)

## Fonte
- **MIMIC-IV-Note v2.2** (PhysioNet, acesso credenciado sob DUA). Descrição: https://physionet.org/content/mimic-iv-note/2.2/note/
- Arquivos do curso (Google Drive, pasta `mimi-iv-note`):

| Arquivo | Tamanho | Uso |
|---|---|---|
| `radiology_primeiras_100000_notas.csv` | 118 MB | **baixado** — base de desenvolvimento |
| `radiology_primeiras_500000_notas.csv` | 590 MB | opcional |
| `radiology_primeiras_1000000_notas.csv` | 1,15 GB | opcional |
| `radiology_primeiras_2000000_notas.csv` | 2,3 GB | **baixado** — universo do estudo (limite máximo; registros posteriores têm erros — ver `readme.txt`) |
| `radiology_detail.csv.gz` | 37 MB | **baixado** — `exam_name`, `exam_code`, `cpt_code`, addendum |
| `radiology.csv.gz` | 746 MB | original completo (não usar além de 2M linhas) |
| `discharge_*` | até 3 GB | fora do escopo (resumos de alta) |
| `radiology_reader.ipynb`, `discharge_reader.ipynb` | — | leitores de referência do professor (`notebooks/reference/`, não versionado) |

Arquivos locais em `data/raw/` (**ignorados pelo git** — a DUA proíbe redistribuição e envio a APIs de terceiros, o que reforça o uso exclusivo de LLMs abertos executados localmente/Colab).

## Esquema (`radiology_*.csv`)
`note_id, subject_id, hadm_id, note_type (RR=laudo, AR=adendo), note_seq, charttime, storetime, text`

`radiology_detail`: `note_id, subject_id, field_name ∈ {exam_code, exam_name, cpt_code, parent_note_id, addendum_note_id}, field_value, field_ordinal`

## Perfil preliminar (100.000 notas, 10.369 pacientes)
- `note_type`: RR 98,9% · AR 1,1%
- Tamanho do texto (caracteres): mediana 784 · Q1 513 · Q3 1.452 · máx 10.759
- Presença de seções (regex `SEÇÃO:`): IMPRESSION 87,6% · FINDINGS 72,0% · INDICATION 71,1% · COMPARISON 68,6% · TECHNIQUE 55,4% · EXAMINATION 42,2%
- 5,5% sem FINDINGS **e** sem IMPRESSION
- Modalidade (mapeamento grosseiro por `exam_name`): RX tórax 26,7% · TC 17,7% · RM 6,7% · US 5,5% · outros 43,4% (a refinar)
- FINDINGS presente por modalidade: TC 88% · RM 94% · US 81% · **RX tórax 58%** (muitos RX trazem só IMPRESSION)
- Anonimização: `___` substitui PHI (mediana 2 por nota) — datas/nomes/idades **não** são avaliáveis.
- Linguagem de incerteza (hedging: *possibly, cannot be excluded, may represent…*): 32% das notas
- Ruído observável: palavras coladas (ex.: "moderateascites"), quebras de linha fixas.
- Datas deslocadas (2109–2212) por de-identificação.

## Perfil do universo (2.000.000 notas)
- 204.375 pacientes · RR 1.977.910 · AR 22.090 · nenhum texto nulo · carrega em 10 s / 4,6 GB RAM
- Modalidade (por `exam_name`): RX tórax 27,2% · TC 20,6% · RM 6,6% · US 5,5% · outros 38,9% · sem exame 1,1%
- Elegíveis (RR com FINDINGS **e** IMPRESSION): **1.298.033** — TC 356.054 · RX tórax 254.794 · RM 121.345 · US 88.381 · outros 477.411
- 80,5% dos elegíveis mencionam lateralidade (left/right)
- 25.735 laudos com adendo (`radiology_detail`) → candidatos a "erros reais" (análise exploratória)
- Atenção: o 1º `exam_name` por nota às vezes é um modificador ("-76 BY SAME PHYSICIAN", "-77 …", "-59 …") — o parser deve escolher o nome de exame principal.

## Implicações para a metodologia
1. Critérios do enunciado que dependem de PHI (identificação, datas reais) **não se aplicam**; CID/prescrição também não aparecem em laudo radiológico.
2. Estrutura de seções é variável → é um eixo de qualidade mensurável por regra.
3. Estratificar a amostra por modalidade (RX tórax ≠ TC ≠ RM).
4. Não há rótulo de "qualidade" → precisamos de validação indireta (injeção controlada de erros + concordância entre modelos + análise de laudos com adendo; sem anotação humana — decisão do grupo).
