#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成中英文各 4 个产品子页（共 8 页）+ SoftwareApplication 结构化数据。

站在真实买方与使用者视角呈现智算平台 2.0 已商用的核心收益与生产规格。
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seo  # noqa: E402
from portal_page import (Ctx, PRODUCT_NAV_GROUP, brand_action, code_divider,  # noqa: E402
                         derive, esc, finish_many, overline, upstream_brand)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

PRODUCTS_CSS = 'products.css'
DOCS_URL = 'https://docs.poxiaoshi.cn'
_CJK = re.compile(r'[\u4e00-\u9fff]')

CONTACT_ZH = '/contact'
CONTACT_EN = '/en/contact/'
ACTION_HREFS_ZH = (CONTACT_ZH, DOCS_URL)
ACTION_HREFS_EN = (CONTACT_EN, DOCS_URL)

SCENE_ZH = {
    'rune': ('/solutions/gov-ai-training-inference/', '对应场景：政企私有机房训推落地 →'),
    'moha': ('/faq/#faq-moha', '查看定义：内网离线同步与模型加密 →'),
    'ai-router': ('/solutions/enterprise-ai-gateway/', '对应场景：企业大模型与 Agent 网关 →'),
    'boss': ('/solutions/compute-center-ops/', '对应场景：智算中心算力与 Token 运营 →'),
}
SCENE_EXPECT_ZH = {
    'rune': '/solutions/gov-ai-training-inference/',
    'moha': '/faq/#faq-moha',
    'ai-router': '/solutions/enterprise-ai-gateway/',
    'boss': '/solutions/compute-center-ops/',
}

SCENE_EN = {
    'rune': ('/en/solutions/gov-ai-training-inference/', 'Scenario: On-Premises Enterprise AI →'),
    'moha': ('/en/faq/#faq-moha', 'Definition: Offline Sync & KMS Encryption →'),
    'ai-router': ('/en/solutions/enterprise-ai-gateway/', 'Scenario: Enterprise LLM & Agent Gateway →'),
    'boss': ('/en/solutions/compute-center-ops/', 'Scenario: Compute Center & Token Billing →'),
}
SCENE_EXPECT_EN = {
    'rune': '/en/solutions/gov-ai-training-inference/',
    'moha': '/en/faq/#faq-moha',
    'ai-router': '/en/solutions/enterprise-ai-gateway/',
    'boss': '/en/solutions/compute-center-ops/',
}

APP_CATEGORY = {
    'rune': 'DeveloperApplication',
    'moha': 'DeveloperApplication',
    'ai-router': 'DeveloperApplication',
    'boss': 'BusinessApplication',
}

