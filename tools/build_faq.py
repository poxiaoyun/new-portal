#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成中英文 /faq/ 与 /en/faq/ —— 十条产品定义问答 + FAQPage JSON-LD。"""

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seo  # noqa: E402
from portal_page import Ctx, derive, esc, ext, finish_many, overline, upstream_brand  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CSS = 'faq.css'
_CJK = re.compile(r'[\u4e00-\u9fff]')

TITLE = '常见问题 | 破晓石科技'
DESCRIPTION = ('十条产品定义问答，复述晓石云已公开的 Rune、Moha、AIRouter、BOSS、'
               'XCMP 与 Rune Harness 口径。')

TITLE_EN = 'Product FAQ | Poxiaoshi Technology'
DESCRIPTION_EN = ('Ten citeable product definitions covering Poxiaoshi Technology\'s Rune, '
                  'Moha, AIRouter, BOSS, XCMP, and planned Rune Harness architecture.')

FAQ = (
    ('faq-matrix',
     '晓石云的产品矩阵覆盖哪些场景？',
     '晓石云的产品矩阵由四大核心板块组成：Rune 承载 AI 训推，Moha 沉淀模型与数据资产，'
     'AIRouter 做 AI 聚合网关，BOSS 面向智算中心运营方提供租户、配额与计量管理；'
     'XCMP 为四大板块提供多云资源底座，并共同向 Rune Harness 云智算内核演进。',
     (('/solutions/', '按场景查看'), ('/', '回到首页'))),
    ('faq-rune',
     'Rune 是什么？',
     'Rune 是晓石云的多租户 AI 训推平台控制面：训练任务、推理服务与算力配额在同一处编排，'
     '可接入集群、隔离工作空间、定义资源规格、下发配额，并把模型服务注册到网关；'
     '下层基于 Kubernetes，支持私有化与离线交付。',
     (('/products/rune/', 'Rune 产品页'),
      ('/solutions/gov-ai-training-inference/', '政务与行业训推'))),
    ('faq-moha',
     'Moha 是什么？',
     'Moha 是晓石云的私有化数字资产仓：模型、数据集、镜像与 Space 共用一个元数据面，'
     '版本采用 Git 语义，大文件走 LFS，镜像兼容 OCI，需要保密的上传可加密入库，'
     '资产可检索、可追溯。',
     (('/products/moha/', 'Moha 产品页'),)),
    ('faq-airouter',
     'AIRouter 是什么？',
     'AIRouter 是晓石云的 AI 聚合网关：一个入口接入集群内自建推理服务与公有云模型，'
     '调用方可用 OpenAI 或 Claude 风格接口，网关负责认证、审核、选路与限额，'
     '并保留每一次调用的用量与审计记录；控制面管配置与落库，数据面只管转发。',
     (('/products/ai-router/', 'AIRouter 产品页'),
      ('/solutions/enterprise-ai-gateway/', '企业级 AI 网关'))),
    ('faq-boss',
     'BOSS 面向谁？做什么？',
     'BOSS 面向智算中心与平台的运营方：租户开户与授权、算力配额分配、'
     'GPU 时长与存储计量、按月出账与运营报表，在同一控制台完成；'
     '它汇总风险待办、容量水位、网关质量等值班视图，不重建 Rune、Moha、AIRouter 各自的业务事实。',
     (('/products/boss/', 'BOSS 产品页'),
      ('/solutions/compute-center-ops/', '智算中心运营'))),
    ('faq-xcmp',
     'XCMP 在产品体系里起什么作用？',
     'XCMP 是晓石云的多云资源管理底座，可识别并接入 Kubernetes、vCenter、OpenStack、'
     '华为云等平台，向下承接多云资源，向上支撑 Rune、Moha、AIRouter、BOSS，'
     '并参与向 Rune Harness 云智算内核的演进。',
     (('/products/rune/', 'Rune 产品页'),)),
    ('faq-harness',
     'Rune Harness 云智算内核是什么？',
     'Rune Harness 是晓石云正在规划的平台级智能操作内核，由 Tenant Harness 与 '
     'BOSS Harness 两个隔离安全域组成，统一会话、资源发现、诊断、变更计划、审批与执行追踪；'
     '它不重建各领域事实，也不持有底层长期凭据，写操作一律走 Plan → Approval → Apply。',
     (('/#faq-harness', '首页上的同一问'),)),
    ('faq-integration',
     '能否对接现有云平台与开发框架？',
     '可以。AIRouter 兼容 OpenAI 等主流接口协议，替换 base URL 即可接入；'
     'XCMP 可自动识别并接入 Kubernetes、vCenter、OpenStack、华为云等；'
     'Rune 兼容主流训练框架与 Transformer 生态，并提供集成 IDE 与桌面仿真环境。',
     (('/products/ai-router/', 'AIRouter 产品页'),
      ('/products/rune/', 'Rune 产品页'))),
    ('faq-delivery',
     '晓石云与常见公有云方案有何交付差异？',
     '晓石云以云原生为统一基座，自研 KubeGems 等开源项目，平台全栈采用 Golang，'
     '兼容国产服务器、操作系统与算力芯片，可完全私有化交付。',
     (('/about', '公司简介'), ('/contact', '预约演示'))),
    ('faq-trial',
     '如何获取产品与试用？',
     'Rune、Moha、AIRouter 与 BOSS 均已提供商业版，XCMP 云管理能力随平台交付；'
     '可通过官网联系页预约演示，团队会在一个工作日内联系，并安排交流。'
     '入口：https://www.poxiaoshi.cn/contact/',
     (('/contact', '联系页'),)),
)

