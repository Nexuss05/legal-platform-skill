# Duties by product type

Run the general checklist (SKILL.md §2) first. Then add the items for each type the product is. Many products are several types at once (a SaaS with a marketing site, a marketplace with an app).

## Marketing site, landing page, blog, portfolio

- [ ] Privacy policy (even with no forms: server logs, embeds and analytics process IP addresses).
- [ ] Cookie banner only if non-essential cookies or third-party requests exist; otherwise none, and say so in the policy. Self-host fonts; facades for videos and maps.
- [ ] Legal notice / imprint for EU businesses (Italy: VAT number on the homepage).
- [ ] Contact form: just-in-time notice; no marketing consent bundled; retention for messages.
- [ ] Newsletter: separate consent, double opt-in, unsubscribe.
- [ ] Logos, testimonials, images, fonts licensed (`ip-licenses.md`); claims substantiated (`marketing.md` §5).
- [ ] Accessibility AA (and an EAA statement if the site sells to consumers).

## E-commerce (own shop, Shopify, WooCommerce, headless)

- [ ] Terms of sale: seller identity, products, prices with VAT and fees, delivery times and costs, payment methods, withdrawal (14 days, model form, exceptions), legal guarantee, complaints, ADR if any. No ODR link.
- [ ] **Withdrawal button** for consumers in the EU (since 19 June 2026), also for guest orders.
- [ ] Payment-labelled order button; no pre-ticked add-ons; order confirmation on a durable medium with the terms.
- [ ] Price reductions show the lowest price of the previous 30 days; no fake strike-through prices or countdowns.
- [ ] Reviews: verification method stated; no fake or filtered reviews.
- [ ] **European Accessibility Act** applies (unless a microenterprise): WCAG AA on the shop, checkout and app; accessibility information published.
- [ ] Shipping/geo-blocking rules for EU customers; product safety (GPSR: EU contact person and product information for goods sold to EU consumers); product-specific rules (cosmetics, food, electronics, toys, age-restricted goods).
- [ ] Payment provider hosted fields (PCI SAQ A); fraud data retention.
- [ ] Abandoned-cart emails: only with marketing consent, or under soft opt-in rules where allowed; never to people who didn't finish sign-up and gave no consent, in strict countries.
- [ ] VAT/OSS and invoicing are outside this skill: point the user to an accountant.

## SaaS for businesses (B2B)

- [ ] Terms of service / master subscription agreement for business customers: governing law and courts, liability caps, SLA, suspension, data return and deletion at termination.
- [ ] **Data processing agreement** (GDPR Art. 28) offered to customers, with the TOMs (security measures) annex, the transfer mechanism (SCCs, DPF) and a liability clause.
- [ ] Public **sub-processor list** (`templates/subprocessors.md`) and a way to notify customers of changes (with a right to object).
- [ ] Security page with only true statements; trust centre; report under NDA if certified.
- [ ] **EU Data Act** (data processing services, since 12 September 2025): contract terms and technical means for customers to **switch provider** and port their data (maximum notice and transition periods, exportable formats); switching charges allowed only at cost until **12 January 2027**, after which they're banned. Check whether the product is a "data processing service" (most IaaS/PaaS/SaaS are).
- [ ] Data export for customers (portability and Data Act); deletion at contract end with confirmation.
- [ ] Admin features that let customers meet *their* duties: user deletion, export, audit logs, retention settings, roles.
- [ ] Consumer law still applies if individuals can sign up: if sole traders or consumers can buy, apply consumer rules or block consumer sign-ups explicitly.

## CRM, helpdesk, email marketing tool, any product holding other people's contacts

- [ ] You're the **processor** for your customers' contacts: DPA, sub-processors, instructions-only processing, confidentiality, deletion on request and at termination.
- [ ] You're the **controller** for your own users' accounts and for any data you use for your own purposes (product analytics, benchmarking): say so in the privacy policy; don't use customer data for your own purposes unless the DPA allows it.
- [ ] Features to help customers comply: consent fields with source and timestamp; suppression lists that block sending; unsubscribe handling with RFC 8058 headers; per-contact export and deletion; retention rules; audit log of who accessed what; field-level permissions for sensitive data.
- [ ] Imports: warn customers that purchased or scraped lists usually can't be used for EU email marketing; record the source of imported contacts (GDPR Art. 14 information duty falls on the customer).
- [ ] Enrichment and scraping features (finding emails, social profiles): high regulatory risk in the EU (Art. 14 notices, lawful basis, CNIL/Garante enforcement against data brokers); get legal review.
- [ ] Sending infrastructure enforces SPF/DKIM/DMARC, complaint thresholds and acceptable use (no spam), or you'll share the blame and the blocklists.
- [ ] Call recording and transcription: notice and consent rules vary (two-party consent states in the US, EU notice); AI transcription vendors in the sub-processor list.

## Marketplace, community, social, any user-generated content

