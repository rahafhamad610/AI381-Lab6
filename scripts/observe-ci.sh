#!/usr/bin/env bash
# GitHub-hosted Linux runner only. Sample the same gateway as the minikube scrape job.
set -euo pipefail
mkdir -p reports
cat > "$RUNNER_TEMP/prometheus.yml" <<'YAML'
global:
  scrape_interval: 5s
scrape_configs:
  - job_name: llm-gateway
    static_configs:
      - targets: ["127.0.0.1:8001"]
YAML
cat > "$RUNNER_TEMP/datasources.yml" <<'YAML'
apiVersion: 1
datasources:
  - name: Prometheus
    type: prometheus
    uid: prometheus
    access: proxy
    url: http://127.0.0.1:9090
YAML
cat > "$RUNNER_TEMP/provider.yml" <<'YAML'
apiVersion: 1
providers:
  - name: lab6
    type: file
    options:
      path: /var/lib/grafana/lab6
YAML
jq '.panels |= map(select(.id==7 or .id==8) | .gridPos.y=0 | .gridPos.h=14)' \
  monitoring/dashboard.json > "$RUNNER_TEMP/llm.json"
chmod 644 "$RUNNER_TEMP"/{prometheus,datasources,provider}.yml "$RUNNER_TEMP/llm.json"
docker run -d --name lab-prom --network host \
  -v "$RUNNER_TEMP/prometheus.yml:/etc/prometheus/prometheus.yml:ro" \
  prom/prometheus:v3.5.0 --config.file=/etc/prometheus/prometheus.yml --web.listen-address=127.0.0.1:9090
docker run -d --name lab-grafana --network host \
  -e GF_SERVER_HTTP_ADDR=127.0.0.1 -e GF_AUTH_ANONYMOUS_ENABLED=true \
  -e GF_AUTH_ANONYMOUS_ORG_ROLE=Viewer -e GF_SECURITY_ADMIN_PASSWORD="$(openssl rand -hex 24)" \
  -v "$RUNNER_TEMP/datasources.yml:/etc/grafana/provisioning/datasources/prom.yml:ro" \
  -v "$RUNNER_TEMP/provider.yml:/etc/grafana/provisioning/dashboards/lab.yml:ro" \
  -v "$RUNNER_TEMP/llm.json:/var/lib/grafana/lab6/llm.json:ro" \
  grafana/grafana:12.3.1
mlflow server --backend-store-uri "$MLFLOW_TRACKING_URI" --port 5050 --workers 1 > "$RUNNER_TEMP/mlflow.log" 2>&1 &
curl -fsS --retry 30 --retry-all-errors --retry-delay 2 http://127.0.0.1:5050/health
curl -fsS --retry 20 --retry-all-errors --retry-delay 2 http://127.0.0.1:3000/api/health
