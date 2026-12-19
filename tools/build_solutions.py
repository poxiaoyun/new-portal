#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成中英文三大核心买方落地场景页 + 索引（共 8 页）。

直接面向买方痛点、落地架构与业务价值对话，无任何内部说明备注。
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seo  # noqa: E402
from portal_page import (Ctx, brand_action, derive, esc, ext, finish_many,  # noqa: E402
                         overline, upstream_brand)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CSS = 'solutions.css'
_CJK = re.compile(r'[\u4e00-\u9fff]')

CONTACT = '/contact'
CONTACT_EN = '/en/contact/'
DOCS = 'https://docs.poxiaoshi.cn/'
RUNE_HOST = 'https://rune.poxiaoshi.cn/'

ALLOWED_HREFS = {
    '/',
    CONTACT,
    '/faq/',
    '/faq/#faq-boss',
    '/faq/#faq-airouter',
    '/faq/#faq-rune',
    '/products/boss/',
    '/products/ai-router/',
    '/products/rune/',
    '/products/moha/',
    '/solutions/',
    '/solutions/compute-center-ops/',
    '/solutions/enterprise-ai-gateway/',
    '/solutions/gov-ai-training-inference/',
    DOCS,
    RUNE_HOST,
}

ALLOWED_HREFS_EN = {
    '/en/',
    CONTACT_EN,
    '/en/faq/',
    '/en/faq/#faq-boss',
    '/en/faq/#faq-airouter',
    '/en/faq/#faq-rune',
    '/en/products/boss/',
    '/en/products/ai-router/',
    '/en/products/rune/',
    '/en/products/moha/',
    '/en/solutions/',
    '/en/solutions/compute-center-ops/',
    '/en/solutions/enterprise-ai-gateway/',
    '/en/solutions/gov-ai-training-inference/',
    DOCS,
    RUNE_HOST,
}


def links(pairs):
    return '<p class="tf-sol-links">' + ''.join(
        '<a href="%s"%s>%s</a>' % (href, ext(href), esc(label))
        for label, href in pairs) + '</p>'


def crumb(parts, aria_label='面包屑'):
    bits = []
    for i, (label, href) in enumerate(parts):
        if i:
            bits.append('<span aria-hidden="true">/</span>')
        if href:
            bits.append('<a href="%s">%s</a>' % (href, esc(label)))
        else:
            bits.append('<span>%s</span>' % esc(label))
    return '<nav class="tf-sol-crumb" aria-label="%s">%s</nav>' % (esc(aria_label), ''.join(bits))


def table(rows, col1='核心能力', col2='业务价值'):
    body = []
    for feature, effect in rows:
        body.append(
            '<tr><td data-label="%s">%s</td><td data-label="%s">%s</td></tr>'
            % (esc(col1), esc(feature), esc(col2), esc(effect)))
    return (
        '<div class="tf-sol-table-wrap"><table class="tf-sol-table">'
        '<thead><tr><th>%s</th><th>%s</th></tr></thead>'
        '<tbody>%s</tbody></table></div>' % (esc(col1), esc(col2), ''.join(body)))


def steps(items):
    lis = ''.join('<li><b>0%d</b>%s</li>' % (i, esc(label))
                  for i, label in enumerate(items, start=1))
    return '<ol class="tf-sol-steps">%s</ol>' % lis


def bullets(items):
    return '<ul class="tf-sol-list">' + ''.join(
        '<li><strong>%s</strong> %s</li>' % (esc(who), esc(text)) for who, text in items
    ) + '</ul>'


def hero(kicker, h1, lede, actions, trail, aria_label='面包屑'):
    buttons = ''.join(brand_action(label, href, kind) for label, href, kind in actions)
    return (
        '<header class="tf-sol-wrap tf-sol-hero tf-motion-section is-motion-visible" '
        'style="--tf-motion-order: 0;">'
        + crumb(trail, aria_label=aria_label)
        + overline(kicker)
        + '<h1 class="tf-sol-title">%s</h1>' % esc(h1)
        + '<p class="tf-sol-lede">%s</p>' % esc(lede)
        + '<div class="tf-sol-actions">%s</div></header>' % buttons)


def block(order, title, inner, last=False):
    extra = ' tf-sol-end' if last else ''
    return (
        '<section class="tf-sol-wrap tf-sol-block%s tf-motion-section" '
        'style="--tf-motion-order: %d;">'
        '<h2 class="tf-sol-h2">%s</h2>%s</section>'
        % (extra, order, esc(title), inner))


def page_shell(inner):
    return '<div class="tf-solutions-page">%s</div>' % inner


# ================================================================ 中文买方场景页
BOSS_LEDE = (
    '区域智算中心与集团算力运营方在设备点亮后，最迫切的挑战是把硬件转化为可持续收益：'
    '多机房异构卡如何对外按整卡或切分出租？长尾算力如何封装成标准大模型 Token 服务变现？'
    '月底如何把每家入驻企业的卡时费、存储费与 Token 账单一次算清？晓石 Rune AI 2.0 提供开箱即用的“建运一体”运营底座。')
