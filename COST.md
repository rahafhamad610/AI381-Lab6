# COST.md · AI381 churn API (starter example)

Approximate list prices in USD for West Europe, rounded for teaching. Re-check the Azure pricing
calculator before you quote a number: prices and free grants change.

## Lab 3 and 4: Azure Container Apps (consumption plan, scale to zero)

| Item | Usage in a teaching week | Cost |
|---|---|---|
| churn-api, 0.5 vCPU / 1 GiB, about 5 active hours per week | about 9,000 vCPU-seconds and 18,000 GiB-seconds | inside the monthly free grant (180,000 vCPU-s, 360,000 GiB-s, 2M requests) |
| Log Analytics, 30-day retention | under 0.5 GB per month | about $1 |
| Storage account for Terraform state | a few KB | under $0.10 |
| **Total per month** | | **about $1** |

## Lab 5: the same deployment on AKS (estimate only: students do not create AKS)

| Item | Choice | Approximate monthly cost |
|---|---|---|
| Control plane | AKS Free tier (no uptime SLA) | $0 |
| Nodes | 2 × Standard_B2s (2 vCPU, 4 GiB), always on, 730 h | about $60–70 |
| Managed disks | 2 × 32 GB Standard SSD (OS) | about $5 |
| Load balancer + public IP | Standard | about $20 |
| Monitoring | Managed Prometheus + Grafana, small | about $10–20 |
| **Total per month** | | **about $95–115** |

## What this tells us

- A small, spiky API costs about 100 times less on Container Apps with scale to zero than on an always-on AKS cluster.
- AKS starts to pay off with many services, steady traffic, or needs that Container Apps cannot meet (custom operators, GPUs, service mesh).
- The biggest saving on AKS would be the cluster autoscaler plus spot nodes for non-critical work.

## Lab 6 — Qwen on Ollama, Option B

The laptop runs the model selected by `llm.choose_model`. The comparison uses the GHCR image with qwen2.5:3b on 2 vCPU and 4 GiB. Both tests use eight streaming requests per level after warm-up. TTFT measures time to first token. Throughput counts generated tokens across all requests divided by total elapsed time.

<!-- lab6-results -->
No live benchmark yet. Run the two measurements in README.md to populate the table.

| Environment | Concurrency | Median TTFT (s) | Worst TTFT (s) | Tokens/s | USD / 1M generated tokens |
|---|---:|---:|---:|---:|---:|
| Laptop | 1 | — | — | — | — |
| Laptop | 4 | — | — | — | — |
| Option B | 1 | — | — | — | — |
| Option B | 4 | — | — | — | — |
<!-- end-results -->

The lab's Azure Container Apps active rate for this size is $0.216/hour. At sustained throughput T, the estimate is 0.216 × 1,000,000 / (3600 × T) = **$60 / T** per million generated tokens. This is a rental comparison. Local electricity and hardware costs are unmeasured. A hosted API can cost less for occasional requests when idle server time makes the effective cost per token high.

The cold-start timer excludes pulling the image and stops when the model appears in the API. Loading weights on the first inference can add more delay. Scale-to-zero saves idle compute costs at the expense of startup latency. With two parallel slots, four simultaneous requests can queue even when total throughput increases.