# ============================================================ 中文买方价值内容
PRODUCTS = [
    {
        'slug': 'rune',
        'name': 'Rune',
        'sub': '智算',
        'accent': 'var(--tf-rune)',
        'card': '异构 GPU/国产 NPU 算力池化与大模型训推平台：支持整卡/虚拟化切分、PD 分离高并发推理与节点数据预热。',
        'overline': 'Rune · AI 训推平台_',
        'title': '异构算力即插即用，大模型训推开箱上线。',
        'lede': '面向多团队共享的私有智算集群：统一池化英伟达与华为昇腾、海光、天数、平头哥等加速卡，'
                '提供整卡独占与虚拟化切分规格；研发在浏览器内一站式完成微调评测、昇腾原生 PD 分离高并发推理、'
                '批量推理与节点级数据预热，一键将在线模型注册至企业网关。',
        'meta': ['英伟达 + 国产异构池化', 'PD 分离推理 & 数据预热', '100% 私有化离线交付'],
        'actions': [('预约实机演示', CONTACT_ZH, 'primary'),
                    ('咨询架构方案', CONTACT_ZH, 'secondary')],
        'preview': {
            'label': 'rune · pd-inference-serving',
            'status': '健康运行',
            'rows_title': '生产推理实例上下文',
            'rows': [('模型服务', 'deepseek-v4.1-flash'),
                     ('算力拓扑', '32 × Ascend 910 (Prefill 16 + Decode 16)'),
                     ('节点预热', '14 / 14 节点缓存就绪')],
            'line': '$ rune deploy inference deepseek-pd.yaml --warmup',
            'steps': [('0 1', '节点权重预热'), ('0 2', '拉起 PD 分离实例'), ('0 3', '一键注册网关')],
            'footer': [('切分模式', '整卡 / vGPU / vNPU'), ('碎片整理', '已启用'),
                       ('网关状态', '已注册公开')],
            'note': '界面示意：拓扑与流程对应晓石 Rune AI 2.0 真实生产能力，数值为示意规格。',
        },
    },
    {
        'slug': 'moha',
        'name': 'Moha',
        'sub': '资产',
        'accent': 'var(--tf-moha)',
        'card': '私有化 AI 模型与语料资产仓：支持内网离线开源镜像同步、国密/KMS 模型加密运行与全链路版本溯源。',
        'overline': 'Moha · AI 资产仓库_',
        'title': '内网断网也能同步开源模型，核心资产可用不可拷。',
        'lede': '解决政企内网“外部开源模型进不来、自研行业模型怕拷走、多团队硬盘重复存百 GB 权重”三大痛点：'
                '统一托管模型、行业数据集、容器镜像与在线魔空间，支持离线镜像站同步、数据集归档恢复，'
                '并内置国密算法与 KMS 模型内存解锁机制，保障核心知识产权不出域。',
        'meta': ['离线开源镜像同步', '国密 / KMS 模型加密运行', '模型与语料全链路溯源'],
        'actions': [('预约实机演示', CONTACT_ZH, 'primary'),
                    ('查看开发者文档', DOCS_URL, 'secondary')],
        'preview': {
            'label': 'moha · encrypted-vault',
            'status': '加密保护中',
            'rows_title': '私有资产版本档案',
            'rows': [('模型仓库', 'industry/logistics-llm-35b-w4a8'),
                     ('安全策略', '国密 SM4 + KMS 受控内存解锁'),
                     ('数据体量', '68.4 GB · 校验通过')],
            'line': '$ moha push model industry/logistics-llm --kms-encrypt',
            'steps': [('0 1', '离线同步或分片上传'), ('0 2', 'KMS 密钥信封加密'), ('0 3', '授权工作区挂载推理')],
            'footer': [('资产类型', '模型 / 语料 / 镜像 / 空间'), ('可见范围', '租户私有'),
                       ('审计轨迹', '拉取全程留痕')],
            'note': '界面示意：字段对应 Moha 2.0 加密模型与离线同步真实链路，数值为示意规格。',
        },
    },
    {
        'slug': 'ai-router',
        'name': 'AIRouter',
        'sub': 'AI聚合网关',
        'accent': 'var(--tf-airouter)',
        'card': '企业级 AI 聚合网关：业务零改代码兼容 OpenAI/Claude，支持多渠道故障自动切流、部门套餐配额与 Tool Call 监控。',
        'overline': 'AIRouter · AI聚合网关_',
        'title': '零改代码接入内外网大模型，稳路由、控配额、防风险。',
        'lede': '把机房内自建推理集群与外部公有云大模型收敛为同一个 OpenAI / Claude 标准接口：'
                '业务代码仅需替换一行地址，即可获得多渠道连通探测与故障自动切流（Failover）、'
                '按部门与项目下发周期 Token 套餐配额、敏感词安全护栏，以及首字延迟（TTFT P95）与 Agent 工具调用（Tool Call）全维可观测。',
        'meta': ['OpenAI / Claude 零改代码', '多渠道故障自动切流', 'Tool Call & TTFT 实时观测'],
        'actions': [('预约实机演示', CONTACT_ZH, 'primary'),
                    ('咨询网关方案', CONTACT_ZH, 'secondary')],
        'preview': {
            'label': 'airouter · gateway-2.0',
            'status': '健康度 99.4%',
            'rows_title': '实时网关治理快照',
            'rows': [('路由策略', '昇腾内网主渠道 → 云端备用自动容灾'),
                     ('性能与 Agent', 'TTFT P95 975ms · TCM 工具调用统计'),
                     ('配额与合规', '周期套餐配额生效 · 敏感词实时拦截')],
            'line': '$ curl -X POST https://gateway.internal/v1/chat/completions',
            'steps': [('0 1', '密钥鉴权与敏感词护栏'), ('0 2', '健康探测与自动容灾选路'), ('0 3', 'Token 与工具调用计量')],
            'footer': [('限流维度', 'RPM · TPM · 并发'), ('对账下钻', '租户 / 用户 / 模型 / Key'),
                       ('重置机制', '支持周期重置与重置券')],
            'note': '界面示意：指标对应 AIRouter 2.0 性能与运营看板真实字段，延迟为示意值。',
        },
    },
    {
        'slug': 'boss',
        'name': 'BOSS',
        'sub': '运营',
        'accent': 'var(--tf-boss)',
        'card': '智算中心建运一体与商业结算后台：支持专属 OEM 品牌、多租户异构配额审批及算力 SKU 与网关 Token 统一计量出账。',
        'overline': 'BOSS · 智算运营与结算_',
        'title': '从多租户配额到算力与 Token 结算，一套后台算清账。',
        'lede': '专为区域智算中心运营商与大型集团 IT 打造：支持机构专属 OEM 品牌与自定义门户交付，'
                '一屏统揽跨机房集群算力水位、大模型网关百亿级 Token 吞吐与全局告警；'
                '深度协同 2.0 独立结算中心，按统一商品目录管理 GPU/NPU 卡时、高速存储与网关 Token 的 SKU 价格时间轴及多租户账单出账。',
        'meta': ['机构专属 OEM 品牌定制', '算力 SKU + Token 统一结算', '多集群容量与告警治理'],
        'actions': [('预约实机演示', CONTACT_ZH, 'primary'),
                    ('咨询运营方案', CONTACT_ZH, 'secondary')],
        'preview': {
            'label': 'boss · operations & billing',
            'status': '零实时告警',
            'rows_title': '智算中心全局运营摘要',
            'rows': [('纳管底座', '双集群 400 卡异构池 · 多租户隔离'),
                     ('Token 运营', '30 天 15.5B Token · 多渠道在线'),
                     ('商业结算', '智算容器 + 模型网关 + 预热存储统一目录')],
            'line': '$ boss billing export --period 2026-12 --format statement',
            'steps': [('0 1', 'OEM 门户与租户开户'), ('0 2', '异构资源池配额审批'), ('0 3', '算力与 Token 同源出账')],
            'footer': [('定价追溯', 'SKU 价格规则时间轴'), ('账户治理', '开户 / 预警 / Webhook'),
                       ('审计合规', '全链路操作审计')],
            'note': '界面示意：字段对应 BOSS 与 2.0 独立结算中心真实管理对象，数值为示意规模。',
        },
    },
]

