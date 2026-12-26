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

### Same-runner comparison

[GitHub Actions run 51891508210](https://github.com/rahafhamad610/AI381-Lab6/actions/runs/51891508210) used one Linux runner with 4 logical CPUs and 15,700 MiB of RAM. Both runs used the published CPU image `ghcr.io/rahafhamad610/ai381-lab6-llm:7d1f2f1`. The baseline ran through the gateway without container limits. The second test used port 8003 directly and verified Docker settings of 2 CPUs and 4 GiB.

| Environment | Concurrency | Median TTFT (s) | Worst TTFT (s) | Tokens/s | USD / 1M generated tokens |
|---|---:|---:|---:|---:|---:|
| Runner gateway | 1 | 0.11 | 0.11 | 9.8 | — |
| Runner gateway | 4 | 18.00 | 18.08 | 10.8 | — |
| Option B | 1 | 0.11 | 0.11 | 9.8 | 6.14 |
| Option B | 4 | 17.97 | 18.14 | 10.8 | 5.56 |

The limited model list was ready within the first second (0 whole seconds recorded, excluding the pull). The first generation still needed a warm-up. At the precision shown, limiting resources did not change throughput in this trial. Increasing concurrency improved aggregate throughput by about 10%, but users waited nearly 18 seconds for the first token. The gateway paths differ, and one trial cannot isolate the effect of the CPU limit.

To repeat, open Actions → Option B comparison → Run workflow on main. This is a cloud comparison. The laptop section below is reserved for physical device measurements.

### Earlier separate-runner measurements on main

The [image workflow](https://github.com/rahafhamad610/AI381-Lab6/actions/runs/51686057282) published `ghcr.io/rahafhamad610/ai381-lab6-llm:7d1f2f1`. The model list was ready in **7 seconds** at `http://localhost:8003/v1/models` on the runner. The [gateway benchmark](evidence/run-51686057239/runner.log) ran on a separate GitHub-hosted CPU machine. Neither measurement represents a student laptop.

| Environment | Concurrency | Median TTFT (s) | Worst TTFT (s) | Tokens/s | USD / 1M generated tokens |
|---|---:|---:|---:|---:|---:|
| Runner through gateway | 1 | 0.09 | 0.09 | 12.7 | — |
| Runner through gateway | 4 | 13.36 | 13.72 | 14.9 | — |
| Option B, 2 vCPU / 4 GiB | 1 | 0.06 | 0.07 | 17.1 | 3.50 |
| Option B, 2 vCPU / 4 GiB | 4 | 9.56 | 9.71 | 20.9 | 2.87 |

At concurrency four, estimated cost fell by 18% while median time to first token increased by 9.50 seconds. For interactive support, limiting concurrent requests would reduce waiting. For batch jobs the higher aggregate throughput is more useful. The different CPUs and gateway paths prevent attributing the speed difference between machines solely to the resource limits.

### Earlier GitHub-hosted CPU measurements

The [gateway baseline](https://github.com/rahafhamad610/AI381-Lab6/actions/runs/51684536244) and the [limited container](https://github.com/rahafhamad610/AI381-Lab6/actions/runs/51685052703) ran on separate Linux runners. Hardware and gateway overhead can differ between runs. Both served qwen2.5:3b. The limited image was `ghcr.io/rahafhamad610/ai381-lab6-llm:96dcb9d`. Its model list was ready after **7 seconds** on port 8003.

| Environment | Concurrency | Median TTFT (s) | Worst TTFT (s) | Tokens/s | USD / 1M generated tokens |
|---|---:|---:|---:|---:|---:|
| Runner through gateway | 1 | 0.08 | 0.09 | 12.9 | — |
| Runner through gateway | 4 | 13.44 | 13.81 | 14.7 | — |
| Option B, 2 vCPU / 4 GiB | 1 | 0.11 | 0.12 | 9.2 | 6.52 |
| Option B, 2 vCPU / 4 GiB | 4 | 20.74 | 21.33 | 9.4 | 6.40 |

The limited server gained only 0.2 tokens/s at concurrency four while the median first token took an extra 20.63 seconds. For an interactive support agent, a small saving per million tokens would be a poor reason to accept that delay. The benchmark calculates costs before rounding throughput to one decimal place.

### Laptop replication

<!-- lab6-results -->
Run `bash scripts/laptop.sh` from the activated environment on the laptop to fill this section. The script records the actual model, both runs and the container start time.

| Environment | Concurrency | Median TTFT (s) | Worst TTFT (s) | Tokens/s | USD / 1M generated tokens |
|---|---:|---:|---:|---:|---:|
<!-- end-results -->

### Price assumptions

The lab's Azure Container Apps active rate for this size is $0.216/hour. At sustained throughput T, the estimate is 0.216 × 1,000,000 / (3600 × T) = **$60 / T** per million generated tokens. This is a rental comparison. Local electricity and hardware costs are unmeasured. A hosted API can cost less for occasional requests when idle server time makes the effective cost per token high.

The cold-start timer excludes pulling the image and stops when the model appears in the API. Loading weights on the first inference can add more delay. Scale-to-zero saves idle compute costs at the expense of startup latency. With two parallel slots, four simultaneous requests can queue even when total throughput increases.
