/*
 * consent-precheck.js — what does this page store and contact WITHOUT consent?
 *
 * Run it in a FRESH browser profile (no stored consent), before clicking the banner:
 *   - paste into DevTools → Console, or
 *   - run it with a browser tool (Claude in Chrome / built-in browser javascript tool, Playwright page.evaluate).
 * Run it again after "Reject all" (reload + navigate a couple of pages), then after "Accept all".
 *
 * Reports: cookies visible to JS, localStorage/sessionStorage keys, third-party hosts contacted (Resource Timing),
 * iframes and scripts from other hosts, known trackers, Google Consent Mode state, GPC signal.
 * Limits: HttpOnly cookies are invisible to JS (check DevTools → Application → Cookies); requests made before the
 * Resource Timing buffer filled or from service workers may be missing; this is evidence, not a full proxy capture.
 * Returns a JSON object (also printed with console.table).
 */
(() => {
  const KNOWN = [
    [/google-analytics\.com|analytics\.google\.com|googletagmanager\.com/, 'Google Analytics / Tag Manager', 'analytics/marketing'],
    [/doubleclick\.net|googlesyndication\.com|googleadservices\.com|google\.[a-z.]+\/pagead|adservice\.google/, 'Google Ads', 'marketing'],
    [/connect\.facebook\.net|facebook\.com\/tr/, 'Meta Pixel', 'marketing'],
    [/analytics\.tiktok\.com/, 'TikTok Pixel', 'marketing'],
    [/snap\.licdn\.com|px\.ads\.linkedin\.com/, 'LinkedIn Insight', 'marketing'],
    [/bat\.bing\.com|clarity\.ms/, 'Microsoft Ads / Clarity', 'marketing/analytics'],
    [/ct\.pinterest\.com|s\.pinimg\.com\/ct/, 'Pinterest Tag', 'marketing'],
    [/sc-static\.net|tr\.snapchat\.com/, 'Snap Pixel', 'marketing'],
    [/static\.ads-twitter\.com|analytics\.twitter\.com|t\.co\/i\/adsct/, 'X Pixel', 'marketing'],
    [/hotjar\.com|hotjar\.io/, 'Hotjar', 'analytics'],
    [/segment\.(com|io)/, 'Segment', 'analytics'],
    [/mixpanel\.com/, 'Mixpanel', 'analytics'],
    [/amplitude\.com/, 'Amplitude', 'analytics'],
    [/posthog\.com/, 'PostHog', 'analytics'],
    [/heapanalytics\.com|heap-api\.com/, 'Heap', 'analytics'],
    [/fullstory\.com|logrocket\.(io|com)|mouseflow\.com|smartlook\.com|crazyegg\.com/, 'Session replay', 'analytics'],
    [/intercom\.io|intercomcdn\.com/, 'Intercom', 'functional'],
    [/hs-scripts\.com|hs-analytics\.net|hubspot\.com|hsforms\.(com|net)/, 'HubSpot', 'marketing'],
    [/crisp\.chat|tawk\.to|driftt\.com|drift\.com|zdassets\.com|zopim/, 'Chat widget', 'functional'],
    [/youtube\.com|ytimg\.com|youtube-nocookie\.com|googlevideo\.com/, 'YouTube', 'marketing/functional'],
    [/vimeo\.com|vimeocdn\.com/, 'Vimeo', 'functional'],
    [/maps\.googleapis\.com|maps\.gstatic\.com|google\.com\/maps/, 'Google Maps', 'functional'],
    [/fonts\.googleapis\.com|fonts\.gstatic\.com/, 'Google Fonts (IP to Google)', 'third-party font'],
    [/use\.typekit\.net|p\.typekit\.net/, 'Adobe Fonts', 'third-party font'],
    [/recaptcha|gstatic\.com\/recaptcha/, 'Google reCAPTCHA', 'disclose'],
    [/sentry\.io|ingest\.sentry|browser\.sentry-cdn/, 'Sentry', 'processor (error monitoring)'],
    [/js\.stripe\.com|m\.stripe\.network|api\.stripe\.com/, 'Stripe', 'necessary on payment pages; disclose'],
    [/cdn\.jsdelivr\.net|unpkg\.com|cdnjs\.cloudflare\.com/, 'Public CDN (IP to CDN)', 'consider self-hosting'],
    [/plausible\.io|usefathom\.com|simpleanalytics|umami/, 'Cookieless analytics', 'disclose (no consent if truly cookieless)'],
    [/consent\.cookiebot\.com|cookielaw\.org|onetrust|iubenda|usercentrics|cookieyes|didomi|osano|termly/, 'Consent platform', 'necessary']
  ];
  const TRACKER_COOKIES = /^(_ga|_gid|_gat|_gcl_|_fbp|_fbc|fr$|_hj|_clck|_clsk|_uetsid|_uetvid|MUID|_ttp|_tt_|li_|lidc|bcookie|_pin_|ajs_|mp_|amp_|AMP_|ph_|intercom-|hubspotutk|__hs|__hstc|_derived_epik|_scid|_rdt_uuid|_pk_|_hjSession)/;
  const host = location.hostname.replace(/^www\./, '');
  const parts = host.split('.');
  const twoLevel = /^(co|com|org|net|gov|ac|edu|ne|or)\.[a-z]{2}$/.test(parts.slice(-2).join('.'));  // co.uk, com.au, co.jp…
  const base = /^[\d.]+$|:/.test(host) ? host : parts.slice(twoLevel ? -3 : -2).join('.');
  const isThird = (h) => { const x = h.replace(/^www\./, ''); return !(x === host || x.endsWith('.' + base) || x === base); };
  const classify = (url) => { for (const [re, name, cat] of KNOWN) if (re.test(url)) return { vendor: name, category: cat }; return { vendor: '', category: '' }; };

  const cookies = document.cookie ? document.cookie.split('; ').map((c) => c.split('=')[0]) : [];
  const storage = (s) => { try { return Object.keys(s); } catch (e) { return ['(blocked)']; } };
  const ls = storage(localStorage), ss = storage(sessionStorage);

  const resources = performance.getEntriesByType('resource').map((e) => e.name).concat(
    [...document.scripts].map((s) => s.src).filter(Boolean),
    [...document.querySelectorAll('iframe[src]')].map((f) => f.src),
    [...document.querySelectorAll('link[href]')].map((l) => l.href)
  );
  const hosts = {};
  for (const u of resources) {
    let h; try { h = new URL(u, location.href).hostname; } catch (e) { continue; }
    if (!h || !isThird(h)) continue;
    const k = classify(u);
    hosts[h] = hosts[h] || { host: h, requests: 0, vendor: k.vendor, category: k.category, example: u.slice(0, 120) };
    hosts[h].requests++;
  }
  const third = Object.values(hosts).sort((a, b) => b.requests - a.requests);
  const trackerHosts = third.filter((t) => t.vendor && !/necessary|Consent platform|Cookieless/.test(t.category + t.vendor));
  const unknownHosts = third.filter((t) => !t.vendor);
  const trackerCookies = cookies.filter((c) => TRACKER_COOKIES.test(c));
  const trackerStorage = ls.concat(ss).filter((k) => TRACKER_COOKIES.test(k) || /^(_hj|amplitude|mp_|ph_|_gcl|ajs_|intercom|hubspot|tt_|_fb)/i.test(k));

  let consentMode = null;
  try {
    const dl = (window.dataLayer || []).find((e) => e && e[0] === 'consent' && e[1] === 'default');
    if (dl) consentMode = { default: dl[2] };
    const ics = window.google_tag_data && window.google_tag_data.ics && window.google_tag_data.ics.entries;
    if (ics) consentMode = Object.assign(consentMode || {}, { current: Object.fromEntries(Object.entries(ics).map(([k, v]) => [k, v.update !== undefined ? v.update : v.default])) });
  } catch (e) { /* ignore */ }

  const problems = [];
  if (trackerHosts.length) problems.push(`${trackerHosts.length} tracker/embed host(s) contacted: ${trackerHosts.map((t) => t.vendor).filter((v, i, a) => a.indexOf(v) === i).join(', ')}`);
  if (trackerCookies.length) problems.push(`tracker cookies set: ${trackerCookies.join(', ')}`);
  if (trackerStorage.length) problems.push(`tracker storage keys: ${trackerStorage.join(', ')}`);
  if (consentMode && consentMode.default && (consentMode.default.ad_storage === 'granted' || consentMode.default.analytics_storage === 'granted')) problems.push('Consent Mode defaults grant storage before consent (must be denied for EEA/UK users)');

  const result = {
    url: location.href,
    when: new Date().toISOString(),
    gpc: navigator.globalPrivacyControl === true,
    verdict: problems.length ? 'FAIL (if no consent was given yet): ' + problems.join(' · ') + (unknownHosts.length ? ` · also check ${unknownHosts.length} unknown third-party host(s): ${unknownHosts.map((h) => h.host).join(', ')}` : '')
      : unknownHosts.length ? `CHECK: no known tracker, but ${unknownHosts.length} unknown third-party host(s) contacted: ${unknownHosts.map((h) => h.host).join(', ')}`
      : 'PASS: no known tracker contacted or stored',
    note: 'Valid only for the current consent state. Check unknown third-party hosts by hand; HttpOnly cookies are not visible here.',
    cookies_visible_to_js: cookies,
    tracker_cookies: trackerCookies,
    localStorage: ls,
    sessionStorage: ss,
    third_party_hosts: third,
    unknown_third_party_hosts: unknownHosts.map((h) => h.host),
    consent_mode: consentMode
  };
  console.log('%cConsent precheck: ' + result.verdict, 'font-weight:bold;color:' + (problems.length ? '#b00020' : unknownHosts.length ? '#8a5a00' : '#0a7d32'));
  if (third.length) console.table(third);
  return result;
})();
