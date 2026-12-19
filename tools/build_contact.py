#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成中英文「联系我们」页：contact/index.html 与 en/contact/index.html。"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portal_page import (ARROW_S, Ctx, code_divider, derive, esc,  # noqa: E402
                         ext, finish_many, overline, reveal, upstream_brand)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CONTACT_CSS = 'contact.css'
_CJK = re.compile(r'[\u4e00-\u9fff]')


def _dotenv(path):
    values = {}
    if os.path.exists(path):
        for line in open(path, encoding='utf-8'):
            line = line.strip()
            if not line or line.startswith('#') or '=' not in line:
                continue
            key, value = line.split('=', 1)
            values[key.strip()] = value.strip().strip('"').strip("'")
    return values


_LOCAL = _dotenv(os.path.join(ROOT, '.env.local'))


def _credential(name, fallback=''):
    return (os.environ.get(name) or _LOCAL.get(name) or fallback).strip()


WEB3FORMS_KEY = _credential('WEB3FORMS_ACCESS_KEY',
                            'REPLACE_WITH_YOUR_WEB3FORMS_ACCESS_KEY')
TENCENT_MAP_KEY = _credential('TENCENT_MAP_KEY')
WEB3FORMS_ENDPOINT = 'https://api.web3forms.com/submit'

LAT, LNG = '30.540905', '104.05972'
MAIL = 'support@xiaoshiai.cn'
GITHUB = 'https://github.com/poxiaoyun'
GITHUB_LABEL = 'github.com/poxiaoyun'

DATA = {
    'zh': {
        'out_rel': 'contact/index.html',
        'depth': 1,
        'page_title': '预约演示与联系我们 | 破晓石科技',
        'page_desc': '联系破晓石科技解决方案架构师，预约晓石 Rune AI 智算平台 2.0 实机演示、国产算力适配方案评审或商用报价。',
        'company_name': '成都破晓石科技有限公司',
        'company_short': '破晓石科技',
        'address': '四川省成都市高新区银泰悦坊 17 号楼 9 层',
        'city_chip': '成都 · 高新区',
        'hero_overline': '预约演示与方案咨询_',
        'hero_title': '携真实生产环境，聊透您的智算方案',
        'hero_lead': '留下您的算力环境或业务场景，解决方案架构师将在 1 个工作日内携实机演示环境与您一对一沟通（支持线上方案评审、PoC 借测或线下技术交流）。',
        'fields': [
            ('contact-name', 'name', '姓名', 'text', '您的称呼', 'user'),
            ('contact-company', 'company', '企业 / 机构名称', 'text', '所在单位或项目主体名称', 'building'),
            ('contact-email', 'email', '企业或工作邮箱', 'email', 'name@company.com', 'mail'),
            ('contact-phone', 'phone', '联系电话', 'tel', '便于架构师快速与您确认演示时间', 'phone'),
        ],
        'message': ('contact-message', 'message', '场景与算力规模说明',
                    '可简述算力卡型号/规模（如昇腾/英伟达卡数）、关注方向（智算中心运营 / 私有大模型训推 / 企业 AI 网关）或期望演示时间'),
        'subject': '官网预约演示与咨询 · 破晓石科技',
        'from_name': '破晓石科技 预约与咨询',
        'submit': '提交预约与咨询',
        'aside_kicker': '响应承诺_',
        'aside_h2': '架构师直连，不走繁琐话术。',
        'aside_copy': '工作日提交后 1 个工作日内由一线解决方案架构师直接对接，可按您现有的服务器/加速卡型号针对性准备实机演示或离线 PoC 清单。',
        'addr_label': '地址',
        'visit_overline': '到访我们_',
        'visit_h2': '成都 · 高新区银泰悦坊',
        'map_aria': '破晓石科技位置地图',
        'map_open': '在腾讯地图中打开',
    },
    'en': {
        'out_rel': 'en/contact/index.html',
        'depth': 2,
        'page_title': 'Book a Demo & Contact Us | Poxiaoshi Technology',
        'page_desc': 'Schedule a live walkthrough of Rune AI Platform 2.0, request an air-gapped PoC review, or discuss commercial licensing with Poxiaoshi solution architects.',
        'company_name': 'Chengdu Poxiaoshi Technology Co., Ltd.',
        'company_short': 'Poxiaoshi Technology',
        'address': '9F, Building 17, Yintaicheng Yuefang, Chengdu High-tech Zone, Sichuan, China',
        'city_chip': 'Chengdu · High-Tech Zone',
        'hero_overline': 'Book a Live Demo_',
        'hero_title': 'See Rune AI 2.0 Live on Real Hardware',
        'hero_lead': 'Share your GPU/NPU setup or target scenario—a frontline solution architect will connect within 1 business day with a tailored live environment or air-gapped PoC plan.',
        'fields': [
            ('contact-name', 'name', 'Full Name', 'text', 'Your name', 'user'),
            ('contact-company', 'company', 'Organization', 'text', 'Company, compute center, or institution', 'building'),
            ('contact-email', 'email', 'Work Email', 'email', 'name@company.com', 'mail'),
            ('contact-phone', 'phone', 'Phone (Optional)', 'tel', '+86 / International number', 'phone'),
        ],
        'message': ('contact-message', 'message', 'Cluster Scale & Scenario',
                    'Briefly share your GPU/NPU models & card count, target scenario (Compute Center Ops / On-Prem LLM Serving / Enterprise AI Gateway), or preferred demo time'),
        'subject': 'Website Demo & Inquiry (EN) · Poxiaoshi Technology',
        'from_name': 'Poxiaoshi Technology Demo Request (EN)',
        'submit': 'Request Live Demo',
        'aside_kicker': 'Direct Engineering Response_',
        'aside_h2': 'Talk directly with solution architects.',
        'aside_copy': 'Every inquiry goes straight to our platform architecture team within 1 business day—with live multi-cluster demos or offline PoC checklists tailored to your hardware.',
        'addr_label': 'Address',
        'visit_overline': 'Visit Our Office_',
        'visit_h2': 'Chengdu · High-Tech Zone Yintaicheng',
        'map_aria': 'Poxiaoshi Technology Office Map',
        'map_open': 'Open in Tencent Maps',
    },
}

