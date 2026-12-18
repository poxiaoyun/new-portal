#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SEO + 双语 hreflang + GEO 资产（robots / sitemap / llms.txt / llms-full.txt）的静态体检。"""

import argparse
import json
import os
import re
import struct
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import seo  # noqa: E402
from portal_page import upstream_brand  # noqa: E402
from qa.links import discover_pages  # noqa: E402

NOINDEX_PAGES = {'404.html'}

TITLE_RE = re.compile(r'<title>(.*?)</title>', re.S)
DESC_RE = re.compile(r'<meta name="description" content="([^"]*)"', re.S)
LD_RE = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
HREFLANG_RE = re.compile(r'<link\s+rel="alternate"\s+hreflang="([^"]+)"\s+href="([^"]+)"')


def meta_map(html):
    out = {}
    for m in re.finditer(r'<meta\s+(name|property)="([^"]+)"\s+content="([^"]*)"', html):
        out[(m.group(1), m.group(2))] = m.group(3)
    return out


def link_href(html, rel):
    m = re.search(r'<link\s+rel="%s"[^>]*href="([^"]*)"' % re.escape(rel), html)
    return m.group(1) if m else None


def robots_groups(text):
    groups = []
    uas, rules = [], []
    for raw in text.splitlines():
        line = raw.split('#', 1)[0].strip()
        if not line:
            continue
        if line.lower().startswith('user-agent:'):
            if rules:
                groups.append((uas, rules))
                uas, rules = [], []
            uas.append(line.split(':', 1)[1].strip())
        elif uas:
            rules.append(line)
    if uas:
        groups.append((uas, rules))
    return groups


def robots_rules_for(groups, ua):
    for uas, rules in groups:
        if ua.lower() in [u.lower() for u in uas]:
            return set(rules)
    return None


def image_size(path):
    with open(path, 'rb') as fh:
        head = fh.read(32)
        if head[:8] == b'\x89PNG\r\n\x1a\n' and head[12:16] == b'IHDR':
            return (struct.unpack('>I', head[16:20])[0],
                    struct.unpack('>I', head[20:24])[0], 'image/png')
        if head[:2] == b'\xff\xd8':
            fh.seek(2)
            while True:
                b = fh.read(1)
                if not b:
                    return None
                if b != b'\xff':
                    continue
                while b == b'\xff':
                    b = fh.read(1)
                marker = b[0] if b else 0
                if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA,
                              0xCB, 0xCD, 0xCE, 0xCF):
                    fh.read(3)
                    h, w = struct.unpack('>HH', fh.read(4))
                    return (w, h, 'image/jpeg')
                if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
                    continue
                seg = fh.read(2)
                if len(seg) < 2:
                    return None
                fh.seek(struct.unpack('>H', seg)[0] - 2, os.SEEK_CUR)
    return None


def expected_types(out_rel):
    rel = out_rel[len('en/'):] if out_rel.startswith('en/') else out_rel
    if rel == 'index.html':
        return ['Organization', 'WebSite', 'FAQPage']
    if rel == 'faq/index.html':
        return ['WebPage', 'FAQPage', 'BreadcrumbList']
    if rel == 'blog/index.html':
        return ['Blog']
    if rel.startswith('blog/') and rel.endswith('/index.html'):
        return ['BlogPosting', 'BreadcrumbList']
    if rel.startswith('products/') and rel.endswith('/index.html'):
        return ['WebPage', 'SoftwareApplication']
    if rel.startswith('solutions/') and rel.endswith('/index.html'):
        return ['WebPage', 'BreadcrumbList']
    return ['WebPage']


def visible_plain(html):
    html = seo.SEO_BLOCK_RE.sub('', html)
    html = re.sub(r'<script\b[^>]*>.*?</script>', '', html, flags=re.S | re.I)
    return re.sub(r'<[^>]+>', '', html)


def url_to_disk(url):
    if not url.startswith(seo.SITE_URL + '/'):
        return None
    rel = url[len(seo.SITE_URL) + 1:].split('#')[0]
    if rel == '' or rel.endswith('/'):
        return rel + 'index.html'
    if not os.path.splitext(rel)[1]:
        return rel + '/index.html'
    return rel


