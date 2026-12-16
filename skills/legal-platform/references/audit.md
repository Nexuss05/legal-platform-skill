# Pre-launch legal audit

Use this before publishing, or whenever the user asks "is this legal?", "can I launch?", "are we GDPR compliant?". It checks the **code**, the **live site or app**, the **legal pages** and the **marketing material** against privacy, consumer, accessibility, IP and advertising rules, and returns evidence-based findings with fixes. It works for any stack: static sites, React/Next.js/Vue/Svelte/Astro, WordPress, Shopify themes, Rails, Django, Laravel, Node back ends, React Native, Flutter, native iOS/Android.

## How to run the audit

1. **Scope.** From SKILL.md §0: product type, entity and country, target markets, users (consumers, businesses, minors), data, third parties, marketing channels, UGC, AI. Read only the reference sections that apply: no payments skips most of `terms-commerce.md` › Selling; no UGC skips DSA notice-and-action.
2. **Static scan.**
   ```bash
   python3 scripts/legal_scan.py <repo>              # human-readable, grouped by area
   python3 scripts/legal_scan.py <repo> --json > scan.json
   python3 scripts/license_scan.py <repo>
   python3 scripts/contrast_check.py --scan <repo>
   ```
   Then **open each hit** and read the surrounding code. A match alone is not a finding: a `countdown` may be a real delivery cut-off; a tracker may already be gated by the consent tool.
