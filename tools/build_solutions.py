#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成中英文买方场景页 + 索引（共 8 页）：

    /solutions/ + 3 个中文场景页
    /en/solutions/ + 3 个英文场景页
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


def table(rows, col1='已公开能力', col2='可感知的效果'):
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


# ================================================================ 中文页面
BOSS_LEDE = (
    '算力中心一年的运营，往往卡在三件事：租户怎么开、配额怎么切、月底怎么对账。'
    '值班同学在表格和工单里来回找，资源水位和网关质量分散在不同系统。'
    '招标书里写「运营服务」，买方要的是：开户、分配、计量、报表能闭环，'
    '且说得出平台当下是否健康。')
BOSS_DESC = '算力中心一年的运营，往往卡在三件事：租户怎么开、配额怎么切、月底怎么对账。'

GATEWAY_LEDE = (
    '应用侧要同时打到自建推理与多家公有云模型时，密钥散落、协议各异、限额各管各的。'
    '招标与内部立项里常见「AI 网关 / 大模型代理」一类表述：要的是统一入口、可审核、'
    '可选路、可计量。AIRouter 把这件事收成控制面配置与数据面转发。')
GATEWAY_DESC = '应用侧要同时打到自建推理与多家公有云模型时，密钥散落、协议各异、限额各管各的。'
GATEWAY_NOTE = (
    '公开招标常写 MCP 代理、Agent 代理。官网当前公开能力落在统一接入、协议适配、'
    '策略路由、限额与审计。本页用这些买方用语对齐检索，正文只陈述上述已公开能力。')

GOV_LEDE = (
    '政务与行业侧上大模型，常见诉求是：有一块可用的训推资源池，任务能提交、'
    '配额看得见、工作空间能隔离，私有化或离线也能交。采购文件里写「算力租用」'
    '「配套算力」「训推平台」，落到平台侧，缺的往往是控制面——谁在哪个池子用了多少卡、'
    '任务卡在哪一步、服务是否已注册到网关。')
GOV_DESC = ('政务与行业侧上大模型，常见诉求是：有一块可用的训推资源池，任务能提交、'
            '配额看得见、工作空间能隔离，私有化或离线也能交。')

INDEX_LEDE = (
    '三页面向招标与立项里常见的买方用语：智算中心运营、企业级 AI 网关、'
    '政务与行业训推。每页只复述官网已公开的能力，并链到对应产品页与联系页。')


def boss_page():
    trail = [('首页', '/'), ('解决方案', '/solutions/'), ('智算中心运营', None)]
    inner = hero(
        'BOSS · 智算中心运营_',
        '智算中心运营：租户、配额与出账在同一控制台',
        BOSS_LEDE,
        [('看 BOSS 产品', '/products/boss/', 'primary'),
         ('预约演示', CONTACT, 'secondary')],
        trail)
    inner += block(1, '现场常见的缺口', bullets([
        ('运营值班', '少一张把风险待办、容量水位、网关质量放在一起的视图，开口先要翻多个后台。'),
        ('平台管理员', '少按租户、资源池与队列统一下发配额、超限自动拦截的路径，靠人工台账卡额度。'),
        ('财务与结算', '少 GPU 时长、存储与调用量的实时计量与按月出账导出，核销依赖二次汇总。'),
    ]))
    inner += block(2, '已公开能力', table([
        ('租户、组织与成员在一个入口完成开户与权限下发', '开户与权限下发走同一入口'),
        ('按租户、资源池与队列分配算力配额，超限自动拦截', '超额占用可在配额策略层被拦住'),
        ('GPU 时长、存储与调用量实时计量，按月出账并可导出', '出账有据可查，月底少一轮二次汇总'),
        ('值班视图汇总风险待办、容量水位、网关质量、资产与账号概览',
         '值班先看一张摘要，再进对应处置入口'),
        ('汇总 Rune、Moha、AIRouter 侧事实，不重建各产品的业务数据',
         '运营面与业务面各管一段账'),
    ]))
    inner += block(3, '一条运营路径', steps(['开户与授权', '配额与调度', '计量与出账']))
    inner += block(4, '下一步', links([
        ('BOSS 产品页', '/products/boss/'),
        ('预约演示', CONTACT),
        ('产品定义', '/faq/#faq-boss'),
        ('企业级 AI 网关', '/solutions/enterprise-ai-gateway/'),
        ('政务与行业训推', '/solutions/gov-ai-training-inference/'),
    ]), last=True)
    return page_shell(inner)