- [ ] Terms with community rules, user-content licence, moderation, termination and appeal; zero tolerance for illegal content.
- [ ] **DSA:** contact point, legal representative if non-EU, terms describing moderation, notice-and-action, statements of reason; platforms (if not micro/small): complaint system, dark-pattern ban, ad and recommender transparency, minors' protection; marketplaces (if not micro/small): trader traceability and compliance by design.
- [ ] **US:** DMCA agent and takedown procedure; **TAKE IT DOWN Act** 48-hour removal process for nonconsensual intimate imagery.
- [ ] Reporting and blocking tools; moderation queue with response times; CSAM detection and reporting to NCMEC (US) or national hotlines.
- [ ] Marketplace payments: payment-service licensing (use a provider's marketplace product, e.g. Stripe Connect, Adyen for Platforms), tax reporting of sellers (EU DAC7, US 1099-K), consumer information about who the seller is (trader or private individual) and whether consumer rights apply.
- [ ] Ranking transparency: main parameters that determine ranking (P2B Regulation for business users; UCPD for consumers); paid placements labelled.
- [ ] Minors: age assurance where content or features are risky; UK Online Safety Act duties; Brazil's ECA Digital (in force March 2026) requires reliable age verification for services likely accessed by minors.

## Mobile apps (iOS, Android)

- [ ] Privacy policy URL in the store listing **and** inside the app.
- [ ] Apple **App Privacy** labels and Google Play **Data safety** form match the data map and the SDKs (ad, analytics, crash SDKs collect data too); Apple privacy manifest (`PrivacyInfo.xcprivacy`).
- [ ] App Tracking Transparency before cross-app tracking (iOS); consent before SDKs start in the EU (`cookies.md` §6).
- [ ] **In-app account deletion** (Apple 5.1.1(v)); Google Play also needs a **web link** to request deletion.
- [ ] Permission prompts with honest purpose strings; ask in context.
- [ ] Open-source licences screen.
- [ ] Subscriptions: store rules plus consumer law; link to the store's subscription management.
- [ ] Age ratings and **app-store age-verification laws**: Texas (SB 2420, enforceable since the Supreme Court declined to block it in July 2026) and Utah require apps to use the stores' age signals and parental consent for minors; check the current state list.
- [ ] For the full App Store submission path, use the `app-store-release` skill if it's installed.

## Children's products, edtech

- [ ] COPPA (US under 13): verifiable parental consent, separate consent for third-party disclosure, written retention and security programmes, no behavioural ads.
- [ ] GDPR Art. 8 national ages; UK Children's Code; Italy's AI law for under-14s; FERPA/state student-privacy laws for schools in the US.
- [ ] No dark patterns, no profiling, no public profiles, no precise location by default; DPIA.
- [ ] Legal review strongly recommended.

## Health, wellness, fitness, femtech

- [ ] Health data is special-category (GDPR Art. 9): explicit consent, DPIA, strict processors, EU hosting preferred.
- [ ] US: HIPAA if you're a covered entity or business associate; otherwise the FTC Health Breach Notification Rule, Washington My Health My Data Act (separate consents, consumer health data policy, geofencing limits, private right of action), Nevada and Connecticut equivalents.
- [ ] Medical-device rules if the software diagnoses, treats or monitors (EU MDR, FDA): legal review.
- [ ] No pixels or ad SDKs on health pages (FTC GoodRx and BetterHelp cases, 2023).
- [ ] Claims backed by evidence; disclaimers don't cure misleading claims.

## Fintech, payments, crypto, insurance, lending

- [ ] Licensing (payment institution, e-money, lending, investment, crypto-asset service provider under MiCA in the EU, money transmitter licences in US states): legal review before launch.
- [ ] KYC/AML duties; record retention under AML law (often 5–10 years) overrides normal retention.
- [ ] GLBA (US) privacy notice and Safeguards Rule; DORA (EU) for financial entities.
- [ ] Credit decisions: Art. 22 GDPR, AI Act high-risk (credit scoring) from 2 December 2027, US ECOA adverse-action notices.
- [ ] Marketing of financial products: risk warnings, no guaranteed returns, finfluencer rules.

## Games

- [ ] Loot boxes: disclose odds; some countries restrict them (Belgium treats paid loot boxes as gambling); age ratings (PEGI, ESRB, IARC).
- [ ] Virtual currencies: show real-money price; no pressure on minors; EU consumer authorities' principles on in-game currencies (2024).
- [ ] Chat and UGC: moderation, reporting, minors' protections.

## AI products

- [ ] Everything in `ai-features.md`, plus the type above that matches the product.

## Internal tools and B2E apps

- [ ] Employee data: works-council or union consultation in some countries (Germany, Italy art. 4 Statuto dei lavoratori for remote monitoring); employee privacy notice; no covert monitoring.
- [ ] Accessibility for employees with disabilities (reasonable accommodation).
