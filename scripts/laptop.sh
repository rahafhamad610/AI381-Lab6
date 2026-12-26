#!/usr/bin/env bash
# Run from the repository root with Python activated and Docker Desktop running.
set -euo pipefail
image=${1:-ghcr.io/rahafhamad610/ai381-lab6-llm:7d1f2f1}
mkdir -p reports
if docker container inspect ai381-llm >/dev/null 2>&1; then
  echo 'The name ai381-llm is already in use. Stop and remove that container first.' >&2
  exit 1
fi
docker pull "$image"
if [[ ! -f llm/.env ]]; then python -m llm.choose_model; fi
model=$(awk -F= '$1=="LLM_MODEL"{print $2}' llm/.env)
mode=$(awk -F= '$1=="LLM_MODE"{print $2}' llm/.env)
export LLM_MODEL="$model"
compose=(docker compose -f llm/docker-compose.yml)
case "$mode" in
  cpu) ;;
  gpu) compose+=(-f llm/docker-compose.gpu.yml) ;;
  mac) ollama pull "$model" ;;
  *) echo 'Refresh the hardware selection with python -m llm.choose_model' >&2; exit 1 ;;
esac
start_gateway() {
  if [[ "$mode" == mac ]]; then
    "${compose[@]}" up -d --no-deps llm-gateway
  else
    "${compose[@]}" up -d
    docker wait "$("${compose[@]}" ps -aq model-pull)" | grep -x 0
  fi
  curl -fsS --retry 20 --retry-delay 2 --retry-all-errors localhost:8001/v1/models | grep -F "$model"
}
start_gateway
python -m llm.benchmark --model "$model" | tee reports/laptop.log
if [[ "$mode" == mac ]]; then
  ollama stop "$model"
  "${compose[@]}" stop llm-gateway
else
  "${compose[@]}" stop llm-gateway ollama
fi
trap start_gateway EXIT
bash scripts/option-b.sh "$image" | tee reports/option-b.log
docker stop ai381-llm
docker rm ai381-llm
python scripts/update_cost.py "Laptop $model ($mode)" "$image"
