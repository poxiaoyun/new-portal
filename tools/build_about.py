#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成中英文「关于我们 / 公司简介」页：about/index.html 与 en/about/index.html。

站在政企与智算中心甲方采购信任视角展示硬核交付实力、国产芯片适配、16 项软著与 2026 最新里程碑。
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portal_page import (ARROW_S, Ctx, brand_action, code_divider, derive, esc, ext,  # noqa: E402
                         finish_many, overline, reveal, upstream_brand)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ABOUT_CSS = 'about.css'
DOCS_URL = 'https://docs.poxiaoshi.cn'
GITHUB_URL = 'https://github.com/kubegems'
_CJK = re.compile(r'[\u4e00-\u9fff]')


def board(sid, order, overline_text, title, copy, body, panel=None, split=True):
    sidebar = (
        '<div class="tf-section-sidebar">%s'
        '<h2 class="tf-section-title mt-5">%s</h2>'
        '<p class="tf-section-copy">%s</p></div>'
        % (overline(overline_text), esc(title), copy))
    if split and panel:
        inner = '<div class="tf-section-split">%s%s</div>' % (sidebar, panel)
    else:
        inner = ('<div class="tf-section-heading">%s'
                 '<h2 class="tf-section-title mt-5">%s</h2>'
                 '<p class="tf-section-copy">%s</p></div>%s'
                 % (overline(overline_text), esc(title), copy, body))
        body = ''
    return (
        '<section id="%s" class="tf-section scroll-mt-[90px] text-white tf-motion-section" '
        'style="--tf-motion-order: %d;">'
        '<div class="tf-section-inner tf-section-frame">%s%s</div></section>'
        % (sid, order, inner, body))