# ============================================================ 英文买方价值内容
PRODUCTS_EN = [
    {
        'slug': 'rune',
        'name': 'Rune',
        'sub': 'AI Compute',
        'accent': 'var(--tf-rune)',
        'card': 'Heterogeneous GPU/NPU pooling and LLM training & inference platform supporting vGPU slicing, PD-disaggregated serving, and node data warmup.',
        'overline': 'Rune · AI Compute Platform_',
        'title': 'Heterogeneous GPUs/NPUs plug-and-play, turnkey LLM training & serving.',
        'lede': 'Built for multi-team private AI clusters: pool NVIDIA GPUs alongside Huawei Ascend, Hygon, Iluvatar, and T-Head accelerators with whole-card and virtualized vGPU/vNPU quotas. '
                'Run fine-tuning, native Ascend Prefill/Decode (PD) disaggregated high-concurrency inference, batch jobs, and node-level data warmup from the browser—and publish endpoints to AIRouter in one click.',
        'meta': ['NVIDIA + Domestic NPU Pooling', 'PD Disaggregated Serving & Warmup', '100% On-Prem & Air-Gapped'],
        'actions': [('Book a Live Demo', CONTACT_EN, 'primary'),
                    ('Talk to Architects', CONTACT_EN, 'secondary')],
        'preview': {
            'label': 'rune · pd-inference-serving',
            'status': 'Healthy',
            'rows_title': 'Production Inference Context',
            'rows': [('Service', 'deepseek-v4.1-flash'),
                     ('Topology', '32 × Ascend 910 (Prefill 16 + Decode 16)'),
                     ('Data Warmup', '14 / 14 nodes pre-cached')],
            'line': '$ rune deploy inference deepseek-pd.yaml --warmup',
            'steps': [('0 1', 'Pre-Warm Weights'), ('0 2', 'Launch PD Replicas'), ('0 3', 'Register to Gateway')],
            'footer': [('Allocation', 'Whole-Card / vGPU / vNPU'), ('Defrag', 'Enabled'),
                       ('Gateway', 'Registered')],
            'note': 'Illustrative UI: topology and workflow mirror Rune AI 2.0 production capabilities.',
        },
    },
    {
        'slug': 'moha',
        'name': 'Moha',
        'sub': 'Asset Registry',
        'accent': 'var(--tf-moha)',
        'card': 'Private AI model and dataset vault with air-gapped open-source mirror sync, KMS-backed encrypted model execution, and full version lineage.',
        'overline': 'Moha · Private AI Asset Vault_',
        'title': 'Sync open-source models offline; keep proprietary weights usable without leakage.',
        'lede': 'Solve the three biggest data-center asset headaches—bringing external open-source models into air-gapped networks, preventing proprietary fine-tuned weights from being copied off disk, '
                'and eliminating duplicate hundred-gigabyte downloads across teams. Moha unifies models, datasets, OCI images, and Spaces with KMS-backed in-memory decryption.',
        'meta': ['Air-Gapped Mirror Sync', 'KMS Encrypted Model Execution', 'Full-Lifecycle Version Lineage'],
        'actions': [('Book a Live Demo', CONTACT_EN, 'primary'),
                    ('Developer Docs', DOCS_URL, 'secondary')],
        'preview': {
            'label': 'moha · encrypted-vault',
            'status': 'Protected',
            'rows_title': 'Private Artifact Record',
            'rows': [('Repository', 'industry/logistics-llm-35b-w4a8'),
                     ('Protection', 'KMS Envelope Encryption (In-Memory Unlock)'),
                     ('Payload', '68.4 GB · SHA-256 Verified')],
            'line': '$ moha push model industry/logistics-llm --kms-encrypt',
            'steps': [('0 1', 'Offline Sync or Multipart Push'), ('0 2', 'KMS Envelope Seal'), ('0 3', 'Scoped Workspace Mount')],
            'footer': [('Artifacts', 'Models / Datasets / Images / Spaces'), ('Visibility', 'Tenant-Private'),
                       ('Audit', 'Every Pull Logged')],
            'note': 'Illustrative UI: fields mirror Moha 2.0 encrypted delivery and offline mirror workflows.',
        },
    },
    {
        'slug': 'ai-router',
        'name': 'AIRouter',
        'sub': 'AI Gateway',
        'accent': 'var(--tf-airouter)',
        'card': 'Enterprise OpenAI/Claude-compatible LLM gateway with automatic channel failover, departmental token quota plans, guardrails, and Tool Call telemetry.',
        'overline': 'AIRouter · Enterprise AI Gateway_',
        'title': 'Zero-code access across internal & cloud LLMs—resilient, governed, observable.',
        'lede': 'Consolidate self-hosted cluster inference and external cloud LLMs behind one OpenAI- and Claude-compatible endpoint. '
                'Switch a single base URL to gain live channel probing with automatic failover, departmental periodic token quota plans, '
                'sensitive-word guardrails, and real-time TTFT P95 latency plus Agent Tool Call (TCM) drill-down analytics.',
        'meta': ['OpenAI / Claude Zero-Code Switch', 'Automatic Channel Failover', 'Tool Call & TTFT P95 Telemetry'],
        'actions': [('Book a Live Demo', CONTACT_EN, 'primary'),
                    ('Discuss Gateway Setup', CONTACT_EN, 'secondary')],
        'preview': {
            'label': 'airouter · gateway-2.0',
            'status': '99.4% Healthy',
            'rows_title': 'Live Gateway Governance',
            'rows': [('Routing', 'On-Prem Ascend Primary → Cloud Auto-Failover'),
                     ('Agent Telemetry', 'TTFT P95 975ms · TCM Tool-Call Analytics'),
                     ('Quotas & Safety', 'Dept Quota Plan Active · Content Guardrails')],
            'line': '$ curl -X POST https://gateway.internal/v1/chat/completions',
            'steps': [('0 1', 'Auth & Content Guardrails'), ('0 2', 'Health Probe & Auto-Failover'), ('0 3', 'Token & Tool-Call Metering')],
            'footer': [('Rate Limits', 'RPM · TPM · Concurrency'), ('Drill-Down', 'Tenant / User / Model / Key'),
                       ('Quotas', 'Periodic Reset & Vouchers')],
            'note': 'Illustrative UI: metrics correspond to AIRouter 2.0 performance and operations dashboards.',
        },
    },
    {
        'slug': 'boss',
        'name': 'BOSS',
        'sub': 'Operations',
        'accent': 'var(--tf-boss)',
        'card': 'Turnkey AI compute center operations and billing console: OEM white-labeling, multi-tenant quota approvals, and unified GPU/NPU + token SKU billing.',
        'overline': 'BOSS · Operations & Billing_',
        'title': 'From multi-tenant quotas to GPU/NPU and token billing, reconciled in one console.',
        'lede': 'Purpose-built for regional AI compute center operators and enterprise IT: ship under your own institutional OEM brand, '
                'oversee multi-cluster accelerator watermarks and tens-of-billions-scale token throughput on one screen, and pair seamlessly '
                'with the Platform 2.0 standalone Billing Center for unified SKU catalogs, versioned pricing timelines, and automated tenant statements.',
        'meta': ['Institutional OEM White-Labeling', 'Unified Compute + Token Billing', 'Multi-Cluster Capacity & Alerts'],
        'actions': [('Book a Live Demo', CONTACT_EN, 'primary'),
                    ('Consult Operations Team', CONTACT_EN, 'secondary')],
        'preview': {
            'label': 'boss · operations & billing',
            'status': '0 Active Alerts',
            'rows_title': 'Compute Center Executive Summary',
            'rows': [('Managed Base', 'Dual-Cluster 400 Cards · Multi-Tenant Isolation'),
                     ('Token Ops', '15.5B Tokens / 30d · Multi-Channel Active'),
                     ('Billing Catalog', 'Compute Instances + LLM Gateway + Storage SKUs')],
            'line': '$ boss billing export --period 2026-12 --format statement',
            'steps': [('0 1', 'OEM Portal & Tenant Onboarding'), ('0 2', 'Pool Quota Approval'), ('0 3', 'Unified Compute & Token Settlement')],
            'footer': [('Pricing', 'Versioned SKU Price Timelines'), ('Accounts', 'Credit / Alerts / Webhooks'),
                       ('Compliance', 'Full Audit Trail')],
            'note': 'Illustrative UI: fields mirror BOSS and the 2.0 standalone Billing Center.',
        },
    },
]

