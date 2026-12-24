"""Save real gateway metrics, dashboard panels and an MLflow tool trace from the runner."""
import json
import shutil
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

import mlflow
from mlflow.tracing.constant import TRACE_RENDERER_ASSET_PATH
from playwright.sync_api import sync_playwright

reports = Path("reports")
with urlopen("http://127.0.0.1:8001/metrics", timeout=10) as response:
    (reports / "gateway.prom").write_bytes(response.read())

panels = json.loads(Path("monitoring/dashboard.json").read_text())["panels"]
metrics = {}
for panel in panels:
    if panel["id"] not in (7, 8):
        continue
    query = urlencode({"query": panel["targets"][0]["expr"]})
    with urlopen(f"http://127.0.0.1:9090/api/v1/query?{query}", timeout=10) as response:
        metrics[panel["title"]] = json.load(response)["data"]["result"]
(reports / "prometheus.json").write_text(json.dumps(metrics, indent=2))
print("Prometheus samples", metrics)

exp = mlflow.get_experiment_by_name("lab6-agent")
traces = mlflow.search_traces(experiment_ids=[exp.experiment_id], return_type="list")
tools = [t for t in traces if any(s.name == "predict_churn" for s in t.data.spans)]
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=shutil.which("google-chrome"))
    page = browser.new_page(viewport={"width": 1600, "height": 900})
    page.goto("http://127.0.0.1:3000/d/ai381-churn/ai381-churn-api?from=now-10m&to=now&kiosk")
    page.get_by_text("Generated tokens per second", exact=True).first.wait_for()
    page.wait_for_timeout(4000)
    page.screenshot(path=reports / "dashboard.png")
    if not tools:
        raise RuntimeError("No predict_churn span. Inspect tool answers in the report.")
    trace = tools[0]
    print("Trace", trace.info.trace_id, "token usage", trace.info.token_usage)
    (reports / "trace.json").write_text(trace.to_json())
    params = urlencode({"trace_id": trace.info.trace_id, "experiment_id": exp.experiment_id})
    page.goto(f"http://127.0.0.1:5050{TRACE_RENDERER_ASSET_PATH}/index.html?{params}")
    page.get_by_text("predict_churn", exact=True).first.wait_for()
    page.wait_for_timeout(1500)
    page.screenshot(path=reports / "trace.png", full_page=True)
    browser.close()
if not trace.info.token_usage or not all(metrics.values()):
    raise RuntimeError("Incomplete token counts or dashboard data")
