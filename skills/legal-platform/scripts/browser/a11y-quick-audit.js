/*
 * a11y-quick-audit.js — fast WCAG 2.2 AA spot check of the live page, using computed styles.
 *
 * Paste into DevTools → Console, or run with a browser tool (javascript tool / Playwright page.evaluate).
 * Run it on: home, sign-up/login, the main feature, checkout or paywall, a form, the cookie banner open.
 *
 * Checks: html lang, title, images without alt, links/buttons without an accessible name, form fields without
 * labels, positive tabindex, heading structure, text contrast (computed colour vs effective background),
 * target size < 24×24, zoom blocked, autoplay media, iframes without title, duplicate ids, vague link text,
 * and (heuristic) focusable elements whose focus state looks identical to the normal state.
 * Automated checks find roughly a third of problems: also tab through the page and try a screen reader.
 * Returns JSON (also printed with console.table).
 */
(() => {
  const MAX = 25;
  const out = { url: location.href, when: new Date().toISOString(), summary: {}, issues: {} };
  const add = (key, wcag, item) => { (out.issues[key] = out.issues[key] || { wcag, count: 0, examples: [] }); out.issues[key].count++; if (out.issues[key].examples.length < MAX) out.issues[key].examples.push(item); };
  const sel = (el) => {
    if (!el || el.nodeType !== 1) return '';
    if (el.id) return `${el.tagName.toLowerCase()}#${el.id}`;
    const parts = [];
    for (let e = el, i = 0; e && e.nodeType === 1 && i < 3; e = e.parentElement, i++) {
      let s = e.tagName.toLowerCase();
      const cls = [...e.classList].filter((c) => !/^(css|sc|jsx|svelte|astro)-|[:[\]/]/.test(c)).slice(0, 2);
      if (cls.length) s += '.' + cls.join('.');
      const sib = e.parentElement ? [...e.parentElement.children].filter((c) => c.tagName === e.tagName) : [];
      if (sib.length > 1) s += `:nth-of-type(${sib.indexOf(e) + 1})`;
      parts.unshift(s);
      if (e.id) break;
    }
    return parts.join(' > ');
  };
  const visible = (el) => {
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none' && cs.opacity !== '0' && !el.closest('[aria-hidden="true"],[hidden],[inert]');
  };
  const text = (el) => (el.textContent || '').replace(/\s+/g, ' ').trim();
  const accName = (el) => {
    const lb = el.getAttribute('aria-labelledby');
    if (lb) { const t = lb.split(/\s+/).map((id) => document.getElementById(id)).filter(Boolean).map(text).join(' ').trim(); if (t) return t; }
    const al = el.getAttribute('aria-label'); if (al && al.trim()) return al.trim();
    if (el.labels && el.labels.length) { const t = [...el.labels].map(text).join(' ').trim(); if (t) return t; }
    const t = text(el); if (t) return t;
    const img = el.querySelector && el.querySelector('img[alt]:not([alt=""]), svg[aria-label], [role="img"][aria-label]');
    if (img) return img.getAttribute('alt') || img.getAttribute('aria-label');
    const sr = el.querySelector && el.querySelector('title'); if (sr && text(sr)) return text(sr);
    return (el.getAttribute('title') || el.getAttribute('placeholder') || el.value || '').trim();
  };

  // --- document
  const lang = document.documentElement.getAttribute('lang');
  if (!lang) add('html-lang-missing', '3.1.1', 'html element has no lang attribute');
  if (!document.title.trim()) add('title-missing', '2.4.2', 'page has no <title>');
  const vp = document.querySelector('meta[name="viewport"]');
  if (vp && /user-scalable\s*=\s*(no|0)|maximum-scale\s*=\s*1(\.0+)?(?![\d.])/i.test(vp.content)) add('zoom-blocked', '1.4.4', vp.content);

  // --- images
  document.querySelectorAll('img').forEach((img) => {
    if (!visible(img) || img.closest('[aria-hidden="true"]')) return;
    if (!img.hasAttribute('alt') && img.getAttribute('role') !== 'presentation') add('img-no-alt', '1.1.1', { el: sel(img), src: (img.currentSrc || img.src).slice(0, 100) });
    else if (/\.(png|jpe?g|webp|gif|svg|avif)$|^(img|image|photo|picture|dsc|screenshot)[\s_-]?\d*$/i.test((img.alt || '').trim())) add('img-alt-filename', '1.1.1', { el: sel(img), alt: img.alt });
  });
  document.querySelectorAll('svg').forEach((svg) => {
    if (!visible(svg) || svg.closest('a,button,[role="button"]')) return;
    if (svg.getAttribute('role') === 'img' && !accName(svg)) add('svg-img-no-name', '1.1.1', sel(svg));
  });

  // --- names of interactive elements
  document.querySelectorAll('a[href], button, [role="button"], [role="link"], [role="tab"], [role="menuitem"], input[type="submit"], input[type="button"], input[type="image"]').forEach((el) => {
    if (!visible(el)) return;
    const n = el.tagName === 'INPUT' && el.type === 'image' ? (el.alt || '') : accName(el);
    if (!n) add('control-no-name', '4.1.2 / 2.4.4', { el: sel(el), html: el.outerHTML.slice(0, 120) });
    else if (el.matches('a[href]') && /^(click here|here|read more|more|learn more|clicca qui|qui|leggi (di )?più|scopri di più|mehr|hier)$/i.test(n)) add('link-text-vague', '2.4.4', { el: sel(el), text: n });
  });

  // --- form fields
  document.querySelectorAll('input:not([type="hidden"]):not([type="submit"]):not([type="button"]):not([type="image"]):not([type="reset"]), select, textarea, [role="textbox"], [role="combobox"], [role="checkbox"], [role="switch"]').forEach((el) => {
    if (!visible(el)) return;
    const hasLabel = (el.labels && el.labels.length && [...el.labels].some((l) => text(l))) || (el.getAttribute('aria-label') || '').trim() || el.getAttribute('aria-labelledby') || (el.getAttribute('title') || '').trim();
    if (!hasLabel) add('field-no-label', '1.3.1 / 3.3.2 / 4.1.2', { el: sel(el), type: el.type || el.getAttribute('role'), placeholder: el.getAttribute('placeholder') || '' });
    if (el.matches('input[type="checkbox"]') && el.checked && /newsletter|marketing|offer|promo|consent|consenso|partner|sms/i.test((el.labels && el.labels[0] && text(el.labels[0])) || el.name || '')) add('prechecked-consent', 'GDPR Art. 7 (not WCAG)', sel(el));
    if (el.matches('input[type="password"]') && el.getAttribute('onpaste')) add('paste-blocked', '3.3.8', sel(el));
  });

  // --- tabindex, iframes, ids
  document.querySelectorAll('[tabindex]').forEach((el) => { if (parseInt(el.getAttribute('tabindex'), 10) > 0) add('tabindex-positive', '2.4.3', sel(el)); });
  document.querySelectorAll('iframe').forEach((f) => { if (visible(f) && !(f.title || '').trim() && !f.getAttribute('aria-label')) add('iframe-no-title', '4.1.2', { el: sel(f), src: (f.src || '').slice(0, 100) }); });
  const ids = {}; document.querySelectorAll('[id]').forEach((el) => { ids[el.id] = (ids[el.id] || 0) + 1; });
  Object.entries(ids).filter(([, n]) => n > 1).forEach(([id, n]) => { if (document.querySelector(`[aria-labelledby~="${CSS.escape(id)}"],[aria-describedby~="${CSS.escape(id)}"],label[for="${CSS.escape(id)}"]`)) add('duplicate-id-referenced', '1.3.1 / 4.1.2', `${id} ×${n}`); });

  // --- headings
  const hs = [...document.querySelectorAll('h1,h2,h3,h4,h5,h6,[role="heading"]')].filter(visible);
  const h1 = hs.filter((h) => h.tagName === 'H1' || h.getAttribute('aria-level') === '1').length;
  if (h1 === 0) add('no-h1', '1.3.1 / 2.4.6', 'no visible h1');
  let prev = 0;
  hs.forEach((h) => { const lv = h.tagName[0] === 'H' ? +h.tagName[1] : +(h.getAttribute('aria-level') || 2); if (prev && lv > prev + 1) add('heading-skip', '1.3.1', `${'h' + prev} → ${'h' + lv}: "${text(h).slice(0, 60)}"`); prev = lv; });
  if (!document.querySelector('main,[role="main"]')) add('no-main-landmark', '1.3.1 / 2.4.1', 'no <main> landmark');

  // --- media
  document.querySelectorAll('video[autoplay], audio[autoplay]').forEach((m) => { if (!m.muted) add('autoplay-sound', '1.4.2', sel(m)); });
  document.querySelectorAll('video').forEach((v) => { if (visible(v) && !v.querySelector('track[kind="captions"],track[kind="subtitles"]') && !v.muted) add('video-no-captions-track', '1.2.2 (verify: captions may be burned in)', sel(v)); });

  // --- contrast
  const parse = (c) => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(/[\s,/]+/).filter(Boolean).map(Number); return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 }; };
  const lum = ({ r, g, b }) => { const f = (v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
  const blend = (top, bot) => ({ r: top.r * top.a + bot.r * (1 - top.a), g: top.g * top.a + bot.g * (1 - top.a), b: top.b * top.a + bot.b * (1 - top.a), a: 1 });
  const bgOf = (el) => {
    const layers = [];
    for (let e = el; e; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.backgroundImage && cs.backgroundImage !== 'none') return { image: true };
      const c = parse(cs.backgroundColor);
      if (c && c.a > 0) { layers.push(c); if (c.a >= 1) break; }
    }
    let bg = { r: 255, g: 255, b: 255, a: 1 };
    for (let i = layers.length - 1; i >= 0; i--) bg = blend(layers[i], bg);
    return bg;
  };
  const toHex = ({ r, g, b }) => '#' + [r, g, b].map((v) => Math.round(v).toString(16).padStart(2, '0')).join('');
  const seen = new Set(); let checked = 0, manual = 0;
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, { acceptNode: (n) => (n.nodeValue.trim().length > 1 ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT) });
  while (walker.nextNode()) {
    const el = walker.currentNode.parentElement;
    if (!el || seen.has(el) || ['SCRIPT', 'STYLE', 'NOSCRIPT', 'OPTION'].includes(el.tagName) || !visible(el)) continue;
    seen.add(el);
    const cs = getComputedStyle(el);
    const fg0 = parse(cs.color); if (!fg0) continue;
    const bg = bgOf(el);
    if (bg.image) { manual++; continue; }
    const fg = fg0.a < 1 ? blend(fg0, bg) : fg0;
    const l1 = lum(fg), l2 = lum(bg);
    const ratio = (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
    const size = parseFloat(cs.fontSize), weight = parseInt(cs.fontWeight, 10) || 400;
    const large = size >= 24 || (size >= 18.66 && weight >= 700);
    const need = large ? 3 : 4.5;
    checked++;
    const disabled = el.closest('[disabled],[aria-disabled="true"]');
    if (ratio < need && !disabled) add('contrast', large ? '1.4.3 (large text 3:1)' : '1.4.3 (4.5:1)', { el: sel(el), text: text(el).slice(0, 50), fg: toHex(fg), bg: toHex(bg), ratio: Math.round(ratio * 100) / 100, need, size: size + 'px' });
  }
  out.summary.contrast = { textElementsChecked: checked, overImagesOrGradients_checkManually: manual };

  // --- target size (2.5.8) for standalone controls, with the spacing exception
  const targets = [...document.querySelectorAll('button, [role="button"], input[type="checkbox"], input[type="radio"], select, a[href]')]
    .filter((el) => visible(el) && !(el.matches('a[href]') && el.closest('p,li,td,dd') && getComputedStyle(el).display === 'inline')) // inline links in text are exempt
    .map((el) => ({ el, r: el.getBoundingClientRect() }));
  const centre = (r) => [r.left + r.width / 2, r.top + r.height / 2];
  const distToRect = ([x, y], r) => Math.hypot(Math.max(r.left - x, 0, x - r.right), Math.max(r.top - y, 0, y - r.bottom));
  const small = targets.filter(({ el, r }) => {
    if (r.width >= 24 && r.height >= 24) return false;
    const lbl = el.labels && el.labels[0] ? el.labels[0].getBoundingClientRect() : null;
    return !(lbl && lbl.width >= 24 && lbl.height >= 24); // clickable label enlarges the target
  });
  small.forEach(({ el, r }) => {
    const c = centre(r);
    // passes if a 24px circle on its centre touches no other target and no other undersized target's circle
    const crowded = targets.some((t) => t.el !== el && !t.el.contains(el) && !el.contains(t.el) &&
      (distToRect(c, t.r) < 12 || (small.some((s) => s.el === t.el) && Math.hypot(c[0] - centre(t.r)[0], c[1] - centre(t.r)[1]) < 24)));
    if (crowded) add('target-small', '2.5.8 (under 24×24 and too close to another target)', { el: sel(el), size: `${Math.round(r.width)}×${Math.round(r.height)}` });
  });

  // --- focus visibility (heuristic)
  const props = ['outlineStyle', 'outlineWidth', 'outlineColor', 'boxShadow', 'borderColor', 'backgroundColor', 'textDecorationLine'];
  const focusables = [...document.querySelectorAll('a[href], button, input:not([type="hidden"]), select, textarea, [tabindex="0"]')].filter(visible).slice(0, 40);
  const active = document.activeElement;
  let noFocus = 0, focusSkipped = 0;
  focusables.forEach((el) => {
    const before = getComputedStyle(el); const b = props.map((p) => before[p]).join('|');
    el.focus({ preventScroll: true });
    if (!el.matches(':focus')) { focusSkipped++; return; }  // window not focused (background tab): :focus styles don't apply
    const after = getComputedStyle(el); const a = props.map((p) => after[p]).join('|');
    if (a === b || (after.outlineStyle === 'none' && after.boxShadow === 'none' && b.split('|').slice(3).join('|') === a.split('|').slice(3).join('|'))) { noFocus++; add('focus-not-visible?', '2.4.7 (heuristic: confirm by pressing Tab)', sel(el)); }
  });
  if (active && active.focus) active.focus({ preventScroll: true });
  out.summary.focusChecked = focusables.length - focusSkipped;
  if (focusSkipped) out.summary.focusCheckSkipped = `${focusSkipped} element(s): the page window isn't focused, so focus styles can't be measured. Bring the tab to the front and re-run, or press Tab through the page.`;

  out.summary.issueTypes = Object.keys(out.issues).length;
  out.summary.total = Object.values(out.issues).reduce((s, i) => s + i.count, 0);
  out.summary.note = 'Automated checks catch about a third of issues. Also: keyboard-only walk-through, screen reader, 200% zoom, 320px width.';
  console.log('%cA11y quick audit: ' + out.summary.total + ' issues in ' + out.summary.issueTypes + ' types', 'font-weight:bold');
  console.table(Object.entries(out.issues).map(([k, v]) => ({ issue: k, wcag: v.wcag, count: v.count })));
  return out;
})();