BOSS_DESC = '区域智算中心与集团算力运营方在设备点亮后，最迫切的挑战是把硬件转化为可持续收益。'

GATEWAY_LEDE = (
    '当企业内部数十个业务系统与智能体（Agent）同时调用内网私有推理集群与多家云端大模型时，'
    '往往面临密钥散落、接口不一、单点故障与部门成本失控。AIRouter 为企业构建统一的 OpenAI / Claude 标准接入关口，'
    '把高可用故障切流、部门套餐配额、敏感词护栏与工具调用监控收拢在一套平台内。')
GATEWAY_DESC = '当企业内部数十个业务系统与智能体（Agent）同时调用内网私有推理集群与多家云端大模型时，往往面临密钥散落、接口不一、单点故障与部门成本失控。'
GATEWAY_NOTE = (
    '随着企业 AI 从单轮问答迈向多步智能体（Agent）协同，网关需要同时洞察模型推理与外部工具调用链。'
    'AIRouter 2.0 原生内置每分钟工具调用数（TCM）与 Top 10 工具调用堆叠趋势下钻、TTFT P95 首字延迟监控及异步队列水位观测，'
    '帮助平台团队精准定位复杂 Agent 链路的延迟与调用成本。')

GOV_LEDE = (
    '政企、金融、制造与交通行业在私有机房落地大模型时，核心诉求集中在三点：'
    '既要兼容华为昇腾、海光、天数、平头哥等国产加速卡与英伟达混插，又要在内网完全离线环境下快速部署百亿/千亿参数模型，'
    '同时确保核心微调模型权重与行业语料数据不出域。Rune + Moha 提供从异构池化到加密推理的全栈闭环。')
GOV_DESC = '政企、金融、制造与交通行业在私有机房落地大模型时，核心诉求集中在国产异构兼容、内网离线交付与核心模型数据不出域。'

INDEX_LEDE = (
    '围绕区域智算中心“算力 + Token”商业运营、企业级高可用大模型网关、政企内网离线训推三大核心落地场景，'
    '提供经过百 P 级生产集群验证的交钥匙软件方案。')


def boss_page():
    trail = [('首页', '/'), ('解决方案', '/solutions/'), ('智算中心运营', None)]
    inner = hero(
        'BOSS + Billing · 智算中心运营_',
        '智算中心商业运营：开启“算力租赁 + Token 服务”双轮变现',
        BOSS_LEDE,
        [('了解 BOSS 平台', '/products/boss/', 'primary'),
         ('预约实机演示', CONTACT, 'secondary')],
        trail)
    inner += block(1, '智算中心投产后的三大运营痛点', bullets([
        ('商业模式单一', '仅靠整机或裸金属出租门槛高，中小生态企业用不起整卡，长尾算力难以转化为高附加值 Token 服务。'),
        ('多租户治理繁琐', '缺少带机构专属品牌的自助门户，租户开户、整卡/虚拟化切分配额审批与超额拦截仍依赖人工工单。'),
        ('月底对账耗时易错', '监控系统里的卡时、网关里的 Token 用量与财务要求的出账单分散在多套表里，月底人工拼表核销极易出错。'),
    ]))
    inner += block(2, '方案核心能力与业务价值', table([
        ('机构专属 OEM 品牌定制与多身份源统一登录', '对外直接呈现智算中心自有品牌门户，提升运营主体品牌形象'),
        ('跨集群异构算力池化，支持整卡独占、虚拟化切分与碎片整理', '兼顾大客户整机训练与中小团队轻量化推理，显著提升集群整体分配率'),
        ('算力实例一键注册至聚合网关，配置套餐、费率与自动续费', '将闲置算力快速封装为标准化大模型 API Token 服务对外售卖'),
        ('2.0 独立结算中心统一维护算力 SKU、存储与 Token 计量项及价格时间轴', '卡时与 Token 同源计量、清晰出账，支持租户余额预警与结算明细导出'),
        ('一屏统揽集群算力水位、卡级功耗温度、百亿级 Token 吞吐与全局告警', '运维与运营同源协同，7×24 小时掌握全站健康度与营收动态'),
    ]))
    inner += block(3, '三步跑通建运一体闭环', steps(['定制 OEM 门户与租户开户', '划分异构资源池与 Token 套餐', '自动计量与月度结算导出']))
    inner += block(4, '延伸了解', links([
        ('BOSS 产品详情', '/products/boss/'),
        ('预约架构师演示', CONTACT),
        ('标准产品定义', '/faq/#faq-boss'),
        ('企业级 AI 网关方案', '/solutions/enterprise-ai-gateway/'),
        ('政企私有机房训推方案', '/solutions/gov-ai-training-inference/'),
    ]), last=True)
    return page_shell(inner)