_LUCIDE_OPEN = ('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" '
                'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
                'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">')
ICONS = {
    'user': '<path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/>'
            '<circle cx="12" cy="7" r="4"/>',
    'building': '<path d="M3 21h18"/><path d="M5 21V6l7-3.5L19 6v15"/>'
                '<path d="M9.5 21v-4.5h5V21"/>',
    'mail': '<rect x="2" y="4.5" width="20" height="15" rx="2"/>'
            '<path d="m22 7-10 6L2 7"/>',
    'phone': '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 '
             '19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7 '
             '12.8 12.8 0 0 0 .7 2.8 2 2 0 0 1-.5 2.1L8.1 9.9a16 16 0 0 0 6 6l1.3-1.3'
             'a2 2 0 0 1 2.1-.4 12.8 12.8 0 0 0 2.8.7A2 2 0 0 1 22 16.9z"/>',
    'message': '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
    'pin': '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0z"/>'
           '<circle cx="12" cy="10" r="3"/>',
    'github': '<path d="M15 22v-4a4.8 4.8 0 0 0-1-3.5c3 0 6-2 6-5.5.1-1.3-.3-2.5-1-3.5'
              '.3-1.2.3-2.4 0-3.5 0 0-1 0-3 1.5a13.4 13.4 0 0 0-8 0C6 2 5 2 5 2'
              'c-.3 1.2-.3 2.4 0 3.5A5.4 5.4 0 0 0 4 9c0 3.5 3 5.5 6 5.5'
              '-.4.5-.7 1-.9 1.7-.2.6-.2 1.2-.1 1.8v4"/>'
              '<path d="M9 18c-4.5 2-5-2-7-2"/>',
}


def icon(name):
    return _LUCIDE_OPEN + ICONS[name] + '</svg>'


def _field(fid, name, label, kind, placeholder, ic):
    req = '' if 'Optional' in label else ' required'
    return ('<label for="%s">%s'
            '<input id="%s" name="%s" type="%s" aria-label="%s" '
            'placeholder="%s" autocomplete="off"%s></label>'
            % (fid, icon(ic), fid, name, kind, esc(label), esc(placeholder), req))


