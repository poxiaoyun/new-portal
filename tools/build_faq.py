#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成中英文 /faq/ 与 /en/faq/ —— 十条面向买方选型与 GEO 引用的标准产品定义 + FAQPage JSON-LD。"""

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

TITLE = '常见问题与产品定义 | 破晓石科技'
DESCRIPTION = ('围绕晓石 Rune AI 智算平台 2.0 的四大核心模块、国产异构算力适配、'
               '内网离线与模型加密交付、算力与 Token 计量结算提供清晰选型解答。')

TITLE_EN = 'Product FAQ & Definitions | Poxiaoshi Technology'
DESCRIPTION_EN = ('Clear buyer-focused answers covering Rune AI Platform 2.0 modules, '
                  'heterogeneous GPU/NPU compatibility, air-gapped encrypted delivery, and unified compute & token billing.')

FAQ = (
    ('faq-matrix',
     '晓石 Rune AI 智算平台覆盖哪些核心业务场景？',
     '晓石 Rune AI 智算平台由四大核心模块协同组成：Rune 负责异构算力池化与大模型训推，Moha 负责私有模型与语料资产加密托管，'
     'AIRouter 提供企业级大模型聚合网关，BOSS 与独立结算中心面向智算中心运营方提供多租户配额与算力、Token 统一计量出账；'
     '底层由 XCMP 提供多云资源支撑，并向规划中的 Rune Harness 智能操作内核演进。',
     (('/solutions/', '按业务场景查看'), ('/', '回到首页'))),
    ('faq-rune',
     'Rune AI 训推平台为研发与运维团队解决什么问题？',
     'Rune 将英伟达与华为昇腾、海光、天数、平头哥等异构加速卡统一池化，支持整卡独占与 vGPU/vNPU 虚拟化切分；'
     '研发团队可在隔离工作区内通过浏览器一站式提交分布式微调、昇腾原生 PD 分离高并发推理、批量推理与节点级数据预热，并一键将服务发布至网关。',
     (('/products/rune/', 'Rune 产品页'),
      ('/solutions/gov-ai-training-inference/', '政企私有机房训推方案'))),
    ('faq-moha',
     'Moha AI 资产仓库如何保障内网模型与数据安全？',
     'Moha 统一托管模型权重、行业数据集、容器镜像与在线魔空间，支持离线环境下外部开源社区镜像同步与数据集归档恢复；'
     '针对高价值专有模型，内置国密算法与 KMS 模型加密解锁运行机制，使权重在磁盘保持密文、仅在受控内存解锁推理，做到可用不可拷。',
     (('/products/moha/', 'Moha 产品页'),)),
    ('faq-airouter',
     'AIRouter AI 聚合网关如何支撑企业应用与智能体（Agent）生产？',
     'AIRouter 将机房自建推理集群与外部公有云大模型收敛为统一的 OpenAI / Claude 标准接口，业务应用替换一行地址即可接入；'
     '运营侧提供多渠道健康探测与故障自动切流（Failover）、部门周期 Token 套餐配额、敏感词安全护栏，并实时监控首字延迟（TTFT P95）与工具调用（Tool Call）明细。',
     (('/products/ai-router/', 'AIRouter 产品页'),
      ('/solutions/enterprise-ai-gateway/', '企业级 AI 网关方案'))),
    ('faq-boss',
     'BOSS 与结算中心如何帮助智算中心实现“算力 + Token”商业化运营？',
     'BOSS 与 2.0 独立结算中心支持自定义机构 OEM 品牌门户与多身份源认证，一屏统揽多集群容量水位、网关吞吐与全局告警；'
     '管理员可按统一商品目录维护 GPU/NPU 容器实例、高速存储与大模型网关 Token 的 SKU 价格时间轴，自动汇总多租户消费账单并导出结算明细。',
     (('/products/boss/', 'BOSS 产品页'),
      ('/solutions/compute-center-ops/', '智算中心商业运营方案'))),
    ('faq-xcmp',
     'XCMP 多云底座在现有 IT 环境中起什么作用？',
     'XCMP 是破晓石科技的多云基础设施纳管底座，可自动识别并接入企业现有的 Kubernetes、VMware vCenter、OpenStack 与华为云环境，'
     '向下屏蔽多机房异构设施差异，向上为 Rune、Moha、AIRouter 与 BOSS 提供统一的集群与网络生命周期支撑。',
     (('/products/rune/', 'Rune 产品页'),)),
    ('faq-harness',
     '规划中的 Rune Harness 智能操作内核是什么定位？',
     'Rune Harness 是破晓石科技正在规划的下一代平台级智能运维与协同操控内核，划分为租户与运营两个隔离安全域，'
     '统一自然语言会话、资源发现、故障诊断与变更审批；各领域业务事实与底层凭据继续由对应子系统独立持有，所有写操作严格遵循 Plan → Approval → Apply。',
     (('/#faq-harness', '首页架构演进说明'),)),
    ('faq-integration',
     '平台已适配哪些国产 AI 芯片与主流开发框架？',
     '硬件侧已规模化验证英伟达 GPU、华为昇腾 910、海光 CPU/DCU、阿里平头哥 PPU 与天数智芯 MRC V100；'
     '软件侧原生兼容 PyTorch、vLLM、vLLM-Ascend、SGLang、Transformers 及 OpenAI / Claude 接口生态，并提供在线 Web IDE 与 SSH 容器开发环境。',
     (('/products/ai-router/', 'AIRouter 产品页'),
      ('/products/rune/', 'Rune 产品页'))),
    ('faq-delivery',
     '破晓石科技采用怎样的私有化交付与商用授权模式？',
     '平台全栈采用 Golang 自主研发，支持 100% 客户机房私有化与完全断网离线安装升级；'
     '商用授权按纳管算力规模周期订阅，支持单底座起步并按需增配功能模块，平台对客户自有算力与 Token 运营流水零抽成。',
     (('/about', '公司简介'), ('/contact', '咨询报价与方案'))),
    ('faq-trial',
     '如何预约实机演示或申请 PoC 验证？',
     '四大核心模块均已成熟商用并经过百 P 级生产智算中心验证。通过官网联系页提交您的算力卡规模或目标场景，'
     '解决方案架构师将在 1 个工作日内携实机环境与您对接：https://www.poxiaoshi.cn/contact/',
     (('/contact', '立即预约演示'),)),
)