def gateway_page():
    trail = [('首页', '/'), ('解决方案', '/solutions/'), ('企业级 AI 网关', None)]
    inner = hero(
        'AIRouter · 企业级 AI 网关_',
        '企业级 AI 网关：多家上游，一个兼容入口',
        GATEWAY_LEDE,
        [('看 AIRouter 产品', '/products/ai-router/', 'primary'),
         ('预约演示', CONTACT, 'secondary')],
        trail)
    inner += block(1, '现场常见的缺口', bullets([
        ('应用与平台研发', '少一个 OpenAI / Claude 风格的统一调用入口，每换一家上游就要改一套客户端。'),
        ('安全与合规', '少认证、审核与策略选路的集中关口，调用是否授权、走哪条渠道说不清。'),
        ('运营与成本', '少按次保留的用量与审计记录，调用对账靠各上游后台拼表。'),
    ]))
    inner += block(2, '已公开能力', table([
        ('一个入口接入集群内自建推理与公有云模型', '调用方更换 base URL 与密钥即可切流'),
        ('兼容 OpenAI、Claude 风格接口，网关按上游方言转发', '上游差异收在网关侧'),
        ('认证、审核、选路、限额', '未授权与超限请求可在入口拦截'),
        ('控制面管配置与落库，数据面只管转发', '配置变更与转发路径分开，便于排障'),
        ('保留每一次调用的用量与审计记录', '调用量、渠道与策略结果可回看'),
    ]))
    inner += block(3, '一次请求的路径', steps(['认证与审核', '选出渠道', '转发计量']))
    inner += block(4, '与 MCP、Agent 代理一类采购用语',
                   '<p class="tf-sol-note">%s</p>' % esc(GATEWAY_NOTE))
    inner += block(5, '下一步', links([
        ('AIRouter 产品页', '/products/ai-router/'),
        ('预约演示', CONTACT),
        ('产品定义', '/faq/#faq-airouter'),
        ('智算中心运营', '/solutions/compute-center-ops/'),
        ('政务与行业训推', '/solutions/gov-ai-training-inference/'),
    ]), last=True)
    return page_shell(inner)


def gov_page():
    trail = [('首页', '/'), ('解决方案', '/solutions/'), ('政务与行业训推', None)]
    inner = hero(
        'Rune · 政务与行业训推_',
        '政务与行业训推：任务、推理与算力配额一套控制面',
        GOV_LEDE,
        [('看 Rune 产品', '/products/rune/', 'primary'),
         ('预约演示', CONTACT, 'secondary')],
        trail)
    inner += block(1, '现场常见的缺口', bullets([
        ('业务与模型团队', '少一次提交贯通资源申请、训练、调优、推理与部署的路径，流程拆在多个工单系统。'),
        ('平台与运维', '少按工作空间隔离、按规格选池、按配额拦截的控制面，卡时与任务状态要事后对人。'),
        ('采购与运营方', '少算力配额与用量结构可回看的记录，续签与扩容时说不清用在哪。'),
    ]))
    inner += block(2, '已公开能力', table([
        ('接入集群、隔离工作空间、定义资源规格、下发配额', '多团队共用资源池时边界清楚'),
        ('上层是训练、微调、推理与应用实例，下层是 Kubernetes', '交付形态贴近云原生运维习惯'),
        ('把模型服务注册到网关', '推理实例可进入统一调用链路，与 AIRouter 衔接'),
        ('支持私有化与离线交付', '适合对部署边界有要求的政务与行业机房'),
        ('以云原生为统一基座，兼容国产服务器、操作系统与算力芯片',
         '可按现有国产机房环境做私有化交付'),
    ]))
    inner += block(3, '从提交到实例就绪', steps(['提交规格', '选资源池', '实例就绪']))
    inner += block(4, '下一步', links([
        ('Rune 产品页', '/products/rune/'),
        ('文档', DOCS),
        ('Rune 控制台', RUNE_HOST),
        ('预约演示', CONTACT),
        ('产品定义', '/faq/#faq-rune'),
        ('同时看运营出账', '/solutions/compute-center-ops/'),
        ('资产入库看 Moha', '/products/moha/'),
    ]), last=True)
    return page_shell(inner)


