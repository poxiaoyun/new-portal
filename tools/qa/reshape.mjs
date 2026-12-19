// Regression guard for the four-board homepage reshape (see tools/reshape_home.py).
//
//   python3 -m http.server 8899 &
//   node tools/qa/reshape.mjs http://127.0.0.1:8899/index.html
//
// Asserts the story structure that reshape_home.py establishes, so a later
// hand-edit or a generator re-run cannot silently drop a board again.
import { readFileSync } from 'node:fs';
import { session } from './cdp.mjs';

const pageUrl = process.argv[2] || 'http://127.0.0.1:8899/index.html';
const W = Number(process.argv[3] || 1440);

const page = await session({
  port: 9346, width: W, profile: 'reshape', url: pageUrl,
  // 等水合：reshape 的标记是页面最后构建出来的，冷 profile 上纯 sleep 会赛跑。
  // 这个选择器必须指向**始终存在**的板块 —— 它曾指向 #harness，板块删掉后
  // 不会报错，只是每次静默跑满 40 轮重试。
  waitFor: '#tools .tf-section-sidebar',
});
const { errors } = page;

const probe = `(() => {
  const $$ = (s) => Array.from(document.querySelectorAll(s));
  const clean = (s) => (s || '').replace(/\\s+/g, ' ').trim();
  const one = (s) => clean((document.querySelector(s) || {}).textContent);
  return {
    title: document.title,
    heroTitle: one('#home h1'),
    heroSubtitle: one('#home h1 + p'),
    heroOverline: one('#home .tf-overline'),
    // the thinking orb is a chat-avatar-only mark now: the overline is a plain
    // text pill, and exactly one \`.tf-thinking\` should exist on the page
    heroOrb: $$('#home .tf-overline-live .tf-thinking').length,
    heroOrbSpin: (() => {
      const e = document.querySelector('#home .tf-thinking-spin');
      return e ? getComputedStyle(e).animationName : '';
    })(),
    heroOrbCore: (() => {
      const e = document.querySelector('#home .tf-thinking-core');
      return e ? getComputedStyle(e).animationName : '';
    })(),
    heroOrbCount: $$('#home .tf-thinking').length,
    heroOrbTriangle: (() => {
      const e = document.querySelector('#home .tf-overline-live');
      return e ? getComputedStyle(e, '::before').display : '';
    })(),
    heroPills: $$('#home .tf-pill').map((e) => clean(e.textContent)),
    terminalTitles: $$('#home .tf-terminal-bar > p').map((e) => clean(e.textContent)),
    chatUser: one('#home .tf-chat-user .tf-chat-bubble'),
    // 正在思考 and 已处理 are stacked in one grid cell and cross-faded, so probe
    // the two state spans rather than the container's textContent
    chatStates: $$('#home .tf-chat-ai .tf-chat-label .tf-chat-state').map((e) => clean(e.textContent)),
    chatStateTimeline: $$('#home .tf-chat-ai .tf-chat-label .tf-chat-state').map((e) => {
      const cs = getComputedStyle(e);
      return cs.animationName + '/' + cs.animationDuration;
    }),
    chatDots: $$('#home .tf-chat-dots i').length,
    chatDotsTimeline: (() => {
      const e = document.querySelector('#home .tf-chat-dots');
      if (!e) return '';
      const cs = getComputedStyle(e);
      return cs.animationName + '/' + cs.animationDuration;
    })(),
    chatAvatarOrb: !!document.querySelector('#home .tf-chat-avatar .tf-thinking'),
    chatDone: one('#home .tf-chat-done'),
    chatDoneColor: (() => {
      const e = document.querySelector('#home .tf-chat-done');
      return e ? getComputedStyle(e).color : '';
    })(),
    // every row rides the same 9.6s cycle; the per-row offset lives in the
    // keyframes, so equal durations + distinct animation names is the signature
    chatTimeline: ['user', 'ai', 'done'].map((row) => {
      const e = document.querySelector('#home .tf-chat-' + row);
      if (!e) return '';
      const cs = getComputedStyle(e);
      return cs.animationName + '/' + cs.animationDuration;
    }),
    // 下拉标题同样套着乱码动效的三层副本，textContent 会把同一词读成三遍。
    navTitles: $$('.tf-nav-dropdown-item .tf-nav-dropdown-title').map((e) => clean((e.querySelector('.tf-scramble-measure') || e).textContent)),
    // 「关于我们」下拉单列一份：2026-09-11 调整过（开源项目改指站外、加入我们移除），
    // 见 reshape_home.py 的 stage_nav_company。带上 target 是为了同时断「站外开新窗」
    companyNav: $$('.tf-nav-company-dropdown .tf-nav-dropdown-item').map((e) => {
      const t = e.querySelector('.tf-nav-dropdown-title');
      return {
        title: t ? clean((t.querySelector('.tf-scramble-measure') || t).textContent) : '',
        href: e.getAttribute('href'),
        blank: e.getAttribute('target') === '_blank',
      };
    }),
    // 顶层菜单项（.tf-nav-menu-link）：2026-09-11「解决方案」改指演示站，见
    // reshape_home.py 的 stage_nav_menu。注意三点：
    //   * 这个类在 <a> 与 <button>（产品/关于我们两个下拉 trigger）上都用，
    //     button 没有 href，取到 null 是正常的；
    //   * 标签外面套着 tf-scramble-label 的三重 span（measure / live / sr-only
    //     各存一份同样的文案），直接 textContent 会得到「解决方案解决方案解决
    //     方案」，所以只取 measure 那一层；
    //   * 移动抽屉那一份没有这个类 —— 抽屉侧由 Python 守卫的计数咬住
    //     （两处必须同时改，只改看得见的那份是踩过的坑）。
    navMenu: $$('.tf-nav-menu-link').map((e) => ({
      title: clean((e.querySelector('.tf-scramble-measure') || e).textContent),
      href: e.getAttribute('href'),
    })),
    // the nav brand is a single <img>; its wordmark is painted inside the SVG,
    // so the DOM can only confirm which asset is mounted and what it announces
    navLogo: (() => {
      const e = document.querySelector('.tf-nav-frame img[src$="logo.svg"]');
      return e ? { src: e.getAttribute('src'), alt: e.getAttribute('alt') } : null;
    })(),
    // vendor.css zeroes the svg stroke in the 产品 dropdown because the upstream
    // entries carried filled icons; the four boards ship lucide stroke icons, so
    // without the custom.css override every row renders blank beside its title
    navDropdownIconStrokes: $$('.tf-nav-product-menu .tf-nav-dropdown-icon svg')
      .map((e) => getComputedStyle(e).strokeWidth),
    tabs: $$('.tf-control-stage-nav button').map((b) => clean(b.textContent)),
    lanes: $$('.tf-control-plane-body .tf-control-lane')
      .map((e) => (e.className.match(/tf-control-(runtime|audit|airouter|boss)/) || [])[1]),
    harnessChips: $$('.tf-control-harness-chips > *').map((e) => clean(e.textContent)),
    // the Rune board carries the authored product wording; #runtime has exactly
    // one sidebar, so these selectors are unambiguous
    runeOverline: one('#runtime .tf-section-sidebar .tf-overline'),
    runeTitle: one('#runtime .tf-section-sidebar .tf-section-title'),
    runeCopy: one('#runtime .tf-section-sidebar .tf-section-copy'),
    // the Moha board is a stacked layout (full-width .tf-section-heading over the
    // audit replay), NOT a .tf-section-sidebar one — probing for a sidebar there
    // silently yields '' and fails every Moha copy assertion
    mohaOverline: one('#audit .tf-section-heading .tf-overline'),
    mohaTitle: one('#audit .tf-section-heading .tf-section-title'),
    mohaCopy: one('#audit .tf-section-heading .tf-section-copy'),
    auditLaneLabel: one('.tf-control-plane-body .tf-control-audit .tf-runtime-label'),
    auditRecords: $$('.tf-audit-event').map((e) => clean(e.querySelector('b').textContent)),
    auditSelected: $$('.tf-audit-event').findIndex((e) => e.classList.contains('is-selected')),
    // the four records share one pair of detail columns, so click each one and
    // read back what the pane rendered — the HTML only carries record 01
    auditPanes: (() => {
      const btns = $$('.tf-audit-event');
      const d = document.querySelector('.tf-audit-decision');
      const ev = document.querySelector('.tf-audit-evidence');
      if (!btns.length || !d || !ev) return [];
      const out = btns.map((b) => {
        b.click();
        return {
          index: clean(d.querySelector('.tf-audit-panel-label small').textContent),
          icon: d.querySelector('.tf-audit-decision-icon').className
            .replace('tf-audit-decision-icon', '').trim(),
          title: clean(d.querySelector('h3').textContent),
          rows: Array.from(d.querySelectorAll('.tf-audit-decision-details > div')).length,
          evidence: Array.from(ev.querySelectorAll('li')).map((x) => clean(x.textContent)),
          live: b.classList.contains('is-selected') && b.getAttribute('aria-pressed') === 'true',
        };
      });
      btns[0].click();
      return out;
    })(),
    // the XCMP capability band was removed on 2026-09-11 pm: no section, no
    // cards, no entry link -- but the XCMP wording survives in five other places
    xcmpBandGone: !document.querySelector('#gateway')
      && !document.querySelector('.tf-advantage-card')
      && !document.querySelector('.tf-advantage-inner'),
    // textContent, not innerText: the runtime story sits in a tab lane and the
    // hidden lanes are display:none, so innerText would miss them.
    // story 区那句「向下由 XCMP 云管理能力提供多云资源底座」写在 HTML 里，
    // 但 main.js 的 renderControl(0) 水合时会换成当前板块的结果文案，
    // 浏览器侧数不到它。这里只数水合之后仍在的五处。
    xcmpSurvivors: [
      '通过 XCMP 统一纳管多地域资源',
      '向下承接 XCMP 多云资源',
      'XCMP 底座对接现有 Kubernetes',
      'XCMP 云管理']
      .filter((k) => document.body.textContent.includes(k)).length,
    footerWordmark: one('.tf-footer-brand-word > span'),
    // the "all systems operational" pill and the ICP placeholder were dropped
    // from the foot of the page on 2026-09-11
    footerStatusGone: !document.querySelector('.tf-footer-status'),
    footerQuote: one('.tf-footer-bottom > p'),
    airouterEyebrow: one('#tools .tf-section-sidebar .tf-overline'),
    airouterTitle: one('#tools .tf-section-sidebar .tf-section-title'),
    airouterCopy: one('#tools .tf-section-sidebar .tf-section-copy'),
    airouterLinks: $$('#tools .tf-section-sidebar .tf-section-link').map((e) => clean(e.textContent)),
    airouterPanelInSplit: !!document.querySelector('#tools .tf-section-split > .tf-managed-api-code-panel'),
    // AIRouter was authored with its own skin (.tf-managed-api-section / -shell /
    // -intro); it now rides the shared board layout, so compare the *computed*
    // styles of both sidebars instead of trusting the class names
    boardShellEq: (() => {
      const pick = (id) => {
        const split = document.querySelector(id + ' .tf-section-split');
        const side = document.querySelector(id + ' .tf-section-sidebar');
        const over = document.querySelector(id + ' .tf-section-sidebar .tf-overline');
        const title = document.querySelector(id + ' .tf-section-sidebar .tf-section-title');
        const copy = document.querySelector(id + ' .tf-section-sidebar .tf-section-copy');
        if (!split || !side || !over || !title || !copy) return null;
        const cs = (e) => getComputedStyle(e);
        return [cs(split).gridTemplateColumns, cs(split).gap,
          cs(side).padding, cs(side).position,
          cs(over).fontSize, cs(over).fontWeight, cs(over).borderRadius, cs(over).padding,
          cs(title).fontSize, cs(title).fontWeight, cs(title).lineHeight,
          cs(copy).fontSize, cs(copy).lineHeight];
      };
      const a = pick('#runtime');
      const b = pick('#tools');
      return { matched: !!a && !!b && JSON.stringify(a) === JSON.stringify(b), rune: a, airouter: b };
    })(),
    // The Moha board puts its title in a full-width .tf-section-heading instead
    // of a .tf-section-sidebar, so it used to inherit the vendor's base title
    // size (clamp(2.35rem,4vw,3.55rem)) — one step larger than the sidebar
    // variant. custom.css pins it to the sidebar value; assert on the computed
    // size rather than on the class name.
    mohaTitleSizeEqRune: (() => {
      const a = document.querySelector('#audit .tf-section-title');
      const b = document.querySelector('#runtime .tf-section-title');
      if (!a || !b) return { matched: false, moha: null, rune: null };
      const sa = getComputedStyle(a).fontSize;
      const sb = getComputedStyle(b).fontSize;
      return { matched: sa === sb, moha: sa, rune: sb };
    })(),
    mohaTitleInHeading: !!document.querySelector('#audit .tf-section-heading .tf-section-title'),
    bossEyebrow: one('#boss .tf-overline'),
    bossTitle: one('#boss .tf-section-title'),
    bossMetrics: $$('#boss .tf-boss-metric').length,
    bossRows: $$('#boss .tf-boss-row:not(.is-head)').length,
    bossBars: $$('#boss .tf-boss-bars > *').length,
    bossSteps: $$('#boss .tf-gateway-capabilities h3').map((e) => clean(e.textContent)),
    // the Rune Harness planning board was removed on 2026-09-11 pm, so the
    // section element itself must be gone rather than merely emptied
    harnessBoardGone: !document.querySelector('#harness')
      && !document.querySelector('.tf-harness-phase'),
    // the pricing board sells one thing -- a compute subscription -- with
    // optional modules stacked on top; assert the copy on all four cards
    pricingEyebrow: one('.tf-home-pricing-overline'),
    pricingTitle: one('#home-pricing-title'),
    pricingIntro: one('.tf-home-pricing-intro > p'),
    pricingNames: $$('.tf-home-pricing-item h3').map((e) => clean(e.textContent)),
    pricingUnits: $$('.tf-home-pricing-item strong').map((e) => clean(e.textContent)),
    pricingCopies: $$('.tf-home-pricing-item p').map((e) => clean(e.textContent)),
    pricingNote: one('.tf-home-pricing-note > span'),
    faqCount: $$('.tf-faq-list article').length,
    faqAnchors: $$('.tf-faq-list article[id]').map((e) => e.id),
    footerProducts: $$('footer a').map((a) => clean((a.querySelector('.tf-scramble-measure') || a).textContent))
      .filter((x) => /^(产品总览|Rune 智算|Moha 资产|AIRouter · AI聚合网关|BOSS 运营|XCMP 云管理|KubeGems)$/.test(x)),
    ids: $$('section[id]').map((e) => e.id),
    docW: document.documentElement.scrollWidth,
    innerW: window.innerWidth,
    leftover: [
      // 上游残留文案（探针只读 innerText，所以这里查的是可见文字）
      ...['AI Router', 'ChatBox', 'XMCP',
        '每一份资产都可追溯', '看清谁在什么时候访问了什么',
        '达阀机器人', 'sess_checkout_42', 'websearch/search', '你的私有化HuggingFace', '晓石云',
        // the XCMP capability band was removed on 2026-09-11 pm
        'XCMP · 云管理能力', '把多云真正用成一朵云。',
        // footer status pill + ICP placeholder, dropped on 2026-09-11 pm
        '所有服务运行正常', '蜀ICP备',
        // the reference page's generic approval story, retired with the Moha pass
        '一次越权访问被策略拦截']
        .filter((k) => document.body.innerText.includes(k)),
      // 上游品牌名哨兵 —— 与 tools/portal_page.py 的 UPSTREAM_BRAND_RE 同一份判据。
      // 写成正则而不是字面量：既咬得住品牌名被拆成两个词的变体，也让这个名字
      // 在仓库里归零（哨兵不能自己是那唯一的命中项）。
      ...(/pipe\s*llm/i.test(document.body.innerText) ? ['上游品牌名'] : []),
    ],
  };
})()`;
const evaluated = await page.rpc('Runtime.evaluate', { expression: probe, returnByValue: true });
page.close();
if (!evaluated.result || !evaluated.result.value) {
  console.error('probe failed:', JSON.stringify(evaluated, null, 1).slice(0, 800));
  process.exit(1);
}
const v = evaluated.result.value;