DATA = {
    'zh': {
        'out_rel': 'about/index.html',
        'depth': 1,
        'title_prefix': '关于我们 | ',
        'home_url': '/',
        'contact_url': '/contact',
        'company': {
            'name': '成都破晓石科技有限公司',
            'short': '破晓石科技',
            'slogan': '原生无界 · 破晓时刻',
            'address': '四川省成都市高新区银泰悦坊17号楼9层',
            'mail': 'support@xiaoshiai.cn',
            'intro': '成都破晓石科技有限公司专注于云原生基础设施与私有化 AI 智算平台的自主研发，'
                     '面向区域智算中心、运营商与政企客户交付从异构算力池化、大模型训推、加密资产治理到 Token 商业结算的建运一体软件底座。',
        },
        'hero_overline': '关于破晓石科技_',
        'hero_h1': '做跑在生产现场的智算底座',
        'btn_contact': '预约实机演示',
        'btn_products': '查看产品矩阵',
        'hero_meta': ('成都 · 高新区', '全栈 Golang 自研', '百 P 级生产交付验证'),
        'pillars_aria': '我们的工程准则',
        'pillars_head': '技术研发与交付的三条硬标准',
        'why_overline': '工程立身',
        'why_title': '从开源云原生起步，把复杂异构算力做成可靠服务。',
        'why_copy': '算力集群建好只是起点，研发好不好用、内网安不安全、月底账单算不算得清，才是决定智算项目成败的关键。我们围绕下面三条标准打磨每一代产品。',
        'pillars': [
            ('01', '建运一体，面向真实商业闭环', '同时解决技术侧“高性能训推”与运营侧“多租户计量出账”，让算力投入持续转化为可用服务与清晰收益。',
             [('研发侧', '浏览器内一站式完成微调、PD 分离高并发推理与网关接入。'),
              ('运营侧', '支持机构 OEM 品牌定制，打通算力 SKU 与网关 Token 同源结算。')]),
            ('02', '开源云原生基因与工程沉淀', '源自 KubeGems 开源容器云社区，核心架构经国内外能源、制造、高校与区域智算中心长期生产检验。',
             [('云原生', '100% 构建于标准 Kubernetes 之上，无黑盒私有绑定。'),
              ('生态协同', '持续开放开源项目、技术文档与行业联合验证实践。')]),
            ('03', '全栈自研与国产异构深度兼容', '平台全栈采用 Golang 自主研发，深度适配多厂商国产算力芯片与服务器操作系统，支持完全断网离线交付。',
             [('异构算力', '已适配英伟达及华为昇腾、海光 DCU、阿里平头哥 PPU、天数智芯。'),
              ('私有安全', '支持离线安装升级、离线开源同步及国密/KMS 模型加密运行。')]),
        ],
        'stats_aria': '交付实力与资质',
        'stats_overline': '交付实力_',
        'stats_title': '经得起生产压测与合规检验的硬指标。',
        'stats_copy': '从开源社区到跨数据中心百 P 级国产智算集群，每一项能力均在真实政企与商业运营现场完成验收。',
        'stats': [
            ('2021', '开源云原生基因', '启动 KubeGems 开源容器云架构研发，奠定大规模多集群云原生底座。'),
            ('5+', '主流算力芯片生态', '完成英伟达及华为昇腾、海光 DCU、平头哥 PPU、天数智芯全链路训推适配。'),
            ('16', '项国家版权局软著', '覆盖 AI 智算、资产仓库、聚合网关与多云运营全栈自研软件著作权。'),
            ('百 P 级', '生产智算中心交付', '成功交付四川 400 卡华为昇腾智算中心（月均百亿 Token 吞吐）及中东大型油田云项目。'),
        ],
        'team_aria': '核心创始架构团队',
        'team_overline': '核心团队',
        'team_title': '源自一线大规模云与 AI 生产现场的工程团队。',
        'team_copy': '核心架构团队拥有十余年云计算、Kubernetes 调度引擎与大规模训练推理平台研发交付经验，坚持用严谨的工程纪律替代短期概念堆砌。',
        'team': [
            ('马', '马青', '创始人 · KubeGems 发起人',
             '曾任达闼机器人云平台负责人，主导大规模云原生基础设施、AI 训推平台架构研发与重点行业交付，拥有十余年云计算与平台工程经验。'),
            ('张', '张李昆', '联合创始人 · KubeGems 首席架构师',
             '深耕云原生底层基础设施与异构算力编排方向，持有十余项技术发明专利，主导平台核心控制面与私有化高可靠交付体系设计。'),
        ],
        'hiring_copy': '我们持续招募热爱云原生、分布式推理与系统工程的研发伙伴。',
        'hiring_link': '投递简历',
        'honor_issuer': '中华人民共和国国家版权局',
        'honor_count_tpl': '<b>%d</b> 项国家版权局登记软件著作权',
        'honors_aria': '软件著作权证书',
        'honors_overline': '自主知识产权',
        'honors_title': '全栈核心组件自主研发，资质完备可核验。',
        'honors_copy': '以下 16 项核心平台软件著作权均由中华人民共和国国家版权局正式登记颁发，支撑政企信创采购与合规验收。',
        'honors': [
            ('晓石 AI 平台', '2024'),
            ('晓石容器云平台', '2024'),
            ('魔哈 AI 仓库平台', '2024'),
            ('晓石云模型服务平台', '2025'),
            ('晓石混合云管理平台', '2025'),
            ('晓石应用管理平台', '2025'),
            ('晓石云平台网关中间件', '2025'),
            ('晓石云应用实时监控插件', '2025'),
            ('晓石应用商店平台', '2025'),
            ('晓石数据库管理平台', '2025'),
            ('晓石多云运营管理平台', '2025'),
            ('晓石多租户应用运维平台', '2025'),
            ('晓石 XMOP 安卓版APP', '2025'),
            ('晓石 MPOP 安卓版APP', '2025'),
            ('晓石 XMOP 苹果版APP', '2025'),
            ('晓石 MPOP 苹果版APP', '2025'),
        ],
        'milestones_aria': '发展历程',
        'milestones_overline': '发展历程_',
        'milestones_title': '从开源容器云到百 P 级智算与 Token 运营平台。',
        'milestones_copy': '五年深耕同一条技术主线：用云原生统一异构硬件，再把算力高效转化为企业可用的模型与 Token 服务。',
        'milestones': [
            ('2021', '启动 KubeGems 开源容器云架构研发，确立多集群云原生基座。'),
            ('2023', '成都破晓石科技有限公司正式成立，聚焦企业级私有化云与 AI 底座。'),
            ('2024', '发布初代智算平台与魔哈资产仓，贯通私有化大模型开发、训练与推理全生命周期。'),
            ('2025', '出海交付伊拉克马基努大型油田生产云平台，并与海光、派兹互连等达成深度生态合作。'),
            ('2026', '发布晓石 Rune AI 智算平台 2.0，交付四川 400 卡华为昇腾智算中心并完成平头哥、天数等多款国产卡适配。'),
        ],
        'cta_h2': '需要评估您的 <strong>智算中心或私有机房方案？</strong>',
        'cta_copy': '无论异构集群选型、国产芯片适配联调还是商业化 Token 运营架构，架构师团队均可提供一对一评审。',
        'cta_links': ('产品矩阵总览', '开发者文档', 'KubeGems 开源社区'),
    },
    'en': {
        'out_rel': 'en/about/index.html',
        'depth': 2,
        'title_prefix': 'About Us | ',
        'home_url': '/en/',
        'contact_url': '/en/contact/',
        'company': {
            'name': 'Chengdu Poxiaoshi Technology Co., Ltd.',
            'short': 'Poxiaoshi Technology',
            'slogan': 'Cloud-Native Without Boundaries · Dawn of Enterprise AI',
            'address': '9F, Building 17, Yintaicheng Yuefang, Chengdu High-tech Zone, Sichuan, China',
            'mail': 'support@xiaoshiai.cn',
            'intro': 'Chengdu Poxiaoshi Technology Co., Ltd. engineers self-developed cloud-native infrastructure and private AI compute platforms—delivering turnkey software across heterogeneous GPU/NPU pooling, distributed LLM training & serving, encrypted asset vaults, and commercial token billing.',
        },
        'hero_overline': 'About Poxiaoshi Technology_',
        'hero_h1': 'Production-Proven Private AI Infrastructure',
        'btn_contact': 'Book a Live Demo',
        'btn_products': 'Explore Platform',
        'hero_meta': ('Chengdu · High-Tech Zone', '100% In-House Golang Stack', '100+ PFLOPS Field-Proven'),
        'pillars_aria': 'Engineering Principles',
        'pillars_head': 'Three Standards Guiding Every Product Release',
        'why_overline': 'Our Engineering DNA',
        'why_title': 'Born in open-source cloud-native, built to operationalize heterogeneous AI compute.',
        'why_copy': 'Powering on GPU racks is only step one—developer velocity, air-gapped IP security, and accurate monthly billing determine whether an AI infrastructure investment succeeds.',
        'pillars': [
            ('01', 'Integrated Build-and-Operate Closure', 'Solve high-concurrency LLM engineering and multi-tenant commercial billing in one unified platform.',
             [('For R&D', 'Browser workbench for fine-tuning, PD-disaggregated serving, and gateway publishing.'),
              ('For Operators', 'OEM white-labeling with unified GPU/NPU SKU and LLM token settlement.')]),
            ('02', 'Open-Source Cloud-Native Heritage', 'Rooted in the KubeGems open-source container cloud ecosystem and hardened across energy, manufacturing, university, and compute center deployments.',
             [('Kubernetes-Native', '100% standard Kubernetes foundation with zero proprietary lock-in.'),
              ('Open Ecosystem', 'Transparent documentation, open-source tooling, and joint partner certifications.')]),
            ('03', 'Full-Stack Golang & Multi-Chip Sovereignty', 'Engineered end-to-end in Golang for native compatibility across NVIDIA and domestic AI chips with air-gapped offline delivery.',
             [('Multi-Chip', 'Verified across NVIDIA, Huawei Ascend 910, Hygon DCU, T-Head PPU, and Iluvatar CoreX.'),
              ('Air-Gapped Security', 'Offline install/upgrades, air-gapped mirror sync, and KMS encrypted model execution.')]),
        ],
        'stats_aria': 'Delivery Track Record',
        'stats_overline': 'Verified Scale_',
        'stats_title': 'Hard delivery metrics proven in production data centers.',
        'stats_copy': 'From open-source Kubernetes foundations to 400-card heterogeneous AI compute centers processing tens of billions of tokens per month.',
        'stats': [
            ('2021', 'Open-Source Cloud-Native Roots', 'Initiated the KubeGems open-source container cloud architecture.'),
            ('5+', 'Verified GPU / NPU Ecosystems', 'Production adaptation across NVIDIA, Huawei Ascend, Hygon DCU, T-Head PPU, and Iluvatar CoreX.'),
            ('16', 'Registered Software Copyrights', 'Independently engineered full-stack platforms certified by the National Copyright Administration of China.'),
            ('100+ PFLOPS', 'Turnkey Cluster Deliveries', 'Delivered a 400-card Huawei Ascend center (10B+ monthly tokens) and Middle East oilfield hybrid clouds.'),
        ],
        'team_aria': 'Founding Architecture Team',
        'team_overline': 'Core Leadership',
        'team_title': 'Frontline cloud and AI infrastructure architects.',
        'team_copy': 'Our leadership team brings over a decade of hands-on Kubernetes scheduling, cloud PaaS, and large-scale LLM cluster engineering into every enterprise deployment.',
        'team': [
            ('M', 'Ma Qing', 'Founder · Creator of KubeGems',
             'Former Head of Cloud Platform at CloudMinds Robotics; over a decade leading large-scale cloud-native infrastructure, AI training/inference platforms, and mission-critical enterprise deliveries.'),
            ('Z', 'Zhang Likun', 'Co-Founder · Chief Architect of KubeGems',
             'Distributed systems and heterogeneous compute specialist holding multiple patents, leading core control-plane architecture and air-gapped enterprise delivery engineering.'),
        ],
        'hiring_copy': 'We are hiring systems engineers passionate about Kubernetes, distributed LLM inference, and AI infrastructure. ',
        'hiring_link': 'Send Resume',
        'honor_issuer': 'National Copyright Administration of China',
        'honor_count_tpl': '<b>%d</b> Official Registered Software Copyrights',
        'honors_aria': 'Registered Software Copyrights',
        'honors_overline': 'Intellectual Property',
        'honors_title': '100% self-developed core stack with verifiable IP credentials.',
        'honors_copy': 'All 16 platform software copyrights below are officially registered with the National Copyright Administration of China.',
        'honors': [
            ('Xiaoshi AI Compute Platform', '2024'),
            ('Xiaoshi Container Cloud Platform', '2024'),
            ('Moha AI Asset Registry Platform', '2024'),
            ('Xiaoshi Cloud Model Serving Platform', '2025'),
            ('Xiaoshi Hybrid Cloud Management Platform', '2025'),
            ('Xiaoshi Application Management Platform', '2025'),
            ('Xiaoshi Cloud Gateway Middleware', '2025'),
            ('Xiaoshi Real-Time Monitoring Plugin', '2025'),
            ('Xiaoshi Application Marketplace Platform', '2025'),
            ('Xiaoshi Database Management Platform', '2025'),
            ('Xiaoshi Multi-Cloud Operations Platform', '2025'),
            ('Xiaoshi Multi-Tenant AppOps Platform', '2025'),
            ('Xiaoshi XMOP Android App', '2025'),
            ('Xiaoshi MPOP Android App', '2025'),
            ('Xiaoshi XMOP iOS App', '2025'),
            ('Xiaoshi MPOP iOS App', '2025'),
        ],
        'milestones_aria': 'Company Milestones',
        'milestones_overline': 'Milestones_',
        'milestones_title': 'From open-source container cloud to 100-PFLOPS AI & token operations.',
        'milestones_copy': 'Five years focused on one trajectory: unifying heterogeneous hardware on Kubernetes and turning raw compute into governed AI services.',
        'milestones': [
            ('2021', 'Initiated KubeGems open-source multi-cluster container cloud architecture.'),
            ('2023', 'Founded Chengdu Poxiaoshi Technology Co., Ltd. for private enterprise cloud & AI.'),
            ('2024', 'Launched first-generation Rune AI Platform and Moha private AI asset vault.'),
            ('2025', 'Delivered Iraq Majnoon Oilfield hybrid cloud & AI governance; certified with Hygon & Pads Interconnect.'),
            ('2026', 'Released Rune AI Platform 2.0; delivered 400-card Huawei Ascend center & adapted T-Head PPU and Iluvatar GPUs.'),
        ],
        'cta_h2': 'Planning an <strong>AI compute center or private LLM cluster?</strong>',
        'cta_copy': 'Schedule a one-on-one architecture review covering heterogeneous GPU/NPU sizing, air-gapped security, or commercial token billing.',
        'cta_links': ('Platform Overview', 'Developer Docs', 'KubeGems Open Source'),
    },
}