def gateway_page():
    trail = [('首页', '/'), ('解决方案', '/solutions/'), ('企业级 AI 网关', None)]
    inner = hero(
        'AIRouter · 企业级 AI 网关_',
        '企业级 AI 网关：零改代码接入内外网模型，高可用且全链路可审计',
        GATEWAY_LEDE,
        [('了解 AIRouter', '/products/ai-router/', 'primary'),
         ('预约实机演示', CONTACT, 'secondary')],
        trail)
    inner += block(1, '多模型与智能体接入常见隐患', bullets([
        ('业务改造成本高', '各部门各自对接内网 vLLM 与多家外部模型 API，每切换或升级一次模型就要改一遍业务代码。'),
        ('线上稳定性缺兜底', '单套推理实例满载或故障时缺少自动探活与无感切流机制，直接导致前端智能应用报错中断。'),
        ('安全合规与成本黑盒', '外发请求缺少统一敏感词拦截与审计留痕，且看不清各部门、各应用与 Agent 工具调用消耗了多少 Token。'),
    ]))
    inner += block(2, '方案核心能力与业务价值', table([
        ('统一兼容 OpenAI / Claude 标准协议，一行地址接入自建与云端模型', '业务应用与主流 Agent 框架零代码改造即可平滑接入或切流'),
        ('渠道连通性自动探测、优先级路由与故障自动切换（Failover）', '主推理渠道异常时自动无缝切至备用渠道，保障核心业务连续在线'),
        ('按租户、部门或项目配置周期 Token 配额套餐、限流策略与额度重置券', '将大模型调用预算前置管住，防止单一应用异常刷爆算力与经费'),
        ('内置敏感词库、审核策略与全量调用审计日志', '违规输入输出在网关入口即被拦截留痕，满足等保与企业内控审查要求'),
        ('支持按租户、用户、模型、应用及 API Key 多维统计与一键导出', '每一笔 Token 消耗归属清晰，轻松支撑内部成本分摊或对外商业计费'),
    ]))
    inner += block(3, '每一次调用的治理闭环', steps(['统一密钥鉴权与内容安全护栏', '渠道健康探测与故障自动切流', 'Token 与工具调用多维计量审计']))
    inner += block(4, '面向智能体（Agent）时代的可观测升级',
                   '<p class="tf-sol-note">%s</p>' % esc(GATEWAY_NOTE))
    inner += block(5, '延伸了解', links([
        ('AIRouter 产品详情', '/products/ai-router/'),
        ('预约架构师演示', CONTACT),
        ('标准产品定义', '/faq/#faq-airouter'),
        ('智算中心商业运营方案', '/solutions/compute-center-ops/'),
        ('政企私有机房训推方案', '/solutions/gov-ai-training-inference/'),
    ]), last=True)
    return page_shell(inner)


def gov_page():
    trail = [('首页', '/'), ('解决方案', '/solutions/'), ('政务与行业训推', None)]
    inner = hero(
        'Rune + Moha · 政企私有机房训推_',
        '政务与行业私有训推：国产异构算力适配，模型与数据安全不出域',
        GOV_LEDE,
        [('了解 Rune 平台', '/products/rune/', 'primary'),
         ('预约实机演示', CONTACT, 'secondary')],
        trail)
    inner += block(1, '政企内网落地大模型的三大难关', bullets([
        ('异构国产卡纳管难', '机房内并存华为昇腾、海光、天数或英伟达等多代际设备，缺乏统一视图与高性能分布式推理编排工具。'),
        ('断网环境交付与冷启动慢', '内网隔离环境下开源模型与镜像拉取困难，百 GB 级大模型多副本扩容拉起动辄耗时数十分钟。'),
        ('核心模型资产怕外泄', '结合行业私域数据微调出的高价值模型若以明文落盘，存在被违规拷贝带出机房的知识产权风险。'),
    ]))
    inner += block(2, '方案核心能力与业务价值', table([
        ('全栈适配英伟达及华为昇腾 910、海光 DCU、平头哥 PPU、天数智芯等加速卡', '充分利旧并兼容政企信创硬件选型，一套控制面统管多厂商异构集群'),
        ('原生支持昇腾 PD 分离（Prefill/Decode）分布式推理、批量推理与参数调优', '在国产算力集群上稳定跑通百亿至千亿参数旗舰模型的高并发低延迟服务'),
        ('新增可视化节点级数据预热（Data Warmup）引擎', '将大模型权重与高频语料提前缓存至计算节点，大幅压缩实例冷启动与扩容耗时'),
        ('Moha 私有资产仓支持内网离线镜像同步，内置国密算法与 KMS 模型加密解锁', '模型磁盘密文存储、仅受控内存解锁推理，真正实现核心资产“可用不可拷”'),
        ('租户—集群—工作区三级隔离架构，全栈支持无外网离线安装与平滑升级', '严格匹配政务、军工、金融与大型央国企的数据边界与合规运维要求'),
    ]))
    inner += block(3, '从离线入库到生产上线路径', steps(['离线同步或加密上传模型与语料', '节点数据预热与 PD 分离推理编排', '一键注册至企业网关对外服务']))
    inner += block(4, '延伸了解', links([
        ('Rune 训推平台详情', '/products/rune/'),
        ('Moha 私有资产仓详情', '/products/moha/'),
        ('技术文档中心', DOCS),
        ('预约架构师演示', CONTACT),
        ('标准产品定义', '/faq/#faq-rune'),
        ('智算中心商业运营方案', '/solutions/compute-center-ops/'),
    ]), last=True)
    return page_shell(inner)


