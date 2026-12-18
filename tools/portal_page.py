#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""new-portal 中英文内容页的公共派生库。

中文内容页从 `index.html`（depth=0）取站芯；
英文内容页从 `en/index.html`（depth=1，取来后先归一化为站点根相对路径）取站芯。
"""

import hashlib
import inspect
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seo  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = os.path.join(ROOT, 'index.html')
HOME_EN = os.path.join(ROOT, 'en', 'index.html')

SEO_EXTRA_KEYS = frozenset(inspect.signature(seo.seo_block).parameters) - {
    'title', 'description', 'url'}

COMPANY_NAV_GROUP = 'class="tf-nav-product tf-nav-company"'
PRODUCT_NAV_GROUP = 'class="tf-nav-product tf-nav-product-menu"'

UPSTREAM_BRAND_RE = re.compile(r'pipe\s*llm', re.I)
LANG_SWITCH_TAG_RE = re.compile(r'<a\b[^>]*\bdata-lang-switch="[^"]*"[^>]*>')


def upstream_brand(doc):
    m = UPSTREAM_BRAND_RE.search(doc)
    return m.group(0) if m else None


def rewrite_lang_switch(doc, new_href):
    """把站芯里所有语言切换链接（带 data-lang-switch）的 href 改成 new_href。"""
    def repl(m):
        tag = m.group(0)
        return re.sub(r'\bhref="[^"]*"', 'href="%s"' % esc(new_href), tag, count=1)
    return LANG_SWITCH_TAG_RE.subn(repl, doc)


class Ctx(object):
    __slots__ = ('miss', 'applied')

    def __init__(self):
        self.miss = []
        self.applied = {}


def esc(text):
    return (str(text).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'))


def ext(href):
    if href.startswith('mailto:') or href.startswith('/') or href.startswith('.'):
        return ''
    return ' target="_blank" rel="noopener noreferrer"'


ARROW = ('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
         'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
         'stroke-linejoin="round" class="lucide lucide-arrow-right" aria-hidden="true">'
         '<path d="M5 12h14"></path><path d="m12 5 7 7-7 7"></path></svg>')
ARROW_S = ARROW.replace('class="lucide lucide-arrow-right"',
                        'class="lucide lucide-arrow-right h-3.5 w-3.5"')


def reveal(markup, delay=0.05, dy=28, duration=0.9):
    return (
        '<div style="opacity:0;transform:translate3d(0px,%dpx, 0);'
        'transition-property:opacity, transform;transition-duration:%ss;'
        'transition-delay:%ss;transition-timing-function:cubic-bezier(0.22, 1, 0.36, 1);'
        'will-change:opacity, transform">%s</div>' % (dy, duration, delay, markup))


def brand_action(label, href, kind='primary'):
    chars = ''.join('<span style="--tf-brand-char:%d">%s</span>' % (i, esc(ch))
                    for i, ch in enumerate(label))
    corners = ''.join('<i class="tf-brand-action-corner is-%s" aria-hidden="true"></i>' % c
                      for c in ('top-left', 'top-right', 'bottom-left', 'bottom-right'))
    return (
        '<a href="%s"%s class="tf-brand-action tf-button tf-button-%s">'
        '<span class="tf-brand-action-label" aria-hidden="true">%s</span>'
        '<span class="sr-only">%s</span>%s</a>'
        % (href, ext(href), kind, chars, esc(label), corners))


def overline(text, live=False):
    return '<span class="tf-overline%s">%s</span>' % (' tf-overline-live' if live else '',
                                                      esc(text))


def code_divider(url, order):
    return (
        '<section class="tf-faq-section-divider tf-motion-section" aria-hidden="true" '
        'style="--tf-motion-order: %d;">'
        '<div class="tf-faq-section-divider-inner"><div class="tf-faq-code-divider">'
        '<span></span><p>const next = await fetch("%s");<b>_</b></p><span></span>'
        '</div></div></section>' % (order, url))


VOID = {'br', 'img', 'input', 'link', 'meta', 'source', 'hr', 'area', 'col', 'embed',
        'track', 'wbr'}

_TAG = re.compile(r'<(/?)([a-zA-Z][a-zA-Z0-9-]*)((?:"[^"]*"|\'[^\']*\'|[^>"\'])*)(/?)>')


def match_close(src, open_start):
    m = re.match(r'<([a-zA-Z][a-zA-Z0-9-]*)', src[open_start:])
    if not m:
        return -1
    tag = m.group(1).lower()
    depth = 0
    for mm in _TAG.finditer(src, open_start):
        close, name, _attrs, self_close = mm.group(1), mm.group(2).lower(), mm.group(3), mm.group(4)
        if name != tag:
            continue
        if close:
            depth -= 1
            if depth == 0:
                return mm.start()
        elif not self_close:
            depth += 1
    return -1


def block(src, open_marker, label, ctx):
    a = src.find(open_marker)
    if a < 0:
        ctx.miss.append('block missing: ' + label)
        return ''
    a = src.rfind('<', 0, a + 1)
    b = match_close(src, a)
    if b < 0:
        ctx.miss.append('block unbalanced: ' + label)
        return ''
    return src[a:b]


def asset_prefix(depth):
    return '../' * depth


def normalize_assets(doc, depth):
    if depth <= 0:
        return doc
    return re.sub(r'(?:\.\./){%d}assets/' % depth, 'assets/', doc)


def chrome_fingerprint(doc, extra_css, ctx, depth=1):
    """归一化站芯（nav / 移动抽屉 / footer / head），断言与对应语种首页逐字节相同。"""
    parts = []
    nav = block(doc, '<nav', 'nav', ctx)
    nav = re.sub(r'\s+is-active', '', nav)
    nav = re.sub(r'class="([^"]*)"',
                 lambda m: 'class="%s"' % ' '.join(m.group(1).split()), nav)
    nav, _ = rewrite_lang_switch(nav, '')
    parts.append(normalize_assets(nav, depth))

    drawer = block(doc, '<div class="fixed inset-0', 'mobile drawer', ctx)
    drawer, _ = rewrite_lang_switch(drawer, '')
    parts.append(normalize_assets(drawer, depth))

    footer = block(doc, '<footer class="tf-reference-footer"', 'footer', ctx)
    footer, _ = rewrite_lang_switch(footer, '')
    parts.append(normalize_assets(footer, depth))

    head = normalize_assets(doc[doc.find('<head'):doc.find('</head>')], depth)
    head = re.sub(r'<title>[^<]*</title>', '<title/>', head, count=1)
    head = re.sub(r'(<meta name="description" content=")[^"]*(")', r'\1\2', head, count=1)
    head = re.sub(seo.SEO_BLOCK_RE, '', head)
    head = head.replace('\n<link rel="stylesheet" href="assets/css/%s">' % extra_css, '')
    parts.append(head)
    return parts


def head_link_anchor():
    return '<link rel="stylesheet" href="assets/css/custom.css"'


def derive(ctx, out_rel, title, description, extra_css, main_markup,
           active_group=COMPANY_NAV_GROUP, main_label=None, nav_label=None, depth=1,
           seo_extra=None, lang=None):
    """派生一个中文或英文内容页，返回 (产物文本, 语种首页原文, 语种首页 md5)。"""
    lang = lang or seo.lang_of(out_rel)
    seo_extra = dict(seo_extra or {})
    seo_extra.setdefault('out_rel', out_rel)
    seo_extra.setdefault('lang', lang)
    unknown = sorted(set(seo_extra) - SEO_EXTRA_KEYS)
    if unknown:
        raise SystemExit('derive(seo_extra=…) 里有 seo_block 不认识的键: %s'
                         % ', '.join(unknown))

    home_path = HOME_EN if lang == 'en' else HOME
    home_base_depth = 1 if lang == 'en' else 0
    if not os.path.exists(home_path):
        script = 'tools/build_home_en.py' if lang == 'en' else 'tools/reshape_home.py'
        raise SystemExit('missing %s — 先跑 %s 生成首页' % (home_path, script))

    prefix = asset_prefix(depth)
    raw_home = open(home_path, encoding='utf-8').read()
    home_md5 = hashlib.md5(raw_home.encode('utf-8')).hexdigest()
    home = normalize_assets(raw_home, home_base_depth)
    home_chrome = chrome_fingerprint(home, extra_css, ctx, depth=0)
    doc = home

    # ---------------------------------------------------------------- head
    before = doc
    doc = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % esc(title), doc, count=1)
    doc = re.sub(r'(<meta name="description" content=")[^"]*(")',
                 lambda m: m.group(1) + esc(description) + m.group(2), doc, count=1)
    if doc == before:
        ctx.miss.append('head rewrite did not apply')
    else:
        ctx.applied['head title/description'] = 1

    # ---------------------------------------------------------------- SEO 块
    if len(seo.SEO_BLOCK_RE.findall(home)) != 1:
        ctx.miss.append('%s does not carry exactly one SEO block' % home_path)
    block_html = seo.seo_block(title=title, description=description,
                               url=seo.page_url(out_rel), **seo_extra)
    doc, n = seo.SEO_BLOCK_RE.subn(lambda _m: block_html, doc, count=1)
    if n != 1:
        ctx.miss.append('SEO block replacement hit %d times (want 1)' % n)
    else:
        ctx.applied['head seo block (%s)' % seo_extra.get('kind', 'webpage')] = 1

    anchor = head_link_anchor()
    if anchor not in doc:
        ctx.miss.append('custom.css link anchor missing')
    else:
        i = doc.find('>', doc.find(anchor))
        doc = (doc[:i + 1]
               + '\n<link rel="stylesheet" href="%sassets/css/%s">' % (prefix, extra_css)
               + doc[i + 1:])
        ctx.applied['head %s link' % extra_css] = 1

    # ------------------------------------------------------------ 语言切换链接
    target_alt = seo.alt_href(out_rel)
    doc, switch_n = rewrite_lang_switch(doc, target_alt)
    if switch_n != 3:
        ctx.miss.append('%s: language switch count %d, want 3 (desktop + drawer + footer)'
                        % (out_rel, switch_n))
    else:
        ctx.applied['lang switch -> %s' % target_alt] = switch_n

    # ------------------------------------------------------------ 导航选中态
    if 'class="tf-nav-menu-link is-active"' not in doc:
        ctx.miss.append('nav active link anchor missing')
    elif active_group is None:
        doc = doc.replace('class="tf-nav-menu-link is-active"',
                          'class="tf-nav-menu-link "', 1)
        if 'class="tf-nav-menu-link is-active"' in doc:
            ctx.miss.append('nav active state survived removal')
        else:
            ctx.applied[nav_label or 'nav active state'] = 1
    else:
        doc = doc.replace('class="tf-nav-menu-link is-active"',
                          'class="tf-nav-menu-link "', 1)
        group = doc.find(active_group)
        if group < 0:
            ctx.miss.append('nav group missing: ' + active_group)
        else:
            tail = doc[group:]
            tail = tail.replace('class="tf-nav-menu-link tf-nav-product-trigger "',
                                'class="tf-nav-menu-link tf-nav-product-trigger is-active"', 1)
            doc = doc[:group] + tail
            ctx.applied[nav_label or 'nav active state'] = 1

    # ---------------------------------------------------------------- main
    m = re.search(r'<main\b[^>]*>', doc)
    if not m:
        ctx.miss.append('<main> not found')
    else:
        b = match_close(doc, m.start())
        if b < 0:
            ctx.miss.append('<main> not balanced')
        else:
            doc = doc[:m.end()] + main_markup + doc[b:]
            ctx.applied[main_label or 'main body'] = 1

    # ------------------------------------------------------- 资源路径加深
    doc, n = re.subn(r'((?:src|href)=")assets/', r'\1%sassets/' % prefix, doc)
    if n == 0:
        ctx.miss.append('asset path rewrite matched nothing')
    ctx.applied['asset paths (%sassets/)' % prefix] = n

    # ------------------------------------------------- 结构守卫（所有内容页共用）
    want_html_lang = 'en' if lang == 'en' else 'zh-CN'
    if '<html lang="%s"' % want_html_lang not in doc:
        ctx.miss.append('%s: html lang lost (want %s)' % (out_rel, want_html_lang))
    for marker in ('pxs-navbar-shell', 'tf-nav-product-menu', 'tf-nav-company-dropdown',
                   'tf-reference-footer', 'tf-footer-columns', 'tf-nav-dropdown-icon'):
        if marker not in doc:
            ctx.miss.append('lifted chrome missing: ' + marker)
    if doc.count('class="tf-nav-dropdown-icon"') != 8:
        ctx.miss.append('nav dropdown icons changed: %d (expect 8)'
                        % doc.count('class="tf-nav-dropdown-icon"'))
    if not re.search(r'<main class="relative"[^>]*>', doc):
        ctx.miss.append('main wrapper lost')
    if '</main>' not in doc:
        ctx.miss.append('</main> lost')
    if doc.count(seo.SEO_START) != 1 or doc.count(seo.SEO_END) != 1:
        ctx.miss.append('SEO block count after rewrite: %d start / %d end'
                        % (doc.count(seo.SEO_START), doc.count(seo.SEO_END)))
    self_url = seo.page_url(out_rel)
    if self_url:
        if '<link rel="canonical" href="%s">' % self_url not in doc:
            ctx.miss.append('canonical does not point at %s' % self_url)
    elif 'rel="canonical"' in doc:
        ctx.miss.append('%s has no URL of its own — it must not carry a canonical'
                        % out_rel)
    for tag in ('div', 'section', 'li', 'ul', 'ol', 'main', 'h2', 'h3', 'p'):
        opens = len(re.findall(r'<%s[\s>]' % tag, doc))
        closes = doc.count('</%s>' % tag)
        if opens != closes:
            ctx.miss.append('%s: unbalanced <%s>: %d open vs %d close'
                            % (out_rel, tag, opens, closes))
    now_md5 = hashlib.md5(open(home_path, 'rb').read()).hexdigest()
    if now_md5 != home_md5:
        ctx.miss.append('%s changed while building (this script must be read-only)' % home_path)
    page_chrome = chrome_fingerprint(doc, extra_css, ctx, depth)
    if len(home_chrome) != len(page_chrome):
        ctx.miss.append('chrome part count changed')
    for i, (want, got) in enumerate(zip(home_chrome, page_chrome)):
        if want != got:
            ctx.miss.append('%s: chrome drifted from %s at part %d (%d vs %d bytes)'
                            % (out_rel, os.path.basename(home_path), i, len(want), len(got)))
    if not os.path.exists(os.path.join(ROOT, 'assets', 'css', extra_css)):
        ctx.miss.append('missing stylesheet assets/css/' + extra_css)
    if '%sassets/css/%s' % (prefix, extra_css) not in doc:
        ctx.miss.append('%s is not linked from the page' % extra_css)
    asset_depths = {m.group(1).count('../')
                    for m in re.finditer(r'(?:src|href)="((?:\.\./)*)assets/', doc)}
    wrong = sorted(asset_depths - {depth})
    if wrong:
        ctx.miss.append('%s: asset path depth %s found, want %d — 一层之差就是 404'
                        % (out_rel, wrong, depth))

    return doc, raw_home, home_md5


def finish(ctx, doc, out_path, out_rel, home_len, home_md5):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, 'w', encoding='utf-8') as fh:
        fh.write(doc)
    print('built %s: %d -> %d bytes (home untouched, md5 %s)'
          % (out_rel, home_len, len(doc), home_md5[:8]))
    print('applied:')
    for k, v in ctx.applied.items():
        print('  + %s x%s' % (k, v))
    if ctx.miss:
        print('ISSUES:')
        for msg in ctx.miss:
            print('  !', msg)
        raise SystemExit(1)
    print('ok')


def finish_many(ctx, pages, home_len, home_md5, extra_lines=()):
    for out_path, _out_rel, doc in pages:
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, 'w', encoding='utf-8') as fh:
            fh.write(doc)
    print('built %d pages (home untouched, md5 %s)' % (len(pages), home_md5[:8]))
    for _out_path, out_rel, doc in pages:
        print('  %-52s %7d bytes' % (out_rel, len(doc)))
    print('applied:')
    for k, v in ctx.applied.items():
        print('  + %s x%s' % (k, v))
    for line in extra_lines:
        print(line)
    if ctx.miss:
        print('ISSUES:')
        for msg in ctx.miss:
            print('  !', msg)
        raise SystemExit(1)
    print('ok')
