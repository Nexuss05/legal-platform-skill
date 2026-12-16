---
name: legal-platform
description: "Use when a website, web app, SaaS, CRM, e-commerce store, marketplace or mobile app must be made legally publishable, or audited before launch. Covers privacy policy, terms of service, cookie banner and consent (GDPR, ePrivacy, CCPA and US state laws, GPC, Consent Mode), imprint, separate marketing consent and unsubscribe (CAN-SPAM, CASL, Gmail/Yahoo sender rules), data retention, data requests (access, export, deletion), accessibility (WCAG 2.2 AA, EAA, ADA: contrast, alt text, keyboard), dark patterns (fake countdowns, false scarcity, confirmshaming), pricing, subscriptions and withdrawal, reviews and testimonials, client logos, licences of images, fonts and code, false security certifications (SOC 2, ISO 27001, HIPAA, GDPR certified), AI disclosures (EU AI Act), children, DSA and DMCA. Scans code with file:line evidence and fixes it."
---

# Legal launch playbook

A step-by-step path from "it works" to **"it's legal to publish"**, for any website, app or platform, in any stack. Answer in the user's language. Legal pages are written in the language(s) of the markets the product targets.

**Routing.** Read only the references you need:

| If the task involves… | Read |
|---|---|
| running a full pre-launch audit, or "is this legal to publish?" | `references/audit.md` (always first for audits) |
| privacy policy, lawful basis, processors, transfers, children, sensitive data, US state laws | `references/privacy.md` |
| cookie banner, analytics, pixels, embeds, Google Fonts, Consent Mode, GPC | `references/cookies.md` |
| data retention, access/export/deletion requests, account deletion, consent records, breaches | `references/data-rights.md` |
| terms of service, EULA, consumer law, withdrawal, subscriptions and cancellation, pricing, imprint, DSA, DMCA | `references/terms-commerce.md` |
| marketing email, SMS, push, newsletter consent, unsubscribe, reviews, testimonials, ad claims | `references/marketing.md` |
| fake countdowns, false scarcity, confirmshaming, pre-ticked boxes, hard-to-cancel flows | `references/dark-patterns.md` |
| contrast, alt text, keyboard, focus, forms, captions, accessibility statement | `references/accessibility.md` |
| client logos, trademarks, stock images, fonts, open-source licences, AI-generated assets | `references/ip-licenses.md` |
| security badges and certifications, "bank-level" claims, baseline security, security.txt, CRA | `references/security-claims.md` |
| chatbots, generated content, AI training on user data, automated decisions | `references/ai-features.md` |
| product-specific duties: e-commerce, SaaS B2B, CRM, marketplace/UGC, mobile app, kids, health, fintech | `references/platform-types.md` |

Tools in `scripts/` (Python 3 standard library only, no install needed):
- `legal_scan.py <repo>`: static scan for trackers, consent gaps, false certification claims, outdated legal references, dark patterns, accessibility defects, missing legal pages, logos and fonts to verify. Prints findings with `file:line`.
- `contrast_check.py`: WCAG contrast for colour pairs, or `--scan <dir>` for CSS rules.
- `license_scan.py <repo>`: dependency licences it can read directly (npm `node_modules`/lockfile, installed Python packages, Composer), copyleft and unknown licences, fonts without licence files; can write `THIRD_PARTY_NOTICES.md`. For Rust, Go, CocoaPods, Flutter, Gradle and Ruby it prints the tool to run instead.
- `browser/consent-precheck.js` and `browser/a11y-quick-audit.js`: paste into a fresh browser session (or run with a browser tool) to see cookies and third-party requests **before** consent, and computed contrast, alt text, labels and focus problems on the live page.

Templates in `templates/`: privacy policy, terms of service, cookie policy, legal notice (imprint), accessibility statement, retention schedule, sub-processor list, an accessible cookie banner (`cookie-consent.html`), marketing email footer, `security.txt`, `THIRD_PARTY_NOTICES.md`.

## Your defaults (fill in once)

Before the first use, look for saved defaults (agent memory, `CLAUDE.md`, `AGENTS.md`, `legal-defaults.local.md`); ask only for what's missing. Never guess them, and never invent company data.