def index_page():
    trail = [('首页', '/'), ('解决方案', None)]
    cards = (
        ('/solutions/compute-center-ops/', 'BOSS + Billing',
         '智算中心商业运营：开启“算力租赁 + Token 服务”双轮变现',
         '专属 OEM 品牌门户、异构算力池切分、算力 SKU 与大模型 Token 统一计量结算。'),
        ('/solutions/enterprise-ai-gateway/', 'AIRouter',
         '企业级 AI 网关：零改代码接入内外网模型，高可用且全链路可审计',
         'OpenAI/Claude 兼容入口、故障自动切流、部门套餐配额、敏感词护栏与 Tool Call 监控。'),
        ('/solutions/gov-ai-training-inference/', 'Rune + Moha',
         '政务与行业私有训推：国产异构算力适配，模型与数据安全不出域',
         '华为昇腾等国产芯片深度适配、PD 分离高并发推理、节点数据预热与国密/KMS 模型加密。'),
    )
    card_html = ''.join(
        '<a class="tf-sol-card" href="%s"><small>%s</small><h2>%s</h2><p>%s</p></a>'
        % (href, esc(kicker), esc(title), esc(copy))
        for href, kicker, title, copy in cards)
    inner = (
        '<header class="tf-sol-wrap tf-sol-hero tf-motion-section is-motion-visible" '
        'style="--tf-motion-order: 0;">'
        + crumb(trail)
        + overline('解决方案_')
        + '<h1 class="tf-sol-title">按业务场景选择落地架构</h1>'
        + '<p class="tf-sol-lede">%s</p>' % esc(INDEX_LEDE)
        + '<div class="tf-sol-cards">%s</div>' % card_html
        + links([
            ('十条标准产品定义（FAQ）', '/faq/'),
            ('预约架构师实机演示', CONTACT),
        ])
        + '</header>')
    return page_shell(inner)


# ================================================================ 英文买方场景页
BOSS_LEDE_EN = (
    'Once an AI compute center powers on its racks, the central challenge shifts to sustainable monetization: '
    'how to lease multi-cluster GPUs/NPUs as whole cards or vGPU slices, turn idle capacity into high-margin LLM token services, '
    'and reconcile every tenant\'s card-hours, storage, and token usage on one accurate monthly statement. '
    'Rune AI Platform 2.0 delivers a turnkey build-and-operate commercial foundation.')
BOSS_DESC_EN = 'Turn multi-cluster GPU/NPU hardware investments into governed compute leasing and commercial LLM token services with unified billing.'

GATEWAY_LEDE_EN = (
    'When dozens of internal applications and AI Agents simultaneously invoke on-premises inference clusters and external cloud LLMs, '
    'scattered API keys, protocol mismatches, single-channel outages, and runaway token spend quickly follow. '
    'AIRouter establishes a single OpenAI/Claude-compatible enterprise checkpoint combining automatic failover, departmental quotas, content guardrails, and Tool Call observability.')
GATEWAY_DESC_EN = 'Unify on-premises and cloud LLMs behind one OpenAI/Claude-compatible checkpoint with automatic failover, quota governance, and Agent telemetry.'
GATEWAY_NOTE_EN = (
    'As enterprise workloads evolve from single-turn chat to multi-step AI Agents, operators need visibility across both model tokens and external tool invocations. '
    'AIRouter 2.0 natively tracks Tool Calls per Minute (TCM) with Top-10 stacked trend drill-downs, TTFT P95 latency, and middleware queue health—pinpointing latency and cost drivers across complex Agent workflows.')

GOV_LEDE_EN = (
    'Public-sector, financial, manufacturing, and logistics organizations deploying foundation models on-premises share three non-negotiable requirements: '
    'seamless pooling across NVIDIA and domestic AI chips (Huawei Ascend, Hygon, Iluvatar, T-Head), reliable air-gapped installation for 100B+ parameter models, '
    'and cryptographic protection so proprietary fine-tuned weights never leak outside the data center. Rune + Moha deliver that full-stack closed loop.')
