---
title: NVIDIA Open-Sourced Run:ai, While Ops Teams Still Reconcile Portals and Billing
slug: 2026-11-02-runai-open-source-rune
date: 2026-11-02
cover: assets/img/news/20261102-twin.webp
tag: Product Insight
summary: NVIDIA recently open-sourced Run:ai under Apache 2.0. While cluster scheduling is now modifiable, on-premises AI compute centers still bottleneck on developer portals, quota billing, and unified model gateways. Poxiaoshi Technology's Rune AI complements Run:ai by owning the training/inference workbench, asset registry, LLM gateway, and operator billing chain.
---

NVIDIA recently open-sourced Run:ai (often written RunAI) at `dsx-ai-factory/run-ai` under the Apache 2.0 license. Fractional GPUs, multi-tenant quotas, and Kubernetes scheduling immediately dominated infrastructure discussions—the scheduler source code is now open for inspection and customization.

Run:ai solves a well-defined problem: scheduling GPUs and workloads on Kubernetes—how cards are sliced, how departmental quotas are queued, and which node receives a job. It is the scheduling layer, and open-sourcing it genuinely lowers the barrier to customizing scheduling policies.

![NVIDIA Run:ai Overview](assets/img/news/20261102-runai-overview.webp)

![NVIDIA Run:ai Projects](assets/img/news/20261102-runai-projects.webp)

Yet at month-end reconciliation, AI compute center operators still face three disconnected artifacts: GPU card-hours in monitoring, tenant quotas in spreadsheets, and billing statements requested by finance. An open-source scheduler does not reconcile those three ledgers. Developers still need a browser workbench to pick flavors, submit training jobs, and launch inference services; application teams call multiple upstream models and need centralized API keys, rate limits, and content audit trails; sensitive weights and corpora must stay inside the enterprise perimeter. Those responsibilities live above the scheduler.

Poxiaoshi Technology's product suite is **Rune AI**. Developers enter the Rune workbench to submit training/inference workloads and spin up dev containers. Administrators track pool capacity and accelerator health, then open BOSS for tenant onboarding, quota governance, metering, and monthly statements—eliminating manual spreadsheet stitching. Models, datasets, and container images reside in Moha. Business apps and Agents route through AIRouter (LLMG) as a unified gateway where routing policies, content moderation, and call auditing travel with every request. Where facilities run 3D digital twins, XCMP multi-cloud management, or mixed NVIDIA, Huawei Ascend, and Hygon pools, everything converges into a single operational view.

![Rune AI Resource Pools](assets/img/news/20261102-rune-pool.webp)

![Rune AI Development Services](assets/img/news/20261102-rune-dev.webp)

![Moha Model Hub](assets/img/news/20261102-moha.webp)

![AIRouter Model Marketplace](assets/img/news/20261102-airouter.webp)

![Rune AI Digital Twin](assets/img/news/20261102-twin.webp)

When enterprise and government buyers talk to us, they rarely start by comparing fractional GPU slicing granularity. Instead they ask: can developers submit training and inference end to end from one portal; can quota and billing export from the same authoritative source; do model calls pass through a single audited gateway; does data stay strictly on-premises; can heterogeneous domestic and international GPUs share one quota system? Rune AI focuses squarely on those operational realities—enforcing limits at the quota layer before overruns happen and preserving audit trails for compliance reviews.

Run:ai excels at scheduling depth, open-source extensibility, and NVIDIA ecosystem integration. Rune AI excels at unifying the workbench, asset registry, LLM gateway, and operator metering chain for private deployments. The two layers complement each other: one governs how GPUs are scheduled on Kubernetes; the other governs how teams consume portals, govern assets, route model APIs, and settle accounts.

To walk through the workbench, unified gateway, and per-tenant metering against your own tenant structure or model call inventory, book a live walkthrough: [Contact Poxiaoshi Technology](/en/contact/)
