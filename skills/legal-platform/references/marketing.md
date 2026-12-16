# Marketing: consent, unsubscribe, sender rules, reviews, testimonials and claims

## 1. Separate consent for marketing

The marketing consent must be its own decision:
- **its own checkbox, unticked by default**, with specific text ("Send me news and offers from Example by email. You can unsubscribe at any time.");
- **not bundled** with accepting the terms or the privacy policy, and not hidden in them;
- **not a condition** for the account, the purchase or the download (GDPR Art. 7(4)). "Download the free guide" in exchange for marketing consent is risky in the EU: offer the guide either way, or make the exchange explicit and fair after checking national guidance;
- **granular** per channel and purpose when they differ: email newsletter, SMS/WhatsApp, phone calls, personalised ads/profiling, sharing with partners. One checkbox can't cover them all;
- **recorded** with the text version, timestamp, source and (for double opt-in) the confirmation time (`data-rights.md` §4);
- **withdrawable** at any time, as easily as given.

**Double opt-in** (a confirmation email with a link) is the best proof that the address belongs to the person. It's effectively required in Germany and Austria, and good practice everywhere.

**Soft opt-in (EU/UK, ePrivacy Art. 13(2); Italy art. 130(4) Codice Privacy):** you may email existing **customers** about your own **similar** products or services without prior consent, if they were given a clear chance to object when you collected the email (an unticked "Don't send me offers" or an opt-out line) and in every message. It doesn't apply to prospects, newsletters to non-customers, or other channels (SMS soft opt-in exists in some countries, not all).

**B2B:** in Italy and Germany consent rules apply to business email too; the UK, France and some others allow email to corporate addresses on legitimate interest with an opt-out. Check the recipient's country, not yours.

**Purchased or scraped lists:** in the EU, almost never usable for email marketing (no valid consent from the people on them). Don't import them into the CRM for campaigns.

## 2. Every marketing message

**Content of the message:**
- clear **sender identity** (the brand and the legal entity, in the footer);
- a **postal address** (required by CAN-SPAM; good practice everywhere);
- a visible **unsubscribe link** that works in one or two clicks without logging in, plus a link to the preference centre;
- the reason they're receiving it ("You subscribed on example.com");
- honest subject line and "From" name; promotional emails identifiable as such;
- template: `templates/email-footer.html`.

**Headers (bulk senders):**
```
List-Unsubscribe: <https://example.com/u/1Q2W3E?l=news>, <mailto:unsubscribe@example.com?subject=unsub-1Q2W3E>
List-Unsubscribe-Post: List-Unsubscribe=One-Click
```
The HTTPS URL must accept a `POST` with body `List-Unsubscribe=One-Click` and unsubscribe immediately, without a confirmation page (RFC 8058). The token identifies the recipient and the list, and must not be guessable.

**Mailbox-provider requirements** (apply them to everyone; they decide deliverability):

| Provider | Rule |
|---|---|
| **Gmail** (bulk senders, about 5,000+ messages a day to Gmail accounts) | SPF **and** DKIM, DMARC published (at least `p=none`) with alignment of SPF or DKIM; **one-click unsubscribe** (RFC 8058) plus a visible unsubscribe link in the body for marketing; process unsubscribes within **48 hours**; spam-complaint rate under 0.3% (aim under 0.1%); valid forward and reverse DNS; TLS. Since November 2025 Gmail rejects non-compliant traffic |
| **Yahoo** | similar: SPF, DKIM, DMARC, one-click unsubscribe, honour within 2 days, low complaint rate |
| **Outlook.com / Hotmail** (5,000+ a day, since 5 May 2025) | SPF, DKIM and DMARC (at least `p=none`) with alignment; non-compliant mail goes to Junk, then is rejected (`550 5.7.515`) |

All senders, whatever the volume: SPF or DKIM, valid DNS, low complaints, an unsubscribe.

**Laws by recipient country:**

| Law | Consent model | Unsubscribe |
|---|---|---|
| **EU** ePrivacy + GDPR | prior opt-in consent, or soft opt-in for existing customers | free, simple opt-out in every message; honour immediately |
| **UK** PECR (+ DUAA 2025, PECR fines now at UK GDPR levels) | opt-in; soft opt-in for customers; corporate subscribers on legitimate interest | in every message |
| **US** CAN-SPAM | opt-out (no prior consent needed for email), but no deceptive headers or subjects, ads identified as ads, postal address | honour within **10 business days**; the opt-out must keep working for at least 30 days after sending; no fee, no login, no info beyond email and preferences. Penalty up to USD 53,088 per email |
| **Canada** CASL | express consent, or implied consent in limited cases (existing business relationship, time-limited) | unsubscribe processed within **10 business days**; mechanism valid for 60 days |
| **Australia** Spam Act | consent (express or inferred) | functional unsubscribe, honoured within 5 business days |

**Transactional messages** (receipts, password resets, security alerts, service changes) need no marketing consent and may omit the unsubscribe, but must not become promotional. Keep marketing out of them except a minimal mention.

**Suppression list:** once someone unsubscribes, hard-bounces or complains, suppress the address across all marketing tools and imports. Store the email or a hash. Re-subscribing needs a new consent.

**Re-permission campaigns** (asking an old list to opt in again) are themselves marketing emails: in the EU you can't email people for consent if you didn't have consent in the first place. The user decides and sends; you prepare.

## 3. SMS, WhatsApp, calls, push