FAQ_EN = (
    ('faq-matrix',
     'What core scenarios does the Rune AI Platform cover?',
     'Rune AI Platform 2.0 unifies four modules: Rune for heterogeneous GPU/NPU pooling and LLM training/serving, '
     'Moha for air-gapped and KMS-encrypted model/dataset governance, AIRouter for enterprise OpenAI/Claude gateway routing, '
     'and BOSS + Billing Center for OEM multi-tenant quotas and unified compute + token settlement—backed by XCMP multi-cloud infrastructure and evolving toward the planned Rune Harness core.',
     (('/en/solutions/', 'Browse by Scenario'), ('/en/', 'Back to Home'))),
    ('faq-rune',
     'What problems does Rune solve for ML engineering and cluster ops teams?',
     'Rune pools NVIDIA GPUs alongside Huawei Ascend, Hygon, Iluvatar, and T-Head accelerators with whole-card and virtualized vGPU/vNPU quotas. '
     'Teams submit distributed fine-tuning, native Ascend Prefill/Decode (PD) disaggregated inference, batch jobs, and node-level data warmup from isolated workspaces and publish services to AIRouter in one click.',
     (('/en/products/rune/', 'Rune Product Page'),
      ('/en/solutions/gov-ai-training-inference/', 'On-Prem Enterprise AI'))),
    ('faq-moha',
     'How does Moha protect proprietary models and datasets in air-gapped networks?',
     'Moha unifies models, datasets, OCI container images, and interactive Spaces with offline open-source mirror synchronization and dataset archiving. '
     'For proprietary fine-tuned weights, KMS-backed envelope encryption keeps files encrypted on disk and unlocks them strictly inside protected runtime memory.',
     (('/en/products/moha/', 'Moha Product Page'),)),
    ('faq-airouter',
     'How does AIRouter govern enterprise LLM and AI Agent traffic in production?',
     'AIRouter exposes a single OpenAI- and Claude-compatible endpoint across in-cluster inference and external cloud LLMs so apps connect by changing one base URL. '
     'Operators gain live channel probing with automatic failover, departmental periodic token quota plans, sensitive-word guardrails, and real-time TTFT P95 latency plus Agent Tool Call (TCM) analytics.',
     (('/en/products/ai-router/', 'AIRouter Product Page'),
      ('/en/solutions/enterprise-ai-gateway/', 'Enterprise AI Gateway'))),
    ('faq-boss',
     'How do BOSS and the Billing Center enable commercial compute and token operations?',
     'BOSS and the Platform 2.0 standalone Billing Center support institutional OEM white-labeling and multi-IdP SSO while overseeing multi-cluster watermarks and token throughput. '
     'Administrators manage unified SKU catalogs and versioned pricing timelines across GPU/NPU card-hours, high-speed storage, and gateway tokens for automated per-tenant settlement.',
     (('/en/products/boss/', 'BOSS Product Page'),
      ('/en/solutions/compute-center-ops/', 'Compute Center Operations'))),
    ('faq-xcmp',
     'How does XCMP integrate with existing enterprise cloud infrastructure?',
     'XCMP discovers and integrates existing Kubernetes, VMware vCenter, OpenStack, and Huawei Cloud environments beneath Rune, Moha, AIRouter, and BOSS, providing unified multi-cluster lifecycle governance.',
     (('/en/products/rune/', 'Rune Product Page'),)),
    ('faq-harness',
     'What is the roadmap role of the Rune Harness Intelligent Operating Core?',
     'Rune Harness is Poxiaoshi Technology\'s planned next-generation intelligent operations and Agent coordination core, separated into isolated Tenant and Operator security domains to unify sessions, diagnostics, and change approvals; '
     'domain records and underlying credentials remain owned by their respective subsystems while every mutating action follows Plan → Approval → Apply.',
     (('/en/#faq-harness', 'Roadmap on Home'),)),
    ('faq-integration',
     'Which GPUs/NPUs and ML frameworks are verified on the platform?',
     'Hardware verification spans NVIDIA GPUs, Huawei Ascend 910, Hygon CPU/DCU, Alibaba Cloud T-Head PPU, and Iluvatar CoreX MRC V100. '
     'Framework support includes PyTorch, vLLM, vLLM-Ascend, SGLang, Transformers, OpenAI/Claude SDKs, and browser Web IDEs with SSH container access.',
     (('/en/products/ai-router/', 'AIRouter Product Page'),
      ('/en/products/rune/', 'Rune Product Page'))),
    ('faq-delivery',
     'How is the platform licensed and delivered for private data centers?',
     'Engineered 100% in Golang for private on-premises and air-gapped offline installation, the platform is licensed via predictable compute-scale subscriptions—start with the core control plane, add modules on demand, and keep 100% of your token operating revenue.',
     (('/en/about/', 'About Us'), ('/en/contact/', 'Request Quote'))),
    ('faq-trial',
     'How can we schedule a live demo or on-premises PoC?',
     'All four modules are proven across 100+ PFLOPS production compute centers. Submit your cluster profile or target use case on our contact page and a solution architect will respond within 1 business day: https://www.poxiaoshi.cn/en/contact/',
     (('/en/contact/', 'Book a Live Demo'),)),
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
        h1 = 'Product Definitions & Buyer FAQ'
    else:
        crumb_aria, home_href, home_lbl, cur_lbl = '面包屑', '/', '首页', '常见问题'
        h1 = '平台选型与标准产品定义（十问十答）'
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
        for banned in ('价值是', '赋能', '抓手', '晓石云', '复述'):
            if banned in main:
                miss('禁用或遗留词: ' + banned)
        if re.search(r'不是.{0,40}而是', main) or re.search(r'不.{1,25}也不', main):
            miss('出现禁用对比句式')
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
