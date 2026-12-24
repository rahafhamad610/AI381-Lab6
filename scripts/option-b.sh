#!/usr/bin/env bash
set -euo pipefail
image=${1:?Pass the full GHCR image tag from llm-image}
if [[ $(docker info --format "{{.CgroupDriver}}") == none ]]; then
  echo "Docker cannot enforce the requested CPU and memory limits." >&2
  exit 1
fi
docker pull "$image"
start=$SECONDS
docker run -d --name ai381-llm --cpus 2 --memory 4g -p 127.0.0.1:8003:11434 "$image"
url=http://localhost:8003/v1
until curl -fsS "$url/models" | grep -q 'qwen2.5:3b'; do
  if (( SECONDS - start >= 180 )); then docker logs ai381-llm; exit 1; fi
  sleep 1
done
echo "Model list ready in $((SECONDS-start)) seconds after docker run"
curl -fsS "$url/models"
echo
python -m llm.benchmark --base-url "$url" --model qwen2.5:3b --cost-per-hour 0.216
