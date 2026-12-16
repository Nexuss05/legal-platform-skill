# Cookies, trackers and the consent banner

"Cookies" here means anything that stores or reads information on the user's device: cookies, `localStorage`/`sessionStorage`, IndexedDB, pixels, SDKs in apps, device fingerprinting. In the EU and UK the rule is **ePrivacy** (consent before storing or reading, unless strictly necessary); in the US it is **opt-out** of sale/sharing and targeted advertising, with honouring of Global Privacy Control.

## 1. Classify everything first

Run `scripts/browser/consent-precheck.js` in a fresh profile and `scripts/legal_scan.py`, then build the cookie table (it goes into the cookie policy):

| Name / storage key | Provider | Purpose | Category | Duration | First/third party |
|---|---|---|---|---|---|
| `session` | own | keeps you logged in | strictly necessary | session | first |
| `_ga`, `_ga_<id>` | Google Analytics | statistics | analytics | 13 months (cap to what you need) | first (set by a third-party script) |
| `_fbp` | Meta | ad measurement, retargeting | marketing | 90 days | first (set by a third-party script) |

Categories:
- **Strictly necessary** (no consent): session and authentication, load balancing, CSRF/security, the consent choice itself, cart contents, language chosen by the user, fraud prevention for a requested payment.
- **Preferences/functional** (consent in the EU): remembering non-essential choices, chat widgets, embedded maps and videos.
- **Analytics/statistics** (consent in the EU, with narrow national exemptions, §4).
- **Marketing/advertising** (consent in the EU; "sharing" or "targeted advertising" opt-out in US states): pixels, retargeting, affiliate tracking that profiles users.

## 2. Banner rules (EU/EEA and UK)

These come from the GDPR consent standard, the EDPB guidelines (05/2020 on consent, 03/2022 on deceptive design patterns, the Cookie Banner Taskforce report of January 2023) and national regulators (Garante's guidelines of 10 June 2021, CNIL's 2020 guidelines, ICO guidance). Apply all of them:

1. **Nothing non-essential before consent.** No analytics, pixels, embeds, fonts from third-party CDNs or chat widgets until the user opts in to their category.
2. **"Reject all" on the first layer**, as visible and as easy as "Accept all": same level, same size, same style weight. The EDPB taskforce, CNIL and most regulators expect it. Italy's Garante accepts an "X" that closes the banner without consent as the equivalent; a visible "Reject all" button **plus** an X that counts as refusal works in every EU market, so build both. The X must never leave tracking on.
3. **No pre-ticked categories** and no "legitimate interest" toggles switched on by default for tracking.
4. **Granular choices** on a second layer, per category (optionally per vendor), with a short description and a link to the cookie policy.
5. **Scrolling, continuing to browse or clicking elsewhere is not consent.**
6. **No cookie walls** that block the site unless the user accepts, unless the regulator in that market accepts a fair paid or tracking-free alternative ("consent or pay" is contested: avoid unless a lawyer approves it).
7. **Withdraw as easily as you consent:** a persistent "Cookie settings" link in the footer (or a small floating button) on every page that reopens the choices. Withdrawal must actually stop the scripts and delete their cookies where possible.
8. **Record consent:** a random consent ID, timestamp, categories accepted, banner version, and (optionally) a hash of the user agent. Store it server-side if you need to prove consent; the GDPR puts the burden of proof on you (Art. 7(1)).
9. **Don't ask again too often:** if the user refused, don't re-show the banner before about **6 months** (Garante; CNIL recommends a similar period) unless something material changes. Re-ask when you add a new purpose or vendor, and renew consent periodically (6–13 months is usual).
10. **Accessible banner:** keyboard-operable, focus moves into it, readable contrast, no focus trap that hides the page forever, works at 200% zoom and on mobile (`accessibility.md`).
11. **Clear language** in the user's language: who, what, why, for how long, with whom, how to change. No "We value your privacy" alone.
12. **Banner and policy agree:** the categories, vendors and durations in the banner match the cookie policy and the real cookies.

## 3. US: opt-out, GPC and "Do Not Sell or Share"