RETIRED_IDS = ('flow', 'capabilities', 'detail', 'boundary', 'siblings')
RETIRED_CLASSES = ('tf-capability-card', 'tf-products-boundary', 'tf-products-sibling',
                   'tf-runtime-showcase', 'tf-products-note',
                   'tf-contact-cta-', 'tf-products-cta-links',
                   'tf-product-hero-badge')
RETIRED_TITLES = ('一次部署的全过程', '一次上传与分发', '一次请求的选路', '一次交班巡检',
                  '想在您的环境里跑', '核心产品 · ')


def product_href(slug, lang='zh'):
    return ('/en/products/%s/' if lang == 'en' else '/products/%s/') % slug


def divider_for(slug):
    return code_divider('https://api.poxiaoshi.cn/products/' + slug, 1)


def hero(p, scene_map):
    v = p['preview']
    actions = ''.join(brand_action(label, href, kind) for label, href, kind in p['actions'])
    scene_href, scene_label = scene_map[p['slug']]
    scene = ('<p class="tf-product-hero-scene"><a href="%s">%s</a></p>'
             % (scene_href, esc(scene_label)))
    meta = ''.join('<span>%s</span>%s' % (esc(x), '<i></i>' if i < len(p['meta']) - 1 else '')
                   for i, x in enumerate(p['meta']))
    rows = ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(k), esc(val))
                   for k, val in v['rows'])
    steps = ''.join('<li><b>%s</b>%s</li>' % (esc(idx), esc(label)) for idx, label in v['steps'])
    footer = ''.join('<span><b>%s</b>%s</span>' % (esc(k), esc(val)) for k, val in v['footer'])
    preview = (
        '<div class="tf-runtime-console tf-product-preview">'
        '<div class="tf-runtime-console-bar">'
        '<div class="tf-runtime-console-dots"><span></span><span></span><span></span></div>'
        '<span>%s</span>'
        '<span class="tf-runtime-console-status">%s</span></div>'
        '<div class="tf-product-preview-body">'
        '<p class="tf-runtime-label">%s</p>'
        '<dl class="tf-product-preview-rows">%s</dl>'
        '<p class="tf-product-preview-line"><i>$</i>%s</p>'
        '<ol class="tf-product-preview-steps">%s</ol>'
        '<p class="tf-product-preview-note">%s</p>'
        '</div>'
        '<div class="tf-runtime-console-footer">%s</div>'
        '</div>'
        % (esc(v['label']), esc(v['status']), esc(v['rows_title']), rows,
           esc(v['line'].lstrip('$ ')), steps, esc(v['note']), footer))
    return (
        '<section class="tf-product-hero tf-motion-section is-motion-visible px-6 md:px-8 lg:px-20" '
        'style="--tf-motion-order: 0;">'
        '<div class="tf-product-hero-shell mx-auto max-w-[1180px]">'
        '<div class="tf-product-hero-copy">%s'
        '<h1 class="tf-product-hero-title">%s</h1>'
        '<p class="tf-product-hero-lede">%s</p>'
        '%s'
        '<div class="tf-product-hero-actions">%s</div>'
        '<p class="tf-product-hero-meta">%s</p>'
        '</div>%s</div></section>'
        % (overline(p['overline']), esc(p['title']),
           esc(p['lede']), scene, actions, meta, preview))