def index_page():
    trail = [('首页', '/'), ('解决方案', None)]
    cards = (
        ('/solutions/compute-center-ops/', 'BOSS',
         '智算中心运营：租户、配额与出账在同一控制台',
         '开户、配额、计量与值班视图，面向智算中心运营方。'),
        ('/solutions/enterprise-ai-gateway/', 'AIRouter',
         '企业级 AI 网关：多家上游，一个兼容入口',
         '统一接入、协议适配、策略路由、限额与审计。'),
        ('/solutions/gov-ai-training-inference/', 'Rune',
         '政务与行业训推：任务、推理与算力配额一套控制面',
         '工作空间隔离、配额下发、私有化与离线交付。'),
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
        + '<h1 class="tf-sol-title">按采购场景看晓石云</h1>'
        + '<p class="tf-sol-lede">%s</p>' % esc(INDEX_LEDE)
        + '<div class="tf-sol-cards">%s</div>' % card_html
        + links([
            ('十条产品定义', '/faq/'),
            ('预约演示', CONTACT),
        ])
        + '</header>')
    return page_shell(inner)


# ================================================================ 英文页面
BOSS_LEDE_EN = (
    'Year-round AI compute center operations often stall on three bottlenecks: onboarding tenants, '
    'slicing quotas, and reconciling monthly statements. Operators jump between spreadsheets and tickets '
    'while capacity watermarks and gateway health sit in separate silos. Buyers specifying "compute center operations" '
    'need onboarding, quota allocation, metering, and operational reporting closed in one console.')
BOSS_DESC_EN = ('Year-round AI compute center operations often stall on three bottlenecks: '
                'onboarding tenants, slicing quotas, and reconciling monthly statements.')

GATEWAY_LEDE_EN = (
    'When enterprise applications call both self-hosted cluster inference and external cloud LLMs, '
    'API keys scatter, protocols diverge, and rate limits fragment. RFPs requesting an "Enterprise AI Gateway" '
    'or "LLM Proxy" require a single audited entry point with protocol translation, policy routing, and per-call metering—'
    'which AIRouter separates cleanly into control-plane governance and data-plane forwarding.')
GATEWAY_DESC_EN = ('When enterprise applications call both self-hosted cluster inference and external cloud LLMs, '
                   'API keys scatter, protocols diverge, and rate limits fragment.')
GATEWAY_NOTE_EN = (
    'Procurement specs frequently reference MCP proxies or Agent gateways. Our publicly released capabilities '
    'focus on unified ingress, protocol translation, policy routing, rate limiting, and call auditing—stated here '
    'verbatim to align buyer terminology with verified product scope.')

GOV_LEDE_EN = (
    'Public-sector and regulated enterprise teams adopting foundation models share a concrete requirement: '
    'a governed training and inference pool where jobs can be submitted, quotas remain visible, workspaces stay isolated, '
    'and the entire stack ships on-premises or air-gapped. Behind "compute leasing" and "AI training/inference platform" '
    'tenders, the missing piece is the Kubernetes-native control plane.')
GOV_DESC_EN = ('Public-sector and regulated enterprise teams adopting foundation models share a concrete requirement: '
               'a governed training and inference pool where jobs can be submitted, quotas remain visible, workspaces stay isolated, '
               'and the entire stack ships on-premises or air-gapped.')

INDEX_LEDE_EN = (
    'Three scenario guides aligned with common enterprise procurement requirements: AI Compute Center Operations, '
    'Enterprise AI Gateway, and Government & Enterprise Training/Inference—grounded strictly in verified product capabilities.')