- Ad pixels and retargeting typically count as **"sharing"** under the CCPA/CPRA and as **targeted advertising** under other state laws.
- Provide a **"Do Not Sell or Share My Personal Information"** link (or "Your Privacy Choices" with the official icon) in the footer when the CCPA applies, and an equivalent opt-out for other states.
- **Global Privacy Control (GPC):** when the browser sends `Sec-GPC: 1` (or `navigator.globalPrivacyControl === true`), treat it as a valid opt-out of sale/sharing and targeted ads for that browser, and for the account if the user is logged in. California, Colorado, Connecticut, Delaware, Maryland, Minnesota, Montana, Nebraska, New Hampshire, New Jersey, Oregon and Texas require universal opt-out signals to be honoured, and California's Opt Me Out Act makes browsers ship a built-in signal by 2027; honouring GPC for all US users is the simplest correct behaviour. Show that it was honoured ("Opt-out preference signal honored") in the privacy choices panel.
- A US-only product can use opt-out (load scripts by default, stop on opt-out or GPC), but **opt-in is required** for sensitive data in most states and for minors.
- If the site serves both EU and US users, the simplest robust setup is opt-in for everyone, plus GPC honoured as a refusal.

## 4. Analytics without consent: only narrow exceptions

- The default in the EU is **consent for analytics**.
- Some regulators exempt **audience measurement** that is first-party, strictly limited to aggregated statistics for the site operator, with no cross-site tracking, no combination with other data, short cookie life and IP truncation. CNIL publishes a list of configurations it considers exempt (e.g. certain Matomo setups); Italy's Garante treats analytics as "technical" only when it's first-party, aggregated and IP-masked, or third-party with masking and no cross-referencing. Germany has no such exemption under § 25 TDDDG in practice. In the **UK**, since 5 February 2026 (Data (Use and Access) Act 2025), cookies used only to collect statistics to improve the service, or to adapt its appearance or functionality to the user's preferences, are exempt from consent **if** users get clear information and a simple, free way to object. Marketing and cross-site cookies still need consent.
- **No change yet from Brussels:** the EU "Digital Omnibus" proposal to move cookie rules into the GDPR and accept browser-level consent signals had not been adopted by December 2026. National ePrivacy rules still apply.
- **Cookieless analytics** (Plausible, Fathom, Simple Analytics, Umami, Matomo without cookies, server-log analytics) avoids device storage, but a GDPR lawful basis (legitimate interest) and a privacy-policy entry are still needed. Fingerprinting to replace cookies needs consent like cookies do.
- **Google Analytics 4** in the EEA: needs consent; Google is DPF-certified for transfers; enable IP-related settings Google offers and set data retention to the minimum you need.

## 5. Google Consent Mode v2 and ad platforms

- Since March 2024 Google requires **Consent Mode v2** signals (`ad_storage`, `analytics_storage`, `ad_user_data`, `ad_personalization`) for measurement and personalisation features for users in the EEA and UK. Set defaults to `denied` **before** any Google tag loads, and update after the choice:
  ```html
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){dataLayer.push(arguments);}
    gtag('consent', 'default', {
      ad_storage: 'denied', analytics_storage: 'denied',
      ad_user_data: 'denied', ad_personalization: 'denied',
      functionality_storage: 'denied', personalization_storage: 'denied',
      security_storage: 'granted', wait_for_update: 500
    });
  </script>
  <!-- then load gtag.js / GTM -->
  ```
  Then `gtag('consent', 'update', {...})` from the banner callback.
- "Advanced" consent mode sends cookieless pings before consent. Several EU regulators consider any pre-consent request to a third party problematic; "basic" mode (no tags until consent) is the safer default for the EU.
- Google requires a **Google-certified CMP** for publishers using AdSense/Ad Manager/AdMob in the EEA, UK and Switzerland (IAB TCF v2.2). For ads monetisation, use a certified CMP instead of a custom banner.
- Meta Pixel, TikTok, LinkedIn, Pinterest and similar: load only after marketing consent. Use their consent APIs (`fbq('consent', 'revoke'|'grant')`) if the script must be present.

## 6. Implementation patterns

**Option A: a consent management platform (CMP)** such as Cookiebot, iubenda, Usercentrics, OneTrust, Didomi, CookieYes, Klaro (open source), Osano, Termly, Complianz (WordPress). Check that it: blocks scripts before consent (automatic blocking or tagged scripts), has reject on the first layer, honours GPC, records consent, scans cookies, supports your languages. A CMP misconfigured with "Accept" only, or with scripts not tagged, is not compliant just because it's installed.