def main_markup(p, scene_map):
    divider = divider_for(p['slug'])
    return ('<div class="tf-products-page" style="--tf-product-accent: %s;">' % p['accent']
            + hero(p, scene_map)
            + divider
            + '</div>')


def guards(ctx, p, doc, main_html, lang):
    slug = p['slug']
    raw_main = main_html
    main_html = main_html.replace(divider_for(slug), '')
    action_hrefs = ACTION_HREFS_EN if lang == 'en' else ACTION_HREFS_ZH
    contact_page = CONTACT_EN if lang == 'en' else CONTACT_ZH
    scene_map = SCENE_EN if lang == 'en' else SCENE_ZH
    scene_expect_map = SCENE_EXPECT_EN if lang == 'en' else SCENE_EXPECT_ZH
    sname = seo.site_name(lang)
    depth = 3 if lang == 'en' else 2
    asset_up = '../' * depth

    def miss(msg):
        ctx.miss.append('%s (%s): %s' % (slug, lang, msg))

    for label, needle in (('title', p['title']), ('lede', p['lede']),
                          ('overline', p['overline'])):
        if esc(needle) not in doc:
            miss('hero field lost: %s' % label)
    for needle, want, label in (
            ('tf-product-preview-steps"', 1, 'hero preview step list'),
            ('class="tf-product-hero ', 1, 'hero')):
        got = doc.count(needle)
        if got != want:
            miss('%s: got %d, want %d' % (label, got, want))
    m = re.search(r'<ol class="tf-product-preview-steps">(.*?)</ol>', doc, re.S)
    if not m or m.group(1).count('<li>') != 3:
        miss('hero preview should carry exactly 3 numbered steps')
    order = ['tf-product-hero', 'tf-faq-code-divider', 'tf-reference-footer']
    pos = [doc.find(x) for x in order]
    if -1 in pos or pos != sorted(pos):
        miss('sections are out of order')
    if raw_main.count('<section') != 2:
        miss('正文应有 2 块（页首 + 分隔线）')
    for sid in RETIRED_IDS:
        if 'id="%s"' % sid in doc:
            miss('已删段落回来了: id="%s"' % sid)
    for cls in RETIRED_CLASSES:
        if cls in doc:
            miss('已删板块的类回来了: ' + cls)
    for title in RETIRED_TITLES:
        if title in doc:
            miss('已删段落的标题还在页面上: ' + title)
    catalog = PRODUCTS_EN if lang == 'en' else PRODUCTS
    for q in catalog:
        if 'href="%s"' % product_href(q['slug'], lang=lang) in main_html:
            miss('main 里不该再有产品页互链: ' + q['slug'])
    btns = re.findall(r'<a href="([^"]*)"[^>]*class="tf-brand-action[^"]*">', main_html)
    if len(btns) != len(p['actions']):
        miss('页首按钮数 %d，actions 声明 %d' % (len(btns), len(p['actions'])))
    for href in btns:
        if href not in action_hrefs:
            miss('页首按钮落在允许的落点之外: %s' % href)
    if contact_page not in btns:
        miss('页首按钮组里没有一条指向 %s' % contact_page)
    scene_expect = scene_expect_map[slug]
    if 'href="%s"' % scene_expect not in main_html:
        miss('页首缺少场景入口 %s' % scene_expect)
    if scene_map[slug][0] != scene_expect:
        miss('SCENE 与 SCENE_EXPECT 不一致: %s' % slug)
    if 'mailto:' in main_html:
        miss('产品页正文不该有 mailto')
    if 'console.poxiaoshi.cn' in main_html:
        miss('产品页正文不该再有控制台直达')
    if '晓石云' in main_html:
        miss('主体品牌已统一为破晓石科技 / 晓石 Rune AI，不应出现晓石云')
    if lang == 'en' and _CJK.search(raw_main):
        miss('English product page <main> contains Chinese characters')
    if re.search(r'(?:src|href)="(?<!%s)assets/' % re.escape(asset_up), doc):
        miss('bare assets/ path survived')
    if '<div class="tf-products-page"' not in doc:
        miss('page container lost')
    if doc.count('--tf-product-accent: var(--tf-') != 1:
        miss('--tf-product-accent 应只有 1 处')
    if '<title>%s</title>' % esc('%s %s | %s' % (p['name'], p['sub'], sname)) not in doc:
        miss('<title> not rewritten')
    if '"@type":"SoftwareApplication"' not in doc:
        miss('missing SoftwareApplication JSON-LD')
    if upstream_brand(doc):
        miss('upstream leftovers')