def render_page(d):
    c = d['company']
    m1, m2, m3 = d['hero_meta']
    hero_html = (
        '<section class="tf-about-hero tf-motion-section is-motion-visible px-6 '
        'md:px-8 lg:px-20" style="--tf-motion-order: 0;">'
        + reveal(
            '<div class="mx-auto flex max-w-[920px] flex-col items-center text-center">'
            + overline(d['hero_overline'])
            + '<h1 class="mt-6 max-w-[1080px] text-[3.1rem] font-semibold leading-[0.98] '
              'tracking-[-0.04em] text-white md:text-[4.65rem] lg:text-[4.55rem] '
              'lg:leading-[1.02] xl:text-[4.85rem]">'
              '<span class="block">%s</span></h1>' % esc(d['hero_h1'])
            + '<p class="mt-5 max-w-[760px] text-base leading-8 text-white/62 md:text-lg">'
            + esc(c['intro']) + '</p>'
            + '<div class="mt-7 flex flex-wrap items-center justify-center gap-3">'
            + brand_action(d['btn_contact'], d['contact_url'])
            + brand_action(d['btn_products'], d['home_url'], 'secondary')
            + '</div>'
            + '<p class="tf-about-hero-meta">'
              '<span>%s</span><i aria-hidden="true"></i>'
              '<span>%s</span><i aria-hidden="true"></i>'
              '<span>%s</span></p>' % (esc(m1), esc(m2), esc(m3))
            + '</div>', delay=0.05)
        + '</section>')

    pillar_rows = ''.join(
        '<div class="tf-about-pillar"><span class="tf-about-pillar-index">%s</span>'
        '<div><h3>%s</h3><p>%s</p><dl>%s</dl></div></div>'
        % (idx, esc(title), esc(copy),
           ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(k), esc(v)) for k, v in items))
        for idx, title, copy, items in d['pillars'])
    pillars_panel = ('<div class="tf-about-pillars" aria-label="%s">'
                     '<p class="tf-about-pillars-head">%s</p>%s</div>'
                     % (esc(d['pillars_aria']), esc(d['pillars_head']), pillar_rows))
    pillars_html = board('why', 1, d['why_overline'], d['why_title'],
                         esc(d['why_copy']), '', pillars_panel)

    stat_cells = ''.join(
        '<li class="tf-about-stat"><p class="tf-about-stat-value">%s</p>'
        '<h3>%s</h3><p class="tf-about-stat-copy">%s</p></li>' % (esc(v), esc(t), esc(cp))
        for v, t, cp in d['stats'])
    numbers_html = board('numbers', 2, d['stats_overline'], d['stats_title'],
                         esc(d['stats_copy']), '',
                         '<ol class="tf-about-stats" aria-label="%s">%s</ol>'
                         % (esc(d['stats_aria']), stat_cells))

    team_cards = ''.join(
        '<li class="tf-about-member">'
        '<span class="tf-about-member-mark" aria-hidden="true"><b>%s</b></span>'
        '<div class="tf-about-member-copy"><h3>%s</h3>'
        '<p class="tf-about-member-role">%s</p>'
        '<p class="tf-about-member-bio">%s</p></div></li>'
        % (esc(mark), esc(name), esc(role), esc(bio))
        for mark, name, role, bio in d['team'])
    hiring = (
        '<div class="tf-about-hiring">'
        '<span class="tf-about-hiring-tag"><i aria-hidden="true"></i>WE\'RE HIRING.</span>'
        '<p class="tf-about-hiring-copy">%s%s</p>'
        '<a class="tf-about-hiring-link" href="mailto:%s">%s %s</a>'
        '</div>' % (esc(d['hiring_copy']), esc(c['slogan']), c['mail'],
                    esc(d['hiring_link']), ARROW_S))
    team_html = board('team', 3, d['team_overline'], d['team_title'],
                      esc(d['team_copy']),
                      '<ul class="tf-about-team" aria-label="%s">%s</ul>%s'
                      % (esc(d['team_aria']), team_cards, hiring))

    honor_items = ''.join(
        '<li class="tf-about-honor"><span class="tf-about-honor-index">%02d</span>'
        '<h3>%s</h3><p>%s · %s</p></li>' % (i + 1, esc(name), esc(d['honor_issuer']), year)
        for i, (name, year) in enumerate(d['honors']))
    ring = ('<div class="tf-about-honors-stage" aria-hidden="true">'
            '<div class="tf-about-honors-glow"></div>'
            '<div class="tf-about-orbit"><span></span><span></span><span></span></div></div>')
    honors_body = ('%s<p class="tf-about-honors-count">%s</p>'
                   '<ul class="tf-about-honors-grid" aria-label="%s">%s</ul>'
                   % (ring, d['honor_count_tpl'] % len(d['honors']),
                      esc(d['honors_aria']), honor_items))
    honors_html = (
        '<section id="honors" class="tf-section tf-about-honors scroll-mt-[90px] '
        'text-white tf-motion-section" style="--tf-motion-order: 4;">'
        '<div class="tf-section-inner tf-section-frame">'
        '<div class="tf-section-heading">%s'
        '<h2 class="tf-section-title mt-5">%s</h2>'
        '<p class="tf-section-copy">%s</p></div>'
        '%s</div></section>'
        % (overline(d['honors_overline']), esc(d['honors_title']),
           esc(d['honors_copy']), honors_body))

    ms_nodes = ''.join(
        '<li class="tf-about-milestone"><span class="tf-about-milestone-dot" '
        'aria-hidden="true"></span><p class="tf-about-milestone-year">%s</p>'
        '<p class="tf-about-milestone-copy">%s</p></li>' % (esc(year), esc(cp))
        for year, cp in d['milestones'])
    milestones_html = board(
        'history', 5, d['milestones_overline'], d['milestones_title'],
        esc(d['milestones_copy']),
        '<div class="tf-about-milestone-track"><ol class="tf-about-milestones" '
        'aria-label="%s">%s</ol></div>' % (esc(d['milestones_aria']), ms_nodes))

    l1, l2, l3 = d['cta_links']
    closing_html = (
        '<section class="tf-contact-cta-section text-white tf-motion-section" '
        'style="--tf-motion-order: 6;">'
        '<div class="tf-contact-cta-structure" aria-hidden="true">'
        '<span class="is-crossline"></span><span class="is-bottomline"></span></div>'
        '<div class="tf-contact-cta-shell"><div class="tf-contact-cta-card">'
        '<div class="tf-contact-cta-primary">'
        '<img src="assets/img/cta-dither.webp" alt="" width="566" height="140" '
        'aria-hidden="true" loading="lazy" decoding="async">'
        '<div class="tf-contact-cta-primary-content">'
        '<h2>%s</h2>'
        '<p>%s</p>'
        + brand_action(d['btn_contact'], d['contact_url'])
        + '</div></div>'
        '<div class="tf-contact-cta-secondary">'
        '<p>%s<br>%s</p>'
        '<div class="tf-about-cta-links">'
        '<a href="%s"%s>%s %s</a>'
        '<a href="%s"%s>%s %s</a>'
        '<a href="%s"%s>%s %s</a></div>'
        '</div></div></div></section>'
    ) % (d['cta_h2'], esc(d['cta_copy']),
         esc(c['name']), esc(c['address']),
         d['home_url'], ext(d['home_url']), esc(l1), ARROW_S,
         DOCS_URL, ext(DOCS_URL), esc(l2), ARROW_S,
         GITHUB_URL, ext(GITHUB_URL), esc(l3), ARROW_S)

    divider = code_divider('https://api.poxiaoshi.cn/about', 1)
    return (hero_html + divider + pillars_html + divider + numbers_html
            + divider + team_html + divider + honors_html + divider
            + milestones_html + closing_html)