FAQ_EN = (
    ('faq-matrix',
     'What scenarios does Poxiaoshi Technology\'s product suite cover?',
     'Poxiaoshi Technology\'s suite consists of four core modules: Rune for AI training and inference, '
     'Moha for private model and dataset asset governance, AIRouter for unified AI gateway routing, '
     'and BOSS for AI compute center tenant, quota, and metering operations—supported by the XCMP multi-cloud substrate and evolving toward the planned Rune Harness Cloud AI Core.',
     (('/en/solutions/', 'Browse by Scenario'), ('/en/', 'Back to Home'))),
    ('faq-rune',
     'What is Rune?',
     'Rune is Poxiaoshi Technology\'s multi-tenant AI training and inference control plane: '
     'it onboards Kubernetes clusters, isolates tenant workspaces, defines accelerator flavors, enforces quotas, '
     'and registers online inference services directly to AIRouter, with full support for on-premises and air-gapped delivery.',
     (('/en/products/rune/', 'Rune Product Page'),
      ('/en/solutions/gov-ai-training-inference/', 'Gov & Enterprise AI'))),
    ('faq-moha',
     'What is Moha?',
     'Moha is Poxiaoshi Technology\'s private AI asset registry: models, datasets, container images, and interactive Spaces '
     'share a unified metadata plane with Git revision semantics, direct LFS object storage, OCI registry compatibility, '
     'and envelope encryption at rest for searchable, auditable lineage.',
     (('/en/products/moha/', 'Moha Product Page'),)),
    ('faq-airouter',
     'What is AIRouter?',
     'AIRouter is Poxiaoshi Technology\'s enterprise AI aggregation gateway: a single endpoint connecting self-hosted cluster inference '
     'and external cloud LLMs via OpenAI- and Claude-compatible protocols, handling authentication, content moderation, policy routing, '
     'rate limits, and per-call token auditing across a decoupled control plane and data plane.',
     (('/en/products/ai-router/', 'AIRouter Product Page'),
      ('/en/solutions/enterprise-ai-gateway/', 'Enterprise AI Gateway'))),
    ('faq-boss',
     'Who is BOSS built for and what does it do?',
     'BOSS is built for AI compute center and platform operators: tenant onboarding, RBAC authorization, accelerator quota allocation, '
     'GPU-hour and storage metering, and monthly operational statements run in one console—aggregating risk items, capacity watermarks, '
     'and gateway telemetry without duplicating domain records owned by Rune, Moha, or AIRouter.',
     (('/en/products/boss/', 'BOSS Product Page'),
      ('/en/solutions/compute-center-ops/', 'Compute Center Operations'))),
    ('faq-xcmp',
     'What role does XCMP play in the product architecture?',
     'XCMP is Poxiaoshi Technology\'s multi-cloud resource management foundation, discovering and integrating Kubernetes, VMware vCenter, '
     'OpenStack, and Huawei Cloud clusters beneath Rune, Moha, AIRouter, and BOSS as part of the evolution toward Rune Harness.',
     (('/en/products/rune/', 'Rune Product Page'),)),
    ('faq-harness',
     'What is the Rune Harness Cloud AI Core?',
     'Rune Harness is Poxiaoshi Technology\'s planned intelligent platform operating core, separated into isolated Tenant Harness and '
     'BOSS Harness security domains to unify sessions, resource discovery, diagnostics, change plans, approvals, and execution tracking; '
     'every mutating action follows Plan → Approval → Apply without duplicating domain state or storing long-lived underlying credentials.',
     (('/en/#faq-harness', 'Same Question on Home'),)),
    ('faq-integration',
     'Can the platform integrate with existing cloud clusters and ML frameworks?',
     'Yes. AIRouter speaks OpenAI-compatible protocols so applications connect by updating their base URL; '
     'XCMP integrates existing Kubernetes, vCenter, OpenStack, and Huawei Cloud environments; '
     'Rune supports PyTorch, vLLM, SGLang, Transformers, and browser-integrated development environments.',
     (('/en/products/ai-router/', 'AIRouter Product Page'),
      ('/en/products/rune/', 'Rune Product Page'))),
    ('faq-delivery',
     'How does Poxiaoshi differ from public-cloud-only AI solutions?',
     'Engineered end-to-end in Golang on a cloud-native Kubernetes foundation with open-source KubeGems heritage, '
     'the entire stack runs natively across domestic and international servers, operating systems, and AI chips with 100% on-premises air-gapped delivery.',
     (('/en/about/', 'About Us'), ('/en/contact/', 'Book a Demo'))),
    ('faq-trial',
     'How can we request a demo or evaluate the platform?',
     'Commercial editions of Rune, Moha, AIRouter, and BOSS are available today with XCMP multi-cloud capabilities included. '
     'Submit a request on our contact page and our engineering team will respond within one business day: https://www.poxiaoshi.cn/en/contact/',
     (('/en/contact/', 'Contact Page'),)),
)


