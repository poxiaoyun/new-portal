#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成中英文「关于我们 / 公司简介」页：about/index.html 与 en/about/index.html。"""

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


# ============================================================ 中英文数据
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
            'intro': '成都破晓石科技有限公司致力于云原生、开源产品与 AI 智算平台的自主研发。'
                     '我们为企业提供覆盖容器云、混合云、AI 智算云及 AI 能力应用的全栈解决方案。',
        },
        'hero_overline': '关于破晓石_',
        'hero_h1': '以技术驱动成长',
        'btn_contact': '联系我们',
        'btn_products': '了解产品',
        'hero_meta': ('成都 · 高新区', '云原生 · AI 智算', '私有化交付'),
        'pillars_aria': '我们的立足点',
        'pillars_head': '技术选型的三把尺子',
        'why_overline': '我们的立足点',
        'why_title': '以云原生为基座，做 AI 原生的基础设施。',
        'why_copy': '从开源容器云起步，我们把同一套底座延伸到 AI 智算、资产仓库、AI 聚合网关与运营平台。下面三件事，是我们判断每一个技术选择的尺子。',
        'pillars': [
            ('01', '使命与愿景', '以云原生为统一基座，打造面向未来的 AI 原生基础设施。',
             [('使命', '让企业以最短路径拥抱云原生与 AI。'),
              ('愿景', '成为企业数智化进程中的长期技术伙伴。')]),
            ('02', '开源生态', 'KubeGems 等自研开源项目已在多个行业落地，构建完善的社区、培训与联合创新机制。',
             [('开源', 'KubeGems 容器云平台与社区生态持续演进。'),
              ('协作', '社区、培训与联合创新机制一并开放。')]),
            ('03', '全栈自研与信创兼容', '平台全栈采用 Golang，兼容国产服务器、操作系统与算力芯片，可完全私有化交付。',
             [('自研', '从容器云到 AI 智算，核心组件全部自研。'),
              ('信创', '适配国产软硬件栈，支持离线安装与升级。')]),
        ],
        'stats_aria': '关键数字',
        'stats_overline': '关键数字_',
        'stats_title': '每一步都有据可查。',
        'stats_copy': '下面每一个数字都来自公开可核验的事实：开源项目、著作权证书、团队履历与已交付的行业项目。',
        'stats': [
            ('2021', '从开源容器云起步', '启动 KubeGems 开源容器云设计，云原生基座由此定型。'),
            ('16', '项软件著作权', '覆盖容器云、AI 智算、多云管理与运营平台，均由中华人民共和国国家版权局颁发。'),
            ('2', '位核心创始成员', '累计十余年云计算与 AI 平台建设经验，主导过多项云平台与模型训练项目。'),
            ('2025', '业务走向海外', '入局中东业务，为能源行业提供云原生 SaaS 化服务。'),
        ],
        'team_aria': '核心团队',
        'team_overline': '核心团队',
        'team_title': '一支把产品做进生产环境的团队。',
        'team_copy': '创始成员来自云平台与 AI 平台一线，既写过调度器，也陪客户跑过训练任务。我们相信长期的工程纪律，比短期的功能密度更重要。',
        'team': [
            ('马', '马青', '创始人 · KubeGems 发起人',
             '曾任达闼机器人云平台负责人，主导云平台与 AI 平台建设及模型训练项目，拥有十余年云计算经验。'),
            ('张', '张李昆', '联合创始人 · KubeGems 架构师',
             '主攻云基础设施方向，取得多项专利，擅长云原生架构与 AI 基础平台设计与落地。'),
        ],
        'hiring_copy': '我们在找愿意把复杂系统做简单的人。',
        'hiring_link': '发送简历',
        'honor_issuer': '中华人民共和国国家版权局',
        'honor_count_tpl': '<b>%d</b> 张证书',
        'honors_aria': '公司荣誉',
        'honors_overline': '公司荣誉',
        'honors_title': '认证证书由官方单位颁发。',
        'honors_copy': '我们用一组「荣誉星环」记录每一次技术与信任的跃迁：每一张证书对应一款自研平台，发行方均为中华人民共和国国家版权局。',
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
        'milestones_title': '从开源容器云，走到 AI 智算。',
        'milestones_copy': '我们没有换过赛道，只是把同一套云原生底座，一年一年往上层推。',
        'milestones': [
            ('2021', '启动 KubeGems 开源容器云设计。'),
            ('2023', '破晓石公司成立。'),
            ('2024', '推出 XPAI 智算平台，构建模型全生命周期能力。'),
            ('2025', '入局中东业务，为能源行业全面提供云原生 SaaS 化服务。'),
        ],
        'cta_h2': '想聊聊您的 <strong>云与 AI 底座？</strong>',
        'cta_copy': '从容器云到 AI 智算，我们可以先聊架构，再谈交付。',
        'cta_links': ('产品总览', '开发者文档', 'KubeGems 开源'),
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
            'intro': 'Chengdu Poxiaoshi Technology Co., Ltd. specializes in self-developed cloud-native software, open-source infrastructure, and private AI compute platforms—delivering full-stack solutions across container cloud, hybrid multi-cloud, AI compute clusters, and enterprise AI gateways.',
        },
        'hero_overline': 'About Poxiaoshi_',
        'hero_h1': 'Growth Driven by Engineering',
        'btn_contact': 'Contact Us',
        'btn_products': 'Explore Platform',
        'hero_meta': ('Chengdu · High-Tech Zone', 'Cloud-Native · AI Compute', 'On-Premises Delivery'),
        'pillars_aria': 'Our Engineering Pillars',
        'pillars_head': 'Three Yardsticks Behind Every Technical Choice',
        'why_overline': 'Our Foundation',
        'why_title': 'Built on cloud-native, engineered for AI-native infrastructure.',
        'why_copy': 'Starting from open-source container clouds, we extended the same Kubernetes foundation upward into AI compute orchestration, private asset vaults, LLM gateways, and compute center operations.',
        'pillars': [
            ('01', 'Mission & Vision', 'Build future-ready AI-native infrastructure on a unified cloud-native substrate.',
             [('Mission', 'Give enterprises the shortest path to production cloud-native and private AI.'),
              ('Vision', 'Serve as a long-term infrastructure engineering partner for digital intelligence.')]),
            ('02', 'Open-Source Ecosystem', 'KubeGems and our self-developed open-source projects run across industries with active community collaboration.',
             [('Open Source', 'Continuous evolution of the KubeGems container cloud platform and ecosystem.'),
              ('Collaboration', 'Open community governance, technical training, and joint industry innovation.')]),
            ('03', 'Full-Stack Golang & Heterogeneous Compatibility', 'Engineered end-to-end in Golang, compatible with domestic and international servers, OSes, and AI accelerators for 100% air-gapped private delivery.',
             [('Self-Developed', 'Core components built in-house from container orchestration to AI compute.'),
              ('Sovereign Stack', 'Adapts to heterogeneous hardware stacks with offline installation and upgrades.')]),
        ],
        'stats_aria': 'Key Figures',
        'stats_overline': 'Key Figures_',
        'stats_title': 'Every milestone backed by verifiable facts.',
        'stats_copy': 'Every number below comes from public, auditable records: open-source repositories, official software copyrights, founder track records, and accepted enterprise deliveries.',
        'stats': [
            ('2021', 'Open-Source Origins', 'Initiated the KubeGems open-source container cloud architecture.'),
            ('16', 'Software Copyrights', 'Issued by the National Copyright Administration of China across AI compute, multi-cloud, and operations platforms.'),
            ('2', 'Founding Architects', 'Over a decade of frontline cloud infrastructure and large-scale model training engineering.'),
            ('2025', 'International Delivery', 'Expanded into Middle East energy operations with cloud-native hybrid PaaS and AI governance.'),
        ],
        'team_aria': 'Leadership Team',
        'team_overline': 'Core Team',
        'team_title': 'Engineers who ship infrastructure into production.',
        'team_copy': 'Our founders come directly from production cloud and AI platform engineering—having built cluster schedulers and run large-scale training workloads alongside enterprise operators.',
        'team': [
            ('M', 'Ma Qing', 'Founder · Creator of KubeGems',
             'Former Head of Cloud Platform at CloudMinds Robotics; led cloud-native infrastructure, AI platform engineering, and large-scale model training with over a decade of cloud architecture experience.'),
            ('Z', 'Zhang Likun', 'Co-Founder · Chief Architect of KubeGems',
             'Cloud infrastructure specialist holding multiple technical patents, focused on Kubernetes architecture and private AI compute platform delivery.'),
        ],
        'hiring_copy': 'We are looking for engineers who turn complex distributed systems into clean products. ',
        'hiring_link': 'Send Resume',
        'honor_issuer': 'National Copyright Administration of China',
        'honor_count_tpl': '<b>%d</b> Registered Software Copyrights',
        'honors_aria': 'Registered Software Copyrights',
        'honors_overline': 'Credentials',
        'honors_title': 'Official software copyrights across the full stack.',
        'honors_copy': 'Each certificate corresponds to an independently engineered software platform registered with the National Copyright Administration of China.',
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
        'milestones_aria': 'Milestones',
        'milestones_overline': 'Milestones_',
        'milestones_title': 'From open-source container cloud to private AI compute.',
        'milestones_copy': 'One consistent cloud-native foundation, extended upward layer by layer every year.',
        'milestones': [
            ('2021', 'Launched KubeGems open-source container cloud architecture.'),
            ('2023', 'Founded Chengdu Poxiaoshi Technology Co., Ltd.'),
            ('2024', 'Released full-lifecycle private AI training and inference platform.'),
            ('2025', 'Delivered hybrid cloud and AI governance platform for Middle East energy operations.'),
        ],
        'cta_h2': 'Planning your <strong>private cloud &amp; AI substrate?</strong>',
        'cta_copy': 'From Kubernetes multi-cloud to heterogeneous GPU/NPU clusters, start with an architecture review.',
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
                      ('honors', 16), ('milestones', 4)):
        if len(d[key]) != want:
            miss('%s: %d entries, expected %d' % (key, len(d[key]), want))
    for needle, want, label in (
        ('tf-about-pillar"', 3, 'pillars'),
        ('tf-about-stat"', 4, 'stats'),
        ('tf-about-member"', 2, 'team cards'),
        ('tf-about-honor"', 16, 'honor chips'),
        ('tf-about-milestone"', 4, 'milestones'),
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
                     'Nia Park', 'WE ARE HIRING', 'src="assets/'):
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