3. **Live check** (if there's a URL or a local dev server). Use a browser tool (Claude in Chrome, the built-in browser, Playwright) in a **fresh profile** with no stored consent:
   - run `scripts/browser/consent-precheck.js` before clicking anything, then again after "Reject all", then after "Accept all";
   - run `scripts/browser/a11y-quick-audit.js` on the home page, sign-up, checkout/paywall, a content page and a form;
   - tab through the main flow with the keyboard only;
   - follow every footer legal link (must load, right language, current date).
4. **Read the legal pages** against the data map: every processor, purpose, retention and right in the code must appear, and nothing in the pages may be false.
5. **Read the marketing material:** home page, pricing, landing pages, email templates, app-store listing, ads if provided. Look for claims, logos, testimonials, urgency, prices.
6. **Report** in the format at the end, most severe first. Then offer to fix. Never publish, send or delete production data without the user's go-ahead.

### Evidence rules (avoid false alarms)

- A finding needs **evidence**: `file:line`, a URL plus what was observed (cookie name, request host), a page and the sentence quoted, or a screenshot. Say what you saw.
- **Context decides several rules:**
  - **Consent:** strictly necessary cookies (session, load balancing, security/CSRF, the consent cookie itself, cart) need no consent. Analytics usually does in the EU; some regulators exempt narrowly configured first-party audience measurement (`cookies.md`). Check the configuration before flagging.
  - **Marketing email:** transactional emails (receipts, password resets, security alerts) need no marketing consent and no unsubscribe, but must not carry promotional content beyond a minimal mention. Existing customers may receive similar-product marketing under a "soft opt-in" in many EU countries, with an opt-out at collection and in every message.
  - **Urgency:** a real deadline (a sale that ends when it says, a shipping cut-off computed from real times) is fine. Only fake, resetting or misleading urgency is a dark pattern.
  - **Logos:** your own integrations shown as "works with X" can be fine under the partner's brand guidelines; "Trusted by X" or "Our clients" implies a relationship and needs permission.
  - **Certifications:** if the user has a current report or certificate, the claim is fine as long as it names the right scope (e.g. "SOC 2 Type II report for the production platform, period ending 2026-06-30").
  - **Accessibility:** decorative images take `alt=""`; that is correct, not missing.
- If you can't verify something (a permission, a licence, a certificate, server-side retention), list it as **"needs verification"** and say what evidence would close it. Don't present it as a certain violation.
- Don't pad the report. One clear finding beats five near-duplicates. Group identical issues ("37 images without alt, e.g. …").

## Risk levels

| Level | Meaning | Typical examples |
|---|---|---|
| **Critical** | Likely regulator action, lawsuit or platform ban; fix before publishing | false security certification or compliance badge; trackers/ad pixels firing before consent for EU users; selling or sharing personal data without notice and opt-out; health, biometric or children's data without the required consent; client logos used without permission after a complaint; secrets or other users' data exposed |
| **High** | Common enforcement target or blocking for launch | no privacy policy or one that contradicts the code; no "Reject all" or reject harder than accept; marketing emails without unsubscribe; pre-ticked marketing consent; fake countdowns or scarcity; no way to delete account or data; hard-to-cancel subscriptions; unlicensed fonts or images; AGPL code in a closed SaaS; missing imprint (EU); prices without mandatory fees |
| **Medium** | Complaint or fine risk, or a page that must be corrected | outdated legal references (Privacy Shield, § 5 TMG, ODR link); no retention periods; missing processors or transfer mechanism in the policy; contrast failures; missing alt text or labels; keyboard traps; unverifiable superlatives ("#1", "best"); testimonials without disclosure |
| **Low** | Polish or risk reduction | effective date missing; no `security.txt`; no accessibility statement where not mandatory; minor focus-style or heading-order issues |

## What to grep for

`legal_scan.py` covers most of this table. Use it, then search manually for anything it can't see (server code paths, CMS content, database seeds).

| Look for | Patterns (examples) | Area |
|---|---|---|
| Trackers and third-party scripts | `googletagmanager`, `gtag(`, `google-analytics`, `fbq(`, `connect.facebook.net`, `hotjar`, `clarity.ms`, `analytics.tiktok`, `snap.licdn`, `segment`, `mixpanel`, `amplitude`, `posthog`, `plausible`, `intercom`, `hubspot`, `crisp`, `tawk`, `youtube.com/embed`, `player.vimeo`, `maps.googleapis`, `recaptcha` | cookies.md |
| Consent tool present and wired | `cookiebot`, `onetrust`, `iubenda`, `usercentrics`, `cookieyes`, `didomi`, `klaro`, `osano`, `termly`, `complianz`, `axeptio`, `data-category=`, `type="text/plain"`, `gtag('consent'` | cookies.md |
| Fonts and assets from third-party CDNs | `fonts.googleapis.com`, `fonts.gstatic.com`, `use.typekit.net`, `cdnjs`, `unpkg`, `jsdelivr` | cookies.md, ip-licenses.md |
| False certification and compliance claims | `SOC 2`, `SOC2`, `ISO 27001`, `HIPAA compliant/certified`, `PCI compliant/certified`, `GDPR compliant/certified/approved`, `CCPA compliant`, `bank-level`, `bank-grade`, `military-grade`, `100% secure`, `unhackable`, `fully encrypted`, `end-to-end encrypted` | security-claims.md |
| Outdated legal references | `Privacy Shield`, `Safe Harbor`, `§ 5 TMG`, `Telemediengesetz`, `TTDSG`, `ec.europa.eu/consumers/odr`, `95/46/EC`, `by continuing to browse`, `by using this site you agree to the use of cookies` | privacy.md, cookies.md, terms-commerce.md |
| Fake urgency and scarcity | `countdown`, `timer`, `offer ends`, `expires in`, `hurry`, `only N left`, `people are viewing`, `selling fast`, `Math.random()` near `stock`/`viewers`/`sold`, `localStorage` resetting a deadline | dark-patterns.md |
| Pre-ticked consent | `<input type="checkbox" … checked>` near `newsletter`/`marketing`/`consent`/`terms`, `defaultChecked`, `checked={true}`, `value: true` defaults in consent forms | marketing.md, dark-patterns.md |
| Confirmshaming | "No thanks, I don't want…", "I prefer paying full price", "I don't care about…" | dark-patterns.md |
| Accessibility defects | `<img` without `alt`, `<html` without `lang`, `outline: none` / `outline: 0` without `:focus-visible` style, `tabindex="1+"`, `onClick` on `div`/`span` without `role` and key handler, `user-scalable=no`, `maximum-scale=1`, `autoplay` without `muted`, icon-only buttons without `aria-label` | accessibility.md |
| Marketing emails | templates with "newsletter", "promo", "offer" and no "unsubscribe" (or local equivalents); sending code without `List-Unsubscribe` | marketing.md |
| Logos and social proof | folders `logos/`, `clients/`, `customers/`, `partners/`, `trusted-by/`; strings "Trusted by", "Used by", "Our clients", "As seen on", "★★★★★", "rated 4.9" | ip-licenses.md, marketing.md |
| Fonts | `.woff`, `.woff2`, `.ttf`, `.otf` files; `@font-face`; commercial families (Helvetica Neue, Gotham, Proxima Nova, Avenir, Futura, Circular, Graphik, Brandon, Gilroy, SF Pro outside Apple platforms) | ip-licenses.md |
| Personal data collection | `navigator.geolocation`, `getUserMedia`, `fingerprintjs`, `canvas.toDataURL` fingerprinting, required `birth`/`gender`/`phone` fields, `localStorage.setItem('email'` | privacy.md |
| Secrets in client code | `sk_live_`, `service_role`, `AKIA`, `-----BEGIN PRIVATE KEY`, `NEXT_PUBLIC_*SECRET*`, `VITE_*SECRET*` | security-claims.md |
| AI features | `openai`, `@anthropic-ai/sdk`, `ai` (Vercel AI SDK), `@google/genai`, `replicate`, `elevenlabs`, chat widgets | ai-features.md |
| Payments and subscriptions | `stripe`, `paddle`, `lemonsqueezy`, `paypal`, `braintree`, `revenuecat`, `trial`, `subscription`, `cancel` | terms-commerce.md |
| Legal pages present | routes or files named `privacy`, `terms`, `cookie`, `imprint`, `impressum`, `legal`, `note-legali`, `mentions-legales`, `aviso-legal`, `accessibility`; footer links to them | terms-commerce.md |

## Checks by area

Run the matching section of each reference. The minimum for any public product:

- **Privacy:** policy exists, matches the data map, names the controller and contact, lists purposes with lawful bases, processors/recipients, transfers, retention, rights and complaint route; linked at every collection point.
- **Cookies:** fresh-profile test passes (no non-essential cookie, storage or request before consent); reject as easy as accept; withdrawal link on every page; consent log.
- **Terms:** exist, are accepted by an explicit action where they bind users (accounts, purchases), don't strip consumer rights, show the provider's identity.
- **Imprint (EU businesses):** complete and reachable in one click from every page.
- **Marketing:** separate unticked consent; unsubscribe in every message; suppression list honoured.
- **Data rights:** export, deletion and account deletion paths exist and work; retention periods defined and enforced.
- **Accessibility:** automated checks pass on key pages, keyboard-only walk-through succeeds, contrast passes.
- **Dark patterns:** no fake urgency, scarcity or social proof; cancellation as easy as sign-up; no pre-ticked add-ons.
- **IP:** logos, testimonials, images, fonts and code licensed or permitted; notices shipped.
- **Security claims:** none unproven; baseline measures in place.
- **AI:** disclosure and labelling where relevant.
- **Product type:** the matching list in `platform-types.md`.

## Fix, then re-check

- After each fix, re-run the checks it affects and mark it resolved only when they pass.
- **Safe automatic fixes** (still show the diff):
  - adding `alt`, `lang`, labels, focus styles, `aria-label` on icon buttons;
  - adjusting colours to pass contrast while keeping the brand hue (show before/after ratios);
  - replacing outdated legal references;
  - gating scripts behind the consent tool;
  - self-hosting Google Fonts;
  - adding unsubscribe links and headers;
  - removing a fake countdown or invented "people viewing" counter.
- **Needs the user's decision first:** removing logos, testimonials or certifications (they may have evidence); lawful-basis and retention choices; refund and cancellation policy; anything that changes prices, checkout or sign-up conversion; legal page text that states facts about the company.

## Report format

Start with a one-line verdict: **"Ready to publish"**, **"Ready after N fixes"**, or **"Blocked"** (any Critical finding, or no privacy policy/consent where required). Then one table per risk level that has findings:

| # | Area | Finding | Evidence | Fix |
|---|---|---|---|---|
| 1 | Cookies | Meta Pixel fires before consent | `app/layout.tsx:31` loads `connect.facebook.net/en_US/fbevents.js` unconditionally; fresh-profile run shows `_fbp` cookie set on first load | Load the pixel only after `marketing` consent via the consent tool's callback; remove the inline snippet |

Then:
- **Passed:** one line per area that was checked and is clean, so the user sees what was covered.
- **Needs verification:** each item with the evidence that would close it (e.g. "Signed permission from Acme for the logo on `/`", "SOC 2 report covering 2026").
- **Open placeholders:** every `[[…]]` left in templates, with who must supply it.
- **Not applicable:** areas skipped and why, in one line.
- One closing line: *"This audit reduces legal risk but is not legal advice; for [regulated area, if any] have a lawyer review before launch."*

Offer to apply the fixes. Re-run only the affected checks afterwards.

## When this guide gets something wrong

If a finding turns out to be a false alarm, a real problem was missed, a rule is outdated, or a fix was wrong, **offer once** to draft a feedback issue for the skill's maintainers. Rules:
- Ask first. If the user says no, don't ask again in this session.
- Show the full title and body before sending anything.
- Never include the user's code, product name, company, URLs, file paths or credentials, unless the user writes them in themselves.
- Include:
  - the category (false positive, missed issue, outdated rule, wrong fix, missing coverage, too noisy);
  - the jurisdiction and law or reference section;
  - what the skill said;
  - what should have happened;
  - today's date.
- Send only after explicit approval, with `gh issue create --repo Nexuss05/legal-platform-skill --title "[Feedback] <category>: <summary>" --body "..."`, or give the user the "New issue" link to file it themselves.