def guards(ctx, lang, d, doc, main_html):
    rel = d['out_rel']

    def miss(msg):
        ctx.miss.append('%s: %s' % (rel, msg))

    for key, want in (('pillars', 3), ('stats', 4), ('team', 2),
                      ('honors', 16), ('milestones', 5)):
        if len(d[key]) != want:
            miss('%s: %d entries, expected %d' % (key, len(d[key]), want))
    for needle, want, label in (
        ('tf-about-pillar"', 3, 'pillars'),
        ('tf-about-stat"', 4, 'stats'),
        ('tf-about-member"', 2, 'team cards'),
        ('tf-about-honor"', 16, 'honor chips'),
        ('tf-about-milestone"', 5, 'milestones'),
    ):
        if doc.count(needle) != want:
            miss('%s: got %d, want %d' % (label, doc.count(needle), want))
    for sid in ('why', 'numbers', 'team', 'honors', 'history'):
        if doc.count('id="%s"' % sid) != 1:
            miss('section id="%s" count %d' % (sid, doc.count('id="%s"' % sid)))
    order = ['tf-about-hero', 'id="why"', 'id="numbers"', 'id="team"', 'id="honors"',
             'id="history"', 'tf-contact-cta-section', 'tf-reference-footer']
    pos = [doc.find(x) for x in order]
    if -1 in pos or pos != sorted(pos):
        miss('sections are out of order')
    for leftover in ('api.example.com', 'Building AI Infrastructure', 'Loki Wong',
                     'Nia Park', 'WE ARE HIRING', 'src="assets/', '位核心创始成员'):
        if leftover in doc:
            miss('leftover / bad path: ' + leftover)
    if upstream_brand(doc):
        miss('leftover: 上游品牌名')
    if 'tf-about-honors-stage' not in doc:
        miss('the honour rings lost their clipping stage')
    got = doc.count('href="%s" class="tf-brand-action' % d['contact_url'])
    if got != 2:
        miss('contact brand-action expected 2, got %d' % got)
    if lang == 'en' and _CJK.search(main_html):
        miss('English about <main> contains Chinese characters')