def boss_page_en():
    trail = [('Home', '/en/'), ('Solutions', '/en/solutions/'), ('AI Compute Center Operations', None)]
    inner = hero(
        'BOSS · Compute Center Ops_',
        'AI Compute Center Operations: Tenants, Quotas & Metering in One Console',
        BOSS_LEDE_EN,
        [('Explore BOSS', '/en/products/boss/', 'primary'),
         ('Book a Demo', CONTACT_EN, 'secondary')],
        trail, aria_label='Breadcrumb')
    inner += block(1, 'Common Field Bottlenecks', bullets([
        ('Shift Operations', 'No single view combining risk alerts, pool capacity watermarks, and gateway quality.'),
        ('Platform Admins', 'Manual quota spreadsheets instead of policy-enforced quotas across tenants, pools, and queues.'),
        ('Finance & Settlement', 'Disparate GPU-hour, storage, and call logs requiring manual month-end spreadsheet stitching.'),
    ]))
    inner += block(2, 'Verified Platform Capabilities', table([
        ('Unified tenant, organization, and member onboarding with RBAC', 'Single entry point for provisioning and access governance'),
        ('Accelerator quota allocation across tenants, pools, and queues', 'Overrun requests intercepted automatically at the policy layer'),
        ('Real-time GPU-hour, storage, and call metering with monthly exports', 'Traceable monthly statements without manual secondary reconciliation'),
        ('Duty dashboard aggregating risks, capacity watermarks, gateway health, and assets',
         'Assess platform health in seconds and jump straight to remediation'),
        ('Aggregates authoritative facts from Rune, Moha, and AIRouter without duplicating records',
         'Clean ownership boundary between operational governance and workload planes'),
    ], col1='Verified Capability', col2='Operational Outcome'))
    inner += block(3, 'Standard Operations Path', steps(['Onboarding & RBAC', 'Quota Governance', 'Metering & Statements']))
    inner += block(4, 'Next Steps', links([
        ('BOSS Product Page', '/en/products/boss/'),
        ('Book a Demo', CONTACT_EN),
        ('Product Definition', '/en/faq/#faq-boss'),
        ('Enterprise AI Gateway', '/en/solutions/enterprise-ai-gateway/'),
        ('Gov & Enterprise AI', '/en/solutions/gov-ai-training-inference/'),
    ]), last=True)
    return page_shell(inner)


def gateway_page_en():
    trail = [('Home', '/en/'), ('Solutions', '/en/solutions/'), ('Enterprise AI Gateway', None)]
    inner = hero(
        'AIRouter · Enterprise AI Gateway_',
        'Enterprise AI Gateway: Multiple Upstreams Behind One Compatible Endpoint',
        GATEWAY_LEDE_EN,
        [('Explore AIRouter', '/en/products/ai-router/', 'primary'),
         ('Book a Demo', CONTACT_EN, 'secondary')],
        trail, aria_label='Breadcrumb')
    inner += block(1, 'Common Field Bottlenecks', bullets([
        ('App & Platform Engineering', 'Rewriting client SDKs every time a team switches or adds an upstream model provider.'),
        ('Security & Compliance', 'No centralized checkpoint for authentication, content moderation, and channel routing decisions.'),
        ('Operations & Cost Governance', 'Missing per-call token and audit logs, forcing manual reconciliation across vendor consoles.'),
    ]))
    inner += block(2, 'Verified Platform Capabilities', table([
        ('Single ingress across in-cluster inference services and public-cloud LLMs', 'Switch or load-balance models by changing base URL and API key'),
        ('OpenAI- and Claude-compatible protocols translated to upstream dialects', 'Protocol differences absorbed entirely inside the gateway'),
        ('Centralized authentication, content moderation, routing, and rate limits', 'Unauthorized or over-quota requests blocked at ingress'),
        ('Control plane manages config & persistence; data plane focuses on forwarding', 'Configuration changes stay decoupled from low-latency traffic forwarding'),
        ('Per-call usage metering and full audit trails retained', 'Traceable token consumption, channel selection, and policy outcomes'),
    ], col1='Verified Capability', col2='Operational Outcome'))
    inner += block(3, 'Life of a Request', steps(['Auth & Moderation', 'Channel Routing', 'Forward & Meter']))
    inner += block(4, 'Alignment with MCP & Agent Gateway Procurement Terms',
                   '<p class="tf-sol-note">%s</p>' % esc(GATEWAY_NOTE_EN))
    inner += block(5, 'Next Steps', links([
        ('AIRouter Product Page', '/en/products/ai-router/'),
        ('Book a Demo', CONTACT_EN),
        ('Product Definition', '/en/faq/#faq-airouter'),
        ('AI Compute Center Operations', '/en/solutions/compute-center-ops/'),
        ('Gov & Enterprise AI', '/en/solutions/gov-ai-training-inference/'),
    ]), last=True)
    return page_shell(inner)