def render_page(d):
    chips = (
        '<div class="tf-contact-hero-chips">'
        '<a href="mailto:%s">%s%s</a>'
        '<span>%s%s</span>'
        '<a href="%s"%s>%s%s</a></div>'
        % (MAIL, icon('mail'), esc(MAIL),
           icon('pin'), esc(d['city_chip']),
           GITHUB, ext(GITHUB), icon('github'), GITHUB_LABEL))
    hero_html = (
        '<section class="tf-contact-hero tf-motion-section is-motion-visible px-6 '
        'md:px-8 lg:px-20" style="--tf-motion-order: 0;">'
        + reveal(
            '<div class="mx-auto flex max-w-[920px] flex-col items-center text-center">'
            + overline(d['hero_overline'])
            + '<h1 class="mt-6 max-w-[1080px] text-[3.1rem] font-semibold leading-[0.98] '
              'tracking-[-0.04em] text-white md:text-[4.65rem] lg:text-[4.55rem] '
              'lg:leading-[1.02] xl:text-[4.85rem]">'
              '<span class="block">' + esc(d['hero_title']) + '</span></h1>'
            + '<p class="mt-5 max-w-[760px] text-base leading-8 text-white/62 md:text-lg">'
            + esc(d['hero_lead']) + '</p>'
            + chips
            + '</div>', delay=0.05)
        + '</section>')

    fields = ''.join(_field(*f) for f in d['fields'])
    fid, name, label, placeholder = d['message']
    fields += ('<label class="tf-company-contact-message" for="%s">%s'
               '<textarea id="%s" name="%s" rows="3" aria-label="%s" '
               'placeholder="%s" required></textarea></label>'
               % (fid, icon('message'), fid, name, esc(label), esc(placeholder)))
    honeypot = ('<label class="tf-contact-honeypot" aria-hidden="true">'
                '<input type="checkbox" name="botcheck" tabindex="-1" '
                'autocomplete="off"></label>')
    form = (
        '<form class="tf-company-contact-form" action="%s" method="POST" novalidate>'
        '<input type="hidden" name="access_key" value="%s">'
        '<input type="hidden" name="subject" value="%s">'
        '<input type="hidden" name="from_name" value="%s">'
        '%s'
        '<p class="tf-company-form-error" hidden></p>'
        '<p class="tf-company-form-success" hidden></p>'
        '<button type="submit">%s %s</button>%s</form>'
        % (WEB3FORMS_ENDPOINT, WEB3FORMS_KEY, esc(d['subject']), esc(d['from_name']),
           fields, esc(d['submit']), ARROW_S, honeypot))

    channels = [
        ('Email', MAIL, 'mailto:' + MAIL, 'mail'),
        ('GitHub', GITHUB_LABEL, GITHUB, 'github'),
        (d['addr_label'], d['address'], None, 'pin'),
    ]
    items = ''
    for title, value, href, ic in channels:
        body = ('<a href="%s"%s>%s</a>' % (href, ext(href), esc(value))
                if href else '<span>%s</span>' % esc(value))
        items += ('<li>%s<div><b>%s</b>%s</div></li>' % (icon(ic), esc(title), body))

    aside = (
        '<aside class="tf-company-contact-aside">'
        '<span class="tf-company-kicker">%s</span>'
        '<h2>%s</h2>'
        '<span>%s</span>'
        '<ul class="tf-contact-channels">%s</ul></aside>'
        % (esc(d['aside_kicker']), esc(d['aside_h2']), esc(d['aside_copy']), items))

    contact_sec = (
        '<section id="reach" class="tf-company-section tf-motion-section" '
        'style="--tf-motion-order: 2;">'
        '<div class="tf-company-contact-layout">%s%s</div></section>' % (form, aside))

    fallback = (
        '<div class="tf-contact-map-fallback" hidden>'
        '<p><b>%s</b>%s</p>'
        '<a class="tf-brand-action tf-button tf-button-secondary" data-map-link '
        'href="https://map.qq.com/"%s>%s %s</a></div>'
        % (esc(d['company_name']), esc(d['address']),
           ext('https://map.qq.com/'), esc(d['map_open']), ARROW_S))
    map_sec = (
        '<section id="visit" class="tf-contact-map-section tf-motion-section" '
        'style="--tf-motion-order: 3;">'
        '<div class="tf-contact-map-head">%s'
        '<h2>%s</h2>'
        '<p>%s</p></div>'
        '<div class="tf-contact-map" id="contact-map" role="region" '
        'aria-label="%s"></div>%s</section>'
        % (overline(d['visit_overline']), esc(d['visit_h2']), esc(d['address']),
           esc(d['map_aria']), fallback))

    divider = code_divider('https://api.poxiaoshi.cn/contact', 1)
    return hero_html + divider + contact_sec + divider + map_sec


def inject_scripts(doc, ctx, depth):
    marker = '</body>'
    if marker not in doc:
        ctx.miss.append('</body> not found, cannot inject the map scripts')
        return doc
    prefix = '../' * depth
    if TENCENT_MAP_KEY:
        comment = '  /* Tencent Maps GL JS (GCJ-02), key injected at build time. */\n'
        sdk = ('<script src="https://map.qq.com/api/gljs?v=1.exp&key=%s" defer\n'
               '        onerror="window.__TF_TMAP_FAILED__=true"></script>\n' % TENCENT_MAP_KEY)
        mode = 'direct'
    else:
        comment = '  /* Tencent Maps GL JS (GCJ-02), local preview proxy mode. */\n'
        sdk = (
            '<script type="text/javascript">\n'
            '  window._TMapSecurityConfig = {\n'
            "    serviceHost: 'http://127.0.0.1:__WB_HTTP_PORT__/_TMapService/_wbt/__WB_TMAP_SECRET__'\n"
            '  };\n'
            '</script>\n'
            '<script src="https://map.qq.com/api/gljs?v=1.exp" defer\n'
            '        onerror="window.__TF_TMAP_FAILED__=true"></script>\n')
        mode = 'proxy'
    block = ('\n<script type="text/javascript">\n' + comment + '</script>\n'
             + sdk
             + '<script src="%sassets/js/contact.js" defer></script>\n' % prefix)
    doc = doc.replace(marker, block + marker, 1)
    ctx.applied['map scripts injected (%s, %sassets/js/contact.js)' % (mode, prefix)] = 1
    return doc