Then offer to save them, and **ask where**, because project files usually end up in git and a public repository publishes them (git history keeps them even after deletion):
- **Public by law** (company name and legal form, registered office, register and VAT number, privacy email): fine in a committed `CLAUDE.md` / `AGENTS.md` if the user wants.
- **Personal or internal** (a sole trader's or freelancer's home address, tax code, personal phone or email, a DPO's private contact, unsigned contracts): never in a tracked file. Use the agent's memory, the user-level instructions (e.g. `~/.claude/CLAUDE.md`, not the project one), or `legal-defaults.local.md` at the project root after adding it to `.gitignore` and checking `git check-ignore legal-defaults.local.md` confirms it is ignored.
- Before writing to any project file, check whether it is tracked (`git ls-files --error-unmatch <file>`) and tell the user if the repository is public.

| Key | Example |
|---|---|
| Legal entity and legal form | `Example S.r.l.` / sole trader `Jane Doe` / `Example Inc. (Delaware)` |
| Registered address | `Via Roma 1, 20100 Milano, Italy` |
| Company register and VAT/tax number | `REA MI-123456`, `IT01234567890` |
| Privacy contact email | `privacy@example.com` |
| DPO / EU or UK representative | none, or name and contact |
| Lead data protection authority | Garante Privacy (IT), CNIL (FR), ICO (UK)… |
| Target markets | EU, UK, US (which states), CH, CA, BR… |
| Languages of the legal pages | `it`, `en` |
| Main processors | hosting, database, email, payments, analytics, AI providers |
| Governing law for B2B terms | `Italian law, courts of Milan` |

## Ground rules

- **This is risk reduction, not legal advice.** Say so once, in the final report, not in every paragraph. Recommend a lawyer for: health, finance, insurance, gambling, crypto, children's products, high-risk AI, large-scale sensitive data, marketplaces with payments, and any dispute or regulator letter.
- **Never invent facts.** Company details, certifications, audit reports, sub-processors, retention periods, DPO names, permissions to use logos: if you don't have them, write a visible placeholder `[[LIKE_THIS]]` and list it as an open item. A wrong fact in a legal page is worse than a gap.
- **The policy must describe the code, and the code must keep the policy's promises.** Every statement in the privacy policy, cookie policy and terms comes from the data map (§1). If the policy says "deleted after 30 days", a job must delete it after 30 days.
- **Claims need evidence.** Security certifications, "GDPR compliant", "HIPAA compliant", client logos, testimonials, "#1", "eco-friendly", review counts: ask for the evidence in one batch. No evidence → remove or rephrase, with the user's OK.
- **The user decides legal positions.** Lawful basis, retention periods, governing law, refund policy, whether to target a market: propose a sensible default with the reason, then let them confirm.
- **Production and outward actions are the user's click:**
  - deleting real user data or running retention jobs on production for the first time;
  - sending emails to a list (including re-permission campaigns);
  - publishing pages, changing DNS, registering with authorities (DMCA agent, DPO notification, data breach report).

  Prepare everything, let them confirm, then verify the result.
- **Fix without breaking.** Gating scripts behind consent can break analytics, ads, embeds, checkout or login. Test the main flows after each change, with consent accepted and refused.
- **Change only what was asked.** If you notice something else, report it and ask.
- **Law changes.** The references are current as of December 2026 and link their sources. For anything time-sensitive (a deadline, a threshold, a fine), check the linked official source before relying on it.

## 0. Gather once, up front

Ask only what's missing, in one question round:
- **Product type(s):** marketing site, blog, e-commerce, SaaS (B2C or B2B), CRM or other tool that stores *other people's* contacts, marketplace, community/UGC, mobile app, game, AI product.
- **Who runs it and where:** legal entity, country of establishment (sets the lead authority and the imprint rules).
- **Where the users are:** target countries and languages. Targeting EU/EEA residents brings GDPR even for a non-EU company. US states and their thresholds matter (`privacy.md`).
- **Users:** consumers, businesses or both; could minors use it (under 13/14/16)?
- **Accounts, payments, subscriptions, free trials.**
- **Data:** what is collected, including sensitive categories (health, biometrics, precise location, financial, sexual orientation, religion, union membership, children's data).
- **Third parties:** hosting, database, analytics, ads/pixels, CRM, email/SMS provider, payments, support chat, maps, video embeds, fonts, AI providers.
- **Marketing:** newsletter, promotional email, SMS/WhatsApp, push, retargeting, affiliates, influencers, reviews and testimonials.
- **Content:** user uploads, comments, messages, listings; AI-generated output.
- **What already exists:** current legal pages, consent tool, certifications held (and their evidence), written permissions for logos and testimonials, licences for paid fonts and images.

## 1. Data map (do this before writing any legal page)

1. Run `python3 scripts/legal_scan.py <repo>` and read every hit in context. A match alone is not a finding.
2. Read dependency manifests, environment variables (names only, never print secrets), database schema and migrations, form components, outgoing email templates, webhooks and server logs configuration.
3. On the running site, in a fresh browser profile, run `scripts/browser/consent-precheck.js` **before** touching the banner: it lists cookies, storage and third-party requests that fire without consent.
4. Write the result to `legal/data-map.md` in the repo:

| Data | Source | Purpose | Lawful basis | Stored in / processor | Country | Retention | Shared with |
|---|---|---|---|---|---|---|---|
| Email, name | sign-up form | account | contract | Supabase (EU) | DE | account life + 30 days | Resend (email) |

This table is the single source of truth for the privacy policy, the cookie policy, the record of processing (ROPA), the retention schedule and the data-request flows. Keep it current when features change.

## 2. The launch checklist, area by area

Each item points to the reference that tells you how to check and fix it.

1. **Privacy policy** (`privacy.md`, `templates/privacy-policy.md`): who you are, what data, why, lawful basis, recipients and processors, transfers outside the EEA/UK, retention, rights, complaint to the authority, children, changes. US: categories, "sell/share", sensitive data, opt-out links, GPC. Linked in the footer, at every point of collection (sign-up, checkout, newsletter, contact form) and in the app.
2. **Terms of service** (`terms-commerce.md`, `templates/terms-of-service.md`): accepted with an explicit action (clickwrap), versioned, with consumer rights that can't be waived. Separate terms of sale for e-commerce.
3. **Cookie banner** (`cookies.md`, `templates/cookie-consent.html`): nothing non-essential before consent; "Reject all" as easy and visible as "Accept all"; granular categories; withdraw as easily as given (a persistent "Cookie settings" link); consent stored with date and version; GPC honoured for US users; Google Consent Mode v2 when Google ads/analytics run in the EEA/UK.
4. **Legal notice / imprint** (`terms-commerce.md`, `templates/legal-notice.md`): company name, address, register and VAT number, contact. Mandatory in the EU for businesses (e.g. § 5 DDG in Germany; VAT number on the homepage in Italy). Remove the dead EU ODR platform link.
5. **Separate marketing consent** (`marketing.md`): its own unticked checkbox, never bundled with the terms, never a condition for the service, recorded with date, text version and source.
6. **Unsubscribe in every marketing message** (`marketing.md`, `templates/email-footer.html`): one-click unsubscribe link plus `List-Unsubscribe` and `List-Unsubscribe-Post` headers, sender identity and postal address, honoured fast (Gmail/Yahoo: 2 days), suppression list kept.
7. **Data retention** (`data-rights.md`, `templates/retention-schedule.md`): a period per data category, written down **and** enforced by scheduled deletion or anonymisation jobs, backups included.
8. **Data requests** (`data-rights.md`): users can access, export (JSON/CSV), correct and delete their data, and delete their account from inside the product; requests answered within the legal deadline (GDPR one month, CCPA 45 days) and logged.
9. **Accessibility** (`accessibility.md`): WCAG 2.2 AA. Contrast 4.5:1 for text (3:1 large text and UI parts), alt text on every meaningful image (`alt=""` on decorative ones), everything usable with the keyboard with a visible focus, labelled form fields, captions, no autoplay audio, zoom and reflow. Accessibility statement where the European Accessibility Act applies. No overlay widget presented as a fix.
10. **No dark patterns** (`dark-patterns.md`): no fake or resetting countdowns, no invented scarcity or "23 people are viewing", no confirmshaming, no pre-ticked boxes, no hidden fees, cancellation as easy as sign-up.
11. **Honest pricing and subscriptions** (`terms-commerce.md`): total price with taxes and mandatory fees up front, trial and renewal terms before payment, renewal reminders where required, online cancellation, the EU withdrawal button for online contracts.
12. **Client logos and testimonials** (`ip-licenses.md`, `marketing.md`): written permission for every logo in "Trusted by" sections; testimonials real, attributable, with consent, and material connections disclosed.
13. **Licences of images, fonts and code** (`ip-licenses.md`, `scripts/license_scan.py`): commercial-use licence for every image and icon set; web or app licence for every font (self-host Google Fonts in the EU); open-source obligations met (attribution notices, copyleft, AGPL for network services); a `THIRD_PARTY_NOTICES` file or "Open-source licences" screen.
14. **Security claims and baseline** (`security-claims.md`): remove any certification, audit or compliance badge you can't prove today (SOC 2, ISO 27001, HIPAA, PCI DSS, "GDPR certified"), and vague superlatives ("bank-level", "unhackable", "100% secure"). Keep the security measures that the law expects anyway: HTTPS, hashed passwords, least-privilege access, encryption, backups, breach procedure, `security.txt`.
15. **AI features** (`ai-features.md`): users told when they talk to an AI; generated or manipulated media labelled; no training on user data without a clear basis and opt-out; AI providers listed as processors; no "AI-powered" claims you can't back up.
16. **Product-specific duties** (`platform-types.md`): e-commerce (terms of sale, withdrawal, price-reduction rule), SaaS B2B (DPA, sub-processor list, SLA), CRM (data you hold *for* customers, imports, cold outreach), marketplace and UGC (DSA notice-and-action, trader traceability, DMCA agent), mobile apps (store privacy labels, in-app account deletion), kids, health, fintech.

## 3. Audit, then fix

1. Run the audit in `references/audit.md` and report findings with evidence (`file:line`, URL, screenshot or field), risk level and fix. Lead with the verdict: **"Ready to publish"**, **"Ready after N fixes"** or **"Blocked"**.
2. Ask for the evidence you need in one batch (certifications, logo permissions, font and image licences, company data).
3. Fix in this order, testing after each step:
   1. **Stop the bleeding:** false claims, unlicensed assets, fake countdowns, trackers firing before consent, secrets in client code.
   2. **Consent:** cookie banner and script gating, separate marketing consent, consent records.
   3. **Legal pages:** privacy, terms, cookie policy, legal notice, accessibility statement, linked from the footer and from each collection point.
   4. **Data lifecycle:** retention jobs, export, deletion, account deletion, request log.
   5. **Marketing:** unsubscribe links and headers, suppression list, sender authentication.
   6. **Accessibility:** contrast, alt text, keyboard and focus, forms, then the statement.
   7. **Product-specific** items.
4. Re-run `legal_scan.py`, `contrast_check.py --scan`, `license_scan.py` and the two browser checks. Mark a finding resolved only when its check passes.

## 4. "Ready to publish" checklist

- [ ] Data map in `legal/data-map.md` matches the code and the live site.
- [ ] Privacy policy, terms, cookie policy and legal notice live, in every target language, linked in the footer, at every collection point and in the app; effective date and version shown.
- [ ] No placeholder `[[…]]` left in any published page.
- [ ] Fresh browser profile: no non-essential cookie, storage or third-party request before consent; "Reject all" works and is as prominent as "Accept all"; consent can be changed later from every page; GPC honoured where required.
- [ ] Marketing consent separate, unticked, optional and recorded. Terms acceptance recorded with version.
- [ ] Every marketing email has a working one-click unsubscribe, `List-Unsubscribe` headers, sender identity and postal address. SPF, DKIM and DMARC pass.
- [ ] Retention schedule written and enforced by jobs; backups covered.
- [ ] Access, export, correction, deletion and in-app account deletion work end to end, including at processors.
- [ ] WCAG 2.2 AA: contrast, alt text, keyboard, focus, labels, captions checked; accessibility statement published where required.
- [ ] No fake urgency, scarcity, social proof, confirmshaming, pre-ticked boxes or hidden fees. Cancellation online and as easy as sign-up.
- [ ] Every logo, testimonial, image, icon set and font has a licence or written permission on file; open-source notices shipped.
- [ ] No unproven certification or compliance badge; security page states only what's true; `security.txt` published.
- [ ] AI interactions disclosed and generated media labelled, where applicable.
- [ ] Product-specific duties done (`platform-types.md`).
- [ ] Final report delivered with open items, owner and the one-line "not legal advice" note.

## 5. After launch

- **Update triggers:** a new tracker, vendor or AI provider; a new purpose for existing data; a new market or language; a new feature that collects data; a price or subscription change; a law change. Update the data map first, then the pages, then the code.
- **Material changes** to the privacy policy or terms: notify users in advance (email or in-app), keep previous versions with dates, and ask for fresh consent when a purpose that relies on consent changes.
- **Review yearly:** licences and permissions still valid, retention jobs running, request log, accessibility regressions, banner still compliant, certifications still current.
- **When something goes wrong** (breach, regulator letter, takedown notice, chargeback dispute over terms): follow `data-rights.md` › Breaches or `terms-commerce.md` › Notices, and involve a lawyer.