GOV_DESC_EN = 'Deploy foundation models inside air-gapped private data centers across heterogeneous GPUs/NPUs with PD-disaggregated serving and KMS model encryption.'

INDEX_LEDE_EN = (
    'Turnkey software architectures proven across 100+ PFLOPS production clusters for three high-impact scenarios: '
    'commercial AI compute center & token operations, resilient enterprise AI gateways, and air-gapped on-premises training & inference.')


def boss_page_en():
    trail = [('Home', '/en/'), ('Solutions', '/en/solutions/'), ('AI Compute Center Operations', None)]
    inner = hero(
        'BOSS + Billing · Compute Center Ops_',
        'AI Compute Center Operations: Dual Monetization Across Compute Leasing & Token Services',
        BOSS_LEDE_EN,
        [('Explore BOSS', '/en/products/boss/', 'primary'),
         ('Book a Live Demo', CONTACT_EN, 'secondary')],
        trail, aria_label='Breadcrumb')
    inner += block(1, 'Three Post-Deployment Bottlenecks for Compute Centers', bullets([
        ('Single-Mode Bare-Metal Leasing', 'Whole-node rentals set a high barrier for SMEs, leaving long-tail accelerator capacity idle instead of monetized as standardized LLM token APIs.'),
        ('Manual Multi-Tenant Provisioning', 'Lack of a white-labeled self-service portal forces operators to manage tenant onboarding, vGPU slicing, and quota caps via manual tickets.'),
        ('Error-Prone Month-End Reconciliation', 'Stitching Prometheus GPU card-hours, gateway token logs, and finance spreadsheets by hand every month delays billing and erodes trust.'),
    ]))
    inner += block(2, 'Core Capabilities & Business Impact', table([
        ('Institutional OEM white-labeling with multi-IdP SSO', 'Launch under your own compute center brand with seamless multi-tenant workspace switching'),
        ('Cross-cluster heterogeneous pooling with whole-card, vGPU/vNPU slicing & defragmentation', 'Serve both large training clusters and lightweight inference tenants to maximize overall utilization'),
        ('One-click inference publishing to AIRouter with rate plans, subscriptions & auto-renewal', 'Convert spare GPU/NPU capacity into commercial OpenAI-compatible token services immediately'),
        ('Standalone 2.0 Billing Center unifying GPU/NPU SKUs, storage & token pricing timelines', 'Single authoritative ledger for card-hours and tokens with credit alerts, webhooks, and statement exports'),
        ('Executive dashboard spanning 400+ card telemetry, thermal/power draw & 10B+ token throughput', 'Unified 24/7 visibility across hardware health, gateway SLA, and tenant revenue'),
    ], col1='Core Capability', col2='Business Impact'))
    inner += block(3, 'Three Steps to Commercial Operation', steps(['Launch OEM Portal & Onboard Tenants', 'Configure Compute Pools & Token Plans', 'Automate Metering & Monthly Settlement']))
    inner += block(4, 'Explore Further', links([
        ('BOSS Product Details', '/en/products/boss/'),
        ('Book an Architect Demo', CONTACT_EN),
        ('Product Definition', '/en/faq/#faq-boss'),
        ('Enterprise AI Gateway Solution', '/en/solutions/enterprise-ai-gateway/'),
        ('On-Premises Enterprise AI Solution', '/en/solutions/gov-ai-training-inference/'),
    ]), last=True)
    return page_shell(inner)