- **EU/UK:** prior consent for marketing SMS, WhatsApp and automated calls (soft opt-in for SMS in some countries). Telemarketing to numbers on national opt-out registers is banned (Italy: Registro Pubblico delle Opposizioni, which also covers mobile numbers).
- **US TCPA:** prior express **written** consent for marketing texts and autodialled or prerecorded calls to mobiles; consent can't be a condition of purchase; honour opt-outs (**STOP**, and "any reasonable means" unless you designate exclusive methods) within **10 business days**. Under the FCC rule in force since 25 November 2026, a telemarketing opt-out covers all telemarketing, while an opt-out from informational messages covers that category only. Respect quiet hours (state laws such as Florida, Oklahoma) and the National Do Not Call Registry.
- **WhatsApp Business:** Meta's opt-in policy plus local consent law; marketing templates only to opted-in users; an easy opt-out.
- **Push notifications:** marketing push needs opt-in (OS permission plus an in-app preference); Apple requires explicit consent for promotional push (guideline 4.5.4).

## 4. Reviews, ratings and testimonials

**Banned or risky everywhere** (FTC Rule on Consumer Reviews and Testimonials, 16 CFR Part 465, since 21 October 2024; EU UCPD as amended by the Omnibus Directive; UK DMCC Act 2024):
- fake reviews or testimonials, including AI-generated ones, reviews by people who didn't use the product, and reviews attributed to non-existent people;
- buying positive reviews or paying only for positive ones (incentives for *any* review must be disclosed, and still can't depend on sentiment);
- reviews by employees, owners or relatives without clear disclosure;
- suppressing or hiding negative reviews; showing only 5-star ones while claiming to show all;
- fake social-media indicators (bought followers, likes, views);
- claiming reviews are "verified" without reasonable checks.

**Do:**
- in the EU, **say whether and how reviews are verified** next to them ("Reviews come from customers who bought the product; we check order numbers") or say they aren't;
- show real ratings with their count and source; keep the date;
- disclose material connections in testimonials and influencer posts ("#ad", "Paid partnership", "I received this for free"), clearly and up front, in the post itself, not only in a bio;
- get **written consent** to publish a customer's name, photo, company or quote; keep it on file; remove on request;
- testimonials reflect typical results, or say clearly what typical results are (FTC Endorsement Guides).

**Ratings widgets:** "★ 4.9 from 2,000 reviews" must come from a real, current source you can show. Hard-coded star ratings in the code are a red flag (`legal_scan.py` flags them).

## 5. Advertising claims

Every factual claim needs evidence **before** it's published.

| Claim | Rule |
|---|---|
| "#1", "the best", "leading", "most popular" | needs objective, current proof (market data, independent test) and the basis stated; otherwise use non-comparative language |
| Comparisons with named competitors | allowed in the EU only if objective, verifiable, like-for-like and not denigrating (Directive 2006/114/EC); in the US must be truthful and substantiated |
| "Free" | only if truly free; trial conversions and conditions stated next to it |
| "AI-powered", "uses AI to…" | must be true and not exaggerate capabilities; the FTC has acted against deceptive AI claims (Operation AI Comply 2024; Workado and Air AI orders 2025). Accuracy claims ("98% accurate") need testing evidence |
| Environmental ("eco-friendly", "green", "sustainable", "climate neutral", "CO₂-compensated") | **EU, since 27 September 2026** (Directive (EU) 2024/825; Italy D.Lgs. 30/2026; Germany UWG): generic environmental claims are banned unless you can show recognised excellent environmental performance; "climate neutral" or "reduced impact" claims based on **offsetting** are banned; sustainability labels must be based on a certification scheme or set by public authorities. Specific, verifiable claims ("80% recycled aluminium, certified by …") are fine |
| Health, medical, financial results | need strong evidence and often sector rules; avoid without a lawyer |
| "Made in…" | origin rules apply |
| "GDPR compliant", "secure", certifications | `security-claims.md` |
| Customer logos and "trusted by" | `ip-licenses.md` §1 |

## 6. Contests, giveaways, affiliate and influencer marketing

- **Prize contests and sweepstakes:** Italy requires a ministerial notification, rules filed and a guarantee for prize contests (DPR 430/2001) unless an exemption applies; the US requires "no purchase necessary", official rules, and registration and bonding in New York and Florida above USD 5,000 in prizes; other countries have their own regimes. Social-network contests must also follow the platform's promotion rules. Get local advice before launching.
- **Affiliate links:** disclose them where they appear ("We earn a commission if you buy through these links"), not only in a footer page.
- **Influencers:** contract requires disclosure; you're responsible for their posts about you (FTC, EU and UK regulators). Provide them the disclosure wording.

## 7. Checklist

- [ ] Marketing consent separate, unticked, optional, granular per channel, recorded; double opt-in for email.
- [ ] Soft opt-in only for existing customers and similar products, with opt-out at collection.
- [ ] Every marketing message: sender identity, postal address, visible unsubscribe, preference centre.
- [ ] `List-Unsubscribe` + `List-Unsubscribe-Post` headers; one-click endpoint handles POST.
- [ ] SPF, DKIM and DMARC aligned and passing; complaint rate monitored.
- [ ] Unsubscribes processed within 48 hours and suppressed everywhere.
- [ ] SMS/calls: written consent (US), STOP honoured, registers checked.
- [ ] Reviews real, verification method stated (EU), connections disclosed, testimonial consents on file.
- [ ] Every claim substantiated; no generic green claims; no unprovable "#1".