def gov_page_en():
    trail = [('Home', '/en/'), ('Solutions', '/en/solutions/'), ('Gov & Enterprise Training & Inference', None)]
    inner = hero(
        'Rune · Gov & Enterprise AI_',
        'Government & Enterprise AI: Workloads, Inference & Quotas on One Control Plane',
        GOV_LEDE_EN,
        [('Explore Rune', '/en/products/rune/', 'primary'),
         ('Book a Demo', CONTACT_EN, 'secondary')],
        trail, aria_label='Breadcrumb')
    inner += block(1, 'Common Field Bottlenecks', bullets([
        ('Model & Domain Teams', 'Resource requests, training, fine-tuning, and inference serving split across disconnected ticket queues.'),
        ('Platform & Infra Ops', 'No workspace isolation, flavor binding, or quota interception on top of raw Kubernetes clusters.'),
        ('Procurement & Stakeholders', 'Lack of auditable quota utilization records when planning cluster renewals or capacity expansion.'),
    ]))
    inner += block(2, 'Verified Platform Capabilities', table([
        ('Cluster onboarding, workspace isolation, flavor definitions, and quota enforcement', 'Clear resource boundaries across departments sharing a GPU/NPU pool'),
        ('Training, fine-tuning, inference, and app instances running natively on Kubernetes', 'Aligns directly with standard cloud-native operations practices'),
        ('One-click inference service registration to AIRouter', 'Connects deployed model replicas straight into governed API routing'),
        ('100% on-premises and offline air-gapped delivery', 'Meets strict data-perimeter mandates in government and regulated data centers'),
        ('Compatible with domestic and international servers, OSes, and AI accelerators',
         'Deploys cleanly onto existing heterogeneous data-center hardware'),
    ], col1='Verified Capability', col2='Operational Outcome'))
    inner += block(3, 'From Submission to Ready Instance', steps(['Select Flavor', 'Bind Resource Pool', 'Instance Ready']))
    inner += block(4, 'Next Steps', links([
        ('Rune Product Page', '/en/products/rune/'),
        ('Documentation', DOCS),
        ('Rune Console', RUNE_HOST),
        ('Book a Demo', CONTACT_EN),
        ('Product Definition', '/en/faq/#faq-rune'),
        ('Compute Center Operations', '/en/solutions/compute-center-ops/'),
        ('Private Asset Registry (Moha)', '/en/products/moha/'),
    ]), last=True)
    return page_shell(inner)