**Option B: a small custom banner** (`templates/cookie-consent.html`): for sites with few vendors. It:
- keeps third-party scripts inert as `<script type="text/plain" data-category="analytics" data-src="…">` until consent, then activates them;
- uses click-to-load placeholders for embeds (`<div data-category="marketing" data-embed="https://www.youtube-nocookie.com/embed/ID">`);
- stores `{id, version, date, categories}` in a first-party cookie and posts it to an optional endpoint;
- reads `navigator.globalPrivacyControl`;
- exposes `window.openCookieSettings()` for the footer link;
- is a keyboard-accessible dialog with equal-weight buttons.

**Frameworks:**
- Next.js: put the banner in the root layout; load third-party scripts with `next/script` only when consent state allows (`strategy="afterInteractive"` inside a consent-checked component), never in `_document` unconditionally.
- WordPress: a CMP plugin plus script blocking; check that themes and plugins don't inject trackers outside the CMP.
- Shopify: use the Customer Privacy API and a consent app; Shopify's own analytics respects it.
- Mobile apps: the same rules apply to SDKs (Firebase Analytics, AppsFlyer, Adjust, Meta SDK). Initialise them after consent; set data-collection flags to off by default (`FirebaseAnalytics.setAnalyticsCollectionEnabled(false)` until consent). iOS also needs App Tracking Transparency for cross-app tracking.

**Third-party content that sets cookies or sends IPs on load:**

| Embed | Problem | Fix |
|---|---|---|
| YouTube | `youtube.com/embed` sets cookies and loads trackers; `youtube-nocookie.com` still uses storage and connects to Google | click-to-load facade (thumbnail stored locally + "Load video from YouTube" button with a note) |
| Vimeo | cookies unless `?dnt=1` | `dnt=1` plus facade if consent is required |
| Google Maps | requests to Google on load | static map image + "Open map" button, or OpenStreetMap tiles you proxy |
| Google Fonts from `fonts.googleapis.com` | transmits the visitor's IP to Google; a German court (LG München I, Jan 2022) awarded damages | **self-host** the font files (`ip-licenses.md` for the licence) |
| reCAPTCHA | Google processing and cookies | disclose it, or use a privacy-friendlier alternative (e.g. Cloudflare Turnstile, Friendly Captcha, hCaptcha) after checking their data terms |
| Chat widgets (Intercom, Crisp, Tawk, HubSpot) | cookies and data on load | load after functional consent or on first click of a "Chat" button |
| Social share buttons / like buttons | tracking on load | plain links (`https://twitter.com/intent/tweet?url=…`) |

## 7. Testing (do it, don't assume)

1. Fresh profile (incognito with all extensions off, or a new browser profile). Clear site data.
2. Open the site with DevTools → Network ("Preserve log") and Application → Cookies/Storage.
3. Before clicking anything: run `scripts/browser/consent-precheck.js`. Expect only strictly necessary first-party cookies and **no** requests to analytics/ad/embed hosts.
4. Click "Reject all": reload, navigate three pages, run the script again. Expect the same as step 3.
5. Click "Cookie settings", accept analytics only: only analytics hosts appear.
6. Accept all: marketing hosts appear. Then withdraw: marketing requests stop on the next page; cookies removed where possible.
7. With GPC enabled (Brave, DuckDuckGo, Firefox setting, or a GPC extension): US opt-out state applied automatically.
8. Repeat on mobile width and in the app (proxy the traffic with Charles/Proxyman to see SDK calls before consent).

## 8. Cookie policy

- Can be a section of the privacy policy or a separate page (`templates/cookie-policy.md`).
- Contains the cookie table (§1), what each category does, how to change consent (link that reopens the banner), browser controls, and the date of the last scan.
- Regenerate the table after every new vendor; CMPs scan automatically, custom setups should rerun the precheck.

## 9. Checklist

- [ ] Every cookie/storage key/SDK classified; table in the cookie policy.
- [ ] Fresh-profile test: nothing non-essential before consent; nothing after "Reject all".
- [ ] Reject all = same prominence as Accept all; X = reject; no pre-ticked boxes.
- [ ] Settings link on every page reopens the choices; withdrawal stops scripts.
- [ ] Consent recorded with ID, timestamp, categories and version.
- [ ] Consent Mode v2 defaults denied before Google tags (if Google tags are used in EEA/UK).
- [ ] Embeds behind click-to-load; Google Fonts self-hosted.
- [ ] US: Do Not Sell or Share / Your Privacy Choices link; GPC honoured.
- [ ] Banner accessible and translated.
