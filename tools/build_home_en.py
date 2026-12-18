#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""派生英文首页 en/index.html（同时作为所有 /en/* 内容页的英文站芯母版）。

单向数据流：
    tools/ref/index.before-reshape.html
        -> reshape_home.py  -> index.html    （中文站芯母版，depth=0）
        -> build_home_en.py -> en/index.html （英文站芯母版，depth=1）
"""

import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import announce  # noqa: E402
import build_blog  # noqa: E402
import seo  # noqa: E402
from portal_page import esc, ext  # noqa: E402

SRC = os.path.join(ROOT, 'index.html')
OUT_REL = 'en/index.html'
OUT = os.path.join(ROOT, 'en', 'index.html')

HOME_TITLE = 'Rune Harness Cloud AI Core | Poxiaoshi Technology'
HOME_DESC = ('Poxiaoshi Technology builds private cloud-native AI infrastructure around four core modules—'
             'Rune AI Compute, Moha Asset Registry, AIRouter LLM Gateway, and BOSS Operations—'
             'converging toward the Rune Harness cloud AI core.')
HOME_TITLE_OG = 'Poxiaoshi Technology | Rune Harness Cloud AI Core'

UPSTREAM_BRAND_RE = re.compile(r'pipe\s*llm', re.I)
TRACK_RE = re.compile(r'<div class="tf-announcement-track"[^>]*>(.*?)</div>', re.S)
_CJK = re.compile(r'[\u4e00-\u9fff]+')

SCRAMBLE_MAP = {
    '首页': 'Home',
    '产品': 'Products',
    '解决方案': 'Solutions',
    '价格与服务': 'Pricing',
    '文档中心': 'Docs',
    '关于我们': 'Company',
    '公司简介': 'About Us',
    '公司动态': 'News & Blog',
    '开源项目': 'Open Source',
    '联系我们': 'Contact Us',
    '联系销售': 'Contact Sales',
    '预约演示': 'Book a Demo',
    'Rune': 'Rune',
    'Moha': 'Moha',
    'AIRouter': 'AIRouter',
    'BOSS': 'BOSS',
    '产品总览': 'Platform Overview',
    'Rune 智算': 'Rune Compute',
    'Moha 资产': 'Moha Registry',
    'AIRouter · AI聚合网关': 'AIRouter · AI Gateway',
    'BOSS 运营': 'BOSS Operations',
    'XCMP 云管理': 'XCMP Multi-Cloud',
    'KubeGems': 'KubeGems',
    '快速开始': 'Quickstart',
    'API 参考': 'API Reference',
    '私有化部署': 'Private Deployment',
    '离线安装': 'Air-Gapped Install',
    '版本变更': 'Changelog',
    '最佳实践': 'Best Practices',
    '智算中心运营': 'Compute Center Ops',
    '企业 AI 网关': 'Enterprise AI Gateway',
    '政务训推': 'Gov & Enterprise AI',
    '常见问题': 'Product FAQ',
    '能源制造': 'Energy & Industry',
}

# 按长度倒序替换普通文案与属性文案，避免短词抢先切碎长句。
COPY_PAIRS = [
    # --- 导航与抽屉描述 ---
    ('AI 训推一体平台，覆盖模型开发、训练、推理与部署全流程。',
     'Unified AI training and inference control plane covering development, fine-tuning, serving, and deployment.'),
    ('私有化 AI 模型、数据集与镜像仓库，支持加密存储与版本治理。',
     'Private registry for AI models, datasets, images, and Spaces with encrypted storage and version governance.'),
    ('AI聚合网关，协议翻译、策略路由与配额用量治理。',
     'Unified LLM and multimodal gateway for protocol translation, policy routing, and quota metering.'),
    ('面向智算中心运营方：租户、配额、计量与运营报表。',
     'Operations console for AI compute centers: multi-tenant onboarding, quotas, metering, and statements.'),
    ('以技术驱动成长，云原生与 AI 智算自主可控。',
     'Engineering-driven cloud-native and sovereign AI compute infrastructure.'),
    ('产品发布、行业洞察与客户实践。',
     'Product releases, hardware adaptations, and field delivery stories.'),
    ('KubeGems 等自研开源项目与社区生态。',
     'KubeGems and our self-developed open-source cloud-native ecosystem.'),
    ('与晓石云团队交流您的多云与 AI 智算需求。',
     'Talk to Poxiaoshi engineers about your multi-cloud and private AI compute architecture.'),
    ('选择产品_', 'Select Module_'),
    ('AI 训推一体平台。', 'AI training & inference platform.'),
    ('私有化 AI 资产仓库。', 'Private AI asset registry.'),
    ('AI聚合网关。', 'Enterprise AI aggregation gateway.'),
    ('智算中心运营控制台。', 'Compute center operations console.'),
    ('>选择产品<', '>Select Module<'),
    ('>首页</a>', '>Home</a>'),
    ('>产品</p>', '>Products</p>'),
    ('>解决方案</a>', '>Solutions</a>'),
    ('>价格与服务</a>', '>Pricing</a>'),
    ('>文档中心</a>', '>Docs</a>'),
    ('>关于我们</p>', '>Company</p>'),
    ('公司简介</a>', 'About Us</a>'),
    ('公司动态</a>', 'News & Blog</a>'),
    ('开源项目</a>', 'Open Source</a>'),
    ('联系我们</a>', 'Contact Us</a>'),
    ('>联系销售</a>', '>Contact Sales</a>'),
    ('aria-label="晓石云公告"', 'aria-label="Poxiaoshi Announcements"'),

    # --- Hero 区 ---
    ('Rune Harness 即将开放', 'Rune Harness Coming Soon'),
    ('>智算为中心的 </span>', '>Compute-Centric </span>'),
    ('>AI 原生云内核<', '>AI-Native Cloud Core<'),
    ('专注云原生开源、混合云与 AI 智算平台，为企业提供覆盖容器云、混合云、智算云及 AI 能力的全栈解决方案。',
     'Focused on open-source cloud-native infrastructure, hybrid cloud, and private AI compute—delivering full-stack container, multi-cloud, and enterprise AI platforms.'),
    ('aria-label="在 Rune Harness 中用自然语言部署模型：部署 DeepSeek V4.1 Flash，harness 思考三秒后显示已处理，模型已调度部署完成"',
     'aria-label="Deploy a model in natural language inside Rune Harness: Deploy DeepSeek V4.1 Flash, harness reasons for 3 seconds, then confirms deployment scheduled"'),
    ('>部署 DeepSeek V4.1 Flash<', '>Deploy DeepSeek V4.1 Flash<'),
    ('>正在思考<', '>Reasoning<'),
    ('>已处理<', '>Completed<'),
    ('>模型已调度部署完成<', '>Model scheduled & deployed<'),
    ('✔ 资产已加密入库', '✔ Assets encrypted in vault'),
    ('→ 版本可追溯', '→ Immutable version lineage'),
    ('✔ 模型调用已授权', '✔ Model request authorized'),
    ('→ 用量已计量入账', '→ Token usage metered'),
    ('>Rune 智算</span>', '>Rune Compute</span>'),
    ('>Moha 资产</span>', '>Moha Registry</span>'),
    ('>AIRouter · AI聚合网关</span>', '>AIRouter · AI Gateway</span>'),
    ('>BOSS 运营</span>', '>BOSS Operations</span>'),

    # --- 客户徽标墙 ---
    ('aria-label="晓石云客户"', 'aria-label="Poxiaoshi Customers"'),
    ('已服务能源、教育、制造与智算中心等行业的领先客户。',
     'Trusted by leading organizations across energy, higher education, manufacturing, and AI compute centers.'),
    ('中国移动 · China Mobile', 'China Mobile'),
    ('ANTON 安东石油', ' Anton Oilfield Services'),
    ('中国地震台网中心', 'China Earthquake Networks Center'),
    ('西南财经大学', 'Southwestern University of Finance and Economics'),
    ('西安交通大学', "Xi'an Jiaotong University"),
    ('达阀机器人', 'CloudMinds Robotics'),
    ('万物智联', 'Wanwu Smart IoT'),

    # --- 四大核心产品 Story 控制平面 ---
    ('四大核心产品构筑云内核', 'Four Core Products, One Cloud AI Core'),
    ('Rune 承载算力，Moha 沉淀资产，AIRouter 聚合网关，BOSS 运营治理。<br>共同构筑 Rune Harness 云智算内核的基座',
     'Rune orchestrates compute, Moha governs assets, AIRouter unifies model APIs, and BOSS closes operations.<br>Together they form the foundation of the Rune Harness Cloud AI Core.'),
    ('aria-label="晓石云四大核心板块"', 'aria-label="Four Core Modules of Poxiaoshi"'),
    ('1 / Rune · AI 训推平台', '1 / Rune · AI Compute Platform'),
    ('跑通每一次训练。', 'Orchestrate every training & inference workload.'),
    ('训练任务、推理服务与算力配额在这里统一编排。',
     'Training jobs, inference services, and accelerator quotas orchestrated in one control plane.'),
    ('<span><b>任务</b>rune-job-2048</span>', '<span><b>Job</b>rune-job-2048</span>'),
    ('<span><b>GPU 配额</b>8 × A800 · pool-cn-southwest</span>', '<span><b>GPU Quota</b>8 × A800 · pool-cn-southwest</span>'),
    ('<span><b>状态</b>运行中</span>', '<span><b>Status</b>Running</span>'),
    ('进入 Rune ', 'Explore Rune '),
    ('2 / Moha · 数字仓库', '2 / Moha · Asset Registry'),
    ('沉淀每一份资产。', 'Govern every private AI asset.'),
    ('模型、数据集与镜像沉淀为可检索、可追溯的加密资产。',
     'Models, datasets, and images stored as searchable, auditable, encrypted artifacts.'),
    ('<span><b>资产</b>moha/model-llama-3.1</span>', '<span><b>Asset</b>moha/model-llama-3.1</span>'),
    ('<span><b>版本</b>12 个版本</span>', '<span><b>Revisions</b>12 tags</span>'),
    ('<span><b>加密</b>AES-256 已启用</span>', '<span><b>Encryption</b>AES-256 enabled</span>'),
    ('进入 Moha ', 'Explore Moha '),
    ('3 / AIRouter · AI聚合网关', '3 / AIRouter · AI Gateway'),
    ('收敛每一次调用。', 'Unify every model invocation.'),
    ('一个入口接入各家大模型，协议翻译、策略路由与用量审计一次到位。',
     'One endpoint across self-hosted and cloud LLMs with protocol translation, routing, and usage audits.'),
    ('<span><b>模型</b>32 个已上架</span>', '<span><b>Models</b>32 registered</span>'),
    ('<span><b>峰值 QPS</b>4.2k</span>', '<span><b>Peak QPS</b>4.2k</span>'),
    ('<span><b>策略</b>已授权</span>', '<span><b>Policy</b>Authorized</span>'),
    ('进入 AIRouter ', 'Explore AIRouter '),
    ('4 / BOSS · 平台运营', '4 / BOSS · Operations'),
    ('看清每一笔消耗。', 'Account for every unit of consumption.'),
    ('租户、配额、计量与运营数据在同一个控制台闭环。',
     'Tenants, quotas, usage metering, and monthly statements closed in a single console.'),
    ('<span><b>租户</b>36 个在管</span>', '<span><b>Tenants</b>36 active</span>'),
    ('<span><b>配额</b>已分配 78%</span>', '<span><b>Quota</b>78% allocated</span>'),
    ('<span><b>计量</b>实时出账</span>', '<span><b>Metering</b>Live statements</span>'),
    ('进入 BOSS', 'Explore BOSS'),
    ('Rune Harness · 云智算内核', 'Rune Harness · Cloud AI Core'),
    ('四大产品之上，一个统一的智算云内核操控。',
     'Above four modules, one unified cloud AI operating core.'),
    ('Rune Harness 统一会话、资源发现、诊断、变更计划、审批与执行追踪，把四大板块的能力收敛为一个入口。',
     'Rune Harness (planned) unifies sessions, resource discovery, diagnostics, change plans, approvals, and execution tracking across all four modules.'),
    ('>当前结果<', '>Current Outcome<'),
    ('✓ 四大板块共享同一套权限、配额与可观测体系',
     '✓ Shared IAM, quota enforcement, and observability across all four modules'),
    ('向下由 XCMP 云管理能力提供多云资源底座，向上沉淀为 Rune Harness 云智算内核。',
     'Backed by XCMP multi-cloud infrastructure beneath and evolving into the Rune Harness Cloud AI Core above.'),

    # --- Rune 板块 ---
    ('Rune · 智算Infra', 'Rune · AI Compute Infra'),
    ('智算与应用基础设施融合平台', 'Converged AI Compute & Cloud-Native Infrastructure'),
    ('覆盖模型开发、训练、推理与部署全流程，同时保持云原生容器能力：算力配额、任务状态与调度记录清晰可见。',
     'Covers model development, training, fine-tuning, and inference serving on Kubernetes—keeping accelerator quotas, workload health, and allocation records transparent.'),
    ('查看产品文档', 'Read Documentation'),
    ('>任务运行中<', '>Job Running<'),
    ('RUNE · AI 训推一体', 'RUNE · Unified Training & Inference'),
    ('提交任务，全程可控。', 'Submit once, govern end to end.'),
    ('一次提交即可完成资源申请、训练、调优、推理与部署，算力配额与数据来源全程保持可见。',
     'From resource request and distributed training to fine-tuning and inference publishing, accelerator quotas and data lineage stay visible throughout.'),
    ('aria-label="Rune 示例"', 'aria-label="Rune SDK & Manifest Examples"'),
    ('执行前已完成策略校验', 'Pre-flight quota & policy verified'),
    ('训练与推理全程留痕', 'Full lineage across training & serving'),
    ('>配额已保留<', '>Quota Reserved<'),
    ('>已授权访问<', '>Access Authorized<'),
    ('>运维视图<', '>Ops View<'),
    ('>调度记录<', '>Allocation Log<'),
    ('>实时可查<', '>Live Trace<'),

    # --- Moha 板块 ---
    ('Moha · 数字仓库', 'Moha · Private AI Vault'),
    ('你的私有化HuggingFace，每一份数据都可追溯',
     'Your Private Hugging Face — Full Lineage for Every Artifact'),
    ('统一社区化管理模型、数据集、镜像、空间和技能',
     'Manage models, datasets, container images, Spaces, and agent skills in one private hub.'),
    ('>4 条记录<', '>4 Records<'),
    ('>生产环境<', '>Production<'),
    ('aria-label="资产审计轨迹"', 'aria-label="Asset Audit Trail"'),
    ('model-llama-3.1 上传', 'model-llama-3.1 push'),
    ('>已上传<', '>Ingested<'),
    ('数据加密完成', 'At-rest encryption sealed'),
    ('>已加密<', '>Encrypted<'),
    ('跨租户授权复核', 'Cross-tenant access review'),
    ('训练任务拉取', 'Training job artifact pull'),
    ('>已记录<', '>Logged<'),
    ('>选中记录<', '>Selected Record<'),
    ('上传即入库，版本自动冻结。', 'Ingested on upload, revision frozen automatically.'),
    ('模型、数据集、镜像、空间与技能包统一收纳，自动计算校验摘要并生成不可变版本标签。',
     'Models, datasets, images, Spaces, and skill bundles share one metadata plane with immutable SHA-256 revision tags.'),
    ('<dt>提交者</dt>', '<dt>Committer</dt>'),
    ('<dt>目标仓库</dt>', '<dt>Repository</dt>'),
    ('<dt>结果</dt>', '<dt>Outcome</dt>'),
    ('已生成版本 v1.0.0', 'Revision v1.0.0 created'),
    ('>证据包<', '>Evidence Bundle<'),
    ('本次上传的原始文件、提交信息与校验摘要，都与这条记录绑定在一起。',
     'Raw files, commit metadata, and checksum digests are permanently bound to this record.'),
    ('content: 15.2 GB · 4 个分片', 'content: 15.2 GB · 4 shards'),
    ('完整且可导出', 'Complete & exportable'),
    ('>记录完整性<', '>Audit Integrity<'),
    ('上下文、策略与结果已关联', 'Context, policy, and outcome linked'),
    ('无需重放任务，即可回看任意一次访问。',
     'Inspect any historical access or pull without replaying the workload.'),

    # --- AIRouter 板块 ---
    ('AIRouter · AI聚合网关', 'AIRouter · AI Gateway'),
    ('一个入口，接入所有大模型', 'One Unified Endpoint for Every Foundation Model'),
    ('AIRouter 是晓石云的 AI聚合网关：一个入口接入各家大模型与多模态能力，统一密钥与配额、按策略路由请求，并保留每一次调用的用量与审计记录。',
     'AIRouter is Poxiaoshi Technology\'s enterprise AI gateway: connect self-hosted cluster inference and cloud LLMs behind one endpoint with unified API keys, policy routing, rate limits, and per-call usage auditing.'),
    ('了解 AIRouter ', 'AIRouter Docs '),
    ('aria-label="AIRouter 接入示例"', 'aria-label="AIRouter API Examples"'),
    ('>对话</button>', '>Chat</button>'),
    ('>向量</button>', '>Embeddings</button>'),
    ('>重排</button>', '>Rerank</button>'),
    ('>多模态</button>', '>Multimodal</button>'),

    # --- BOSS 板块 ---
    ('BOSS · 运营平台', 'BOSS · Operations Console'),
    ('看清每一笔消耗，管住每一个租户', 'Every Tenant Governed, Every Unit Metered'),
    ('BOSS 面向智算中心与平台的运营方：租户开户、配额分配、计量计费、资源水位与运营报表在同一控制台闭环，运营决策不再依赖人工台账。',
     'Built for AI compute center operators: tenant onboarding, accelerator quota allocation, GPU-hour and token metering, capacity watermarks, and monthly statements in one console.'),
    ('aria-label="BOSS 运营能力"', 'aria-label="BOSS Operations Capabilities"'),
    ('>BOSS 运营路径<', '>BOSS Operations Flow<'),
    ('>开户与授权<', '>Onboarding & RBAC<'),
    ('租户、组织与成员在一个入口完成开户与权限下发。',
     'Provision tenants, organizations, and member roles from a single entry point.'),
    ('>配额与调度<', '>Quota Governance<'),
    ('按租户、资源池与队列分配算力配额，超限自动拦截。',
     'Allocate compute quotas across tenants, pools, and queues with automatic overrun interception.'),
    ('>计量与出账<', '>Metering & Statements<'),
    ('GPU 时长、存储与调用量实时计量，按月出账并可导出。',
     'Meter GPU card-hours, storage volumes, and gateway tokens in real time with exportable monthly reports.'),
    ('>运营视图<', '>Operations Overview<'),
    ('2026 年 9 月 · 智算中心 A', 'Sep 2026 · Compute Center A (Sample)'),
    ('<b>在管租户</b><span>36</span><i>+4 本季度</i>', '<b>Active Tenants</b><span>36</span><i>+4 this quarter</i>'),
    ('<b>已分配配额</b><span>78%</span><i>1.24 P GPU 卡时</i>', '<b>Quota Allocated</b><span>78%</span><i>1.24P GPU-hrs</i>'),
    ('<b>本月用量</b><span>412 TB·h</span><i>环比 +12%</i>', '<b>Monthly Usage</b><span>412 TB·h</span><i>+12% MoM</i>'),
    ('<b>待出账</b><span>0</span><i>已全部核销</i>', '<b>Pending Statements</b><span>0</span><i>All reconciled</i>'),
    ('<span>租户</span><span>资源池</span><span>本月用量</span><span>状态</span>',
     '<span>Tenant</span><span>Pool</span><span>Monthly Usage</span><span>Status</span>'),
    ('>已出账<', '>Billed<'),
    ('>计量中<', '>Metering<'),
    ('>配额预警<', '>Quota Alert<'),
    ('近 8 期算力用量 · P GPU 卡时', '8-Period Compute Usage · P GPU-hrs'),
    ('>环比 +12%<', '>+12% MoM<'),
    ('计量周期 2026-09-01 ~ 2026-09-30', 'Period 2026-09-01 ~ 2026-09-30'),
    ('✓ 出账已生成', '✓ Statement generated'),

    # --- 定价区 ---
    ('算力订阅制_', 'Compute Subscription_'),
    ('按算力订阅，按模块组合。', 'Subscribe by Compute, Compose by Module.'),
    ('四大产品共用一套算力订阅计价：以算力为基准，按需选择模块组合，统一订阅、统一出账。',
     'All four modules share one compute-anchored subscription model: size your accelerator baseline, select functional modules on demand, and manage everything under one subscription.'),
    ('>查看完整报价<', '>Request Full Quote<'),
    ('算力订阅 · 训练推理', 'Compute Subscription · Training & Inference'),
    ('训练、推理与容器编排随订阅开通，按 GPU 算力规格计价。',
     'Training, inference serving, and Kubernetes orchestration priced by subscribed GPU/NPU tier.'),
    ('算力订阅 · 资产模块', 'Compute Subscription · Asset Vault Module'),
    ('资产仓库随订阅开通，存储、加密与审计按容量叠加。',
     'Private model, dataset, and image registry with encryption and audit trails scaled by storage tier.'),
    ('算力订阅 · 网关模块', 'Compute Subscription · Gateway Module'),
    ('AI聚合网关随订阅开通，路由策略与用量看板按调用规模叠加。',
     'Enterprise LLM gateway with failover routing, quota plans, and usage analytics scaled by call volume.'),
    ('算力订阅 · 运营模块', 'Compute Subscription · Operations Module'),
    ('运营控制台随订阅开通，租户、配额与计量出账按纳管规模叠加。',
     'Multi-tenant operations console with quota governance and usage statements scaled by managed cluster size.'),
    ('模块可按需增减，变更于下一订阅周期生效；交付与实施服务按项目范围单独报价。',
     'Modules can be added or adjusted per billing cycle; private deployment and custom engineering are quoted by project scope.'),
    ('>查看商务条款<', '>Commercial Terms<'),

    # --- 首页动态区与文档导流条 ---
    ('>公司动态</h2>', '>News & Insights</h2>'),
    ('了解我们的最新进展、产品发布和行业洞察。',
     'Explore our latest product releases, domestic GPU adaptations, and field delivery milestones.'),
    ('>查看全部动态<', '>View All Updates<'),
    ('>阅读全文<', '>Read full story<'),
    ('初次了解晓石云？从开发者文档快速上手。',
     'New to Poxiaoshi? Get started with our developer documentation.'),
    ('>浏览文档<', '>Browse Docs<'),
    ('快速开始、SDK 示例与生产环境落地指南一应俱全。',
     'Quickstarts, SDK examples, and production air-gapped deployment guides.'),

    # --- 首页 FAQ 9 问 ---
    ('>常见问题<', '>FAQ<'),
    ('关于晓石云产品与交付的常见解答。',
     'Answers to common questions about Poxiaoshi products, architecture, and private delivery.'),
    ('>产品定义问答<', '>10 Citeable Product Definitions<'),
    ('答案会随产品迭代持续更新。', 'Updated continuously alongside product releases.'),
    ('晓石云的产品矩阵覆盖哪些场景？',
     'What scenarios does Poxiaoshi Technology\'s product suite cover?'),
    ('晓石云的产品矩阵由四大核心板块组成：Rune 承载 AI 训推，Moha 沉淀模型与数据资产，AIRouter 聚合网关，BOSS 面向智算中心运营方提供租户、配额与计量管理。XCMP 云管理能力为四大板块提供多云资源底座，并共同向 Rune Harness 云智算内核演进。',
     'Our product suite comprises four core modules: Rune for AI training and inference, Moha for private model and dataset governance, AIRouter for unified LLM gateway routing, and BOSS for AI compute center tenant, quota, and metering operations—backed by XCMP multi-cloud management and evolving toward the planned Rune Harness Cloud AI Core.'),
    ('晓石云与其他厂商的差异在哪里？',
     'How does Poxiaoshi differ from public-cloud-only AI platforms?'),
    ('我们以云原生为统一基座，自研 KubeGems 等开源项目，平台全栈采用 Golang，兼容国产服务器、操作系统与算力芯片，可完全私有化交付。',
     'Built on a unified cloud-native foundation and our open-source KubeGems heritage, the entire platform stack is engineered in Golang, compatible with domestic and international servers, operating systems, and AI accelerators, and deliverable 100% on-premises or air-gapped.'),
    ('是否能对接我们现有的云平台与框架？',
     'Can the platform integrate with our existing cloud clusters and ML frameworks?'),
    ('支持。AIRouter 兼容 OpenAI 等主流接口协议，替换 base URL 即可接入；XCMP 可自动识别并接入 Kubernetes、vCenter、OpenStack、华为云等平台；Rune 兼容主流训练框架与 Transformer 生态，并提供集成 IDE 与桌面仿真环境。',
     'Yes. AIRouter speaks OpenAI- and Claude-compatible protocols so applications connect by changing a single base URL; XCMP discovers and integrates Kubernetes, VMware vCenter, OpenStack, and Huawei Cloud; Rune supports PyTorch, vLLM, SGLang, Transformers, and browser-based IDEs.'),
    ('Rune 支持哪些 GPU 与调度方式？',
     'Which GPUs/NPUs and allocation modes does Rune support?'),
    ('支持英伟达、华为昇腾等国产 GPU，兼容异构 GPU 资源池管理，提供多维调度、多租户资源隔离与弹性伸缩能力。',
     'Rune supports NVIDIA GPUs alongside Huawei Ascend, Hygon DCU, Alibaba Cloud PPU, and Iluvatar CoreX accelerators—providing heterogeneous resource pooling, whole-card and virtualized vGPU/vNPU flavors, multi-tenant isolation, and elastic scaling.'),
    ('是否支持私有化与离线部署？',
     'Do you support fully private and air-gapped offline deployment?'),
    ('全线产品支持私有化部署，可在离线环境下安装与升级。Moha 提供数据加密存储与传输加密，满足企业合规与安全要求。',
     'Every module supports 100% on-premises installation and offline upgrades inside air-gapped data centers. Moha enforces envelope encryption at rest and TLS in transit for strict enterprise compliance.'),
    ('Moha 会记录哪些内容？',
     'What metadata and lineage does Moha record?'),
    ('Moha 记录模型与数据集的版本、元数据、标签与访问轨迹，支持全生命周期追踪、搜索分类、标签治理与协同发布。',
     'Moha records Git/LFS revisions, checksums, tags, visibility scopes, and access/pull audit trails across models, datasets, container images, and Spaces for full-lifecycle traceability.'),
    ('如何获取产品与试用？',
     'How can we evaluate the platform or book a PoC demo?'),
    ('Rune、Moha、AIRouter 与 BOSS 均已提供商业版，XCMP 云管理能力随平台交付。可通过官网预约演示，我们会在一个工作日内与您联系，并安排专家团队深入交流。',
     'Commercial editions of Rune, Moha, AIRouter, and BOSS are available now with XCMP multi-cloud capabilities included. Request a demo via our contact page and our engineering team will respond within one business day.'),
    ('BOSS 面向谁？',
     'Who is BOSS built for?'),
    ('BOSS 面向智算中心与平台的运营方：租户开户与授权、算力配额分配、GPU 时长与存储计量、按月出账与运营报表，都在同一个控制台完成。',
     'BOSS is built for AI compute center and platform operators: tenant onboarding, RBAC, compute quota allocation, GPU-hour and token metering, and monthly operational statements all run from a single console.'),
    ('Rune Harness 云智算内核是什么？',
     'What is the Rune Harness Cloud AI Core?'),
    ('Rune Harness 是晓石云正在规划的平台级智能操作内核，由 Tenant Harness 与 BOSS Harness 两个隔离安全域组成，统一会话、资源发现、诊断、变更计划、审批与执行追踪。它不重建各领域事实，也不持有底层长期凭据；写操作一律走 Plan → Approval → Apply。',
     'Rune Harness is Poxiaoshi Technology\'s planned intelligent operating core, structured around isolated Tenant Harness and BOSS Harness security domains to unify sessions, resource discovery, diagnostics, change plans, approvals, and execution tracking—enforcing Plan → Approval → Apply for every mutating operation without duplicating domain state or holding long-lived credentials.'),

    # --- 收尾 CTA 与页脚 ---
    ('>即刻开启您的<', '>Ready to Build Your<'),
    ('>云智算内核之旅？<', '>Private Cloud AI Core?<'),
    ('四大板块为基座，共同构建 Rune Harness 云智算内核。',
     'Four production modules working as one foundation toward the Rune Harness Cloud AI Core.'),
    ('从多云纳管到 AI 训推，从资产沉淀到应用落地，晓石云陪您走完全程。',
     'From heterogeneous cluster pooling to LLM training, asset governance, and token operations—delivered on your infrastructure.'),
    ('>企业邮箱<', '>Enterprise Email<'),
    ('>破晓石科技</span>', '>Poxiaoshi</span>'),
    ('>文档与资源<', '>Documentation<'),
    ('>客户案例<', '>Case Studies<'),
    ('>公司<', '>Company<'),
    ('原生无界 · 破晓时刻。', 'Cloud-Native Without Boundaries · Dawn of Enterprise AI.'),
    ('© 2026 成都破晓石科技有限公司 · 四川省成都市高新区银泰悦坊17号楼9层',
     '© 2026 Chengdu Poxiaoshi Technology Co., Ltd. · 9F, Bldg 17, Yintaicheng Yuefang, Chengdu High-tech Zone, Sichuan, China'),
    ('aria-label="联系我们"', 'aria-label="Contact Us"'),
    ('aria-label="邮箱"', 'aria-label="Email"'),
    ('aria-label="联系方式"', 'aria-label="Contact Channels"'),
    ('>任务</span>', '>Job</span>'),
    ('>GPU 配额</span>', '>GPU Quota</span>'),
    ('>资产审计轨迹</span>', '>Asset Audit Trail</span>'),
    ('>已授权</i>', '>Authorized</i>'),
    ('>查看完整报价 ', '>Request Full Quote '),
    ('>查看商务条款 ', '>Commercial Terms '),
    ('>即刻开启您的 <strong', '>Ready to Build Your <strong'),
    ('placeholder="您的企业邮箱"', 'placeholder="name@company.com"'),
    ('>联系销售 <svg', '>Contact Sales <svg'),
    ('>产品</h3>', '>Products</h3>'),
    ('>解决方案</h3>', '>Solutions</h3>'),
    ('aria-label="文档中心"', 'aria-label="Documentation"'),
]


def brand_btn_inner(label):
    chars = ''.join('<span style="--tf-brand-char:%d">%s</span>' % (i, esc(ch))
                    for i, ch in enumerate(label))
    corners = ''.join('<i class="tf-brand-action-corner is-%s" aria-hidden="true"></i>' % c
                      for c in ('top-left', 'top-right', 'bottom-left', 'bottom-right'))
    return ('<span class="tf-brand-action-label" aria-hidden="true">%s</span>'
            '<span class="sr-only">%s</span>%s' % (chars, esc(label), corners))


def match_close(s, open_start):
    m = re.match(r'<([a-zA-Z0-9-]+)', s[open_start:])
    if not m:
        return -1
    tag = m.group(1).lower()
    depth, i = 0, open_start
    pat = re.compile(r'<(/?)' + tag + r'\b', re.I)
    while True:
        mm = pat.search(s, i)
        if not mm:
            return -1
        gt = s.find('>', mm.start())
        if mm.group(1) == '/':
            depth -= 1
            if depth == 0:
                return gt + 1
        elif not s[mm.start():gt].rstrip().endswith('/'):
            depth += 1
        i = mm.end()


def replace_anchor_inner(doc, node_id, new_inner, miss):
    idx = doc.find('data-page-node-id="%s"' % node_id)
    if idx < 0:
        miss.append('anchor node-id missing: ' + node_id)
        return doc
    a = doc.rfind('<a ', 0, idx)
    open_end = doc.find('>', idx) + 1
    close_end = match_close(doc, a)
    close_start = doc.rfind('<', a, close_end)
    if min(a, open_end, close_end, close_start) < 0:
        miss.append('anchor unbalanced: ' + node_id)
        return doc
    return doc[:open_end] + new_inner + doc[close_start:]


def en_path(href):
    """把中文站内根相对路径映射为英文 /en/... 路径。"""
    if href == '/' or href == '':
        return '/en/'
    if href.startswith('/#'):
        return '/en/' + href[1:]
    if href.startswith('/en/') or href == '/en':
        return href
    path, sep, frag = href.partition('#')
    path = path.rstrip('/')
    mapped = '/en' + path + '/'
    return mapped + (sep + frag if sep else '')


def main():
    if not os.path.exists(SRC):
        raise SystemExit('missing %s — 先跑 tools/reshape_home.py' % SRC)
    src_raw = open(SRC, encoding='utf-8').read()
    src_md5 = hashlib.md5(src_raw.encode('utf-8')).hexdigest()
    doc = src_raw
    miss = []
    applied = {}

    # 1) html lang + logo
    if '<html lang="zh-CN"' not in doc:
        miss.append('source index.html missing <html lang="zh-CN"')
    doc = doc.replace('<html lang="zh-CN"', '<html lang="en"', 1)
    doc = doc.replace('src="assets/img/logo.svg" alt="破晓石科技 logo"',
                      'src="assets/img/logo-en.svg" alt="Poxiaoshi Technology logo"', 1)
    applied['html lang=en + logo-en.svg'] = 1

    # 2) 语言切换器翻转为「中文 -> /」
    doc, n1 = re.subn(
        r'<a href="/en/" class="tf-lang-switch" lang="en" hreflang="en" '
        r'aria-label="[^"]*" data-lang-switch="en">EN</a>',
        '<a href="/" class="tf-lang-switch" lang="zh-CN" hreflang="zh-CN" '
        'aria-label="切换至中文" data-lang-switch="zh-CN">中文</a>',
        doc)
    doc, n2 = re.subn(
        r'<a href="/en/" class="tf-lang-switch-mobile" lang="en" hreflang="en" '
        r'data-lang-switch="en">English / EN</a>',
        '<a href="/" class="tf-lang-switch-mobile" lang="zh-CN" hreflang="zh-CN" '
        'data-lang-switch="zh-CN">中文 / ZH</a>',
        doc)
    if (n1, n2) != (2, 1):
        miss.append('lang switch flip expected (2, 1), got (%d, %d)' % (n1, n2))
    applied['lang switch -> 中文'] = n1 + n2

    # 3) 三个逐字动画按钮替换成英文
    doc = replace_anchor_inner(doc, 'IUeOC7hH1y3BdmrFmMXc1z', brand_btn_inner('Book a Demo'), miss)
    doc = replace_anchor_inner(doc, '1n7O8DV3gBwxnd5iL2wTef', brand_btn_inner('Read Docs'), miss)
    doc = replace_anchor_inner(doc, 'pZ011MTZ4ISN6rqe9QHCZt', brand_btn_inner('Book a Demo'), miss)
    applied['brand_action buttons'] = 3

    # 4) 首页三张精选动态卡：从中文与英文博客内容源直接读取并替换，保持单一真源
    zh_posts = {p['slug']: p for p in build_blog.load_posts('zh')}
    en_posts = {p['slug']: p for p in build_blog.load_posts('en')}
    # 卡 2 与卡 3 在快照里用的是短摘要，这里一并加上内容源标题与快照短摘要映射
    blog_card_Extras = [
        (zh_posts['2026-12-18-ascend-400-cards']['title'],
         en_posts['2026-12-18-ascend-400-cards']['title']),
        (zh_posts['2026-12-18-ascend-400-cards']['summary'],
         en_posts['2026-12-18-ascend-400-cards']['summary']),
        ('破晓石与海光完成兼容性认证', en_posts['2024-12-15-hygon']['title']),
        ('晓石云全线产品完成与海光处理器的兼容性认证，覆盖容器云、多云纳管与 AI 智算平台，为全信创场景提供稳定支撑。',
         'Poxiaoshi Technology completed joint compatibility certification with Hygon CPUs and DCU accelerators across container cloud, multi-cloud management, and private AI training and inference.'),
        ('破晓石交付马基努油田云项目', en_posts['2025-07-24-majnoon']['title']),
        ('面向中东能源行业交付云原生 SaaS 化服务，通过 XCMP 统一纳管多地域资源，以计量计费支撑跨境业务的精细化运营。',
         'Delivered a cloud-native hybrid PaaS, private oilfield SaaS marketplace, and centralized GPU & API token governance platform for Middle East energy operations.'),
    ]
    for zt, et in blog_card_Extras:
        if zt not in doc:
            miss.append('blog card source text missing: ' + zt[:40])
        doc = doc.replace(zt, et)
    applied['featured blog cards'] = len(blog_card_Extras)

    # 5) 乱码动效三段式宿主统一翻译
    scramble_hits = [0]

    def translate_scramble(m):
        open_s, m_attr, t1, l_attr, t2, sr_attr, t3 = m.groups()
        if t1 in SCRAMBLE_MAP:
            en_t = SCRAMBLE_MAP[t1]
            scramble_hits[0] += 1
            return ('%s<span class="tf-scramble-measure"%s>%s</span>'
                    '<span class="tf-scramble-live"%s>%s</span>'
                    '<span class="sr-only"%s>%s</span></span>'
                    % (open_s, m_attr, en_t, l_attr, en_t, sr_attr, en_t))
        miss.append('unmapped scramble label: %r' % t1)
        return m.group(0)

    doc = re.sub(
        r'(<span class="tf-scramble-label"[^>]*>)'
        r'<span class="tf-scramble-measure"([^>]*)>([^<]*)</span>'
        r'<span class="tf-scramble-live"([^>]*)>([^<]*)</span>'
        r'<span class="sr-only"([^>]*)>([^<]*)</span>'
        r'</span>',
        translate_scramble, doc)
    applied['scramble hosts translated'] = scramble_hits[0]

    # 6) 顶部跑马灯换成英文动态轨道（在翻译普通文本前换掉，避免中文标题干扰）
    doc = TRACK_RE.sub(
        lambda m: m.group(0)[:m.group(0).find('>') + 1] + announce.track_html('en') + '</div>',
        doc, count=1)
    applied['english announcement track'] = 1

    # 7) 站内根相对链接切换到 /en/...（跳过带 data-lang-switch 的语言切换锚点）
    link_rewrites = [0]

    def rewrite_anchor(m):
        tag = m.group(0)
        if 'data-lang-switch=' in tag:
            return tag
        hm = re.search(r'\bhref="(/[^"]*)"', tag)
        if not hm or hm.group(1).startswith('//'):
            return tag
        new_h = en_path(hm.group(1))
        if new_h == hm.group(1):
            return tag
        link_rewrites[0] += 1
        return tag[:hm.start(1)] + new_h + tag[hm.end(1):]

    doc = re.sub(r'<a\b[^>]*>', rewrite_anchor, doc)
    applied['in-site links -> /en/...'] = link_rewrites[0]

    # 8) 先剥掉中文 SEO 块与 head title/desc，再执行正文文案对译
    doc = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % esc(HOME_TITLE), doc, count=1)
    doc = re.sub(r'(<meta name="description" content=")[^"]*(")',
                 lambda m: m.group(1) + esc(HOME_DESC) + m.group(2), doc, count=1)

    for zh_text, en_text in sorted(COPY_PAIRS, key=lambda kv: len(kv[0]), reverse=True):
        if zh_text in doc:
            doc = doc.replace(zh_text, en_text)

    # 9) 提取英文可见 FAQ 9 问，生成英文 SEO 块（Organization + WebSite + FAQPage）
    faq_pairs = []
    for art_m in re.finditer(r'<article id="([^"]+)"[^>]*>(.*?)</article>', doc, re.S):
        anchor, inner = art_m.group(1), art_m.group(2)
        qm = re.search(r'<span[^>]*>\d{2}</span>\s*<b[^>]*>(.*?)</b>', inner)
        am = re.search(r'<div class="tf-faq-answer-row"[^>]*>\s*<div[^>]*>\s*<p[^>]*>(.*?)</p>', inner)
        if qm and am:
            faq_pairs.append((qm.group(1), am.group(1), anchor))
    if len(faq_pairs) != 9:
        miss.append('en home FAQ count %d, want 9' % len(faq_pairs))

    en_url = seo.page_url(OUT_REL)
    seo_html = seo.seo_block(
        title=HOME_TITLE,
        description=HOME_DESC,
        url=en_url,
        kind='website',
        og_title=HOME_TITLE_OG,
        image_alt='Poxiaoshi Technology — Rune Harness Cloud AI Core',
        extra_jsonld=(seo.faq_page(faq_pairs, en_url),) if faq_pairs else (),
        out_rel=OUT_REL,
        lang='en',
    )
    doc, sn = seo.SEO_BLOCK_RE.subn(lambda _m: seo_html, doc, count=1)
    if sn != 1:
        miss.append('SEO block replace count %d, want 1' % sn)
    applied['en seo block + FAQPage'] = 1

    # 10) en/index.html 深度为 1：站内相对资产路径统一加 ../
    doc, an = re.subn(r'((?:src|href)=")assets/', r'\1../assets/', doc)
    if an == 0:
        miss.append('asset path ../assets/ rewrite matched nothing')
    applied['asset paths (../assets/)'] = an

    # ============================================================ 守卫
    if hashlib.md5(open(SRC, 'rb').read()).hexdigest() != src_md5:
        miss.append('index.html mutated while building en/index.html')
    if '<html lang="en"' not in doc:
        miss.append('missing <html lang="en"')
    if 'src="../assets/img/logo-en.svg" alt="Poxiaoshi Technology logo"' not in doc:
        miss.append('missing English navbar logo-en.svg')
    if UPSTREAM_BRAND_RE.search(doc):
        miss.append('upstream brand leftover')

    # 无中文残留强守卫：剥掉 SEO 块（含双语 alternateName）与语言切换按钮（中文 / 切换至中文）后，
    # 整份英文首页的可见文案与无障碍属性不得残留任何汉字。
    stripped = seo.SEO_BLOCK_RE.sub('', doc)
    stripped = re.sub(r'<a\b[^>]*\bdata-lang-switch="zh-CN"[^>]*>.*?</a>', '', stripped)
    cjk_left = _CJK.findall(stripped)
    if cjk_left:
        miss.append('untranslated Chinese survived in en/index.html (%d hits): %s'
                    % (len(cjk_left), cjk_left[:12]))

    # 跑马灯无缝循环守卫
    tm = TRACK_RE.search(doc)
    if not tm:
        miss.append('announcement track missing')
    else:
        raw_t = tm.group(1)
        t_anchors = re.findall(r'<a\b[^>]*>.*?</a>', raw_t, re.S)
        half = len(t_anchors) // 2
        if len(t_anchors) % 2 or t_anchors[:half] != t_anchors[half:]:
            miss.append('en announcement track halves do not match')
        want_first = [announce.anchor(t, h) for t, h in announce.items('en')]
        if t_anchors[:len(want_first)] != want_first:
            miss.append('en announcement track does not match English blog items')

    # 资源深度必须全为 1
    depths = {m.group(1).count('../')
              for m in re.finditer(r'(?:src|href)="((?:\.\./)*)assets/', doc)}
    if depths != {1}:
        miss.append('en/index.html asset depths %s, want {1}' % sorted(depths))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as fh:
        fh.write(doc)

    print('built %s: %d -> %d bytes (index.html untouched, md5 %s)'
          % (OUT_REL, len(src_raw), len(doc), src_md5[:8]))
    print('applied:')
    for k, v in applied.items():
        print('  + %s x%s' % (k, v))
    if miss:
        print('ISSUES:')
        for m in miss:
            print('  !', m)
        sys.exit(1)
    print('ok')


if __name__ == '__main__':
    main()
