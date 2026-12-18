---
title: Poxiaoshi Completes Iluvatar CoreX GPU Adaptation
slug: 2026-11-20-iluvatar-mrc-v100
date: 2026-11-20
cover: assets/img/news/20261120-iluvatar-cover.png
tag: Hardware Adaptation
summary: As domestic accelerators rapidly enter AI compute centers and enterprise AI systems, a platform's multi-chip adaptation capability determines how quickly hardware investments become production model services. Poxiaoshi Technology's Rune AI Platform has completed adaptation for the Iluvatar CoreX MRC V100 GPU, supporting resource pool onboarding, model inference, whole-card and vGPU slicing, and card-level telemetry.
---

As domestic accelerators rapidly enter AI compute centers and enterprise AI systems, a platform's multi-chip adaptation capability determines how quickly hardware investments become production model services. Recently, Poxiaoshi Technology's Xiaoshi Cloud Rune AI Platform completed adaptation for the **Iluvatar CoreX MRC V100** accelerator card—covering resource pool onboarding, model inference, whole-card and vGPU slicing, and card-level runtime monitoring to expand deployment options for teams adopting domestic GPUs.

## Domestic GPUs Scale Up, Putting Platform Engineering to the Test

Recent public disclosures from Iluvatar CoreX highlight steady product iteration and expanding shipment scale across domestic GPUs. Its 2026 interim results announcement noted the July release of its next-generation flagship Tiangai Gen 4 architecture, while its November 2 shipment disclosure reported cumulative shipments exceeding 80,000 chips in the first ten months of the year (unaudited company-wide figures across product lines rather than standalone sales of the adapted SKU).

Domestic AI infrastructure policies are likewise emphasizing practical utilization. The *15th Five-Year Plan for the Information and Communications Industry*, published by the Ministry of Industry and Information Technology (MIIT) in September, calls for accelerating domestic AI chip adaptation, deploying scenario-driven inference facilities on demand, and deepening automated compute monitoring and supply-demand matching.

For compute centers and enterprise teams, hardware arrival is only the beginning: can the control plane recognize the new card, how are inference services deployed, must lightweight workloads occupy an entire GPU, and where do operators inspect HBM occupancy and thermal states? The more diverse the accelerator fleet, the more essential unified platform governance becomes.

## Resource Pool Onboarding: Bringing Iluvatar Cards into Standard Operations

With this adaptation, Iluvatar MRC V100 accelerators plug directly into Rune AI resource pools. Administrators inspect card models and runtime states within the standard node and accelerator views alongside existing clusters.

When expanding capacity or introducing heterogeneous hardware generations, operations teams use the same resource pool workflow to assess capacity and allocate compute for downstream services.

![Figure 1: Iluvatar MRC V100 recognized inside a Rune AI resource pool.](assets/img/news/20261120-01-resource-pool-original.png "Figure 1: Iluvatar MRC V100 recognized inside a Rune AI resource pool.")

## Model Inference Support: Connecting Hardware to Production Services

Adaptation covers online model inference workloads. Users configure inference services backed by MRC V100 accelerators directly in the platform and track health states, replica counts, and allocated resources in the service list.

For teams deploying private AI applications, developers and operators reuse the familiar service management console for deployment verification and day-to-day maintenance.

![Figure 2: Inference service list running on MRC V100, displaying service status and resource allocation.](assets/img/news/20261120-02-inference-original.png "Figure 2: Inference service list running on MRC V100, displaying service status and resource allocation.")

## Whole-Card & vGPU Flavors: Right-Sizing Compute to Workload Demand

Inference workloads vary widely in compute and memory requirements. Rune AI supports both whole-card MRC V100 flavors and virtualized vGPU slices—such as 50% compute with 16 GiB video memory—selectable directly during workload submission.

This gives platform operators finer allocation granularity: lightweight tasks run on sliced vGPU flavors while demanding models reserve full cards, improving overall cluster efficiency.

![Figure 3: Selecting whole-card and vGPU resource flavors for MRC V100.](assets/img/news/20261120-03-whole-card-vgpu-original.png "Figure 3: Selecting whole-card and vGPU resource flavors for MRC V100.")

## Card-Level Telemetry: Grounding Operations and Capacity Planning

Once onboarded, the platform surfaces per-card compute utilization, memory utilization, HBM consumption, temperature, and power draw with historical trend charts.

Operators diagnose memory bottlenecks, observe load shifts, and audit thermal and power profiles in one place—reducing tool switching across multi-vendor environments.

![Figure 4: MRC V100 card-level telemetry capturing point-in-time operational state rather than benchmark results.](assets/img/news/20261120-04-monitoring-original.png "Figure 4: MRC V100 card-level telemetry capturing point-in-time operational state rather than benchmark results.")

Effective adoption of domestic compute relies on tight alignment across chips, runtime toolchains, and platform governance. Covering resource pooling, inference deployment, vGPU flavors, and card-level monitoring, this adaptation integrates Iluvatar MRC V100 seamlessly into Rune AI's operational workflow.

For AI compute centers and enterprise teams planning to introduce Iluvatar accelerators, Poxiaoshi Technology can tailor onboarding architectures around existing clusters, model services, and quota policies.

[Contact Poxiaoshi Technology to discuss adaptation solutions](/en/contact/)

---

References:
- [Iluvatar CoreX 2026 Interim Results Announcement, August 28, 2026](https://www.hkexnews.hk/listedco/listconews/sehk/2026/0828/2026082802627_c.pdf)
- [Iluvatar CoreX Voluntary Chip Shipment Announcement, November 2, 2026](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1102/2026110203300_c.pdf)
- [MIIT Notice on the 15th Five-Year Plan for the Information and Communications Industry](https://www.miit.gov.cn/zwgk/zcwj/wjfb/tz/art/2026/art_456511e63be14508aa5b0d113af559fe.html)
- [Chongqing Communications Administration Policy Interpretation Reprint](https://cqca.miit.gov.cn/zwgk/zcwj/zcjd/art/2026/art_33db208c418d41e0b506f9db571da33c.html)