def gateway_page_en():
    trail = [('Home', '/en/'), ('Solutions', '/en/solutions/'), ('Enterprise AI Gateway', None)]
    inner = hero(
        'AIRouter · Enterprise AI Gateway_',
        'Enterprise AI Gateway: Zero-Code Multi-Model Access with Auto-Failover & Full Auditing',
        GATEWAY_LEDE_EN,
        [('Explore AIRouter', '/en/products/ai-router/', 'primary'),
         ('Book a Live Demo', CONTACT_EN, 'secondary')],
        trail, aria_label='Breadcrumb')
    inner += block(1, 'Risks of Direct, Ungoverned Model Integrations', bullets([
        ('Repeated Application Rewrites', 'Every department integrates vLLM and external cloud APIs differently, requiring code changes whenever models upgrade or shift.'),
        ('Single-Channel Fragility', 'Without active health probing and automatic failover, an overloaded or offline inference instance breaks downstream business apps immediately.'),
        ('Compliance & Cost Blind Spots', 'No centralized sensitive-word interception or audit trail, and zero visibility into per-department token and Agent Tool Call consumption.'),
    ]))
    inner += block(2, 'Core Capabilities & Business Impact', table([
        ('OpenAI- and Claude-compatible unified ingress across on-prem and cloud LLMs', 'Connect existing apps and Agent frameworks by changing a single base URL—zero code rewrites'),
        ('Automated channel connectivity probing, priority routing & instant failover', 'Seamlessly reroute traffic to healthy backup channels during peak load or hardware maintenance'),
        ('Departmental & project periodic token quota plans, rate limits, and reset vouchers', 'Enforce AI budgets proactively at ingress before anomalous scripts exhaust cluster capacity'),
        ('Built-in sensitive-word lexicons, moderation policies & full call audit logs', 'Intercept policy violations at the perimeter and maintain complete compliance records'),
        ('Multi-dimensional usage drill-down by tenant, user, model, app, and API key', 'Accurate internal chargeback and commercial token billing with one-click CSV/statement export'),
    ], col1='Core Capability', col2='Business Impact'))
    inner += block(3, 'Governance Lifecycle of Every Request', steps(['API Key Auth & Content Guardrails', 'Health Probe & Failover Routing', 'Token & Tool-Call Metering']))
    inner += block(4, 'Built for Production AI Agents & Tool-Call Observability',
                   '<p class="tf-sol-note">%s</p>' % esc(GATEWAY_NOTE_EN))
    inner += block(5, 'Explore Further', links([
        ('AIRouter Product Details', '/en/products/ai-router/'),
        ('Book an Architect Demo', CONTACT_EN),
        ('Product Definition', '/en/faq/#faq-airouter'),
        ('Compute Center Operations Solution', '/en/solutions/compute-center-ops/'),
        ('On-Premises Enterprise AI Solution', '/en/solutions/gov-ai-training-inference/'),
    ]), last=True)
    return page_shell(inner)


def gov_page_en():
    trail = [('Home', '/en/'), ('Solutions', '/en/solutions/'), ('On-Premises Enterprise AI', None)]
    inner = hero(
        'Rune + Moha · On-Premises Enterprise AI_',
        'Government & Enterprise Private AI: Heterogeneous GPU/NPU Pooling with Zero Data Leakage',
        GOV_LEDE_EN,
        [('Explore Rune', '/en/products/rune/', 'primary'),
         ('Book a Live Demo', CONTACT_EN, 'secondary')],
        trail, aria_label='Breadcrumb')
    inner += block(1, 'Three Hurdles in Private Data-Center LLM Rollouts', bullets([
        ('Heterogeneous Accelerator Silos', 'Data centers running mixed Huawei Ascend, Hygon, Iluvatar, or NVIDIA hardware lack a unified control plane and high-concurrency distributed serving stack.'),
        ('Air-Gapped Friction & Slow Cold Starts', 'Isolated networks complicate open-source weight synchronization, while pulling 100+ GB models across nodes stalls scale-out for tens of minutes.'),
        ('Proprietary Model IP Exposure', 'Domain-tuned models stored as plaintext weights on shared storage risk unauthorized copying outside the enterprise perimeter.'),
    ]))
    inner += block(2, 'Core Capabilities & Business Impact', table([
        ('Production support for NVIDIA GPUs, Huawei Ascend 910, Hygon DCU, T-Head PPU & Iluvatar', 'Future-proof hardware procurement by governing international and domestic chips on one platform'),
        ('Native Prefill/Decode (PD) disaggregated distributed inference, batch serving & engine tuning', 'Serve 100B+ parameter flagship and vertical models with high throughput and low TTFT on domestic NPUs'),
        ('Visual node-level Data Warmup engine with live coverage verification', 'Pre-distribute weights and datasets to compute nodes, slashing cold-start and autoscaling latency'),
        ('Moha air-gapped mirror sync paired with KMS-backed encrypted model execution', 'Keep proprietary weights encrypted on disk and unlock strictly in memory—"usable, never copyable"'),
        ('Three-tier Tenant — Cluster — Workspace isolation with offline installation & upgrades', 'Satisfy strict air-gapped security mandates across government, finance, defense, and industrial facilities'),
    ], col1='Core Capability', col2='Business Impact'))
    inner += block(3, 'From Air-Gapped Ingestion to Production Serving', steps(['Sync or Encrypt Models in Moha Vault', 'Pre-Warm Nodes & Launch PD Inference', 'Publish Endpoint to Enterprise Gateway']))
    inner += block(4, 'Explore Further', links([
        ('Rune Compute Platform', '/en/products/rune/'),
        ('Moha Private Asset Vault', '/en/products/moha/'),
        ('Technical Documentation', DOCS),
        ('Book an Architect Demo', CONTACT_EN),
        ('Product Definition', '/en/faq/#faq-rune'),
        ('Compute Center Operations Solution', '/en/solutions/compute-center-ops/'),
    ]), last=True)
    return page_shell(inner)