def index_page_en():
    trail = [('Home', '/en/'), ('Solutions', None)]
    cards = (
        ('/en/solutions/compute-center-ops/', 'BOSS',
         'AI Compute Center Operations: Tenants, Quotas & Metering in One Console',
         'Tenant onboarding, quota governance, usage metering, and shift dashboards for compute center operators.'),
        ('/en/solutions/enterprise-ai-gateway/', 'AIRouter',
         'Enterprise AI Gateway: Multiple Upstreams Behind One Compatible Endpoint',
         'Unified ingress, OpenAI/Claude protocol translation, policy routing, rate limits, and call auditing.'),
        ('/en/solutions/gov-ai-training-inference/', 'Rune',
         'Government & Enterprise AI: Workloads, Inference & Quotas on One Control Plane',
         'Workspace isolation, heterogeneous GPU/NPU quota allocation, and air-gapped private delivery.'),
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
        + '<h1 class="tf-sol-title">Explore Poxiaoshi by Buyer Scenario</h1>'
        + '<p class="tf-sol-lede">%s</p>' % esc(INDEX_LEDE_EN)
        + '<div class="tf-sol-cards">%s</div>' % card_html
        + links([
            ('10 Citeable Product Definitions', '/en/faq/'),
            ('Book a Demo', CONTACT_EN),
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
        'h1': '按采购场景看晓石云',
        'crumb_name': '解决方案',
        'markup': index_page,
        'trail': [('首页', seo.SITE_URL + '/'), ('解决方案', None)],
    },
    {
        'lang': 'zh',
        'out_rel': 'solutions/compute-center-ops/index.html',
        'depth': 2,
        'title': '智算中心运营 | 破晓石科技',
        'description': BOSS_DESC,
        'h1': '智算中心运营：租户、配额与出账在同一控制台',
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
        'title': '企业级 AI 网关 | 破晓石科技',
        'description': GATEWAY_DESC,
        'h1': '企业级 AI 网关：多家上游，一个兼容入口',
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
        'title': '政务与行业训推 | 破晓石科技',
        'description': GOV_DESC,
        'h1': '政务与行业训推：任务、推理与算力配额一套控制面',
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
        'h1': 'Explore Poxiaoshi by Buyer Scenario',
        'crumb_name': 'Solutions',
        'markup': index_page_en,
        'trail': [('Home', seo.SITE_URL + '/en/'), ('Solutions', None)],
    },
    {
        'lang': 'en',
        'out_rel': 'en/solutions/compute-center-ops/index.html',
        'depth': 3,
        'title': 'AI Compute Center Operations | Poxiaoshi Technology',
        'description': BOSS_DESC_EN,
        'h1': 'AI Compute Center Operations: Tenants, Quotas & Metering in One Console',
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
        'title': 'Enterprise AI Gateway | Poxiaoshi Technology',
        'description': GATEWAY_DESC_EN,
        'h1': 'Enterprise AI Gateway: Multiple Upstreams Behind One Compatible Endpoint',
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
        'title': 'Government & Enterprise AI Training & Inference | Poxiaoshi Technology',
        'description': GOV_DESC_EN,
        'h1': 'Government & Enterprise AI: Workloads, Inference & Quotas on One Control Plane',
        'crumb_name': 'Gov & Enterprise Training & Inference',
        'markup': gov_page_en,
        'trail': [('Home', seo.SITE_URL + '/en/'),
                  ('Solutions', seo.abs_url('en/solutions/')),
                  ('Gov & Enterprise Training & Inference', None)],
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
    if esc(spec['description']) not in main_html:
        miss('description 不在可见正文里')
    if ('aria-label="%s"' % crumb_aria) not in main_html:
        miss('缺少可见面包屑')
    if esc(spec['crumb_name']) not in main_html:
        miss('面包屑当前页名称不可见')
    for href in re.findall(r'href="([^"]+)"', main_html):
        if href not in allowed:
            miss('正文链接不在白名单: ' + href)
    for banned in ('价值是', '赋能', '抓手', '充值', '扣费', '余额', 'top-up', 'recharge'):
        if banned in main_html.lower():
            miss('禁用词: ' + banned)
    if lang == 'zh' and re.search(r'不是.{0,40}而是', main_html):
        miss('出现「不是…而是…」')
    if lang == 'en' and _CJK.search(main_html):
        miss('English solutions <main> contains Chinese characters')
    if upstream_brand(doc):
        miss('上游品牌名')
    for leaked in ('edu-university', 'energy-makinu', 'gov-datacenter', '环比 +12%', '1.24 P'):
        if leaked in main_html:
            miss('带进了首页示意数据: ' + leaked)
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
