#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成中英文各 4 个产品子页（共 8 页）+ SoftwareApplication 结构化数据：

    /products/{rune,moha,ai-router,boss}/index.html
    /en/products/{rune,moha,ai-router,boss}/index.html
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
    'rune': ('/solutions/gov-ai-training-inference/', '政务与行业训推'),
    'moha': ('/faq/#faq-moha', 'Moha 的产品定义'),
    'ai-router': ('/solutions/enterprise-ai-gateway/', '企业级 AI 网关'),
    'boss': ('/solutions/compute-center-ops/', '智算中心运营'),
}
SCENE_EXPECT_ZH = {
    'rune': '/solutions/gov-ai-training-inference/',
    'moha': '/faq/#faq-moha',
    'ai-router': '/solutions/enterprise-ai-gateway/',
    'boss': '/solutions/compute-center-ops/',
}

SCENE_EN = {
    'rune': ('/en/solutions/gov-ai-training-inference/', 'Government & Enterprise AI'),
    'moha': ('/en/faq/#faq-moha', 'Moha Product Definition'),
    'ai-router': ('/en/solutions/enterprise-ai-gateway/', 'Enterprise AI Gateway'),
    'boss': ('/en/solutions/compute-center-ops/', 'AI Compute Center Operations'),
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

# ============================================================ 中文内容
PRODUCTS = [
    {
        'slug': 'rune',
        'name': 'Rune',
        'sub': '智算',
        'accent': 'var(--tf-rune)',
        'card': '多租户 AI 平台控制面：集群、工作空间、资源规格、配额与推理服务注册。',
        'overline': 'Rune 智算_',
        'title': '训练与推理，一套控制面管到底。',
        'lede': 'Rune 是晓石云的多租户 AI 平台控制面：接入集群、隔离工作空间、定义资源规格、'
                '下发配额，把模型服务注册到网关。上层是训练、微调、推理与应用实例，'
                '下层是 Kubernetes —— 中间不再需要一套自研的编排胶水。',
        'meta': ['K8s 原生', '多租户隔离', '私有化 / 离线交付'],
        'actions': [('联系我们', CONTACT_ZH, 'primary'),
                    ('预约演示', CONTACT_ZH, 'secondary')],
        'preview': {
            'label': 'rune · control-plane',
            'status': '运行中',
            'rows_title': '工作空间上下文',
            'rows': [('Workspace', 'ws-dev-a'), ('Flavor', 'nvidia-h100.2'), ('状态', 'Running')],
            'line': '$ rune apply -f workspace.yaml',
            'steps': [('0 1', '提交规格'), ('0 2', '选资源池'), ('0 3', '实例就绪')],
            'footer': [('集群', 'cluster-a 已连接'), ('资源池', 'h100-pool'),
                       ('配额', '8 / 20 卡')],
            'note': '界面示意：字段取自平台真实对象，数值为示意值，非实时数据。',
        },
    },
    {
        'slug': 'moha',
        'name': 'Moha',
        'sub': '资产',
        'accent': 'var(--tf-moha)',
        'card': '私有化 AI 资产仓库：模型、数据集、镜像与 Space 的统一元数据与版本治理。',
        'overline': 'Moha 资产_',
        'title': '模型、数据集与镜像，一个仓库管到底。',
        'lede': 'Moha 是私有化的 AI 资产仓库：四类仓库（模型 / 数据集 / 镜像 / Space）'
                '共用一个元数据面，版本用 Git 语义，大文件走 LFS 直连对象存储，'
                '镜像与 OCI 生态兼容，需要保密的上传即加密。',
        'meta': ['Git + LFS', 'OCI 兼容', '信封加密'],
        'actions': [('联系我们', CONTACT_ZH, 'primary'),
                    ('开发者文档', DOCS_URL, 'secondary')],
        'preview': {
            'label': 'moha · registry',
            'status': '已同步',
            'rows_title': '仓库上下文',
            'rows': [('仓库', 'demo/ocr-lora'), ('版本', 'v2.1.0'), ('体积', '142.0 GB')],
            'line': '$ moha upload model demo/ocr-lora ./ckpt',
            'steps': [('0 1', '分片上传'), ('0 2', '元数据索引'), ('0 3', '打标签发布')],
            'footer': [('类型', 'model'), ('可见性', 'internal'), ('加密', 'AES-256-CTR')],
            'note': '界面示意：字段取自 Moha 的真实模型与 CLI 参数，数值为示意值。',
        },
    },
    {
        'slug': 'ai-router',
        'name': 'AIRouter',
        'sub': 'AI聚合网关',
        'accent': 'var(--tf-airouter)',
        'card': 'AI聚合网关：协议翻译、策略路由、配额限流与用量计量，收口所有模型调用。',
        'overline': 'AIRouter · AI聚合网关_',
        'title': '多家上游，一个 OpenAI 兼容入口。',
        'lede': 'AIRouter 把集群内自建推理服务与公有云模型收成同一个入口：'
                '调用方用 OpenAI 或 Claude 风格说话，网关负责认证、审核、选路、限额，'
                '再按上游方言转发。控制面管配置与落库，数据面只管转发。',
        'meta': ['OpenAI 兼容', 'Claude 兼容', '控制面 / 数据面分离'],
        'actions': [('联系我们', CONTACT_ZH, 'primary'),
                    ('预约演示', CONTACT_ZH, 'secondary')],
        'preview': {
            'label': 'airouter · data-plane',
            'status': 'healthy',
            'rows_title': '本次请求',
            'rows': [('模型', 'deepseek-v3.2'), ('渠道', 'vllm-a100'), ('选路', 'priority')],
            'line': '$ curl -X POST /v1/chat/completions',
            'steps': [('0 1', '认证与审核'), ('0 2', '选出渠道'), ('0 3', '转发计量')],
            'footer': [('回退', '最多再试 2 条'), ('限流', 'RPM · TPM · 并发'),
                       ('用量', 'usage_id 幂等')],
            'note': '界面示意：字段取自网关真实对象与响应头，延迟为示意值。',
        },
    },
    {
        'slug': 'boss',
        'name': 'BOSS',
        'sub': '运营',
        'accent': 'var(--tf-boss)',
        'card': '智算中心运营控制台：租户、配额、网关运营、资产与审计的跨域值班视图。',
        'overline': 'BOSS 运营_',
        'title': '平台是否健康，30 秒内说得清。',
        'lede': 'BOSS 是平台的后台运营与治理面。它不重建 Rune、Moha、AIRouter 的事实，'
                '而是把它们汇总成一张值班视图：风险待办、容量水位、网关质量、'
                '资产与账号概览，以及下一步该去哪里处置。',
        'meta': ['多租户运营', '配额与计量', '值班视图'],
        'actions': [('联系我们', CONTACT_ZH, 'primary'),
                    ('预约演示', CONTACT_ZH, 'secondary')],
        'preview': {
            'label': 'boss · overview',
            'status': '巡检正常',
            'rows_title': '当班摘要',
            'rows': [('待办', '3 项待处理'), ('数据源', '5 / 10 已接入'),
                     ('容量', 'GPU 78% 已分配')],
            'line': '$ boss overview --window 24h',
            'steps': [('0 1', '看风险'), ('0 2', '看容量'), ('0 3', '看质量')],
            'footer': [('租户', '28 个在管'), ('请求', '3.8M · 24h'), ('成功率', '99.2%')],
            'note': '界面示意：字段取自平台真实对象，数值为示意值，非实时数据。',
        },
    },
]

# ============================================================ 英文内容
PRODUCTS_EN = [
    {
        'slug': 'rune',
        'name': 'Rune',
        'sub': 'AI Compute',
        'accent': 'var(--tf-rune)',
        'card': 'Multi-tenant AI control plane: clusters, workspaces, resource flavors, quotas, and inference service registration on Kubernetes.',
        'overline': 'Rune AI Compute_',
        'title': 'Training and inference, governed from one control plane.',
        'lede': 'Rune is Poxiaoshi Technology\'s multi-tenant AI control plane: onboard clusters, isolate workspaces, define resource flavors, '
                'enforce accelerator quotas, and register inference services to the gateway. Workloads run at the top while Kubernetes runs underneath—no custom orchestration glue required.',
        'meta': ['Kubernetes-Native', 'Multi-Tenant Isolation', 'On-Prem & Air-Gapped'],
        'actions': [('Contact Us', CONTACT_EN, 'primary'),
                    ('Book a Demo', CONTACT_EN, 'secondary')],
        'preview': {
            'label': 'rune · control-plane',
            'status': 'Running',
            'rows_title': 'Workspace Context',
            'rows': [('Workspace', 'ws-dev-a'), ('Flavor', 'nvidia-h100.2'), ('State', 'Running')],
            'line': '$ rune apply -f workspace.yaml',
            'steps': [('0 1', 'Select Flavor'), ('0 2', 'Bind Pool'), ('0 3', 'Instance Ready')],
            'footer': [('Cluster', 'cluster-a connected'), ('Pool', 'h100-pool'),
                       ('Quota', '8 / 20 GPUs')],
            'note': 'Illustrative UI: fields mirror real platform objects; values are sample figures.',
        },
    },
    {
        'slug': 'moha',
        'name': 'Moha',
        'sub': 'Asset Registry',
        'accent': 'var(--tf-moha)',
        'card': 'Private AI asset registry unifying metadata, Git/LFS versioning, OCI images, and envelope encryption for models, datasets, images, and Spaces.',
        'overline': 'Moha Asset Registry_',
        'title': 'Models, datasets, and images in one private vault.',
        'lede': 'Moha is an on-premises AI asset registry where four artifact types—models, datasets, container images, and Spaces—share one metadata plane, '
                'Git revision semantics, direct LFS object storage streaming, OCI registry compatibility, and automatic envelope encryption.',
        'meta': ['Git + LFS', 'OCI-Compatible', 'Envelope Encryption'],
        'actions': [('Contact Us', CONTACT_EN, 'primary'),
                    ('Developer Docs', DOCS_URL, 'secondary')],
        'preview': {
            'label': 'moha · registry',
            'status': 'Synced',
            'rows_title': 'Repository Context',
            'rows': [('Repo', 'demo/ocr-lora'), ('Tag', 'v2.1.0'), ('Size', '142.0 GB')],
            'line': '$ moha upload model demo/ocr-lora ./ckpt',
            'steps': [('0 1', 'Multipart Upload'), ('0 2', 'Metadata Index'), ('0 3', 'Tag Release')],
            'footer': [('Type', 'model'), ('Scope', 'internal'), ('Cipher', 'AES-256-CTR')],
            'note': 'Illustrative UI: fields mirror real Moha CLI and repository objects; figures are illustrative.',
        },
    },
    {
        'slug': 'ai-router',
        'name': 'AIRouter',
        'sub': 'AI Gateway',
        'accent': 'var(--tf-airouter)',
        'card': 'Enterprise AI aggregation gateway for OpenAI/Claude protocol translation, policy routing, quota rate limiting, and per-call token metering.',
        'overline': 'AIRouter · AI Gateway_',
        'title': 'Multiple upstreams, one OpenAI-compatible entry point.',
        'lede': 'AIRouter consolidates self-hosted cluster inference services and external cloud LLMs behind a single endpoint: '
                'callers speak OpenAI or Claude protocols while the gateway enforces authentication, moderation, routing, and quotas—with control plane and data plane cleanly separated.',
        'meta': ['OpenAI-Compatible', 'Claude-Compatible', 'Control / Data Plane Split'],
        'actions': [('Contact Us', CONTACT_EN, 'primary'),
                    ('Book a Demo', CONTACT_EN, 'secondary')],
        'preview': {
            'label': 'airouter · data-plane',
            'status': 'healthy',
            'rows_title': 'Request Context',
            'rows': [('Model', 'deepseek-v3.2'), ('Channel', 'vllm-a100'), ('Route', 'priority')],
            'line': '$ curl -X POST /v1/chat/completions',
            'steps': [('0 1', 'Auth & Audit'), ('0 2', 'Pick Channel'), ('0 3', 'Forward & Meter')],
            'footer': [('Failover', 'up to 2 retries'), ('Limits', 'RPM · TPM · Concurrency'),
                       ('Metering', 'idempotent usage_id')],
            'note': 'Illustrative UI: fields mirror real gateway objects and headers; latency is illustrative.',
        },
    },
    {
        'slug': 'boss',
        'name': 'BOSS',
        'sub': 'Operations',
        'accent': 'var(--tf-boss)',
        'card': 'AI compute center operations console aggregating tenant onboarding, quota watermarks, gateway quality, assets, and usage metering.',
        'overline': 'BOSS Operations_',
        'title': 'Know if your platform is healthy in under 30 seconds.',
        'lede': 'BOSS is the back-office operations and governance plane. Rather than duplicating domain records from Rune, Moha, or AIRouter, '
                'it aggregates them into one duty dashboard: risk alerts, pool capacity watermarks, gateway health, asset summaries, and direct drill-down entry points.',
        'meta': ['Multi-Tenant Ops', 'Quotas & Metering', 'Duty Overview'],
        'actions': [('Contact Us', CONTACT_EN, 'primary'),
                    ('Book a Demo', CONTACT_EN, 'secondary')],
        'preview': {
            'label': 'boss · overview',
            'status': 'Nominal',
            'rows_title': 'Shift Summary',
            'rows': [('Pending', '3 items'), ('Sources', '5 / 10 connected'),
                     ('Capacity', 'GPU 78% allocated')],
            'line': '$ boss overview --window 24h',
            'steps': [('0 1', 'Check Risks'), ('0 2', 'Check Capacity'), ('0 3', 'Check Quality')],
            'footer': [('Tenants', '28 active'), ('Calls', '3.8M · 24h'), ('Success', '99.2%')],
            'note': 'Illustrative UI: fields mirror real platform objects; values are sample figures.',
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
    for word in ('充值', '扣费', '余额', 'top-up', 'recharge'):
        if word in main_html.lower():
            miss('口径：%r 不得出现在产品页' % word)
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