def index_page_en():
    trail = [('Home', '/en/'), ('Solutions', None)]
    cards = (
        ('/en/solutions/compute-center-ops/', 'BOSS + Billing',
         'AI Compute Center Operations: Dual Monetization Across Compute Leasing & Token Services',
         'Institutional OEM portal, heterogeneous GPU/NPU slicing, and unified card-hour + LLM token billing.'),
        ('/en/solutions/enterprise-ai-gateway/', 'AIRouter',
         'Enterprise AI Gateway: Zero-Code Multi-Model Access with Auto-Failover & Full Auditing',
         'OpenAI/Claude ingress, automatic failover, departmental quota plans, guardrails, and Tool Call analytics.'),
        ('/en/solutions/gov-ai-training-inference/', 'Rune + Moha',
         'Government & Enterprise Private AI: Heterogeneous GPU/NPU Pooling with Zero Data Leakage',
         'Huawei Ascend & multi-chip pooling, PD-disaggregated serving, node data warmup, and KMS model encryption.'),
    )
    card_html = ''.join(
        '<a class="tf-sol-card" href="%s"><small>%s</small><h2>%s</h2><p>%s</p></a>'
        % (href, esc(kicker), esc(title), esc(copy))
        for href, kicker, title, copy in cards)
    inner = (
        '<header class="tf-sol-wrap tf-sol-hero tf-motion-section is-motion-visible" '
        'style="--tf-motion-order: 0;">'
        + crumb(trail, aria_label='Breadcrumb')
        + overline('Solutions_')
        + '<h1 class="tf-sol-title">Solutions by Deployment Scenario</h1>'
        + '<p class="tf-sol-lede">%s</p>' % esc(INDEX_LEDE_EN)
        + '<div class="tf-sol-cards">%s</div>' % card_html
        + links([
            ('Product Definitions & Buyer FAQ', '/en/faq/'),
            ('Book a Live Architect Demo', CONTACT_EN),
        ])
        + '</header>')
    return page_shell(inner)


PAGES = (
    # --- ZH ---
    {
        'lang': 'zh',
        'out_rel': 'solutions/index.html',
        'depth': 1,
        'title': '解决方案 | 破晓石科技',
        'description': INDEX_LEDE,
        'h1': '按业务场景选择落地架构',
        'crumb_name': '解决方案',
        'markup': index_page,
        'trail': [('首页', seo.SITE_URL + '/'), ('解决方案', None)],
    },
    {
        'lang': 'zh',
        'out_rel': 'solutions/compute-center-ops/index.html',
        'depth': 2,
        'title': '智算中心商业运营方案 | 破晓石科技',
        'description': BOSS_DESC,
        'h1': '智算中心商业运营：开启“算力租赁 + Token 服务”双轮变现',
        'crumb_name': '智算中心运营',
        'markup': boss_page,
        'trail': [('首页', seo.SITE_URL + '/'),
                  ('解决方案', seo.abs_url('solutions/')),
                  ('智算中心运营', None)],
    },
    {
        'lang': 'zh',
        'out_rel': 'solutions/enterprise-ai-gateway/index.html',
        'depth': 2,
        'title': '企业级 AI 网关方案 | 破晓石科技',
        'description': GATEWAY_DESC,
        'h1': '企业级 AI 网关：零改代码接入内外网模型，高可用且全链路可审计',
        'crumb_name': '企业级 AI 网关',
        'markup': gateway_page,
        'trail': [('首页', seo.SITE_URL + '/'),
                  ('解决方案', seo.abs_url('solutions/')),
                  ('企业级 AI 网关', None)],
    },
    {
        'lang': 'zh',
        'out_rel': 'solutions/gov-ai-training-inference/index.html',
        'depth': 2,
        'title': '政企私有机房大模型训推方案 | 破晓石科技',
        'description': GOV_DESC,
        'h1': '政务与行业私有训推：国产异构算力适配，模型与数据安全不出域',
        'crumb_name': '政务与行业训推',
        'markup': gov_page,
        'trail': [('首页', seo.SITE_URL + '/'),
                  ('解决方案', seo.abs_url('solutions/')),
                  ('政务与行业训推', None)],
    },
    # --- EN ---
    {
        'lang': 'en',
        'out_rel': 'en/solutions/index.html',
        'depth': 2,
        'title': 'Solutions | Poxiaoshi Technology',
        'description': INDEX_LEDE_EN,
        'h1': 'Solutions by Deployment Scenario',
        'crumb_name': 'Solutions',
        'markup': index_page_en,
        'trail': [('Home', seo.SITE_URL + '/en/'), ('Solutions', None)],
    },
    {
        'lang': 'en',
        'out_rel': 'en/solutions/compute-center-ops/index.html',
        'depth': 3,
        'title': 'AI Compute Center Operations Solution | Poxiaoshi Technology',
        'description': BOSS_DESC_EN,
        'h1': 'AI Compute Center Operations: Dual Monetization Across Compute Leasing & Token Services',
        'crumb_name': 'AI Compute Center Operations',
        'markup': boss_page_en,
        'trail': [('Home', seo.SITE_URL + '/en/'),
                  ('Solutions', seo.abs_url('en/solutions/')),
                  ('AI Compute Center Operations', None)],
    },
    {
        'lang': 'en',
        'out_rel': 'en/solutions/enterprise-ai-gateway/index.html',
        'depth': 3,
        'title': 'Enterprise AI Gateway Solution | Poxiaoshi Technology',
        'description': GATEWAY_DESC_EN,
        'h1': 'Enterprise AI Gateway: Zero-Code Multi-Model Access with Auto-Failover & Full Auditing',
        'crumb_name': 'Enterprise AI Gateway',
        'markup': gateway_page_en,
        'trail': [('Home', seo.SITE_URL + '/en/'),
                  ('Solutions', seo.abs_url('en/solutions/')),
                  ('Enterprise AI Gateway', None)],
    },
    {
        'lang': 'en',
        'out_rel': 'en/solutions/gov-ai-training-inference/index.html',
        'depth': 3,
        'title': 'On-Premises Government & Enterprise AI Solution | Poxiaoshi Technology',
        'description': GOV_DESC_EN,
        'h1': 'Government & Enterprise Private AI: Heterogeneous GPU/NPU Pooling with Zero Data Leakage',
        'crumb_name': 'On-Premises Enterprise AI',
        'markup': gov_page_en,
        'trail': [('Home', seo.SITE_URL + '/en/'),
                  ('Solutions', seo.abs_url('en/solutions/')),
                  ('On-Premises Enterprise AI', None)],
    },
)


