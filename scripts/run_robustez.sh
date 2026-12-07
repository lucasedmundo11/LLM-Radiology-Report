#!/usr/bin/env bash
# Correções da análise adversarial (docs/06): rerodar omissões renumeradas, troca de prompt (H2),
# baseline e exploratório de adendos pareado por tamanho. Resumível. Uso: caffeinate -i bash scripts/run_robustez.sh
set -euo pipefail
cd "$(dirname "$0")/.."
PY=.venv/bin/python
LOG=outputs/log_run_robustez.txt
echo "[$(date +%H:%M:%S)] reavaliação dos itens alterados (principal + estabilidade)" | tee -a "$LOG"
bash scripts/run_all.sh
echo "[$(date +%H:%M:%S)] baseline" | tee -a "$LOG"
rm -f outputs/judge/baseline/baseline-regras.jsonl
$PY scripts/03b_baseline.py 2>&1 | tail -2 | tee -a "$LOG"
$PY scripts/02b_audit_perturbations.py 2>&1 | tail -2 | tee -a "$LOG"
echo "[$(date +%H:%M:%S)] troca de prompt: Huatuo c/ prompt genérico v2; Qwen3 c/ template do Huatuo" | tee -a "$LOG"
$PY scripts/03_judge.py --model huatuo-grader-8b --variant v2 --template generic --out swap_v2 2>>"$LOG.err" | tee -a "$LOG"
$PY scripts/03_judge.py --model qwen3-8b --variant v2 --template huatuo --out swap_v2 2>>"$LOG.err" | tee -a "$LOG"
echo "[$(date +%H:%M:%S)] adendos pareados por tamanho (250 × 250)" | tee -a "$LOG"
$PY scripts/05_addendum.py --model huatuo-grader-8b --n 250 2>>"$LOG.err" | grep -v "it/s" | tee -a "$LOG"
echo "[$(date +%H:%M:%S)] FIM" | tee -a "$LOG"
