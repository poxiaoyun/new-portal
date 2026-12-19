#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""派生英文首页 en/index.html（同时作为所有 /en/* 内容页的英文站芯母版）。"""

import hashlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import announce  # noqa: E402
import build_blog  # noqa: E402
import seo  # noqa: E402
from portal_page import esc  # noqa: E402

SRC = os.path.join(ROOT, 'index.html')
OUT_REL = 'en/index.html'
OUT = os.path.join(ROOT, 'en', 'index.html')

HOME_TITLE = 'Rune AI Platform — Private AI Compute & Token Operations | Poxiaoshi Technology'
HOME_DESC = ('Poxiaoshi Technology delivers the Rune AI Platform for AI compute centers and private data centers—'
             'unifying heterogeneous NVIDIA & domestic NPU clusters, distributed LLM training & PD-disaggregated inference, '
             'encrypted model vaults, enterprise LLM gateways, and multi-tenant token billing.')
HOME_TITLE_OG = 'Poxiaoshi Technology | Rune AI Platform'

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

COPY_PAIRS = [
    # --- 导航与抽屉 ---
    ('异构算力池化与大模型训推控制面，支持整卡/虚拟化切分、PD 分离高并发推理与节点数据预热。',
     'Heterogeneous GPU/NPU pooling and LLM control plane with vGPU slicing, PD-disaggregated serving, and node data warmup.'),
    ('私有化模型、数据集、镜像与魔空间仓库，支持离线开源同步与国密/KMS 模型加密运行。',
     'Private vault for models, datasets, images, and Spaces with air-gapped mirror sync and KMS-encrypted model execution.'),
    ('企业级 AI 聚合网关，兼容 OpenAI/Claude，支持故障自动切流、套餐配额与 Tool Call 监控。',
     'Enterprise OpenAI/Claude-compatible AI gateway with automatic failover, quota plans, guardrails, and Tool Call telemetry.'),
    ('智算中心建运一体后台：支持专属 OEM 品牌、多租户配额审批及算力与 Token 统一计量结算。',
     'Turnkey AI compute center console: OEM white-labeling, multi-tenant quotas, and unified GPU/NPU & token billing.'),
    ('以技术驱动成长，云原生与 AI 智算自主可控。',
     'Engineering-driven cloud-native and sovereign AI compute infrastructure.'),
    ('产品发布、行业洞察与客户实践。',
     'Product releases, hardware adaptations, and field delivery stories.'),
    ('KubeGems 等自研开源项目与社区生态。',
     'KubeGems and our self-developed open-source cloud-native ecosystem.'),
    ('与破晓石科技架构师交流您的私有化算力与大模型落地需求。',
     'Speak directly with Poxiaoshi solution architects about your private AI cluster or LLM deployment.'),
    ('aria-label="破晓石科技公告"', 'aria-label="Poxiaoshi Announcements"'),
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
    ('>预约演示</a>', '>Book a Demo</a>'),

    # --- Hero 首屏（买方价值导向） ---
    ('晓石 Rune AI 智算平台 2.0', 'Rune AI Platform 2.0 · On-Prem & Air-Gapped'),
    ('>私有化 AI 算力与 </span>', '>Private AI Compute &amp; </span>'),
    ('>Token 运营底座</span>', '>Token Operations Platform</span>'),
    ('面向智算中心与政企私有机房：统一池化英伟达与国产异构算力卡，一站式交付大模型训推、私有模型资产仓、企业级 AI 网关与多租户计量结算，支持 100% 私有化与离线部署。',
     'Built for AI compute centers and enterprise on-premises clusters: pool NVIDIA and domestic accelerators, run distributed LLM training and PD-disaggregated inference, govern encrypted models, route API tokens, and automate multi-tenant billing—100% private and air-gapped.'),
    ('aria-label="在 Rune Harness 中用自然语言部署模型：部署 DeepSeek V4.1 Flash，harness 思考三秒后显示已处理，模型已调度部署完成"',
     'aria-label="Deploy a model in natural language inside Rune Harness: Deploy DeepSeek V4.1 Flash, harness reasons for 3 seconds, then confirms deployment scheduled"'),
    ('>部署 DeepSeek V4.1 Flash<', '>Deploy DeepSeek V4.1 Flash<'),
    ('>正在思考<', '>Reasoning<'),
    ('>已处理<', '>Completed<'),
    ('>模型已调度部署完成<', '>Model scheduled &amp; deployed<'),
    ('✔ 资产已加密入库', '✔ Assets encrypted in vault'),
    ('→ 版本可追溯', '→ Immutable version lineage'),
    ('✔ 模型调用已授权', '✔ Model request authorized'),
    ('→ 用量已计量入账', '→ Token usage metered'),
    ('>Rune 智算</span>', '>Rune Compute</span>'),
    ('>Moha 资产</span>', '>Moha Registry</span>'),
    ('>AIRouter · AI聚合网关</span>', '>AIRouter · AI Gateway</span>'),
    ('>BOSS 运营</span>', '>BOSS Operations</span>'),

    # --- 客户徽标墙 ---
    ('aria-label="破晓石科技客户"', 'aria-label="Poxiaoshi Customers"'),
    ('已服务能源、教育、制造与智算中心等行业的领先客户。',
     'Trusted by leading organizations across energy, higher education, manufacturing, and regional AI compute centers.'),
    ('中国移动 · China Mobile', 'China Mobile'),
    ('ANTON 安东石油', 'Anton Oilfield Services'),
    ('中国地震台网中心', 'China Earthquake Networks Center'),
    ('西南财经大学', 'Southwestern University of Finance and Economics'),
    ('西安交通大学', "Xi'an Jiaotong University"),
    ('达闼机器人', 'CloudMinds Robotics'),
    ('万物智联', 'Wanwu Smart IoT'),

    # --- 四大核心模块控制面 ---
    ('从算力纳管到 Token 变现，全链路运营闭环',
     'From Heterogeneous Compute Pooling to Commercial Token Operations'),
    ('Rune 池化异构算力与大模型训推，Moha 加密托管私有资产，AIRouter 统一高可用模型入口，BOSS 闭环多租户配额与计量结算。<br>四大模块可独立启用或协同交付，向下承接 XCMP 多云资源，向上向规划中的 Rune Harness 智能操作内核演进。',
     'Rune pools heterogeneous GPUs/NPUs for training and serving, Moha encrypts private assets, AIRouter governs high-availability model APIs, and BOSS closes multi-tenant quota and token settlement.<br>Deploy modules standalone or together on XCMP multi-cloud infrastructure, evolving toward the planned Rune Harness operating core.'),
    ('aria-label="破晓石科技四大核心模块"', 'aria-label="Four Core Modules of Poxiaoshi"'),
    ('1 / Rune · AI 训推平台', '1 / Rune · AI Compute Platform'),
    ('异构算力即插即用，训推开箱上线。', 'Plug in heterogeneous GPUs/NPUs, launch LLMs fast.'),
    ('统一池化英伟达与华为昇腾、海光、天数、平头哥加速卡，支持 PD 分离推理与数据预热。',
     'Pool NVIDIA, Huawei Ascend, Hygon, Iluvatar, and T-Head accelerators with PD-disaggregated serving and node warmup.'),
    ('<span><b>服务</b>deepseek-pd-serving</span>', '<span><b>Service</b>deepseek-pd-serving</span>'),
    ('<span><b>算力池</b>32 × Ascend 910 · PD 分离</span>', '<span><b>Pool</b>32 × Ascend 910 · PD Split</span>'),
    ('<span><b>状态</b>健康运行</span>', '<span><b>Status</b>Healthy</span>'),
    ('了解 Rune ', 'Explore Rune '),
    ('2 / Moha · AI 资产仓库', '2 / Moha · AI Asset Registry'),
    ('内网离线同步，核心模型可用不可拷。', 'Air-gapped sync, encrypted models usable without leakage.'),
    ('模型、语料、镜像与魔空间统一版本治理，国密/KMS 加密保护专有模型知识产权。',
     'Version models, corpora, images, and Spaces in one hub while KMS encryption protects proprietary weights.'),
    ('<span><b>资产</b>moha://models/deepseek-w4a8</span>', '<span><b>Asset</b>moha://models/deepseek-w4a8</span>'),
    ('<span><b>同步</b>内网离线镜像就绪</span>', '<span><b>Mirror</b>Air-gapped sync ready</span>'),
    ('<span><b>保护</b>国密 / KMS 已启用</span>', '<span><b>Protection</b>KMS encryption active</span>'),
    ('了解 Moha ', 'Explore Moha '),
    ('3 / AIRouter · AI聚合网关', '3 / AIRouter · AI Gateway'),
    ('零改代码接入，稳路由、控配额。', 'Zero-code migration, resilient routing &amp; quota control.'),
    ('一行地址接入内外网大模型，上游故障自动切流，按部门发配额并监控 Tool Call 与延迟。',
     'Connect internal and cloud LLMs via one URL with automatic failover, departmental quotas, and Tool Call telemetry.'),
    ('<span><b>容灾</b>多渠道自动切流</span>', '<span><b>Failover</b>Multi-channel auto-switch</span>'),
    ('<span><b>可观测</b>RPM · TPM · Tool Call</span>', '<span><b>Telemetry</b>RPM · TPM · Tool Call</span>'),
    ('<span><b>护栏</b>敏感词与配额生效</span>', '<span><b>Guardrails</b>Moderation &amp; quotas active</span>'),
    ('了解 AIRouter ', 'Explore AIRouter '),
    ('4 / BOSS · 智算运营平台', '4 / BOSS · Operations &amp; Billing'),
    ('算力与 Token 一套账单算清楚。', 'Reconcile GPU card-hours and tokens on one ledger.'),
    ('支持机构 OEM 专属品牌交付，打通多租户配额审批、算力 SKU 与网关 Token 统一计量出账。',
     'Deliver under your OEM brand with multi-tenant quota approvals, unified GPU/NPU &amp; token SKU pricing, and automated statements.'),
    ('<span><b>租户</b>多级组织与 OEM 门户</span>', '<span><b>Tenants</b>Multi-org &amp; OEM portal</span>'),
    ('<span><b>定价</b>算力 SKU + Token 时间轴</span>', '<span><b>Pricing</b>Compute SKU + Token timeline</span>'),
    ('<span><b>结算</b>同源计量出账</span>', '<span><b>Billing</b>Unified statements</span>'),
    ('了解 BOSS ', 'Explore BOSS '),
    ('了解 BOSS', 'Explore BOSS'),
    ('架构演进 · Rune Harness 智能操作内核（规划中）', 'Architecture Roadmap · Rune Harness Intelligent Core (Planned)'),
    ('面向下一代 AI 运维与智能体协同的统一操控层。',
     'Unified operating core for next-generation AI cluster operations and Agent orchestration.'),
    ('规划中的 Rune Harness 将会话、资源发现、故障诊断、变更计划、审批与执行追踪收敛为受控闭环，所有写操作遵循 Plan → Approval → Apply。',
     'The planned Rune Harness unifies sessions, resource discovery, diagnostics, change plans, approvals, and execution tracking under strict Plan → Approval → Apply governance.'),
    ('>当前结果<', '>Operational Value<'),
    ('✓ 四大模块共享统一身份认证、多租户配额与计量结算体系',
     '✓ Unified IAM, multi-tenant quota governance, and commercial billing across all four modules'),
    ('兼顾政企内网离线安全合规与区域智算中心“算力租赁 + Token 运营”商业闭环。',
     'Engineered for both air-gapped enterprise compliance and commercial "Compute Leasing + Token Operations" compute centers.'),

    # --- Rune 深潜板块 ---
    ('>Rune · AI 训推平台</span>', '>Rune · AI Compute Platform</span>'),
    ('异构算力即插即用，大模型训推开箱上线',
     'Heterogeneous GPUs/NPUs Plug-and-Play, Turnkey LLM Training &amp; Serving'),
    ('统一池化英伟达与华为昇腾、海光、天数、平头哥等加速卡，支持整卡与虚拟化切分、PD 分离分布式推理、批量推理及节点级数据预热，显著缩短百 GB 大模型冷启动与扩容耗时。',
     'Pool NVIDIA GPUs alongside Huawei Ascend, Hygon DCU, Iluvatar, and T-Head accelerators—supporting whole-card and virtualized vGPU/vNPU slicing, PD-disaggregated high-concurrency inference, batch inference, and node-level data warmup.'),
    ('查看产品文档', 'Read Documentation'),
    ('>任务运行中<', '>Service Healthy<'),
    ('RUNE · AI 训推一体', 'RUNE · Training &amp; PD Inference'),
    ('提交任务，全程可控。', 'One workflow from fine-tuning to PD serving.'),
    ('一次提交即可完成资源申请、训练、调优、推理与部署，算力配额与数据来源全程保持可见。',
     'Provision flavors, run distributed fine-tuning, pre-warm weights to target nodes, and register online inference endpoints in one place.'),
    ('aria-label="Rune 示例"', 'aria-label="Rune Deployment Examples"'),
    ('执行前已完成策略校验', 'Pre-flight quota &amp; policy verified'),
    ('训练与推理全程留痕', 'Full lineage across training &amp; serving'),
    ('>算力规格</span>', '>Compute Topology</span>'),
    ('>PD 分离配额已锁定</small>', '>PD split quota reserved</small>'),
    ('>模型与预热</span>', '>Model &amp; Warmup</span>'),
    ('>节点级预热已就绪</small>', '>Node cache pre-warmed</small>'),
    ('>运维视图<', '>Ops View<'),
    ('>调度记录<', '>Allocation Log<'),
    ('>实时可查<', '>Live Trace<'),

    # --- Moha 深潜板块 ---
    ('>Moha · AI 资产仓库</span>', '>Moha · Private AI Asset Vault</span>'),
    ('私有化 AI 资产仓，核心模型与语料可用不可拷',
     'Private AI Asset Vault — Air-Gapped Sync &amp; Encrypted Model Delivery'),
    ('支持内网离线环境下开源模型镜像同步、国密与 KMS 模型加密解锁运行，统一管理模型、数据集、镜像与魔空间版本溯源。',
     'Synchronize open-source models into air-gapped networks, protect proprietary weights via KMS-backed encrypted execution, and govern full-lifecycle revisions across models, datasets, OCI images, and Spaces.'),
    ('>4 条记录<', '>4 Records<'),
    ('>生产环境<', '>Production<'),
    ('>资产审计轨迹</span>', '>Asset Audit Trail</span>'),
    ('aria-label="资产审计轨迹"', 'aria-label="Asset Audit Trail"'),
    ('model-llama-3.1 上传', 'model-llama-3.1 push'),
    ('>已上传<', '>Ingested<'),
    ('数据加密完成', 'At-rest encryption sealed'),
    ('>已加密<', '>Encrypted<'),
    ('跨租户授权复核', 'Cross-tenant access review'),
    ('>已授权</i>', '>Authorized</i>'),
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
    ('完整且可导出', 'Complete &amp; exportable'),
    ('>记录完整性<', '>Audit Integrity<'),
    ('上下文、策略与结果已关联', 'Context, policy, and outcome linked'),
    ('无需重放任务，即可回看任意一次访问。',
     'Inspect any historical access or pull without replaying the workload.'),

    # --- AIRouter 深潜板块 ---
    ('AIRouter · AI聚合网关', 'AIRouter · AI Gateway'),
    ('一行地址接入内外网大模型，稳路由、控配额',
     'One Endpoint Across Internal &amp; Cloud LLMs — Resilient, Governed, Observable'),
    ('AIRouter 是晓石 Rune AI 的企业级 AI聚合网关：业务零改代码接入集群自建推理与公有云大模型，支持多渠道健康探测与故障自动切流、部门周期 Token 套餐配额、敏感词安全护栏，并实时监控首字延迟（TTFT）与 Agent 工具调用（Tool Call）趋势。',
     'AIRouter is the enterprise AI aggregation gateway of Rune AI: connect applications with zero code changes via OpenAI/Claude protocols, enforce automatic channel failover, departmental token quota plans, and sensitive-word guardrails, while tracking TTFT P95 latency and Agent Tool Call (TCM) analytics in real time.'),
    ('aria-label="AIRouter 接入示例"', 'aria-label="AIRouter API Examples"'),
    ('>对话</button>', '>Chat</button>'),
    ('>向量</button>', '>Embeddings</button>'),
    ('>重排</button>', '>Rerank</button>'),
    ('>多模态</button>', '>Multimodal</button>'),

    # --- BOSS 深潜板块 ---
    ('BOSS · 智算运营平台', 'BOSS · Operations &amp; Billing'),
    ('从多租户配额到算力与 Token 结算，一套后台闭环',
     'From Multi-Tenant Quotas to Compute &amp; Token Settlement in One Console'),
    ('面向智算中心运营方与大型政企 IT，支持机构专属 OEM 品牌交付；打通租户开户授权、异构资源池配额审批，以及 GPU/NPU 容器卡时、高速存储与大模型网关 Token 的统一商品 SKU 定价、价格规则时间轴与多租户计量出账，彻底告别月底手工拼表核销。',
     'Built for AI compute center operators and enterprise IT with full OEM branding: unify tenant onboarding, heterogeneous pool quota approvals, and SKU catalog pricing timelines across GPU/NPU card-hours, high-speed storage, and gateway tokens—eliminating manual month-end spreadsheet reconciliation.'),
    ('aria-label="BOSS 运营能力"', 'aria-label="BOSS Commercial Operations"'),
    ('>智算中心商业运营三步闭环<', '>Three-Step Commercial Operations Loop<'),
    ('>OEM 门户与租户开户<', '>OEM Portal &amp; Tenant Onboarding<'),
    ('支持自定义机构品牌与多身份源登录，一键开通多级企业空间与角色权限。',
     'Deliver under your institutional brand with multi-IdP SSO, multi-tenant workspaces, and granular RBAC.'),
    ('>异构配额与容量治理<', '>Heterogeneous Quota Governance<'),
    ('按租户与资源池下发整卡或切分配额，超额自动拦截并实时监控集群水位。',
     'Allocate whole-card or vGPU/vNPU quotas per tenant and pool with automatic overrun interception and watermark alerts.'),
    ('>算力与 Token 统一结算<', '>Unified Compute &amp; Token Billing<'),
    ('统一管理 GPU/NPU 实例、存储与网关 Token 计量项及 SKU 定价，自动汇总结算账单。',
     'Manage GPU/NPU instance, storage, and gateway token meters with versioned SKU pricing timelines and exportable statements.'),
    ('>运营与结算视图（示意）<', '>Operations &amp; Billing Overview (Sample)<'),
    ('多集群异构算力 · 算力 + Token 同源计量', 'Multi-Cluster Heterogeneous Pool · Unified Compute + Token Metering'),
    ('<b>在管租户</b><span>36</span><i>+4 本季度</i>', '<b>Active Tenants</b><span>36</span><i>+4 this quarter</i>'),
    ('<b>算力分配率</b><span>78%</span><i>400 卡异构池</i>', '<b>Pool Allocated</b><span>78%</span><i>400-card pool</i>'),
    ('<b>网关吞吐</b><span>15.5B</span><i>30 天 Token 计量</i>', '<b>Token Volume</b><span>15.5B</span><i>30-day metered</i>'),
    ('<b>结算对账</b><span>同源</span><i>卡时 + Token 统一出账</i>', '<b>Settlement</b><span>Unified</span><i>Card-hrs + Tokens</i>'),
    ('<span>租户</span><span>资源池</span><span>算力 + Token 用量</span><span>结算状态</span>',
     '<span>Tenant</span><span>Pool</span><span>Compute + Token Usage</span><span>Billing Status</span>'),
    (' 卡时 + ', ' card-hrs + '),
    ('>已结算<', '>Settled<'),
    ('>计量中<', '>Metering<'),
    ('>配额预警<', '>Quota Alert<'),
    ('近 8 期算力卡时与 Token 综合负载', '8-Period Compute Card-Hours &amp; Token Load'),
    ('健康度 &gt; 97%', 'Health &gt; 97%'),
    ('支持按服务边界维护 SKU 目录与价格时间轴', 'Service-scoped SKU catalogs &amp; pricing timelines'),
    ('✓ 月度账单与明细可导出', '✓ Exportable monthly statements'),

    # --- 定价区 ---
    ('灵活商用授权_', 'Commercial Licensing_'),
    ('按算力规模订阅，零 Token 流水抽成。', 'Subscribe by Compute Scale — Zero Token Revenue Share.'),
    ('支持单底座起步、按需增配功能模块；平台按纳管加速卡或节点规模周期订阅，客户自有算力与 Token 运营收益 100% 归属运营方。',
     'Start with the core control plane and add modules as you grow. Subscriptions scale predictably by managed accelerator cards or nodes—100% of your compute leasing and token operating revenue stays yours.'),
    ('>查看完整报价 ', '>Request Custom Quote '),
    ('算力底座 · 训推编排', 'Compute Base · Training &amp; Serving'),
    ('含异构 GPU/国产 NPU 池化、整卡与虚拟化切分、分布式微调、PD 分离高并发推理及节点数据预热。',
     'Includes heterogeneous GPU/NPU pooling, whole-card &amp; vGPU slicing, distributed fine-tuning, PD-disaggregated serving, and node data warmup.'),
    ('私有资产 · 加密托管', 'Private Vault · Encrypted Assets'),
    ('含模型、数据集、镜像与魔空间版本库，支持离线开源同步、国密/KMS 模型加密运行与拉取审计。',
     'Includes versioned repositories for models, datasets, images, and Spaces with air-gapped mirror sync, KMS model encryption, and pull lineage.'),
    ('企业网关 · Token 路由', 'AI Gateway · Token Operations'),
    ('含 OpenAI/Claude 统一入口、多渠道故障自动切流、周期套餐配额、敏感词护栏与 Tool Call 调用分析。',
     'Includes OpenAI/Claude ingress, multi-channel failover, periodic quota plans, sensitive-word guardrails, and Tool Call analytics.'),
    ('运营结算 · OEM 交付', 'Operations &amp; Billing · OEM'),
    ('含机构专属 OEM 品牌定制、多租户配额审批、算力 SKU 与网关 Token 统一商品目录定价及计量出账。',
     'Includes institutional OEM white-labeling, multi-tenant quota approvals, unified GPU/NPU &amp; token SKU pricing timelines, and settlement statements.'),
    ('可配套提供内网离线部署、国产算力芯片联调、OEM 专属换标与 7×24 企业级 SLA 维保；模块可随业务规模按周期增配。',
     'Turnkey options available for air-gapped deployment, domestic accelerator tuning, OEM branding, and 24/7 enterprise SLA support.'),
    ('>查看商务条款 ', '>Commercial Terms '),

    # --- 动态导语与文档条 ---
    ('>公司动态</h2>', '>News &amp; Insights</h2>'),
    ('了解我们的最新进展、产品发布和行业洞察。',
     'Explore our latest 400-card cluster deliveries, domestic GPU adaptations, and Platform 2.0 releases.'),
    ('>查看全部动态<', '>View All Updates<'),
    ('>阅读全文<', '>Read full story<'),
    ('正在评估技术架构或离线部署方案？从产品与 API 文档快速了解细节。',
     'Evaluating private deployment architecture or API compatibility? Dive into our technical documentation.'),
    ('>浏览文档<', '>Browse Docs<'),
    ('快速开始、SDK 示例与生产环境落地指南一应俱全。',
     'Architecture guides, OpenAI-compatible gateway specs, and air-gapped installation manuals.'),

    # --- 首页 9 条买方视角 FAQ ---
    ('>常见问题<', '>FAQ<'),
    ('关于平台选型、国产算力兼容、离线安全与商业结算的常见解答。',
     'Practical answers on buyer selection, domestic GPU/NPU compatibility, air-gapped security, and commercial token billing.'),
    ('>查看十条标准产品定义<', '>View 10 Citeable Product Definitions<'),
    ('答案会随产品迭代持续更新。', 'Updated continuously alongside product releases.'),
    ('晓石 Rune AI 智算平台适合哪些企业与机构？',
     'Which organizations is the Rune AI Platform built for?'),
    ('平台面向两类核心买方：一是区域智算中心与算力运营商，提供跨集群异构算力池化、多租户开户配额、Token 商业化运营与统一计量结算；二是政企、金融、制造、交通与科研机构，在内网私有机房一站式落地大模型训推、加密模型托管与企业级 AI 网关。',
     'Rune AI serves two primary buyers: (1) regional AI compute centers and operators monetizing multi-cluster GPU/NPU capacity and commercial LLM token services with unified billing; and (2) government, financial, industrial, logistics, and research organizations deploying private LLMs, encrypted model vaults, and enterprise AI gateways inside on-premises data centers.'),
    ('破晓石科技与公有云或纯调度器方案有何差异？',
     'How does Poxiaoshi Technology differ from public-cloud MaaS or standalone K8s schedulers?'),
    ('破晓石科技基于云原生与自研 KubeGems 开源基因，全栈采用 Golang 自主研发；相比仅负责底层排卡的调度器，晓石 Rune AI 2.0 贯通了“开发者训推门户 + 私有模型资产仓 + 企业 AI 网关 + 多租户算力与 Token 结算”全链路，支持 100% 私有化与离线交付。',
     'Built in Golang on our open-source KubeGems heritage, Rune AI 2.0 goes far beyond low-level GPU scheduling—unifying the developer training/inference workbench, private model/dataset vault, high-availability LLM gateway, and multi-tenant compute + token settlement for 100% on-premises or air-gapped delivery.'),
    ('能否无缝对接现有的云平台与业务代码？',
     'Can we integrate existing clusters and connect business apps without rewriting code?'),
    ('可以。应用侧仅需替换一行 Base URL 即可通过 AIRouter 标准 OpenAI / Claude 协议调用内外网模型；基础设施侧由 XCMP 底座对接现有 Kubernetes、VMware vCenter、OpenStack 与华为云；算法侧原生集成 PyTorch、vLLM、SGLang 及在线 Web IDE。',
     'Yes. Business apps switch a single base URL to call internal or cloud models via OpenAI/Claude protocols on AIRouter; XCMP integrates existing Kubernetes, VMware vCenter, OpenStack, and Huawei Cloud clusters; ML engineers work natively with PyTorch, vLLM, SGLang, and browser Web IDEs.'),
    ('平台已适配哪些国产与国际算力卡？支持哪些推理加速能力？',
     'Which NVIDIA and domestic AI chips are supported, and how is LLM inference accelerated?'),
    ('已规模化适配英伟达全系 GPU 以及华为昇腾 910、海光 DCU、阿里平头哥 PPU、天数智芯等主流国产加速卡；支持异构资源池混插、整卡与 vGPU/vNPU 虚拟化切分、碎片整理调度、昇腾原生 PD 分离分布式推理、批量推理及节点级数据预热。',
     'Verified in production across NVIDIA GPUs as well as Huawei Ascend 910, Hygon DCU, Alibaba Cloud T-Head PPU, and Iluvatar CoreX GPUs—supporting mixed pools, whole-card & vGPU/vNPU slicing, defragmentation policies, native Ascend Prefill/Decode (PD) disaggregated inference, batch inference, and node-level data warmup.'),
    ('支持内网完全断网（离线）部署与专有模型防拷贝吗？',
     'Do you support air-gapped offline installation and proprietary model IP protection?'),
    ('支持全栈离线安装、升级与外部开源模型离线镜像同步。针对高价值行业微调模型，平台内置基于国密算法与 KMS 的加密模型解锁运行机制，模型权重在磁盘保持密文、仅在受控内存解锁推理，确保核心资产可用不可拷、数据不出域。',
     'Yes—full air-gapped installation, offline upgrades, and controlled open-source model mirror sync are supported. High-value fine-tuned models run via KMS-backed encryption where weights stay encrypted on disk and unlock strictly in protected runtime memory, keeping IP usable without leakage.'),
    ('Moha 资产仓库能为团队解决什么日常痛点？',
     'What day-to-day bottlenecks does the Moha Asset Registry eliminate?'),
    ('Moha 将分散在各台服务器硬盘上的百 GB 模型权重、行业语料、容器镜像与在线魔空间收敛为统一版本库，自动校验文件摘要并记录每一次上传、授权审批与训练拉取轨迹，彻底消除多团队重复下载与数据版本混乱。',
     'Moha consolidates hundred-gigabyte model weights, domain datasets, container images, and interactive Spaces scattered across server disks into one versioned hub—recording SHA-256 digests, access approvals, and training pull lineage to eliminate redundant downloads and dataset drift.'),
    ('如何预约实机演示或启动 PoC 测试？',
     'How can we book a live demo or start an on-premises PoC?'),
    ('Rune、Moha、AIRouter 与 BOSS 均已成熟商用，支持从数十卡团队集群平滑扩展至百 P 级多中心集群。点击官网「预约演示」提交算力环境或场景诉求，解决方案架构师将在 1 个工作日内携实机环境与您对接。',
     'All four modules are in commercial production scaling from tens of GPUs to 100+ PFLOPS multi-cluster centers. Click "Book a Demo" to share your accelerator setup or target scenario, and a solution architect will connect within 1 business day with a live environment.'),
    ('智算中心运营方如何用 BOSS 和结算中心算清卡时与 Token 账单？',
     'How do compute center operators meter and bill both GPU card-hours and LLM tokens?'),
    ('2.0 版本提供独立结算中心与 BOSS 运营后台，支持机构专属 OEM 品牌定制；管理员可统一维护 GPU/NPU 容器实例、高速存储与大模型网关 Token 的商品 SKU 目录与价格时间轴，系统按租户自动采集计量并生成明细账单，告别月底手工拼表对账。',
     'Platform 2.0 pairs BOSS with a standalone Billing Center and institutional OEM white-labeling: administrators maintain unified product SKU catalogs and versioned pricing timelines across GPU/NPU instances, high-speed storage, and gateway tokens for automated per-tenant settlement.'),
    ('架构图中的 Rune Harness 智能操作内核是什么定位？',
     'What is the role of the Rune Harness Intelligent Operating Core on the roadmap?'),
    ('Rune Harness 是破晓石科技正在规划的下一代平台级智能运维与协同操控内核，划分为租户与运营两个隔离安全域，统一会话、资源发现、故障诊断与变更审批；各领域业务数据与底层凭据继续由对应子系统独立持有，所有变更操作严格遵循 Plan → Approval → Apply。',
     'Rune Harness is Poxiaoshi Technology\'s planned next-generation intelligent operations and Agent coordination core, divided into isolated Tenant and Operator security domains to unify sessions, diagnostics, and change approvals; domain state and credentials remain owned by their respective subsystems while every mutating action follows Plan → Approval → Apply.'),

    # --- 收尾 CTA 与页脚 ---
    ('>准备构建或运营您的 <strong', '>Ready to Build or Operate Your <strong'),
    ('>私有化 AI 智算平台？</strong>', '>Private AI Compute Platform?</strong>'),
    ('无论是百 P 级智算中心商业运营，还是政企内网私有化落地大模型，解决方案架构师均可携实机环境为您定制演示。',
     'Whether operating a 100-PFLOPS regional AI compute center or deploying foundation models inside an air-gapped enterprise data center, our solution architects will walk you through a live environment.'),
    ('从异构算力池化到大模型训推，从加密资产托管到算力与 Token 统一结算，破晓石科技提供建运一体全栈支撑。',
     'From heterogeneous GPU/NPU pooling and LLM serving to encrypted model vaults and unified compute + token billing—engineered end-to-end by Poxiaoshi Technology.'),
    ('咨询方案与报价 ', 'Request Architecture &amp; Quote '),
    ('查看技术文档 ', 'Read Technical Docs '),
    ('>破晓石科技</span>', '>Poxiaoshi</span>'),
    ('>产品</h3>', '>Products</h3>'),
    ('>文档与资源<', '>Documentation<'),
    ('>解决方案</h3>', '>Solutions</h3>'),
    ('>客户案例<', '>Case Studies<'),
    ('>公司<', '>Company<'),
    ('原生无界 · 破晓时刻。', 'Cloud-Native Without Boundaries · Dawn of Enterprise AI.'),
    ('© 2026 成都破晓石科技有限公司 · 四川省成都市高新区银泰悦坊17号楼9层',
     '© 2026 Chengdu Poxiaoshi Technology Co., Ltd. · 9F, Bldg 17, Yintaicheng Yuefang, Chengdu High-tech Zone, Sichuan, China'),
    ('aria-label="联系我们"', 'aria-label="Contact Us"'),
    ('aria-label="邮箱"', 'aria-label="Email"'),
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

    if '<html lang="zh-CN"' not in doc:
        miss.append('source index.html missing <html lang="zh-CN"')
    doc = doc.replace('<html lang="zh-CN"', '<html lang="en"', 1)
    doc = doc.replace('src="assets/img/logo.svg" alt="破晓石科技 logo"',
                      'src="assets/img/logo-en.svg" alt="Poxiaoshi Technology logo"', 1)
    applied['html lang=en + logo-en.svg'] = 1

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

    doc = replace_anchor_inner(doc, 'IUeOC7hH1y3BdmrFmMXc1z', brand_btn_inner('Book a Demo'), miss)
    doc = replace_anchor_inner(doc, '1n7O8DV3gBwxnd5iL2wTef', brand_btn_inner('Read Docs'), miss)
    doc = replace_anchor_inner(doc, 'pZ011MTZ4ISN6rqe9QHCZt', brand_btn_inner('Book a Demo'), miss)
    applied['brand_action buttons'] = 3

    zh_posts = {p['slug']: p for p in build_blog.load_posts('zh')}
    en_posts = {p['slug']: p for p in build_blog.load_posts('en')}
    blog_card_pairs = [
        (zh_posts['2026-12-18-ascend-400-cards']['title'],
         en_posts['2026-12-18-ascend-400-cards']['title']),
        (zh_posts['2026-12-18-ascend-400-cards']['summary'],
         en_posts['2026-12-18-ascend-400-cards']['summary']),
        ('破晓石与海光完成兼容性认证', en_posts['2024-12-15-hygon']['title']),
        ('破晓石科技完成与海光 CPU 及 DCU 加速卡的兼容性认证，覆盖容器云、多云纳管与 AI 智算平台，支撑全信创生产环境稳定交付。',
         'Poxiaoshi Technology completed joint compatibility certification with Hygon CPUs and DCU accelerators across container cloud, multi-cloud management, and private AI training and inference.'),
        ('破晓石交付马基努油田云项目', en_posts['2025-07-24-majnoon']['title']),
        ('面向中东能源行业交付云原生 SaaS 化服务，通过 XCMP 统一纳管多地域资源，以计量计费支撑跨境业务的精细化运营。',
         'Delivered a cloud-native hybrid PaaS, private oilfield SaaS marketplace, and centralized GPU & API token governance platform for Middle East energy operations.'),
    ]
    for zt, et in blog_card_pairs:
        if zt not in doc:
            miss.append('blog card source text missing: ' + zt[:40])
        doc = doc.replace(zt, et)
    applied['featured blog cards'] = len(blog_card_pairs)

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
    # 页脚 Company 列下的「关于我们」链接在英文中改为 About Us，避免与列头 Company 重复
    doc = re.sub(
        r'(data-page-node-id="WQs06tBb1wDxj7OvovKSYT"><span class="tf-scramble-label">'
        r'<span class="tf-scramble-measure" aria-hidden="true">)Company(</span>'
        r'<span class="tf-scramble-live" aria-hidden="true">)Company(</span>'
        r'<span class="sr-only">)Company(</span></span></a>)',
        r'\1About Us\2About Us\3About Us\4',
        doc, count=1)
    applied['scramble hosts translated'] = scramble_hits[0]

    doc = TRACK_RE.sub(
        lambda m: m.group(0)[:m.group(0).find('>') + 1] + announce.track_html('en') + '</div>',
        doc, count=1)
    applied['english announcement track'] = 1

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

    doc = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % esc(HOME_TITLE), doc, count=1)
    doc = re.sub(r'(<meta name="description" content=")[^"]*(")',
                 lambda m: m.group(1) + esc(HOME_DESC) + m.group(2), doc, count=1)

    for zh_text, en_text in sorted(COPY_PAIRS, key=lambda kv: len(kv[0]), reverse=True):
        if zh_text in doc:
            doc = doc.replace(zh_text, en_text)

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
        image_alt='Poxiaoshi Technology — Rune AI Platform',
        extra_jsonld=(seo.faq_page(faq_pairs, en_url),) if faq_pairs else (),
        out_rel=OUT_REL,
        lang='en',
    )
    doc, sn = seo.SEO_BLOCK_RE.subn(lambda _m: seo_html, doc, count=1)
    if sn != 1:
        miss.append('SEO block replace count %d, want 1' % sn)
    applied['en seo block + FAQPage'] = 1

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

    stripped = seo.SEO_BLOCK_RE.sub('', doc)
    stripped = re.sub(r'<a\b[^>]*\bdata-lang-switch="zh-CN"[^>]*>.*?</a>', '', stripped)
    cjk_left = _CJK.findall(stripped)
    if cjk_left:
        miss.append('untranslated Chinese survived in en/index.html (%d hits): %s'
                    % (len(cjk_left), cjk_left[:12]))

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
