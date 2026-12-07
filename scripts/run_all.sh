#!/usr/bin/env bash
# Execução principal local: 7 modelos × 600 itens (prompt v2) + estabilidade (50 itens, paráfrase).
# Resumível: itens já avaliados são pulados. Uso: caffeinate -i bash scripts/run_all.sh
set -u
cd "$(dirname "$0")/.."
PY=.venv/bin/python
LOG=outputs/log_run_all.txt
mkdir -p outputs
# ordem: avaliadores e 8B primeiro; Prometheus (mais lento) por último
MODELS="huatuo-grader-8b qwen3-8b gemma3-4b medgemma-4b phi3.5-mini mediphi-clinical prometheus-7b"
for m in $MODELS; do
  echo "[$(date +%H:%M:%S)] principal $m" | tee -a "$LOG"
  $PY scripts/03_judge.py --model "$m" --variant v2 2>>"$LOG.err" | tee -a "$LOG"
done
for m in $MODELS; do
  echo "[$(date +%H:%M:%S)] estabilidade $m" | tee -a "$LOG"
  $PY scripts/03_judge.py --model "$m" --variant v2_paraphrase --stability 50 2>>"$LOG.err" | tee -a "$LOG"
done
echo "[$(date +%H:%M:%S)] FIM" | tee -a "$LOG"
