#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""全站 SEO 与双语 / GEO 资产的单一真源：canonical / hreflang / og / twitter / JSON-LD / AI 爬虫。

谁在用
------
    tools/reshape_home.py   stage_seo()     中文首页 head 注入这一块
    tools/build_home_en.py  stage_seo()     英文首页 head 注入这一块
    tools/portal_page.py    derive()        中英文内容页按页整块替换
    tools/build_seo.py                      robots.txt / sitemap.xml / llms.txt / llms-full.txt
    tools/qa/seo.py                         产物静态体检
"""

import html
import json
import os
import re

# --------------------------------------------------------------- 站点身份
SITE_URL = (os.environ.get('SITE_URL') or 'https://www.poxiaoshi.cn').rstrip('/')

SITE_NAME = '破晓石科技'
SITE_NAME_EN = 'Poxiaoshi Technology'
COMPANY_LEGAL = '成都破晓石科技有限公司'
COMPANY_LEGAL_EN = 'Chengdu Poxiaoshi Technology Co., Ltd.'
LOCALE = 'zh_CN'
LOCALE_EN = 'en_US'
LOCALE_HTML = 'zh-CN'
LOCALE_HTML_EN = 'en'
CONTACT_EMAIL = 'support@xiaoshiai.cn'
ADDRESS = {
    'region': '四川省',
    'locality': '成都市',
    'street': '高新区银泰悦坊17号楼9层',
}
ADDRESS_EN = {
    'region': 'Sichuan',
    'locality': 'Chengdu',
    'street': '9F, Building 17, Yintaicheng Yuefang, Chengdu High-tech Zone',
}

# 权威外部实体图谱关联（Organization.sameAs）
SAME_AS = (
    'https://docs.poxiaoshi.cn',
    'https://github.com/poxiaoyun',
    'https://github.com/kubegems',
    'https://www.kubegems.io/',
)

KNOWS_ABOUT = (
    'AI Compute Infrastructure',
    'Kubernetes AI Training and Inference Platform',
    'Heterogeneous GPU and Domestic NPU Cluster Operations',
    'Private AI Model and Dataset Registry',
    'Enterprise LLM Gateway and Token Metering',
    'Multi-Cloud Resource Management',
)

# og 图。1200x630 是各平台通用的 1.91:1；由 tools/gen_og.py 渲染，产物入库。
DEFAULT_OG_IMAGE = 'assets/img/og-default.png'
DEFAULT_OG_IMAGE_EN = 'assets/img/og/og-default-en.png'
OG_IMAGE_W, OG_IMAGE_H = 1200, 630
ORG_LOGO = 'assets/img/icon-512.png'

# 分隔标记。derive() 靠它整块换、chrome_fingerprint() 靠它整块剥。
SEO_START = '<!--tf-seo:start-->'
SEO_END = '<!--tf-seo:end-->'
SEO_BLOCK_RE = re.compile(re.escape(SEO_START) + r'.*?' + re.escape(SEO_END), re.S)

ROBOTS_INDEX = ('index, follow, max-image-preview:large, '
                'max-snippet:-1, max-video-preview:-1')
ROBOTS_NOINDEX = 'noindex, follow'

# GEO：AI 爬虫分「检索/引文」与「模型训练」两类，规则分开声明。
AI_SEARCH_BOTS = (
    'OAI-SearchBot',
    'ChatGPT-User',
    'PerplexityBot',
    'Perplexity-User',
    'Claude-SearchBot',
    'Claude-User',
    'Googlebot',
    'Bingbot',
    'Applebot',
    'DuckAssistBot',
    'MistralAI-User',
    'Meta-ExternalFetcher',
)
AI_TRAIN_BOTS = (
    'Google-Extended',
    'CCBot',
    'GPTBot',
    'ClaudeBot',
    'Applebot-Extended',
    'Bytespider',
    'Meta-ExternalAgent',
)

THEME_COLOR = '#0d0e10'

# JSON-LD 跨页共享实体 @id（中英文共用同一主体与站点图谱节点）
ORG_ID = SITE_URL + '/#organization'
SITE_ID = SITE_URL + '/#website'


# ------------------------------------------------------------------- 小工具
def esc(text):
    return html.escape(str(text), quote=True)


def abs_url(path):
    return SITE_URL + '/' + str(path).lstrip('/')


def norm_rel(out_rel):
    return str(out_rel).replace(os.sep, '/').lstrip('./')


def lang_of(out_rel):
    rel = norm_rel(out_rel)
    return 'en' if (rel == 'en/index.html' or rel.startswith('en/')) else 'zh'


def site_name(lang='zh'):
    return SITE_NAME_EN if lang == 'en' else SITE_NAME


def locale_og(lang='zh'):
    return LOCALE_EN if lang == 'en' else LOCALE


def locale_html(lang='zh'):
    return LOCALE_HTML_EN if lang == 'en' else LOCALE_HTML


def default_og_image(lang='zh'):
    if lang == 'en' and os.path.exists(os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            DEFAULT_OG_IMAGE_EN)):
        return DEFAULT_OG_IMAGE_EN
    return DEFAULT_OG_IMAGE


def page_url(out_rel):
    """产物相对路径 -> 规范 URL。404 返回 None。"""
    out_rel = norm_rel(out_rel)
    if out_rel == '404.html':
        return None
    if out_rel == 'index.html':
        return SITE_URL + '/'
    if out_rel.endswith('/index.html'):
        return abs_url(out_rel[:-len('index.html')])
    return abs_url(out_rel)


def zh_en_pair_rels(out_rel):
    """返回 (zh_out_rel, en_out_rel)。404 返回 None。"""
    rel = norm_rel(out_rel)
    if rel == '404.html':
        return None
    if rel == 'index.html' or rel == 'en/index.html':
        return ('index.html', 'en/index.html')
    if rel.startswith('en/'):
        return (rel[len('en/'):], rel)
    return (rel, 'en/' + rel)


def counterpart_rel(out_rel):
    """当前页对应的另一语种产物路径。"""
    rel = norm_rel(out_rel)
    if rel == '404.html':
        return 'en/index.html'
    pair = zh_en_pair_rels(rel)
    return pair[0] if lang_of(rel) == 'en' else pair[1]


def rel_to_href(out_rel):
    """产物路径 -> 站内根相对 href（以 `/` 开头并以 `/` 结尾）。"""
    rel = norm_rel(out_rel)
    if rel == 'index.html':
        return '/'
    if rel.endswith('/index.html'):
        return '/' + rel[:-len('index.html')]
    return '/' + rel


def alt_href(out_rel):
    """当前页语言切换按钮应指向的站内根相对 href。"""
    return rel_to_href(counterpart_rel(out_rel))


def hreflang_urls(out_rel):
    """返回 [('zh-CN', zh_url), ('en', en_url), ('x-default', en_url)]；404 返回 ()。

    x-default 指向英文页：中文用户命中 zh-CN，未匹配到的其他国际语种回落到英文版。
    中英两页输出完全相同的三元组，满足双向互指对称性。
    """
    pair = zh_en_pair_rels(out_rel)
    if not pair:
        return ()
    zh_url = page_url(pair[0])
    en_url = page_url(pair[1])
    return (
        ('zh-CN', zh_url),
        ('en', en_url),
        ('x-default', en_url),
    )


def rel_from_url(url):
    """从规范绝对 URL 反推 out_rel（供未显式传 out_rel 的调用方兜底）。"""
    if not url or not url.startswith(SITE_URL):
        return None
    tail = url[len(SITE_URL):].lstrip('/')
    if not tail:
        return 'index.html'
    if tail.endswith('/'):
        return tail + 'index.html'
    return tail


def social_title(title, lang='zh'):
    for name in (SITE_NAME, SITE_NAME_EN):
        suffix = ' | ' + name
        if title.endswith(suffix):
            return title[:-len(suffix)]
    return title


def og_image(prefix, slug, lang='zh'):
    """某一页专属 og 图的站内路径。英文若存在独立渲染卡则优先使用，否则复用同 slug 卡。"""
    if lang == 'en':
        en_rel = 'assets/img/og/%s-en-%s.png' % (prefix, slug)
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        if os.path.exists(os.path.join(root, en_rel)):
            return en_rel
    return 'assets/img/og/%s-%s.png' % (prefix, slug)


def clamp(text, limit):
    text = re.sub(r'\s+', ' ', str(text)).strip()
    return text if len(text) <= limit else text[:limit - 1].rstrip() + '…'


_MIME = {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
         '.webp': 'image/webp', '.gif': 'image/gif', '.avif': 'image/avif'}


def image_mime(path):
    return _MIME.get(os.path.splitext(str(path))[1].lower(), 'image/png')


def jsonld_dump(obj):
    raw = json.dumps(obj, ensure_ascii=False, separators=(',', ':'))
    return raw.replace('<', '\\u003c')


def _iso_datetime(date_iso):
    if not date_iso:
        return None
    date_iso = date_iso.strip()
    if re.match(r'^\d{4}-\d{2}-\d{2}$', date_iso):
        return date_iso + 'T00:00:00+08:00'
    return date_iso


# ------------------------------------------------------------ JSON-LD 实体
def organization(lang='zh'):
    addr = ADDRESS_EN if lang == 'en' else ADDRESS
    return {
        '@type': 'Organization',
        '@id': ORG_ID,
        'name': COMPANY_LEGAL_EN if lang == 'en' else COMPANY_LEGAL,
        'alternateName': [
            SITE_NAME,
            SITE_NAME_EN,
            COMPANY_LEGAL,
            COMPANY_LEGAL_EN,
            'Xiaoshi Cloud',
        ],
        'foundingDate': '2023',
        'url': SITE_URL + ('/en/' if lang == 'en' else '/'),
        'logo': {
            '@type': 'ImageObject',
            'url': abs_url(ORG_LOGO),
            'contentUrl': abs_url(ORG_LOGO),
            'width': 512, 'height': 512,
        },
        'email': CONTACT_EMAIL,
        'contactPoint': {
            '@type': 'ContactPoint',
            'contactType': 'sales and technical support',
            'email': CONTACT_EMAIL,
            'availableLanguage': ['zh-CN', 'en'],
        },
        'address': {
            '@type': 'PostalAddress',
            'addressCountry': 'CN',
            'addressRegion': addr['region'],
            'addressLocality': addr['locality'],
            'streetAddress': addr['street'],
        },
        'knowsAbout': list(KNOWS_ABOUT),
        'sameAs': list(SAME_AS),
    }


def website(lang='zh'):
    return {
        '@type': 'WebSite',
        '@id': SITE_ID,
        'url': SITE_URL + '/',
        'name': site_name(lang),
        'alternateName': [SITE_NAME, SITE_NAME_EN],
        'inLanguage': [LOCALE_HTML, LOCALE_HTML_EN],
        'publisher': {'@id': ORG_ID},
    }


def webpage(url, title, description, lang='zh'):
    return {
        '@type': 'WebPage',
        '@id': url + '#webpage',
        'url': url,
        'name': title,
        'description': description,
        'inLanguage': locale_html(lang),
        'isPartOf': {'@id': SITE_ID},
    }


def software_application(url, name, description, category='DeveloperApplication',
                         features=(), lang='zh'):
    """产品子页的 SoftwareApplication 实体，字段全部取自产品页可见定义。"""
    entity = {
        '@type': 'SoftwareApplication',
        '@id': url + '#software',
        'name': name,
        'description': description,
        'url': url,
        'applicationCategory': category,
        'operatingSystem': 'Linux, Kubernetes',
        'inLanguage': locale_html(lang),
        'author': {'@id': ORG_ID},
        'publisher': {'@id': ORG_ID},
    }
    if features:
        entity['featureList'] = list(features)
    return entity


def blog(url, title, description, posts=(), lang='zh'):
    entity = {
        '@type': 'Blog',
        '@id': url + '#blog',
        'url': url,
        'name': title,
        'description': description,
        'inLanguage': locale_html(lang),
        'isPartOf': {'@id': SITE_ID},
        'publisher': {'@id': ORG_ID},
    }
    if posts:
        entity['blogPost'] = [{'@type': 'BlogPosting', '@id': u + '#article', 'url': u,
                               'headline': t} for u, t in posts]
    return entity


def blog_posting(url, title, description, published, image, image_size,
                 section=None, lang='zh'):
    entity = {
        '@type': 'BlogPosting',
        '@id': url + '#article',
        'mainEntityOfPage': {'@type': 'WebPage', '@id': url + '#webpage'},
        'url': url,
        'headline': title,
        'description': description,
        'datePublished': _iso_datetime(published),
        'inLanguage': locale_html(lang),
        'author': {'@id': ORG_ID},
        'publisher': {'@id': ORG_ID},
    }
    if image:
        entity['image'] = {'@type': 'ImageObject', 'url': abs_url(image)}
        if image_size:
            entity['image']['width'], entity['image']['height'] = image_size
    if section:
        entity['articleSection'] = section
    return entity


def breadcrumb(trail):
    items = []
    for i, (name, url) in enumerate(trail, start=1):
        item = {'@type': 'ListItem', 'position': i, 'name': name}
        if url:
            item['item'] = url
        items.append(item)
    return {'@type': 'BreadcrumbList', 'itemListElement': items}


def faq_page(pairs, url):
    if not url.endswith('/'):
        url = url + '/'
    main = []
    for name, text, anchor in pairs:
        main.append({
            '@type': 'Question',
            '@id': url + '#' + anchor,
            'name': name,
            'acceptedAnswer': {'@type': 'Answer', 'text': text},
        })
    return {
        '@type': 'FAQPage',
        '@id': url + '#faqpage',
        'url': url,
        'mainEntity': main,
    }


# --------------------------------------------------------------- SEO 块本体
def seo_block(title, description, url, *, kind='webpage', image=None, image_alt=None,
              image_size=(OG_IMAGE_W, OG_IMAGE_H), og_title=None, published=None,
              section=None, noindex=False, breadcrumb_trail=None, extra_jsonld=(),
              posts=(), out_rel=None, lang=None):
    """生成一整块（含分隔标记）的 SEO + 双语 hreflang + JSON-LD 标签。"""
    resolved_rel = norm_rel(out_rel) if out_rel else rel_from_url(url)
    lang = lang or (lang_of(resolved_rel) if resolved_rel else 'zh')
    sname = site_name(lang)
    loc = locale_og(lang)
    alt_loc = LOCALE if lang == 'en' else LOCALE_EN

    lines = [SEO_START]
    add = lines.append

    def meta(attr, name, content):
        add('<meta %s="%s" content="%s">' % (attr, esc(name), esc(content)))

    if noindex:
        meta('name', 'robots', ROBOTS_NOINDEX)
    else:
        meta('name', 'robots', ROBOTS_INDEX)
        add('<link rel="canonical" href="%s">' % esc(url))
        if resolved_rel:
            for hlang, hurl in hreflang_urls(resolved_rel):
                add('<link rel="alternate" hreflang="%s" href="%s">'
                    % (esc(hlang), esc(hurl)))

    meta('name', 'theme-color', THEME_COLOR)

    image = image or default_og_image(lang)
    if not image_alt:
        if lang == 'en':
            image_alt = '%s card: %s' % (sname, clamp(social_title(title, lang), 42))
        else:
            image_alt = '%s品牌卡片：%s' % (sname, clamp(social_title(title, lang), 24))
    og = og_title or social_title(title, lang)
    desc = clamp(description, 200)

    if not noindex:
        meta('property', 'og:type', 'article' if kind == 'article' else 'website')
    meta('property', 'og:site_name', sname)
    meta('property', 'og:locale', loc)
    if not noindex:
        meta('property', 'og:locale:alternate', alt_loc)
    meta('property', 'og:title', og)
    meta('property', 'og:description', desc)
    if not noindex:
        meta('property', 'og:url', url)
    meta('property', 'og:image', abs_url(image))
    meta('property', 'og:image:type', image_mime(image))
    if image_size:
        meta('property', 'og:image:width', image_size[0])
        meta('property', 'og:image:height', image_size[1])
    meta('property', 'og:image:alt', image_alt)
    if kind == 'article' and published:
        meta('property', 'article:published_time', _iso_datetime(published))
        meta('property', 'article:author', sname)
        if section:
            meta('property', 'article:section', section)

    meta('name', 'twitter:card', 'summary_large_image')
    meta('name', 'twitter:title', og)
    meta('name', 'twitter:description', desc)
    meta('name', 'twitter:image', abs_url(image))
    meta('name', 'twitter:image:alt', image_alt)

    graph = []
    if not noindex:
        if kind == 'website':
            graph += [organization(lang), website(lang)]
        elif kind == 'blog':
            graph.append(blog(url, title, description, posts, lang=lang))
        elif kind == 'article':
            graph.append(blog_posting(url, title, description, published, image,
                                      image_size, section=section, lang=lang))
            if breadcrumb_trail:
                graph.append(breadcrumb(breadcrumb_trail))
        else:
            graph.append(webpage(url, title, description, lang=lang))
    graph += [e for e in extra_jsonld if e]
    if graph:
        add('<script type="application/ld+json">%s</script>'
            % jsonld_dump({'@context': 'https://schema.org', '@graph': graph}))

    add(SEO_END)
    return '\n'.join(lines)