def item(anchor, question, answer, links):
    related = ''.join(
        '<a href="%s"%s>%s</a>' % (href, ext(href), esc(label))
        for href, label in links)
    return (
        '<li id="%s" class="tf-faqpage-item scroll-mt-[132px]">'
        '<h2 class="tf-faqpage-q">%s</h2>'
        '<p class="tf-faqpage-a">%s</p>'
        '<p class="tf-faqpage-more">%s</p>'
        '</li>' % (esc(anchor), esc(question), esc(answer), related))


def main_markup(faq_rows, desc, lang='zh'):
    items = ''.join(item(*row) for row in faq_rows)
    if lang == 'en':
        crumb_aria, home_href, home_lbl, cur_lbl = 'Breadcrumb', '/en/', 'Home', 'FAQ'
        h1 = 'Ten Citeable Product Definitions'
    else:
        crumb_aria, home_href, home_lbl, cur_lbl = '面包屑', '/', '首页', '常见问题'
        h1 = '产品定义，十条可以单独引用'
    return (
        ('<div class="tf-faqpage">'
         '<section class="tf-section scroll-mt-[132px] text-white '
         'tf-motion-section is-motion-visible" style="--tf-motion-order: 0;">'
         '<div class="tf-section-inner tf-section-frame">'
         '<header class="tf-faqpage-hero">'
         '<nav class="tf-faqpage-crumb" aria-label="%s">'
         '<a href="%s">%s</a><span aria-hidden="true">/</span><span>%s</span>'
         '</nav>'
         + overline('FAQ_') +
         '<h1 class="tf-section-title mt-5">%s</h1>'
         '<p class="tf-section-copy">%s</p>'
         '</header>'
         '<ol class="tf-faqpage-list">%s</ol>'
         '</div></section></div>')
        % (crumb_aria, home_href, home_lbl, cur_lbl, h1, esc(desc), items))