def highlight_solutions(doc, lang='zh'):
    sol_href = '/en/solutions/' if lang == 'en' else '/solutions/'

    def repl(m):
        tag = m.group(0)
        if ('href="%s"' % sol_href) not in tag or 'is-active' in tag:
            return tag
        return tag.replace('class="tf-nav-menu-link "',
                           'class="tf-nav-menu-link is-active "', 1)
    return re.sub(r'<a\b[^>]*class="tf-nav-menu-link "[^>]*>', repl, doc)


def guards(ctx, spec, doc, main_html):
    rel = spec['out_rel']
    lang = spec['lang']
    allowed = ALLOWED_HREFS_EN if lang == 'en' else ALLOWED_HREFS
    crumb_aria = 'Breadcrumb' if lang == 'en' else '面包屑'

    def miss(msg):
        ctx.miss.append('%s: %s' % (rel, msg))

    if main_html.count('<h1') != 1:
        miss('应有且仅有一个 h1')
    if esc(spec['h1']) not in main_html:
        miss('h1 不在正文里')
    if ('aria-label="%s"' % crumb_aria) not in main_html:
        miss('缺少可见面包屑')
    if esc(spec['crumb_name']) not in main_html:
        miss('面包屑当前页名称不可见')
    for href in re.findall(r'href="([^"]+)"', main_html):
        if href not in allowed:
            miss('正文链接不在白名单: ' + href)
    for banned in ('价值是', '抓手', '晓石云', '只复述', '买方用语对齐检索', '已公开能力'):
        if banned in main_html:
            miss('禁用或内部备注词: ' + banned)
    if lang == 'zh' and (re.search(r'不是.{0,40}而是', main_html) or re.search(r'不.{1,25}也不', main_html)):
        miss('出现禁用对比句式')
    if lang == 'en' and _CJK.search(main_html):
        miss('English solutions <main> contains Chinese characters')
    if upstream_brand(doc):
        miss('上游品牌名')
    if doc.count('class="tf-nav-menu-link is-active "') != 1:
        miss('桌面「解决方案」应恰好亮起一处')


def main():
    ctx = Ctx()
    built = []
    home_len = home_md5 = 0
    for spec in PAGES:
        lang = spec['lang']
        markup = spec['markup']()
        doc, home, md5 = derive(
            ctx,
            out_rel=spec['out_rel'],
            title=spec['title'],
            description=spec['description'],
            extra_css=CSS,
            main_markup=markup,
            active_group=None,
            main_label='main body -> %s' % spec['out_rel'],
            nav_label='nav active state -> solutions (%s)' % lang,
            depth=spec['depth'],
            lang=lang,
            seo_extra=dict(extra_jsonld=(seo.breadcrumb(spec['trail']),)),
        )
        doc = highlight_solutions(doc, lang=lang)
        if not home_len:
            home_len, home_md5 = len(home), md5
        guards(ctx, spec, doc, markup)
        built.append((os.path.join(ROOT, spec['out_rel']), spec['out_rel'], doc))
    finish_many(ctx, built, home_len, home_md5,
                extra_lines=['solutions: %s' % ', '.join(s['out_rel'] for s in PAGES)])


if __name__ == '__main__':
    sys.stdout.reconfigure(line_buffering=True)
    main()