def main():
    ctx = Ctx()
    pages = []
    home_len = home_md5 = 0
    for lang in ('zh', 'en'):
        d = DATA[lang]
        markup = render_page(d)
        doc, home, md5 = derive(
            ctx,
            out_rel=d['out_rel'],
            title=d['title_prefix'] + d['company']['short'],
            description=d['company']['intro'],
            extra_css=ABOUT_CSS,
            main_markup=markup,
            main_label='main body -> about (%s)' % lang,
            nav_label='nav active state -> company (%s)' % lang,
            depth=d['depth'],
            lang=lang,
        )
        if not home_len:
            home_len, home_md5 = len(home), md5
        guards(ctx, lang, d, doc, markup)
        pages.append((os.path.join(ROOT, d['out_rel']), d['out_rel'], doc))

    css_path = os.path.join(ROOT, 'assets', 'css', ABOUT_CSS)
    css_bare = (re.sub(r'/\*.*?\*/', '', open(css_path, encoding='utf-8').read(), flags=re.S)
                if os.path.exists(css_path) else '')
    if re.search(r'\.tf-about-honors\s+\.tf-section-inner\s*\{', css_bare):
        ctx.miss.append('about.css must not style .tf-section-inner directly')

    finish_many(ctx, pages, home_len, home_md5, extra_lines=['about: zh + en'])


if __name__ == '__main__':
    main()
