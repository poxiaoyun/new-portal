#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成中英文「公司动态」整条链路：

    content/blog/<slug>.md     -> blog/index.html + blog/<slug>/index.html
    content/blog/en/<slug>.md  -> en/blog/index.html + en/blog/<slug>/index.html
"""

import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mdrender  # noqa: E402
import seo  # noqa: E402
from portal_page import (ARROW, ARROW_S, Ctx, derive, esc, ext,  # noqa: E402
                         finish_many, match_close, upstream_brand)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT_DIR = os.path.join(ROOT, 'content', 'blog')
CONTENT_DIR_EN = os.path.join(ROOT, 'content', 'blog', 'en')
BLOG_CSS = 'blog.css'
DITHER_BG = 'assets/img/dither-bg-01.webp'
NEWS_DIR = 'assets/img/news'
DIVIDER_CODE = 'const next = await fetch("https://api.poxiaoshi.cn/blog");'
RELATED_ID = 'related-insights'
RELATED_COUNT = 2
REQUIRED_FIELDS = ('title', 'slug', 'date', 'cover', 'tag', 'summary')

POSTER_SLUGS = {'2026-11-20-iluvatar-mrc-v100', '2026-12-18-ascend-400-cards'}

_CJK = re.compile(r'[\u4e00-\u9fff]')
_LATIN = re.compile(r'[A-Za-z]+')

MONTHS_EN = ('', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
             'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec')

LOCALE_CFG = {
    'zh': {
        'list_rel': 'blog/index.html',
        'list_depth': 1,
        'detail_prefix': 'blog',
        'detail_depth': 2,
        'blog_href': '/blog',
        'blog_trail_url': seo.abs_url('/blog/'),
        'home_name': '首页',
        'home_url': seo.SITE_URL + '/',
        'site_name': seo.SITE_NAME,
        'page_title': '公司动态 | 破晓石科技',
        'page_desc': '浏览成都破晓石科技的公司动态、行业观察、技术文章与 AI 智算实践内容。',
        'kicker': '动态_',
        'heading': '公司动态',
        'lead': '了解我们的最新进展、产品发布和行业洞察。',
        'read_label': '阅读全文',
        'aria_view_prefix': '查看',
        'related_overline': '更多动态_',
        'related_heading': '继续阅读。',
        'author': seo.SITE_NAME,
    },
    'en': {
        'list_rel': 'en/blog/index.html',
        'list_depth': 2,
        'detail_prefix': 'en/blog',
        'detail_depth': 3,
        'blog_href': '/en/blog/',
        'blog_trail_url': seo.abs_url('/en/blog/'),
        'home_name': 'Home',
        'home_url': seo.SITE_URL + '/en/',
        'site_name': seo.SITE_NAME_EN,
        'page_title': 'News & Insights | Poxiaoshi Technology',
        'page_desc': 'Company updates, hardware adaptation reports, delivery case studies, and private AI infrastructure insights from Poxiaoshi Technology.',
        'kicker': 'Updates_',
        'heading': 'News & Insights',
        'lead': 'Explore our latest product releases, hardware adaptations, and field delivery stories.',
        'read_label': 'Read full story',
        'aria_view_prefix': 'View ',
        'related_overline': 'More updates_',
        'related_heading': 'Further reading.',
        'author': seo.SITE_NAME_EN,
    },
}


# ============================================================ 内容源
def parse_front_matter(text, path):
    if not text.startswith('---\n'):
        raise SystemExit('%s: front matter 必须以 --- 开头' % path)
    end = text.find('\n---\n', 4)
    if end < 0:
        raise SystemExit('%s: front matter 没有收尾的 ---' % path)
    meta = {}
    for lineno, line in enumerate(text[4:end].split('\n'), start=2):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        if ':' not in line:
            raise SystemExit('%s:%d: front matter 行无法解析: %r' % (path, lineno, line))
        key, value = line.split(':', 1)
        meta[key.strip()] = value.strip()
    return meta, text[end + 5:]


def load_posts(lang='zh'):
    """读 content/blog/（或 content/blog/en/）下所有内容源，按日期倒序返回。"""
    cdir = CONTENT_DIR_EN if lang == 'en' else CONTENT_DIR
    href_prefix = '/en/blog' if lang == 'en' else '/blog'
    if not os.path.isdir(cdir):
        raise SystemExit('missing %s' % cdir)
    posts = []
    for name in sorted(os.listdir(cdir)):
        full = os.path.join(cdir, name)
        if os.path.isdir(full) or not name.endswith('.md') or name.upper() == 'README.MD':
            continue
        meta, body = parse_front_matter(open(full, encoding='utf-8').read(), full)
        for key in REQUIRED_FIELDS:
            if not meta.get(key):
                raise SystemExit('%s: front matter 缺 %s' % (full, key))
        if name[:-3] != meta['slug']:
            raise SystemExit('%s: 文件名与 slug 不符（slug=%s）' % (full, meta['slug']))
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', meta['date']):
            raise SystemExit('%s: date 必须是 YYYY-MM-DD，得到 %r' % (full, meta['date']))
        cover = meta['cover']
        if not os.path.exists(os.path.join(ROOT, cover)):
            raise SystemExit('%s: 封面不存在: %s' % (full, cover))
        posts.append({
            'title': meta['title'],
            'slug': meta['slug'],
            'date': meta['date'],
            'cover': cover,
            'tag': meta['tag'],
            'summary': meta['summary'],
            'body': body.strip(),
            'href': '%s/%s/' % (href_prefix, meta['slug']),
            'lang': lang,
        })
    if not posts:
        raise SystemExit('%s 里没有任何 .md 内容源' % cdir)
    posts.sort(key=lambda p: (p['date'], p['slug']), reverse=True)
    return posts


def read_minutes(body, lang='zh'):
    text = re.sub(r'<[^>]+>', '', mdrender.render(body))
    if lang == 'en':
        n = len(_LATIN.findall(text))
        return max(1, int(round(n / 220.0)))
    n = len(_CJK.findall(text)) + len(_LATIN.findall(text))
    return max(1, int(round(n / 400.0)))


def png_wh(rel):
    path = os.path.join(ROOT, rel)
    with open(path, 'rb') as fh:
        head = fh.read(24)
    if len(head) < 24 or head[:8] != b'\x89PNG\r\n\x1a\n' or head[12:16] != b'IHDR':
        raise SystemExit('%s: 分享图不是 PNG，无法声明宽高' % rel)
    return struct.unpack('>II', head[16:24])


def fmt_date(iso, lang='zh'):
    y, m, d = [int(x) for x in iso.split('-')]
    if lang == 'en':
        return '%s %d, %d' % (MONTHS_EN[m], d, y)
    return '%d 年 %d 月 %d 日' % (y, m, d)


def clamp_desc(text, limit=155):
    text = re.sub(r'\s+', ' ', text).strip()
    if len(text) <= limit:
        return text
    cut = text[:limit]
    for mark in ('。', '；', '！', '？', '. ', '; '):
        i = cut.rfind(mark)
        if i > limit * 0.5:
            return cut[:i + 1].strip()
    return cut.rstrip('，、；：,. ') + '…'


def _main_html(doc):
    m = re.search(r'<main\b[^>]*>', doc)
    if not m:
        return ''
    b = match_close(doc, m.start())
    return doc[m.end():b] if b > 0 else ''


# ============================================================ 渲染
def hero(cfg):
    return (
        '<section class="tf-blog-index-hero">'
        '<div class="tf-blog-index-hero-shell">'
        '<img src="%s" alt="" aria-hidden="true" '
        'width="1440" height="759" decoding="async">'
        '<div class="tf-blog-index-hero-content">'
        '<span class="tf-blog-index-kicker"><i aria-hidden="true">▶</i> %s</span>'
        '<h1>%s</h1><p>%s</p>'
        '</div></div></section>'
        % (DITHER_BG, esc(cfg['kicker']), esc(cfg['heading']), esc(cfg['lead'])))


def snippet(post, cfg):
    src = '%s/%s' % (NEWS_DIR, os.path.basename(post['cover']))
    link_attr = ext(post['href'])
    return (
        '<article class="tf-blog-index-snippet">'
        '<a class="tf-blog-index-image" aria-label="%s%s" href="%s"%s>'
        '<img src="%s" alt="%s" loading="lazy" decoding="async"></a>'
        '<div class="tf-blog-index-snippet-content"><div>'
        '<a class="tf-blog-index-title" href="%s"%s>%s</a>'
        '<p class="tf-blog-index-meta">%s <span>•</span> %s</p>'
        '</div>'
        '<a class="tf-blog-index-read" href="%s"%s>%s %s</a>'
        '</div></article>'
        % (esc(cfg['aria_view_prefix']), esc(post['title']), post['href'], link_attr,
           src, esc(post['title']),
           post['href'], link_attr, esc(post['title']),
           esc(post['date']), esc(post['tag']),
           post['href'], link_attr, esc(cfg['read_label']), ARROW_S))


def list_divider():
    return ('<div class="tf-blog-index-divider" aria-hidden="true"><span></span>'
            '<code>%s</code><span></span></div>' % esc(DIVIDER_CODE))


def list_markup(posts, cfg):
    rows = ''.join(snippet(p, cfg) for p in posts)
    return (
        '<div class="tf-blog-index-page">'
        + hero(cfg)
        + '<section class="tf-blog-index-list">'
          '<div class="tf-blog-index-list-shell">'
          '<div class="tf-blog-index-row-frame">' + rows + '</div>'
          '</div></section>'
        + list_divider()
        + '</div>')


def detail_hero(post, cfg, lang):
    mins = read_minutes(post['body'], lang=lang)
    read_str = ('%d min read' % mins) if lang == 'en' else ('%d 分钟阅读' % mins)
    return (
        '<section class="tf-blog-detail-hero">'
        '<div class="tf-blog-detail-hero-shell">'
        '<img src="%s" alt="" aria-hidden="true" decoding="async">'
        '<header class="tf-blog-detail-hero-content">'
        '<a class="tf-blog-detail-category" href="%s">%s_</a>'
        '<h1>%s</h1><p>%s</p>'
        '<div class="tf-blog-detail-info">'
        '<time datetime="%s">%s</time>'
        '<span aria-hidden="true">•</span><span>%s</span>'
        '<span aria-hidden="true">•</span><span>%s</span>'
        '</div></header></div></section>'
        % (DITHER_BG, cfg['blog_href'], esc(post['tag']),
           esc(post['title']), esc(post['summary']),
           post['date'], esc(fmt_date(post['date'], lang=lang)),
           esc(read_str), esc(cfg['author'])))


def detail_related(related, cfg):
    if not related:
        return ''
    cards = []
    for r in related:
        cards.append(
            '<a class="tf-blog-detail-related-card" href="%s">'
            '<img src="%s/%s" alt="" loading="lazy" decoding="async">'
            '<span>%s <i>•</i> %s</span>'
            '<strong>%s</strong>'
            '<em>%s %s</em></a>'
            % (r['href'], NEWS_DIR, os.path.basename(r['cover']),
               esc(r['date']), esc(r['tag']), esc(r['title']),
               esc(cfg['read_label']), ARROW))
    return (
        '<section class="tf-blog-detail-related" aria-labelledby="%s">'
        '<div class="tf-blog-detail-related-heading">'
        '<span>%s</span><h2 id="%s">%s</h2>'
        '</div>'
        '<div class="tf-blog-detail-related-grid">%s</div>'
        '</section>'
        % (RELATED_ID, esc(cfg['related_overline']), RELATED_ID,
           esc(cfg['related_heading']), ''.join(cards)))


def detail_markup(post, related, cfg, lang):
    body_html = mdrender.render(post['body'])
    article = (
        '<article class="tf-blog-detail-article">'
        '<figure class="tf-blog-detail-image">'
        '<img src="%s" alt="%s" decoding="async">'
        '</figure>'
        '<div class="tf-blog-detail-richtext"><div class="prose">%s</div></div>'
        '</article>' % (post['cover'], esc(post['title']), body_html))
    return ('<div class="tf-blog-detail-page">'
            + detail_hero(post, cfg, lang) + article + detail_related(related, cfg)
            + '</div>')


def related_for(post, posts):
    others = [p for p in posts if p['slug'] != post['slug']]
    return others[:RELATED_COUNT]


def build_lang(ctx, lang, posts):
    cfg = LOCALE_CFG[lang]
    list_rel = cfg['list_rel']
    list_out = os.path.join(ROOT, list_rel)
    list_depth = cfg['list_depth']
    detail_depth = cfg['detail_depth']
    limit = 155 if lang == 'en' else 110

    doc, _home, home_md5 = derive(
        ctx,
        out_rel=list_rel,
        title=cfg['page_title'],
        description=cfg['page_desc'],
        extra_css=BLOG_CSS,
        main_markup=list_markup(posts, cfg),
        main_label='main body -> blog list (%s)' % lang,
        nav_label='nav active state -> company (%s)' % lang,
        depth=list_depth,
        lang=lang,
        seo_extra=dict(
            kind='blog',
            posts=[(seo.abs_url(p['href']), p['title']) for p in posts],
        ),
    )

    main = _main_html(doc)
    if doc.count('tf-blog-index-snippet"') != len(posts):
        ctx.miss.append('%s: snippets on the page: %d, want %d'
                        % (list_rel, doc.count('tf-blog-index-snippet"'), len(posts)))
    for p in posts:
        for needle in (p['title'], p['date'], p['tag']):
            if esc(needle) not in main:
                ctx.miss.append('%s: post field lost: %s' % (list_rel, needle))
        got = len(re.findall(r'href="%s"(?! target=)' % re.escape(p['href']), main))
        if got != 3:
            ctx.miss.append('%s: local link count for %s: %d, want 3'
                            % (list_rel, p['slug'], got))
        if 'href="%s" target=' % p['href'] in main:
            ctx.miss.append('%s: %s still opens in a new tab' % (list_rel, p['slug']))
        if '%s/%s' % (NEWS_DIR, os.path.basename(p['cover'])) not in doc:
            ctx.miss.append('%s: cover not linked: %s' % (list_rel, p['cover']))
    if 'poxiaoshi.cn' in _main_html(doc).replace(DIVIDER_CODE, ''):
        ctx.miss.append('%s: unexpected poxiaoshi.cn reference inside <main>' % list_rel)
    order = ['tf-blog-index-hero', 'tf-blog-index-list', 'tf-blog-index-divider',
             'tf-reference-footer']
    pos = [doc.find(x) for x in order]
    if -1 in pos or pos != sorted(pos):
        ctx.miss.append('%s: section order invalid' % list_rel)
    if upstream_brand(doc):
        ctx.miss.append('%s: leftover: 上游品牌名' % list_rel)
    if lang == 'en' and _CJK.search(main):
        ctx.miss.append('%s: English blog list <main> still contains Chinese characters' % list_rel)

    pages = [(list_out, list_rel, doc)]
    asset_up = '../' * detail_depth

    for post in posts:
        slug = post['slug']
        rel = '%s/%s/index.html' % (cfg['detail_prefix'], slug)
        image = (post['cover'] if slug in POSTER_SLUGS
                 else seo.og_image('blog', slug, lang=lang))
        d, _h, _m = derive(
            ctx,
            out_rel=rel,
            title='%s | %s' % (post['title'], cfg['site_name']),
            description=clamp_desc(post['summary'], limit=limit),
            extra_css=BLOG_CSS,
            main_markup=detail_markup(post, related_for(post, posts), cfg, lang),
            main_label='main body -> %s (%s)' % (slug, lang),
            nav_label='nav active state -> company (%s)' % lang,
            depth=detail_depth,
            lang=lang,
            seo_extra=dict(
                kind='article',
                published=post['date'],
                section=post['tag'],
                image=image,
                image_size=png_wh(image),
                breadcrumb_trail=[
                    (cfg['home_name'], cfg['home_url']),
                    (cfg['heading'], cfg['blog_trail_url']),
                    (post['title'], None),
                ],
            ),
        )

        dmain = _main_html(d)
        if d.count('tf-blog-detail-page"') != 1:
            ctx.miss.append('%s: page container count %d'
                            % (rel, d.count('tf-blog-detail-page"')))
        for needle in (esc(post['title']), esc(post['tag']), esc(post['summary'])):
            if needle not in dmain:
                ctx.miss.append('%s: hero field lost' % rel)
        if '<title>%s</title>' % esc('%s | %s' % (post['title'], cfg['site_name'])) not in d:
            ctx.miss.append('%s: <title> not rewritten' % rel)
        if 'datetime="%s"' % post['date'] not in d:
            ctx.miss.append('%s: <time datetime> lost' % rel)
        if lang == 'zh':
            src_chars = len(_CJK.findall(post['body']))
            out_chars = len(_CJK.findall(re.sub(r'<[^>]+>', '', d)))
            if out_chars < src_chars:
                ctx.miss.append('%s: 正文中文字数掉了 %d -> %d' % (rel, src_chars, out_chars))
        else:
            if _CJK.search(dmain):
                ctx.miss.append('%s: English blog post <main> contains Chinese text' % rel)
        body_imgs = set(re.findall(r'<img src="(%sassets/img/[^"]+)"' % re.escape(asset_up), d))
        for im in sorted(body_imgs):
            if not os.path.exists(os.path.join(ROOT, im.replace(asset_up, '', 1))):
                ctx.miss.append('%s: missing image %s' % (rel, im))
        if not body_imgs:
            ctx.miss.append('%s: 正文里一张图都没有' % rel)
        if '%s/%s' % (NEWS_DIR, os.path.basename(post['cover'])) not in d:
            ctx.miss.append('%s: cover not linked' % rel)
        blog_href_re = r'href="(/en/blog/[^"/]+/)"' if lang == 'en' else r'href="(/blog/[^"/]+/)"'
        rel_cards = re.findall(blog_href_re, dmain)
        if len(rel_cards) != RELATED_COUNT:
            ctx.miss.append('%s: related cards %d, want %d' % (rel, len(rel_cards), RELATED_COUNT))
        if post['href'] in rel_cards:
            ctx.miss.append('%s: related list links back to itself' % rel)
        seq = ['tf-blog-detail-hero', 'tf-blog-detail-article', 'tf-blog-detail-related',
               'tf-reference-footer']
        ppos = [d.find(x) for x in seq]
        if -1 in ppos or ppos != sorted(ppos):
            ctx.miss.append('%s: section order invalid' % rel)
        if lang == 'zh':
            for leftover in ('More from', 'Keep reading', 'Read article'):
                if leftover in d:
                    ctx.miss.append('%s: leftover: %s' % (rel, leftover))
        if upstream_brand(d):
            ctx.miss.append('%s: leftover: 上游品牌名' % rel)
        for href in re.findall(r'href="(/(?:en/)?blog/[^"]+)" target=', d):
            ctx.miss.append('%s: in-site link opens in a new tab: %s' % (rel, href))

        pages.append((os.path.join(ROOT, rel), rel, d))

    return pages, len(_home), home_md5


def main():
    ctx = Ctx()
    zh_posts = load_posts('zh')
    en_posts = load_posts('en')

    # 双语博客 1:1 对称守卫：slug、date、cover 必须完全一致
    zh_map = {p['slug']: (p['date'], p['cover']) for p in zh_posts}
    en_map = {p['slug']: (p['date'], p['cover']) for p in en_posts}
    if set(zh_map) != set(en_map):
        ctx.miss.append('blog zh/en slug mismatch: only_zh=%s only_en=%s'
                        % (sorted(set(zh_map) - set(en_map)),
                           sorted(set(en_map) - set(zh_map))))
    for slug, zpair in zh_map.items():
        if slug in en_map and en_map[slug] != zpair:
            ctx.miss.append('blog %s zh/en date or cover mismatch: %s vs %s'
                            % (slug, zpair, en_map[slug]))

    pages_zh, home_len, home_md5 = build_lang(ctx, 'zh', zh_posts)
    pages_en, _, _ = build_lang(ctx, 'en', en_posts)
    all_pages = pages_zh + pages_en

    finish_many(ctx, all_pages, home_len, home_md5, extra_lines=[
        'content sources: %d zh + %d en' % (len(zh_posts), len(en_posts)),
        '  ' + ', '.join('%s (%s)' % (p['slug'], p['date']) for p in zh_posts),
    ])


if __name__ == '__main__':
    main()