def check(quiet=False):
    problems = []
    pages = discover_pages(ROOT)
    posts_dates = {'zh': {}, 'en': {}}
    for lang, sub in (('zh', ('content', 'blog')), ('en', ('content', 'blog', 'en'))):
        cdir = os.path.join(ROOT, *sub)
        if os.path.isdir(cdir):
            for name in os.listdir(cdir):
                full = os.path.join(cdir, name)
                if os.path.isfile(full) and name.endswith('.md') and name.upper() != 'README.MD':
                    text = open(full, encoding='utf-8').read()
                    m = re.search(r'(?m)^slug:\s*(\S+)\s*$', text)
                    d = re.search(r'(?m)^date:\s*(\S+)\s*$', text)
                    if m and d:
                        posts_dates[lang][m.group(1)] = d.group(1)

    canonicals = {}
    og_images = {}
    hreflang_by_url = {}
    rows = []

    for page in pages:
        html = open(os.path.join(ROOT, page), encoding='utf-8').read()
        metas = meta_map(html)
        noindex_expected = page in NOINDEX_PAGES
        is_en = (page == 'en/index.html' or page.startswith('en/'))
        want_html_lang = seo.LOCALE_HTML_EN if is_en else seo.LOCALE_HTML
        want_og_locale = seo.LOCALE_EN if is_en else seo.LOCALE
        want_alt_locale = seo.LOCALE if is_en else seo.LOCALE_EN

        title = TITLE_RE.search(html)
        desc = DESC_RE.search(html)
        if not title or not title.group(1).strip():
            problems.append('%s: <title> 为空' % page)
        if not desc or not desc.group(1).strip():
            problems.append('%s: <meta name="description"> 为空' % page)
        if ('<html lang="%s"' % want_html_lang) not in html:
            problems.append('%s: <html lang> 不是 %s' % (page, want_html_lang))

        blocks = seo.SEO_BLOCK_RE.findall(html)
        if len(blocks) != 1:
            problems.append('%s: SEO 块 %d 个（必须恰好 1 个）' % (page, len(blocks)))
            continue
        block = blocks[0]

        robots = metas.get(('name', 'robots'), '')
        if noindex_expected:
            if not robots.startswith('noindex'):
                problems.append('%s: robots=%r，这一页应当 noindex' % (page, robots))
            if link_href(html, 'canonical'):
                problems.append('%s: 这一页不该有 canonical' % page)
            if ('property', 'og:url') in metas:
                problems.append('%s: 这一页不该有 og:url' % page)
            if LD_RE.search(block):
                problems.append('%s: 这一页不该有结构化数据' % page)
            if HREFLANG_RE.search(block):
                problems.append('%s: 这一页不该有 hreflang' % page)
        else:
            if robots != seo.ROBOTS_INDEX:
                problems.append('%s: robots=%r，期望 %r' % (page, robots, seo.ROBOTS_INDEX))
            want = seo.page_url(page)
            got = link_href(html, 'canonical')
            if got != want:
                problems.append('%s: canonical=%r，期望 %r' % (page, got, want))
            if got:
                canonicals.setdefault(got, []).append(page)
            og_url = metas.get(('property', 'og:url'))
            if og_url != got:
                problems.append('%s: og:url=%r 与 canonical=%r 不一致' % (page, og_url, got))

            # hreflang 三元组检查
            hmap = dict(HREFLANG_RE.findall(block))
            if set(hmap.keys()) != {'zh-CN', 'en', 'x-default'}:
                problems.append('%s: hreflang 集合=%s，期望 {zh-CN, en, x-default}'
                                % (page, sorted(hmap.keys())))
            else:
                my_key = 'en' if is_en else 'zh-CN'
                if hmap[my_key] != want:
                    problems.append('%s: hreflang[%s]=%r 未指向自身 canonical %r'
                                    % (page, my_key, hmap[my_key], want))
                if hmap['x-default'] != hmap['en']:
                    problems.append('%s: hreflang[x-default]=%r 应指向英文版 %r'
                                    % (page, hmap['x-default'], hmap['en']))
                for hk, hu in hmap.items():
                    disk_t = url_to_disk(hu)
                    if not disk_t or not os.path.exists(os.path.join(ROOT, disk_t)):
                        problems.append('%s: hreflang[%s]=%s 在磁盘上不存在' % (page, hk, hu))
                if want:
                    hreflang_by_url[want] = hmap

        required_meta = [('property', 'og:site_name'), ('property', 'og:locale'),
                         ('property', 'og:title'), ('property', 'og:description'),
                         ('property', 'og:image'),
                         ('name', 'twitter:card'), ('name', 'twitter:title'),
                         ('name', 'twitter:description'), ('name', 'twitter:image')]
        if not noindex_expected:
            required_meta.append(('property', 'og:type'))
            required_meta.append(('property', 'og:locale:alternate'))
        for key in required_meta:
            if not metas.get(key):
                problems.append('%s: 缺 %s=%s' % (page, key[0], key[1]))
        if metas.get(('name', 'twitter:card')) not in (None, 'summary_large_image'):
            problems.append('%s: twitter:card 应为 summary_large_image' % page)
        if metas.get(('property', 'og:locale')) != want_og_locale:
            problems.append('%s: og:locale=%r，期望 %s'
                            % (page, metas.get(('property', 'og:locale')), want_og_locale))
        if not noindex_expected and metas.get(('property', 'og:locale:alternate')) != want_alt_locale:
            problems.append('%s: og:locale:alternate=%r，期望 %s'
                            % (page, metas.get(('property', 'og:locale:alternate')), want_alt_locale))
        if metas.get(('property', 'og:type')) == 'article' and not noindex_expected:
            if not metas.get(('property', 'article:published_time')):
                problems.append('%s: og:type=article 但没有 article:published_time' % page)

        image = metas.get(('property', 'og:image'))
        if image:
            if not image.startswith(seo.SITE_URL + '/'):
                problems.append('%s: og:image 不在本站主机下: %s' % (page, image))
            else:
                rel = image[len(seo.SITE_URL) + 1:]
                disk = os.path.join(ROOT, rel)
                og_images.setdefault(rel, []).append(page)
                if not os.path.exists(disk):
                    problems.append('%s: og:image 指向的文件不存在: %s' % (page, rel))
                else:
                    size = image_size(disk)
                    if size is None:
                        problems.append('%s: 认不出的图片格式: %s' % (page, rel))
                    else:
                        w, h, mime = size
                        declared = (metas.get(('property', 'og:image:width')),
                                    metas.get(('property', 'og:image:height')))
                        if declared != (str(w), str(h)):
                            problems.append('%s: 声明 %sx%s，实际 %dx%d（%s）'
                                            % (page, declared[0], declared[1], w, h, rel))
                        if metas.get(('property', 'og:image:type')) != mime:
                            problems.append('%s: og:image:type=%r，实际 %s'
                                            % (page, metas.get(('property', 'og:image:type')),
                                               mime))

        scripts = LD_RE.findall(block)
        if not noindex_expected:
            if len(scripts) != 1:
                problems.append('%s: 结构化数据 %d 段（期望 1 段 @graph）'
                                % (page, len(scripts)))
            else:
                try:
                    data = json.loads(scripts[0])
                except ValueError as exc:
                    problems.append('%s: JSON-LD 解析失败: %s' % (page, exc))
                    data = None
                if isinstance(data, dict):
                    if data.get('@context') != 'https://schema.org':
                        problems.append('%s: JSON-LD @context 不是 schema.org' % page)
                    types = [e.get('@type') for e in data.get('@graph', [])]
                    want = expected_types(page)
                    if types != want:
                        problems.append('%s: @graph=%s，期望 %s' % (page, types, want))
                    for node in data.get('@graph', []):
                        for key, value in node.items():
                            if key in ('url', '@id', 'item', 'mainEntityOfPage'):
                                value = value.get('@id') if isinstance(value, dict) else value
                                if isinstance(value, str) and not value.startswith('https://'):
                                    problems.append('%s: JSON-LD %s 不是绝对地址: %s'
                                                    % (page, key, value))
                        if node.get('@type') in ('WebPage', 'Blog', 'BlogPosting', 'SoftwareApplication'):
                            if node.get('inLanguage') != want_html_lang:
                                problems.append('%s: %s.inLanguage=%r，期望 %s'
                                                % (page, node.get('@type'),
                                                   node.get('inLanguage'), want_html_lang))
                    if 'BlogPosting' in types:
                        slug = page.split('/')[2 if is_en else 1]
                        lang_key = 'en' if is_en else 'zh'
                        want_date = posts_dates[lang_key].get(slug)
                        got_date = next((n.get('datePublished') for n in data['@graph']
                                         if n.get('@type') == 'BlogPosting'), None)
                        if want_date and not str(got_date).startswith(want_date):
                            problems.append('%s: datePublished=%r，内容源里是 %s'
                                            % (page, got_date, want_date))
                    if 'FAQPage' in types:
                        plain = visible_plain(html)
                        for node in data['@graph']:
                            if node.get('@type') != 'FAQPage':
                                continue
                            entities = node.get('mainEntity') or []
                            if not entities:
                                problems.append('%s: FAQPage 没有 mainEntity' % page)
                            for q in entities:
                                name = q.get('name') or ''
                                answer = (q.get('acceptedAnswer') or {}).get('text') or ''
                                if not name or name not in plain:
                                    problems.append('%s: FAQ 问题不在可见正文里: %s'
                                                    % (page, name[:40]))
                                if not answer or answer not in plain:
                                    problems.append('%s: FAQ 答案不在可见正文里: %s'
                                                    % (page, name[:40]))
                                anchor = q.get('@id') or ''
                                if anchor and '#' in anchor:
                                    frag = anchor.split('#', 1)[1]
                                    if 'id="%s"' % frag not in html:
                                        problems.append('%s: FAQ 锚点 #%s 在页面上不存在'
                                                        % (page, frag))

        rows.append((page, seo.page_url(page) or '(noindex)', image or '-'))

    # ------------------------------------------------------------ 跨页一致性与双向 hreflang 对称
    for url, pages_with_it in sorted(canonicals.items()):
        if len(pages_with_it) > 1:
            problems.append('canonical 重复: %s 被 %s 同时声明'
                            % (url, ', '.join(pages_with_it)))

    for url, hmap in sorted(hreflang_by_url.items()):
        for lang_code, target_url in hmap.items():
            peer_map = hreflang_by_url.get(target_url)
            if peer_map is None:
                problems.append('hreflang 目标无索引页: %s -> %s (%s)' % (url, target_url, lang_code))
            elif peer_map != hmap:
                problems.append('hreflang 不对称: %s 声明 %s，而 %s 声明 %s'
                                % (url, hmap, target_url, peer_map))

    # -------------------------------------------------------------- robots.txt
    robots_path = os.path.join(ROOT, 'robots.txt')
    if not os.path.exists(robots_path):
        problems.append('robots.txt 不存在')
    else:
        text = open(robots_path, encoding='utf-8').read()
        if not re.search(r'(?m)^User-agent:\s*\*\s*$', text):
            problems.append('robots.txt 里没有 `User-agent: *`')
        if not re.search(r'(?m)^Allow:\s*/\s*$', text):
            problems.append('robots.txt 里没有 `Allow: /`')
        groups = robots_groups(text)
        star_rules = robots_rules_for(groups, '*')
        if star_rules and 'Disallow: /' in star_rules:
            problems.append('robots.txt 默认组（*）里有 Disallow: /')
        want = '%s/sitemap.xml' % seo.SITE_URL
        if not re.search(r'(?m)^Sitemap:\s*%s\s*$' % re.escape(want), text):
            problems.append('robots.txt 的 Sitemap 行不是 %s' % want)
        for ua in seo.AI_SEARCH_BOTS:
            rules = robots_rules_for(groups, ua)
            if rules is None or 'Allow: /' not in rules:
                problems.append('robots.txt 未具名放行检索爬虫 %s' % ua)
        for ua in seo.AI_TRAIN_BOTS:
            rules = robots_rules_for(groups, ua)
            if rules is None or 'Disallow: /' not in rules:
                problems.append('robots.txt 未具名拒绝训练爬虫 %s' % ua)

    # ------------------------------------------------------------- sitemap.xml
    sm_path = os.path.join(ROOT, 'sitemap.xml')
    if not os.path.exists(sm_path):
        problems.append('sitemap.xml 不存在')
    else:
        try:
            root = ET.parse(sm_path).getroot()
        except ET.ParseError as exc:
            problems.append('sitemap.xml 解析失败: %s' % exc)
            root = None
        if root is not None:
            ns = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
            xns = '{http://www.w3.org/1999/xhtml}'
            if root.tag != ns + 'urlset':
                problems.append('sitemap.xml 根元素是 %s，期望 urlset' % root.tag)
            locs = [e.findtext(ns + 'loc') for e in root.findall(ns + 'url')]
            dupes = sorted({x for x in locs if locs.count(x) > 1})
            if dupes:
                problems.append('sitemap.xml 有重复 loc: %s' % ', '.join(dupes))
            want = sorted(seo.page_url(p) for p in pages if p not in NOINDEX_PAGES)
            if sorted(locs) != want:
                problems.append('sitemap 与页面清单不一致：漏 %s / 多 %s'
                                % (sorted(set(want) - set(locs)),
                                   sorted(set(locs) - set(want))))
            if sorted(canonicals) != sorted(locs):
                problems.append('canonical 集合与 sitemap 不一致')
            for e in root.findall(ns + 'url'):
                loc = e.findtext(ns + 'loc')
                xlinks = {}
                for child in e:
                    if child.tag == xns + 'link':
                        if child.get('rel') == 'alternate' and child.get('hreflang'):
                            xlinks[child.get('hreflang')] = child.get('href')
                    elif child.tag not in (ns + 'loc', ns + 'lastmod'):
                        problems.append('sitemap 里有无效元素 %s' % child.tag)
                if loc in hreflang_by_url and xlinks != hreflang_by_url[loc]:
                    problems.append('sitemap xhtml:link 与页面 head hreflang 不一致: %s' % loc)

    # ------------------------------------------------- GEO: llms.txt & llms-full.txt
    for fname in ('llms.txt', 'llms-full.txt'):
        fpath = os.path.join(ROOT, fname)
        if not os.path.exists(fpath):
            problems.append('%s 不存在（跑 tools/build_seo.py）' % fname)
            continue
        ltxt = open(fpath, encoding='utf-8').read()
        if len(ltxt.strip()) < 400:
            problems.append('%s 内容过短' % fname)
        if upstream_brand(ltxt):
            problems.append('%s 含上游品牌残留' % fname)
        for m in re.finditer(re.escape(seo.SITE_URL) + r'(/[^\s)\]]*)', ltxt):
            disk = url_to_disk(seo.SITE_URL + m.group(1))
            if disk and disk not in ('llms.txt', 'llms-full.txt'):
                if not os.path.exists(os.path.join(ROOT, disk)):
                    problems.append('%s 指向不存在的站内页面: %s' % (fname, m.group(0)))

    if not quiet:
        print('pages (%d):' % len(rows))
        for page, url, image in rows:
            print('  %-50s %-58s %s' % (page, url, image))
        print()
        print('og images (%d):' % len(og_images))
        for rel, used in sorted(og_images.items()):
            size = image_size(os.path.join(ROOT, rel))
            print('  %-54s %sx%s  %d page(s)'
                  % (rel, size[0] if size else '?', size[1] if size else '?', len(used)))
        print()

    if problems:
        print('PROBLEMS:')
        for p in problems:
            print('  !', p)
        return 1
    print('ok — %d pages, canonical/hreflang/og/JSON-LD 齐备，robots + sitemap + llms.txt 一致'
          % len(pages))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--quiet', action='store_true', help='只输出问题与汇总')
    args = ap.parse_args()
    return check(quiet=args.quiet)


if __name__ == '__main__':
    sys.stdout.reconfigure(line_buffering=True)
    sys.exit(main())