// The nav lockup is an <img>, so neither its wordmark nor its colours are in the
// DOM: read the asset itself. tools/gen_icons.py §10 bakes the hero hub's mono
// treatment (grayscale/contrast/brightness on assets/img/icon-mark.svg) into the
// mark's stops, so the brand gradient hexes must not appear in this file.
const navLogoSvg = readFileSync(new URL('../../assets/img/logo.svg', import.meta.url), 'utf8');
// 品牌的另一份 mark（favicon / hero hub / Harness 带标共用同一张图），
// 与 logo 的 mark 保持同形 —— 见 gen_icons.py §6 与 §10。
const hubMarkSvg = readFileSync(new URL('../../assets/img/icon-mark.svg', import.meta.url), 'utf8');

const eq = (label, got, want) => {
  const ok = JSON.stringify(got) === JSON.stringify(want);
  console.log((ok ? '  ok   ' : '  FAIL ') + label + (ok ? '' : `\n         got  ${JSON.stringify(got)}\n         want ${JSON.stringify(want)}`));
  return ok;
};
const has = (label, got, needle) => {
  const ok = got.includes(needle);
  console.log((ok ? '  ok   ' : '  FAIL ') + label + (ok ? '' : `  (missing ${JSON.stringify(needle)})`));
  return ok;
};
const results = [
  eq('four boards in the product dropdown', v.navTitles.slice(0, 4), ['Rune', 'Moha', 'AIRouter', 'BOSS']),
  // 「关于我们」下拉：开源项目现在指向站外 KubeGems，加入我们整项移除（2026-09-11）
  eq('company dropdown lists four entries', v.companyNav.map((e) => e.title),
    ['公司简介', '公司动态', '开源项目', '联系我们']),
  eq('company dropdown carries the expected targets', v.companyNav.map((e) => e.href),
    ['/about', '/blog', 'https://www.kubegems.io/', '/contact']),
  has('the opensource entry opens in a new tab', String(v.companyNav[2].blank), 'true'),
  has('the contact entry stays in-site', String(v.companyNav[3].blank), 'false'),
  // 顶层菜单「解决方案」2026-09-11 改指演示站第一页（见 stage_nav_menu）。
  // 按 label 查找而不是按索引 —— 这个选择器还命中两个下拉 trigger（button，
  // 无 href）与「联系销售」，索引会随上游增删项漂移。
  eq('the solutions menu entry points at /solutions/',
    (v.navMenu.find((e) => e.title === '解决方案') || {}).href,
    '/solutions/'),
  // 商务出口统一收口 /contact（2026-09-11 晚（十三），见 reshape_home.py 的
  // stage_contact_retarget）。这里只核导航条右侧那条 CTA —— 它是四条里唯一能在
  // 现有采集字段（navMenu）里读到的；页脚两条与移动抽屉那条由 Python 守卫按
  // data-page-node-id 断言，浏览器通道看不到 node-id 的语义，别在这里重复实现一遍。
  // 注意按 label 找而不是按索引：navMenu 里还有两个下拉 trigger（button，无 href）。
  eq('the nav sales CTA points at the contact page',
    (v.navMenu.find((e) => e.title === '联系销售') || {}).href, '/contact'),
  eq('nav logo keeps its asset', v.navLogo && v.navLogo.src, 'assets/img/logo.svg'),
  eq('nav logo announces the company', v.navLogo && v.navLogo.alt, '破晓石科技 logo'),
  eq('nav logo wordmark names the company', /<text[^>]*>破晓石科技<\/text>/.test(navLogoSvg), true),
  eq('nav logo mark is mono, like the hub glyph',
    /7DF3F0|2CC7D8|8E7BFF|5A46E0/i.test(navLogoSvg), false),
  // 两条 mark 顶部对齐（2026-09-11 用户要求，见 gen_icons.py §10 的注释）。
  // 这是一个纯视觉约定，图画错不会有任何报错 —— 而且旧坐标（右条低 4）看着
  // 也挺正常，最容易被人「顺手改回去」，所以在这里钉死。
  eq('nav logo bars share one top edge', (() => {
    const ys = [...navLogoSvg.matchAll(/<rect x="[-\d.]+" y="([-\d.]+)"/g)].map((m) => m[1]);
    return ys.length === 2 && ys[0] === ys[1];
  })(), true),
  // 渐变必须跟着矩形走：右条上移后 y1/y2 还停在旧位置的话，色阶会整体偏下
  eq('nav logo short bar gradient tracks the bar', (() => {
    const g = navLogoSvg.match(/id="lg-mono" x1="[-\d.]+" y1="([-\d.]+)" x2="[-\d.]+" y2="([-\d.]+)"/);
    const r = navLogoSvg.match(/<rect x="11\.4" y="([-\d.]+)" width="7\.6" height="([-\d.]+)"/);
    if (!g || !r) return false;
    return Number(g[1]) === Number(r[1])
      && Number(g[2]) === Number(r[1]) + Number(r[2]);
  })(), true),
  // brand mark（favicon / hero hub / Harness 带标）。同一天改成顶部对齐，
  // 两条 mark 从此几何同源（nav lockup 是它的 0.5x）—— 断言也一起钉住，
  // 免得只改一边又飘回去。
  eq('brand mark bars share one top edge', (() => {
    const ys = [...hubMarkSvg.matchAll(/<rect x="[-\d.]+" y="([-\d.]+)"/g)].map((m) => m[1]);
    return ys.length === 2 && ys[0] === ys[1];
  })(), true),
  eq('brand mark short bar gradient tracks the bar', (() => {
    const g = hubMarkSvg.match(/id="mk-violet" x1="[-\d.]+" y1="([-\d.]+)" x2="[-\d.]+" y2="([-\d.]+)"/);
    const r = hubMarkSvg.match(/<rect x="31" y="([-\d.]+)" width="15" height="([-\d.]+)"/);
    if (!g || !r) return false;
    return Number(g[1]) === Number(r[1])
      && Number(g[2]) === Number(r[1]) + Number(r[2]);
  })(), true),
  // 两个文件的绑定关系：bar 尺寸恰好 2:1（48/30 vs 24/15），顶部关系一致。
  // 这条是「同一份素材只声明一次」的可执行版本 —— 谁只调一边就会在这里断。
  eq('the two marks keep the same bar geometry at 2:1', (() => {
    const dims = (svg) => [...svg.matchAll(/<rect x="[-\d.]+" (?:y="[-\d.]+" )?width="([\d.]+)" height="([\d.]+)"/g)]
      .map((m) => [Number(m[1]), Number(m[2])]);
    const [hub, nav] = [dims(hubMarkSvg), dims(navLogoSvg)];
    if (hub.length !== 2 || nav.length !== 2) return false;
    return hub.every((d, i) => d[1] === nav[i][1] * 2);
  })(), true),
  eq('product dropdown icons keep their stroke', v.navDropdownIconStrokes,
    ['2px', '2px', '2px', '2px']),
  eq('hero slogan leads with private AI compute & token operations', v.heroTitle, '私有化 AI 算力与 Token 运营底座'),
  eq('hero subtitle speaks directly to compute centers & enterprise buyers', v.heroSubtitle,
    '面向智算中心与政企私有机房：统一池化英伟达与国产异构算力卡，一站式交付大模型训推、私有模型资产仓、企业级 AI 网关与多租户计量结算，支持 100% 私有化与离线部署。'),
  eq('hero overline names Rune AI 2.0', v.heroOverline, '晓石 Rune AI 智算平台 2.0'),
  eq('overline carries no leading mark', v.heroOrb, 0),
  eq('orb arc is animated', v.heroOrbSpin.includes('tf-thinking-spin'), true),
  eq('orb core is animated', v.heroOrbCore.includes('tf-thinking-breathe'), true),
  eq('one thinking orb on the page, on the chat avatar', v.heroOrbCount, 1),
  eq('static play triangle is suppressed', v.heroOrbTriangle, 'none'),
  eq('hero pills list the four boards', v.heroPills,
    ['Rune 智算', 'Moha 资产', 'AIRouter · AI聚合网关', 'BOSS 运营']),
  eq('hero chat asks in plain language', v.chatUser, '部署 DeepSeek V4.1 Flash'),
  eq('hero chat stacks a thinking and a settled label', v.chatStates, ['正在思考', '已处理']),
  eq('the two chat labels cross-fade off one timeline', v.chatStateTimeline,
    ['tf-chat-thinking-visible/9.6s', 'tf-chat-state-settled/9.6s']),
  eq('hero chat animates three thinking dots', v.chatDots, 3),
  eq('thinking dots retire when the label settles', v.chatDotsTimeline, 'tf-chat-thinking-visible/9.6s'),
  eq('hero chat reuses the thinking mark', v.chatAvatarOrb, true),
  eq('hero chat reports the deploy result', v.chatDone, '✔模型已调度部署完成'),
  eq('deploy result is rendered in success green', v.chatDoneColor, 'rgb(138, 255, 193)'),
  eq('hero chat rows share one CSS timeline', v.chatTimeline,
    ['tf-chat-turn-user/9.6s', 'tf-chat-turn-ai/9.6s', 'tf-chat-turn-done/9.6s']),
  eq('centre terminal is titled Rune Harness', v.terminalTitles, ['~/moha', 'Rune Harness', '~/airouter']),
  has('document title names Rune AI platform', v.title, '晓石 Rune AI 智算平台'),
  eq('document title matches HOME_TITLE', v.title,
    '晓石 Rune AI 智算平台 — 私有化 AI 算力与 Token 运营底座 | 破晓石科技'),
  eq('control plane exposes four tabs', v.tabs, ['01Rune', '02Moha', '03AIRouter', '04BOSS']),
  eq('control plane exposes four lanes', v.lanes, ['runtime', 'audit', 'airouter', 'boss']),
  eq('harness band lists its four chips', v.harnessChips,
    ['Harness', 'Agents', 'Skills', 'Execute']),
  eq('the XCMP capability band is gone', v.xcmpBandGone, true),
  eq('XCMP wording survives in the four expected places', v.xcmpSurvivors, 4),
  eq('footer wordmark carries the company name', v.footerWordmark, '破晓石科技'),
  eq('the all-systems-operational pill is gone', v.footerStatusGone, true),
  eq('copyright line keeps company and address only', v.footerQuote,
    '© 2026 成都破晓石科技有限公司 · 四川省成都市高新区银泰悦坊17号楼9层'),
  eq('Rune board overline reads Rune · AI 训推平台', v.runeOverline, 'Rune · AI 训推平台'),
  eq('Rune board headline', v.runeTitle, '异构算力即插即用，大模型训推开箱上线'),
  eq('Rune board copy', v.runeCopy,
    '统一池化英伟达与华为昇腾、海光、天数、平头哥等加速卡，支持整卡与虚拟化切分、PD 分离分布式推理、批量推理及节点级数据预热，显著缩短百 GB 大模型冷启动与扩容耗时。'),
  eq('Moha board overline', v.mohaOverline, 'Moha · AI 资产仓库'),
  eq('Moha board headline', v.mohaTitle, '私有化 AI 资产仓，核心模型与语料可用不可拷'),
  eq('Moha board copy', v.mohaCopy, '支持内网离线环境下开源模型镜像同步、国密与 KMS 模型加密解锁运行，统一管理模型、数据集、镜像与魔空间版本溯源。'),
  eq('Moha board headline sits in the full-width heading block', v.mohaTitleInHeading, true),
  eq('Moha board headline is the same size as the Rune board one',
    v.mohaTitleSizeEqRune.matched, true),
  eq('control plane lane 02 uses unified Moha naming', v.auditLaneLabel, '2 / Moha · AI 资产仓库'),
  eq('audit timeline lists the four Moha records', v.auditRecords,
    ['moha.push', 'encrypt.aes256', 'access.grant', 'rune.pull']),
  eq('record 01 is selected on load', v.auditSelected, 0),
  eq('each record renders its own decision pane', v.auditPanes.map((p) => p.title), [
    '上传即入库，版本自动冻结。',
    '落盘即加密，密钥留在你自己手里。',
    '一次越权的资产读取被拦截。',
    '训练拉取了哪份资产，同样留痕。']),
  eq('the pane index follows the click', v.auditPanes.map((p) => p.index),
    ['01 / 04', '02 / 04', '03 / 04', '04 / 04']),
  eq('the pane accent follows the record', v.auditPanes.map((p) => p.icon),
    ['is-cyan', 'is-green', 'is-amber', 'is-violet']),
  eq('every pane keeps three detail rows', v.auditPanes.map((p) => p.rows), [3, 3, 3, 3]),
  eq('every pane keeps three evidence items', v.auditPanes.map((p) => p.evidence.length), [3, 3, 3, 3]),
  eq('clicking a record sets it selected and pressed', v.auditPanes.map((p) => p.live),
    [true, true, true, true]),
  has('AIRouter section overline reads AIRouter · AI聚合网关', v.airouterEyebrow,
    'AIRouter · AI聚合网关'),
  eq('AIRouter board rides the shared panel layout', v.boardShellEq.matched, true),
  eq('AIRouter board headline', v.airouterTitle, '一行地址接入内外网大模型，稳路由、控配额'),
  eq('AIRouter board copy',
    v.airouterCopy,
    'AIRouter 是晓石 Rune AI 的企业级 AI聚合网关：业务零改代码接入集群自建推理与公有云大模型，支持多渠道健康探测与故障自动切流、部门周期 Token 套餐配额、敏感词安全护栏，并实时监控首字延迟（TTFT）与 Agent 工具调用（Tool Call）趋势。'),
  eq('AIRouter keeps a single entry link on the board link style', v.airouterLinks,
    ['了解 AIRouter']),
  eq('the AIRouter code panel stays inside the shared grid', v.airouterPanelInSplit, true),
  has('BOSS section overline reads BOSS · 智算运营平台', v.bossEyebrow, 'BOSS · 智算运营平台'),
  has('BOSS board headline', v.bossTitle, '从多租户配额到算力与 Token 结算，一套后台闭环'),
  eq('BOSS panel shows four metrics', v.bossMetrics, 4),
  eq('BOSS panel lists six tenants', v.bossRows, 6),
  eq('BOSS panel charts eight periods', v.bossBars, 8),
  eq('BOSS names its three operating steps', v.bossSteps, ['OEM 门户与租户开户', '异构配额与容量治理', '算力与 Token 统一结算']),
  eq('the Rune Harness planning board is gone', v.harnessBoardGone, true),
  eq('pricing board overline', v.pricingEyebrow, '灵活商用授权_'),
  eq('pricing board headline', v.pricingTitle, '按算力规模订阅，零 Token 流水抽成。'),
  eq('pricing board intro', v.pricingIntro,
    '支持单底座起步、按需增配功能模块；平台按纳管加速卡或节点规模周期订阅，客户自有算力与 Token 运营收益 100% 归属运营方。'),
  eq('pricing covers the four boards', v.pricingNames, ['Rune', 'Moha', 'AIRouter', 'BOSS']),
  eq('every board names its commercial capability tier', v.pricingUnits,
    ['算力底座 · 训推编排', '私有资产 · 加密托管', '企业网关 · Token 路由', '运营结算 · OEM 交付']),
  eq('each card names the concrete buyer deliverables', v.pricingCopies,
    ['含异构 GPU/国产 NPU 池化、整卡与虚拟化切分、分布式微调、PD 分离高并发推理及节点数据预热。',
      '含模型、数据集、镜像与魔空间版本库，支持离线开源同步、国密/KMS 模型加密运行与拉取审计。',
      '含 OpenAI/Claude 统一入口、多渠道故障自动切流、周期套餐配额、敏感词护栏与 Tool Call 调用分析。',
      '含机构专属 OEM 品牌定制、多租户配额审批、算力 SKU 与网关 Token 统一商品目录定价及计量出账。']),
  eq('pricing note explains delivery & SLA options', v.pricingNote,
    '可配套提供内网离线部署、国产算力芯片联调、OEM 专属换标与 7×24 企业级 SLA 维保；模块可随业务规模按周期增配。'),
  eq('FAQ carries nine entries', v.faqCount, 9),
  eq('each FAQ entry has its own anchor', v.faqAnchors, [
    'faq-matrix', 'faq-difference', 'faq-integration', 'faq-gpu', 'faq-private',
    'faq-moha-records', 'faq-trial', 'faq-boss', 'faq-harness']),
  eq('footer product column is complete', v.footerProducts,
    ['产品总览', 'Rune 智算', 'Moha 资产', 'AIRouter · AI聚合网关', 'BOSS 运营', 'XCMP 云管理', 'KubeGems']),
  // the XCMP band was cut from the foot of the page, so the closing CTA is now
  // the last block: the FAQ must still precede it
  eq('section order is stable, CTA last', v.ids,
    ['home', 'runtime', 'audit', 'tools', 'boss', 'pricing', 'blog', 'faq']),
  eq('no rebrand leftovers', v.leftover, []),
  eq('no horizontal overflow', v.docW <= v.innerW, true),
  eq('no runtime errors', errors, []),
];
const failed = results.filter((r) => !r).length;
console.log(`\n${failed === 0 ? 'PASS' : 'FAIL'} — ${results.length - failed}/${results.length} checks`);
process.exit(failed === 0 ? 0 : 1);
