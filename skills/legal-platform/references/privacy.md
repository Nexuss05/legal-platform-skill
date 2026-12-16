# Privacy: laws, lawful bases, privacy policy, processors

The privacy policy is the most-read legal page by regulators. It must be **true** (it matches the code and the data map), **complete** (every item the law lists), and **readable** (plain language, layered, in the user's language).

## 1. Which laws apply

Decide by where the users are, not only where the company is.

| Law | Applies when | Key extras |
|---|---|---|
| **GDPR** (EU/EEA) | the company is established in the EU/EEA, **or** offers goods/services to people in the EU/EEA, or monitors their behaviour (Art. 3). A local-language site, EUR prices or EU shipping are signs of targeting | lawful basis per purpose; rights; DPAs with processors; transfer safeguards; EU representative (Art. 27) for non-EU companies unless processing is occasional and low-risk |
| **ePrivacy** national laws | storing or reading anything on the user's device (cookies, local storage, pixels, SDKs), and electronic marketing | consent rules: `cookies.md`, `marketing.md`. Germany § 25 TDDDG; Italy art. 122 and 130 Codice Privacy; France art. 82 Loi Informatique et Libertés |
| **UK GDPR** + Data Protection Act 2018 + PECR, as amended by the Data (Use and Access) Act 2025 | users in the UK | UK representative for non-UK companies; ICO as regulator. Commenced so far: new cookie exemptions and PECR fines at UK GDPR levels (from 5 Feb 2026); a duty to **facilitate complaints** (e.g. an electronic form) and acknowledge them within 30 days (from 19 Jun 2026). Other parts are commenced in stages: check the ICO's guidance |
| **Swiss revised FADP** (since 1 Sep 2023) | users in Switzerland | similar to GDPR; information duty, data-breach reporting to the FDPIC; Swiss representative in some cases |
| **CCPA/CPRA** (California) | for-profit businesses doing business in California that meet a threshold: annual gross revenue over USD 26,625,000 (USD 28,488,750 from 1 Jan 2027); or buy/sell/share personal information of 100,000+ consumers or households; or derive 50%+ of revenue from selling/sharing it | notice at collection; "Do Not Sell or Share" link; GPC; sensitive-data limit. Regulations in force since 1 Jan 2026: risk assessments (from 2026, attestations due April 2028), cybersecurity audits (due 2028–2030 by revenue), automated decision-making technology duties (from 1 Jan 2027) |
| **Other US state privacy laws.** In force by Dec 2026 (with California, 20 states): VA, CO, CT, UT, TX, OR, FL (narrow), MT, IA, DE, NE, NH, NJ, TN, MN, MD, and IN, KY, RI (from 1 Jan 2026). Enacted, not yet in force: Oklahoma and Louisiana (1 Jan 2027), Alabama (1 May 2027), Vermont (1 Jan 2028) | mostly volume thresholds (typically 100,000 consumers, or 25,000 plus revenue from data sales). **Texas and Nebraska** apply to almost any business that isn't a "small business" under SBA rules (and even small businesses need consent to sell sensitive data) | opt-in consent for sensitive data in most; opt-out of targeted ads, sale and profiling; appeal process; **universal opt-out signals (GPC)** must be honoured in CA, CO, CT, DE, MD, MN, MT, NE, NH, NJ, OR and TX. California's Opt Me Out Act requires browsers to offer a built-in signal by 2027, so expect GPC from most users |
| **CalOPPA** (California) | any commercial website or online service that collects personal information from California residents, **no threshold** | conspicuous privacy policy; effective date; how you respond to "Do Not Track"; how users learn of changes |
| **US sector laws** | children under 13 (COPPA), health data of covered entities (HIPAA), consumer health data (Washington My Health My Data Act, Nevada, Connecticut), biometrics (Illinois BIPA, Texas, Washington), financial (GLBA), education (FERPA) | see §6 and §7 below and `platform-types.md` |
| **Canada** PIPEDA; **Quebec** Law 25 | users in Canada / Quebec | Quebec: person in charge of personal information named; privacy impact assessments; privacy-protective defaults; consent for technologies that track or profile, off by default |
| **Brazil** LGPD; ECA Digital (Lei 15.211/2025, in force 17 Mar 2026) | users in Brazil | legal bases similar to GDPR; a data protection officer (encarregado) with published contact (small-agent exemptions exist); ANPD as regulator. ECA Digital: reliable age verification (self-declaration not enough) and child protections for services likely to be accessed by minors |
| **India** DPDP Act and Rules (notified 13 Nov 2025) | users in India | phased: consent managers from 13 Nov 2026; most duties (notice, consent, security, breach notification, rights, children) from **13 May 2027** |
| **Others** | users there | UK and EU rules cover most of: Australia Privacy Act (small businesses under AUD 3 million mostly exempt), Japan APPI, South Korea PIPA (strict, separate consents), China PIPL (separate consent, local storage, transfer rules), Singapore PDPA, South Africa POPIA, Turkey KVKK |

**Practical default:** build to the GDPR standard everywhere, then add the US state notices and opt-outs if the product has US users, and country-specific extras for the markets you target.

## 2. Lawful basis per purpose (GDPR Art. 6)

Pick one basis per purpose and write it in the data map. Don't use consent for something you'd do anyway, and don't stretch legitimate interest to tracking.

| Purpose | Usual basis | Notes |
|---|---|---|
| Create and run the account, deliver what the user ordered | contract (6(1)(b)) | only what is necessary for the service |
| Invoices, tax, accounting | legal obligation (6(1)(c)) | retention set by tax law |
| Security, fraud prevention, abuse, server logs | legitimate interest (6(1)(f)) | document the balancing test (LIA); keep logs short |
| Product analytics with cookies or SDKs | consent | ePrivacy requires consent for the device access; the GDPR basis follows |
| Cookieless, aggregated first-party analytics | legitimate interest | only if truly no device storage/fingerprinting, or a regulator exemption applies (`cookies.md`) |
| Newsletter, promotions | consent | separate checkbox, `marketing.md` |
| Similar-product email to existing customers | legitimate interest + soft opt-in | opt-out at collection and in every message; check national rules |
| B2B outreach to business contacts | legitimate interest | ePrivacy for email varies by country: consent needed even for B2B in Italy and Germany |
| Personalised advertising, profiling, retargeting | consent | |
| Customer support | contract or legitimate interest | |
| Special categories (health, biometrics for ID, religion, sexual orientation…) | explicit consent (Art. 9(2)(a)) or another Art. 9 condition | plus a DPIA in most cases |
| AI training on user content | usually consent, or a documented legitimate interest with a real opt-out | `ai-features.md` |

## 3. What the privacy policy must contain

**GDPR (Art. 13, and Art. 14 when data comes from elsewhere):**
1. Identity and contact details of the controller (legal entity name, address, email).
2. DPO contact, if one is appointed. EU/UK representative, if required.
3. Each purpose, its lawful basis and, for legitimate interest, what the interest is.
4. Recipients or categories of recipients: processors (hosting, email, payments, analytics, AI…), other controllers, authorities.
5. Transfers outside the EEA/UK and the safeguard used (adequacy decision, EU–US Data Privacy Framework for certified US companies, Standard Contractual Clauses), and how to get a copy.
6. Retention period for each category, or the criteria used (`data-rights.md`).
7. Rights: access, rectification, erasure, restriction, portability, objection (absolute for direct marketing), withdrawal of consent at any time, and the right to **complain to a supervisory authority** (name the lead one).
8. Whether providing the data is required by law or contract, and what happens if the user doesn't.
9. Automated decision-making with legal or similarly significant effects, including profiling: the logic involved, significance and consequences (Art. 22).
10. When data isn't collected from the user: the source and categories (Art. 14).
11. Effective date and how changes are communicated.

**US additions** (CCPA/CPRA and other state laws, when they apply):
- categories of personal information collected in the last 12 months, their sources, the business purposes, and the categories of third parties they're disclosed to;
- whether personal information is **sold** or **shared** (sharing = cross-context behavioural advertising, e.g. most ad pixels). If yes: a "Do Not Sell or Share My Personal Information" link (or the alternative opt-out link), and honour GPC;
- sensitive personal information and, if used beyond the permitted purposes, a "Limit the Use of My Sensitive Personal Information" link;
- retention per category;
- rights to know, delete, correct, opt out, limit, non-discrimination, and (other states) appeal; how to exercise them (at least two methods for California; an email address is enough for online-only businesses with a direct consumer relationship); authorised agents;
- a notice of financial incentive for discount-for-email or loyalty programmes;
- updated at least every 12 months.

**CalOPPA:** effective date, how the site responds to Do Not Track signals (an honest "we don't respond to DNT; we do honour GPC" is fine), how users are told about changes.

**Form:**
- Layered: a short summary at the top, then the full text with headings that match the list above.
- A table of processors with purpose and country.
- Just-in-time notices at each collection point: one sentence under the form ("We use your email to send the order confirmation. Privacy policy.") with a link.
- Separate sections for EEA/UK users and for US state rights, so each audience finds its part.
- In the language of each target market, with the same content in every version.
- Template: `templates/privacy-policy.md`.

## 4. Processors, contracts and transfers

- **A data processing agreement (DPA, Art. 28) with every processor.** Most SaaS vendors offer one online (accept it in the dashboard or sign it). Keep copies or links in `legal/dpas/` and list the vendors in the policy and, for B2B products, in a public sub-processor list (`templates/subprocessors.md`).
- **Some vendors are independent or joint controllers, not processors:** payment providers for their own fraud and compliance duties; social networks whose pixels or plugins you embed (CJEU *Fashion ID*: the site operator is joint controller for the collection and transmission). Say so in the policy and gate those pixels behind consent.
- **Transfers outside the EEA/UK:**
  - US vendors certified under the **EU–US Data Privacy Framework** (check the vendor on dataprivacyframework.gov) can receive EU data on that basis; the UK Extension and the Swiss–US framework cover UK and Swiss data. The EU General Court upheld the framework in September 2025, but an appeal (C-703/25 P) is pending at the Court of Justice: keep Standard Contractual Clauses in vendor DPAs as a fallback;
  - otherwise use **Standard Contractual Clauses** (UK: the IDTA or the UK Addendum) plus a transfer impact assessment;
  - choose EU hosting regions where offered; it simplifies but doesn't replace the above when the vendor's support or sub-processors can access data from abroad.
- **Your product as a processor:** if business customers put *their* customers' data into your product (SaaS, CRM, helpdesk, email tool), you are their processor. Offer a DPA, a sub-processor list with change notifications, security measures (TOMs) and deletion at contract end. `platform-types.md` › SaaS B2B and CRM.

## 5. Records, assessments and roles

- **Record of processing activities (ROPA, Art. 30).** The exemption for under-250-employee organisations does not cover regular processing, so almost every online service needs one. Generate it from the data map.
- **Legitimate interest assessment (LIA)** for each purpose based on legitimate interest: purpose, necessity, balancing, safeguards. One paragraph each is enough for low-risk processing.
- **Data protection impact assessment (DPIA, Art. 35)** when processing is likely high-risk: large-scale special categories, systematic monitoring, profiling with significant effects, innovative technology (including AI) on personal data at scale, children's data at scale, combining datasets. National authorities publish lists.
- **DPO (Art. 37)** when core activities involve large-scale regular and systematic monitoring, or large-scale special categories. Germany also requires one when 20 or more people regularly process personal data (§ 38 BDSG).
- **Privacy by design and by default (Art. 25):** optional fields really optional, profiles private by default, minimal data, short retention, pseudonymisation where possible.

## 6. Children

- **EU:** for information-society services offered directly to a child on the basis of consent, parental consent is needed below the national age, between 13 and 16. Examples: Germany, Ireland, Netherlands 16; France 15; Italy, Austria, Spain 14; Belgium, Denmark, Finland, Portugal, Sweden 13. Check the current national law: several countries have discussed raising it.
- **UK:** 13, plus the ICO's **Age Appropriate Design Code** for services *likely to be accessed* by children: high-privacy defaults, no nudges, geolocation off, profiling off, DPIA.
- **US COPPA** (under 13): verifiable parental consent before collecting personal information, including persistent identifiers used for ads. The amended rule (in force since June 2025, compliance required by April 2026) adds separate parental consent for disclosures to third parties such as targeted advertising, a written data-retention policy and a written security programme.
- **If children could use the product:** a neutral age gate (don't reveal the "right" answer, don't let users just go back and change it), no behavioural ads or profiling for minors, no public profiles by default, plain-language notices for kids. If the product isn't for children, say so in the terms and act on knowledge of underage accounts.
- **Italy:** parental consent is also needed for under-14s to use AI systems (Legge 132/2025, `ai-features.md`).
- Age-verification laws are spreading: app-store laws in Texas (SB 2420, enforceable since July 2026) and Utah that require apps to use the stores' age signals and parental consent; the UK Online Safety Act ("highly effective" age assurance for harmful content since July 2025); Brazil's ECA Digital (March 2026); US state laws for adult content. If the product hosts adult content or could attract teens, check the current rules for each market.

## 7. Sensitive data

- **GDPR Art. 9:** health, genetic, biometric data used to identify someone, racial or ethnic origin, political opinions, religious or philosophical beliefs, trade-union membership, sex life or sexual orientation. Needs explicit consent or another Art. 9 condition, plus a DPIA in most cases. Criminal-offence data (Art. 10) is restricted further.
- **US "sensitive personal information"** (California and most state laws): precise geolocation, government IDs, account log-ins with credentials, financial account numbers, racial/ethnic origin, religion, union membership, contents of mail and messages, genetic, biometric, health, sex life or orientation, and (several states) data of known children. Most states require **opt-in consent**; California requires the "Limit" right when used beyond permitted purposes.
- **Consumer health data** (Washington My Health My Data Act and similar laws in Nevada and Connecticut): broad definition (fitness, period tracking, inferred health), separate consent to collect and to share, a signed authorisation to sell, a dedicated consumer health data privacy policy; Washington has a private right of action.
- **Biometrics** (Illinois BIPA, Texas, Washington): written notice and release before collecting face geometry, voiceprints or fingerprints; a public retention and destruction schedule; no selling.

## 8. Wrong or outdated wording to fix

| Found in a policy | Problem | Replace with |
|---|---|---|
| "EU–US Privacy Shield" | invalidated in 2020 (*Schrems II*) | the EU–US Data Privacy Framework (only for certified vendors) or Standard Contractual Clauses |
| "We don't collect any personal data" while there are server logs, analytics, forms or embeds | false: IP addresses and online identifiers are personal data | an accurate list |
| "By using this site you agree to this privacy policy" | a policy is information, not a contract; consent can't be obtained this way | delete; obtain consent where needed with a real action |
| "We keep your data as long as necessary" | no period or criteria | a period per category (`data-rights.md`) |
| "Anonymous" or "anonymised" for hashed emails, device IDs or pseudonymous IDs | still personal data | "pseudonymised", and treat as personal data |
| "We may share your data with partners" | recipients not identified | named processors or precise categories |
| "We are GDPR certified" | there's no general GDPR certificate in practice | remove; describe the measures instead (`security-claims.md`) |
| "Directive 95/46/EC" | repealed in 2018 | GDPR (Regulation (EU) 2016/679) |
| "Cookies are only small text files and harmless" in place of a cookie list | not information | the real cookie table (`cookies.md`) |

## 9. Checklist

- [ ] Data map done; policy written from it; every processor, purpose, transfer, retention period and right covered.
- [ ] Controller identity and contact, DPO/representative if needed, supervisory authority named.
- [ ] Lawful basis per purpose; LIA for legitimate interests; DPIA where high-risk.
- [ ] DPAs accepted with all processors; transfer mechanism per non-EEA vendor.
- [ ] US sections if US users: categories, sale/share, sensitive data, rights, GPC, links in the footer.
- [ ] Children and sensitive data handled per §6–§7, or excluded in the terms with real age checks.
- [ ] Linked from the footer, every collection point, the app's settings and the app-store listing; effective date; version archive.