def main():
    ctx = Ctx()
    pages = []
    home_len = home_md5 = 0

    for lang, catalog, scene_map, prefix_dir, depth in (
        ('zh', PRODUCTS, SCENE_ZH, 'products', 2),
        ('en', PRODUCTS_EN, SCENE_EN, 'en/products', 3),
    ):
        sname = seo.site_name(lang)
        for p in catalog:
            markup = main_markup(p, scene_map)
            out_rel = '%s/%s/index.html' % (prefix_dir, p['slug'])
            url = seo.page_url(out_rel)
            sw_entity = seo.software_application(
                url=url,
                name='%s %s' % (p['name'], p['sub']),
                description=p['lede'],
                category=APP_CATEGORY[p['slug']],
                features=p['meta'],
                lang=lang,
            )
            doc, home, md5 = derive(
                ctx,
                out_rel=out_rel,
                title='%s %s | %s' % (p['name'], p['sub'], sname),
                description=p['card'],
                extra_css=PRODUCTS_CSS,
                main_markup=markup,
                active_group=PRODUCT_NAV_GROUP,
                main_label='main body -> %s (%s)' % (p['name'], lang),
                nav_label='nav active state -> products (%s)' % lang,
                depth=depth,
                lang=lang,
                seo_extra=dict(
                    image=seo.og_image('product', p['slug'], lang=lang),
                    extra_jsonld=(sw_entity,),
                ),
            )
            if not home_len:
                home_len, home_md5 = len(home), md5
            guards(ctx, p, doc, markup, lang)
            pages.append((os.path.join(ROOT, out_rel), out_rel, doc))

    finish_many(ctx, pages, home_len, home_md5,
                extra_lines=['products: 4 zh + 4 en'])


if __name__ == '__main__':
    main()