def guards(ctx, doc, faq_rows, desc, lang='zh'):
    def miss(msg):
        ctx.miss.append('faq (%s): %s' % (lang, msg))

    if doc.count('<h1') != 1:
        miss('应有且仅有一个 h1')
    if esc(desc) not in doc:
        miss('导语不在页面上')
    if '<div class="tf-section-inner tf-section-frame">' not in doc.split('<main', 1)[-1]:
        miss('FAQ 未放进全站 section 栏')
    ids = re.findall(r'<li id="([^"]+)" class="tf-faqpage-item[^"]*">', doc)
    if ids != [row[0] for row in faq_rows]:
        miss('锚点顺序不对: %s' % ids)
    for anchor, question, answer, links in faq_rows:
        if '<h2 class="tf-faqpage-q">%s</h2>' % esc(question) not in doc:
            miss('问题不可见: ' + question)
        if '<p class="tf-faqpage-a">%s</p>' % esc(answer) not in doc:
            miss('答案不可见: ' + anchor)
        for href, label in links:
            a_html = '<a href="%s"%s>%s</a>' % (href, ext(href), esc(label))
            if a_html not in doc:
                miss('相关链接不对: %s -> %s' % (label, href))
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', doc, re.S)
    if not m:
        miss('缺少 JSON-LD')
    else:
        data = json.loads(m.group(1))
        types = [e.get('@type') for e in data.get('@graph', [])]
        if types != ['WebPage', 'FAQPage', 'BreadcrumbList']:
            miss('@graph=%s' % types)
        entity = next(e for e in data['@graph'] if e.get('@type') == 'FAQPage')
        got = [(q['name'], q['acceptedAnswer']['text'], q['@id'].split('#', 1)[1])
               for q in entity['mainEntity']]
        want = [(q, a, anchor) for anchor, q, a, _links in faq_rows]
        if got != want:
            miss('JSON-LD 与 FAQ 元组不一致')
    main = doc.split('<main', 1)[-1].split('</main>', 1)[0]
    if lang == 'zh':
        for banned in ('价值是', '赋能', '抓手'):
            if banned in doc.split('<footer', 1)[0]:
                miss('禁用词: ' + banned)
        if re.search(r'不是.{0,40}而是', main):
            miss('出现「不是…而是…」')
        if 'Rune Harness' in main and main.count('正在规划') < 1:
            miss('提到 Rune Harness 时必须写明正在规划')
    else:
        if _CJK.search(main):
            miss('English FAQ <main> contains Chinese characters')
        if 'Rune Harness' in main and 'planned' not in main.lower():
            miss('English FAQ mentioning Rune Harness must state it is planned')
    if upstream_brand(doc):
        miss('上游品牌名')


def main():
    ctx = Ctx()
    if [r[0] for r in FAQ] != [r[0] for r in FAQ_EN]:
        ctx.miss.append('FAQ zh/en anchor IDs do not match 1:1')
    pages = []
    home_len = home_md5 = 0

    for lang, out_rel, depth, title, desc, rows, trail in (
        ('zh', 'faq/index.html', 1, TITLE, DESCRIPTION, FAQ,
         [('首页', seo.SITE_URL + '/'), ('常见问题', None)]),
        ('en', 'en/faq/index.html', 2, TITLE_EN, DESCRIPTION_EN, FAQ_EN,
         [('Home', seo.SITE_URL + '/en/'), ('FAQ', None)]),
    ):
        url = seo.page_url(out_rel)
        markup = main_markup(rows, desc, lang=lang)
        doc, home, md5 = derive(
            ctx,
            out_rel=out_rel,
            title=title,
            description=desc,
            extra_css=CSS,
            main_markup=markup,
            active_group=None,
            main_label='main body -> FAQ (%s)' % lang,
            nav_label='nav active state -> none (%s)' % lang,
            depth=depth,
            lang=lang,
            seo_extra=dict(
                extra_jsonld=(
                    seo.faq_page([(q, a, anchor) for anchor, q, a, _l in rows], url),
                    seo.breadcrumb(trail),
                ),
            ),
        )
        if not home_len:
            home_len, home_md5 = len(home), md5
        guards(ctx, doc, rows, desc, lang=lang)
        pages.append((os.path.join(ROOT, out_rel), out_rel, doc))

    finish_many(ctx, pages, home_len, home_md5, extra_lines=['faq: zh + en'])


if __name__ == '__main__':
    sys.stdout.reconfigure(line_buffering=True)
    main()