def guards(ctx, lang, d, doc, main_html):
    rel = d['out_rel']

    def miss(msg):
        ctx.miss.append('%s: %s' % (rel, msg))

    for fid, _n, _l, _k, _p, _i in d['fields']:
        if 'id="%s"' % fid not in doc:
            miss('form field missing: ' + fid)
    if 'id="contact-message"' not in doc:
        miss('form textarea missing: contact-message')
    if doc.count('class="tf-company-contact-form"') != 1:
        miss('expected exactly one .tf-company-contact-form')
    if 'action="%s"' % WEB3FORMS_ENDPOINT not in doc:
        miss('web3forms endpoint missing')
    if 'name="access_key" value="%s"' % WEB3FORMS_KEY not in doc:
        miss('web3forms access_key field missing')
    if 'name="botcheck"' not in doc:
        miss('web3forms honeypot (botcheck) missing')
    if doc.count('type="hidden" name=') != 3:
        miss('expected three hidden web3forms inputs')
    for slot in ('tf-company-form-success', 'tf-company-form-error'):
        if 'class="%s"' % slot not in doc:
            miss('result slot missing: ' + slot)
    for val in (MAIL, GITHUB_LABEL, d['address']):
        if esc(val) not in doc:
            miss('contact channel missing: ' + val)
    if 'id="contact-map"' not in doc or 'class="tf-contact-map-fallback"' not in doc:
        miss('map container or fallback card missing')
    if TENCENT_MAP_KEY:
        if 'key=%s' % TENCENT_MAP_KEY not in doc or '_TMapSecurityConfig' in doc:
            miss('direct map mode invalid')
    else:
        if '__WB_TMAP_SECRET__' not in doc or 'window._TMapSecurityConfig' not in doc:
            miss('proxy map mode invalid')
    for url in re.findall(r'(?:src|href)="([^"]+)"', doc):
        low = url.lower()
        for banned in ('googleapis.com/maps', 'maps.google', 'google.com/maps',
                       'openstreetmap', 'mapbox', 'leaflet', 'apple.com/maps',
                       'bing.com/maps'):
            if banned in low:
                miss('non-compliant map provider reference: ' + banned)
    order = ['tf-contact-hero', 'id="reach"', 'id="visit"', 'tf-reference-footer']
    pos = [doc.find(x) for x in order]
    if -1 in pos or pos != sorted(pos):
        miss('sections are out of order')
    for leftover in ('src="assets/', 'ant-form', 'ant-btn'):
        if leftover in doc:
            miss('leftover / bad path: ' + leftover)
    if upstream_brand(doc):
        miss('leftover: 上游品牌名')
    if lang == 'en' and _CJK.search(main_html):
        miss('English contact <main> contains Chinese characters')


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
            title=d['page_title'],
            description=d['page_desc'],
            extra_css=CONTACT_CSS,
            main_markup=markup,
            main_label='main body -> contact (%s)' % lang,
            nav_label='nav active state -> company (%s)' % lang,
            depth=d['depth'],
            lang=lang,
        )
        doc = inject_scripts(doc, ctx, d['depth'])
        if not home_len:
            home_len, home_md5 = len(home), md5
        guards(ctx, lang, d, doc, markup)
        pages.append((os.path.join(ROOT, d['out_rel']), d['out_rel'], doc))

    js = open(os.path.join(ROOT, 'assets', 'js', 'contact.js'), encoding='utf-8').read()
    if LAT not in js or LNG not in js or 'new TMap.Map(' not in js or 'contact-map' not in js:
        ctx.miss.append('contact.js lost map invariants')

    if WEB3FORMS_KEY.startswith('REPLACE_WITH_'):
        print('WARN: web3forms access_key 未注入（当前是占位符）。')
    if not TENCENT_MAP_KEY:
        print('WARN: TENCENT_MAP_KEY 未注入，地图走「代理模式」占位符。')

    finish_many(ctx, pages, home_len, home_md5, extra_lines=['contact: zh + en'])


if __name__ == '__main__':
    main()
