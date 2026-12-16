# Terms, consumer law, selling online, imprint, platform duties

## 1. Terms of service

**What they must do:** set the rules of use, allocate liability within legal limits, license user content where needed, explain termination, and identify the provider. Template: `templates/terms-of-service.md`.

**Acceptance that holds up:**
- **Clickwrap:** an unticked checkbox or a button that says what it does ("Create account and accept the Terms"), with the terms linked right there. Record user ID, timestamp and terms version (`data-rights.md` §4).
- **Browsewrap** ("by using this site you agree") is often unenforceable, especially against consumers. Use it only for a pure information site with no accounts or purchases, and don't rely on it for important clauses.
- Show the terms **before** the contract (sign-up, checkout), in a form the user can save or print (a downloadable page or PDF; a confirmation email with the terms attached or linked to a versioned URL).
- **Changes:** notify registered users in advance (30 days is common; EU platforms under the P2B Regulation must give business users at least 15 days), explain what changes, and let them leave. Never change terms retroactively. Keep previous versions online with dates.

**Contents checklist:**
1. Who provides the service (legal name, address, register and VAT number, contact) and who can use it (age, business or consumer).
2. Description of the service; free vs paid features; changes to the service.
3. Accounts: security, accuracy, one account per person if relevant, termination and suspension (reasons, notice, appeal for platforms under the DSA).
4. Acceptable use: prohibited content and behaviour (spam, illegal content, scraping, reverse engineering, abuse, infringement).
5. User content: who owns it (the user), the licence the provider needs to host and display it (limited to running the service), moderation rules and remedies (`§6` DSA), notice-and-takedown contact.
6. Intellectual property of the provider; feedback licence.
7. Fees, billing, renewals, cancellation, refunds (`§3`), taxes.
8. Third-party services and links.
9. Disclaimers and limitation of liability **within the law**: in the EU you cannot exclude liability towards consumers for intent, gross negligence, death or personal injury, or statutory guarantees (conformity of goods and digital content, 2 years minimum for goods); unfair terms in consumer contracts are void (Directive 93/13/EEC). In the US, broad disclaimers are common but must be conspicuous; some states limit them.
10. Indemnity (mainly for business users).
11. Governing law and courts: for **EU consumers** you can choose a law, but the consumer keeps the protection of their country's mandatory rules and can sue at home (Rome I Art. 6, Brussels I bis). Don't write "exclusive jurisdiction of the courts of Milan" for consumers. US: arbitration and class-action waivers are common for consumers but face mass-arbitration risk and state limits; get a lawyer if you use them.
12. Severability, entire agreement, assignment, notices, language version that prevails (where allowed).
13. Contact.

**Separate documents when needed:** terms of sale (e-commerce), subscription terms, an EULA for downloadable software, an acceptable use policy, a DPA and SLA for business customers, community guidelines for UGC, API terms.

## 2. Consumer law basics for online sales (EU)

**Before the contract** (Consumer Rights Directive Arts. 6 and 8): trader identity and contact; main characteristics; **total price including taxes and all mandatory fees**, or how it's calculated; delivery costs; payment, delivery and performance arrangements; complaint handling; right of withdrawal (conditions, time limit, procedure, model form) or why it doesn't apply; legal guarantee of conformity; duration and termination of the contract; minimum duration; functionality, compatibility and interoperability of digital content; whether the price was personalised by automated decision-making.

**The order button** must say clearly that it means paying: "Order with obligation to pay", "Buy now", "Pay now". "Continue" or "Submit" on the final step is not enough, and in Germany the contract isn't binding without it (§ 312j BGB).

**No pre-ticked boxes** for extra payments (Art. 22 CRD): insurance, donations, express shipping, upsells must be opt-in.

**Right of withdrawal: 14 days** for most distance contracts (goods from delivery; services and digital content from conclusion). Exceptions include personalised goods, perishable goods, sealed hygiene goods once unsealed, and digital content/services once performance has started **with the consumer's express prior consent and acknowledgement** that they lose the right. For services started during the 14 days, the consumer pays for what was provided. Without proper information, the period extends up to 12 months.

**The withdrawal button (in force since 19 June 2026).** Directive (EU) 2023/2673 added Art. 11a to the Consumer Rights Directive. For **every distance contract concluded through an online interface** (not only financial services), the trader must provide a **withdrawal function**:
- labelled **"withdraw from contract here"** or an unambiguous equivalent, prominently displayed and continuously available on the same interface throughout the withdrawal period;
- it lets the consumer identify themselves and the contract, then confirm with a second button labelled **"confirm withdrawal"** or an unambiguous equivalent;
- the trader then sends, without undue delay, an acknowledgement on a durable medium (email) with the content of the withdrawal and its date and time.

National law: Italy art. 54-bis Codice del consumo (D.Lgs. 209/2025); Germany § 356a BGB. Implementation: a "Withdraw from contract" link in the account's order page and in the footer (for guest orders, a form asking for order number and email), a confirmation step, an automatic email with a timestamp.

**Legal guarantee:** goods 2 years minimum from delivery (Sale of Goods Directive 2019/771); digital content and services must conform for the duration of supply (Directive 2019/770), including necessary updates. Don't write "no refunds" or "sold as is" for consumers.

**Price indications** (Directive 98/6/EC as amended by the Omnibus Directive):
- show the selling price including VAT and unavoidable fees; unit price where required;
- **price reductions:** when you announce one, the "prior price" shown must be the **lowest price applied in the 30 days** before the reduction. Strike-through prices that were never charged are illegal;
- personalised pricing based on automated decisions must be disclosed.

**Reviews** (Unfair Commercial Practices Directive as amended): say whether and how you check that reviews come from real customers; fake or commissioned reviews and misleading claims that reviews are verified are banned (`marketing.md`).

**Language:** consumer information and terms must be in the language of the market in several countries (Italy art. 9 Codice del consumo requires Italian for information to consumers; France Loi Toubon; Quebec French-language rules). Translate the legal pages for every market you target.

**Dead links to remove:** the EU **ODR platform** (`ec.europa.eu/consumers/odr`) closed and the duty to link to it ended on **20 July 2025** (Regulation (EU) 2024/3228). Remove the link and the sentence from sites and terms. National ADR information duties remain in some countries (e.g. the ADR body you're committed to, if any).

**Geo-blocking** (Regulation 2018/302): don't block or redirect EU customers from other member states, or apply different conditions by nationality or residence, without a legal reason. You don't have to ship everywhere, but you must let them buy on the same terms (e.g. pick-up in your country).

**Watch (proposal, not law):** the EU **Digital Fairness Act** proposal of 11 November 2026 targets dark patterns, subscription traps, addictive design and hidden fees. Track it; don't present it as current law.

## 3. Subscriptions, free trials and cancellation

**Everywhere:**
- before payment, show the price per period, billing frequency, when the trial ends and what it converts to, renewal terms and how to cancel;
- express consent to the recurring charge (not hidden in the terms);
- a confirmation email with these terms;
- **cancel online, as easily as signing up**, without forced calls, chats or retention mazes. One retention offer is fine; repeated obstacles are not.

**US:**
- **ROSCA** (federal) requires clear disclosure of material terms before billing, express informed consent, and a simple cancellation mechanism. The FTC's 2024 "Click-to-Cancel" rule was **vacated** by the 8th Circuit in July 2025; the FTC restarted rulemaking (advance notice in March 2026) but no new rule was in force by December 2026. ROSCA and the original Negative Option Rule still apply, and the FTC enforces them actively.
- **California Automatic Renewal Law** (amended by AB 2863, from 1 July 2025): express affirmative consent to the automatic renewal, kept as a record for 3 years or 1 year after termination (whichever is longer); online cancellation if the user signed up online, with a prominent direct link or button; an annual reminder for subscriptions; notice 7–30 days before a price change; limits on save offers.
- **New York** (General Business Law § 527-a, amended in 2025) and **New York City** (click-to-cancel rule in force since 1 October 2026) add similar duties; several other states have auto-renewal laws. If the product sells subscriptions in the US, apply the California standard everywhere.

**EU and UK:**
- **Germany:** a **cancellation button** (§ 312k BGB) for consumer subscriptions concluded online: labelled "Verträge hier kündigen" (or equivalent), leading to a confirmation page with a "jetzt kündigen" button; contracts with a minimum term can auto-renew only month-to-month after the first term.
- Withdrawal button for the first 14 days (§2).
- **UK:** the Digital Markets, Competition and Consumers Act 2024 creates a subscription-contracts regime (reminders, cooling-off, easy exit); its start date depended on regulations not yet laid as of late 2026. Check the current status before launch in the UK.

**App stores:** subscriptions bought through Apple or Google are cancelled in the store; link to the store's subscription page in the app and in the help centre, and follow their paywall rules.

## 4. Pricing honesty

- **Total price first** for consumers: taxes and all mandatory fees in the headline price, not added at the last step ("drip pricing"). The FTC's fees rule (in force 12 May 2025) covers live-event tickets and short-term lodging; **California SB 478** (since 1 July 2024) requires all-in prices for most businesses (government taxes and shipping excepted); EU price rules require the total price.
- Optional add-ons opt-in, never pre-selected.
- "From €X" only if that price is actually available.
- Currency and VAT shown correctly per market (B2B prices may be shown excluding VAT if the site is clearly B2B-only).

## 5. Legal notice / imprint

Who must publish it, and what:

| Market | Rule | Contents |
|---|---|---|
| **EU (all)** | E-Commerce Directive Art. 5 (information society services) | name, geographic address, email and quick contact, trade register and number, VAT number, supervisory authority if licensed, professional title and body for regulated professions |
| **Germany** | **§ 5 DDG** (Digitale-Dienste-Gesetz, since 14 May 2024; replaces § 5 TMG) and § 18 MStV for editorial content | the EU list plus legal form, authorised representatives, share capital if stated; easily recognisable, directly reachable (one click), always available |
| **Austria** | § 5 ECG, § 25 MedienG, § 14 UGB | the EU list plus media-law disclosure |
| **Italy** | art. 7 D.Lgs. 70/2003; **art. 35 DPR 633/1972**: VAT number (Partita IVA) on the **homepage** of any business website, even a purely promotional one; art. 2250 c.c. for companies | company name, registered office, REA number, share capital paid in (for companies), VAT number, PEC or email |
| **France** | LCEN art. 6 ("mentions légales") | publisher identity, publication director, host's name and address |
| **Spain** | LSSI art. 10 ("aviso legal") | the EU list |
| **UK** | Companies Act 2006 and the Trading Disclosures Regulations; E-Commerce Regulations 2002 | company name, number, registered office, place of registration, VAT number |
| **US** | no general imprint rule | CAN-SPAM postal address in emails; state rules for specific businesses |

Template: `templates/legal-notice.md`. Link it in the footer as "Legal notice" / "Impressum" / "Note legali" / "Mentions légales" / "Aviso legal". Replace any "§ 5 TMG" with "§ 5 DDG", and any "TTDSG" with "TDDDG".

## 6. Platforms with user content (DSA, DMCA, TAKE IT DOWN)

**EU Digital Services Act**, for any intermediary (hosting, cloud, forums, social, marketplaces, comment sections):

| Duty | Who |
|---|---|
| single point of contact for authorities and for users, in the terms or on the site (Arts. 11–12) | all intermediaries |
| legal representative in the EU (Art. 13) | non-EU intermediaries offering services in the EU |
| terms describe content restrictions, moderation policies, algorithmic decision-making and internal complaint handling, in clear language (Art. 14) | all intermediaries |
| annual transparency reports (Art. 15) | not micro and small enterprises |
| **notice-and-action** mechanism for illegal content, easy electronic notices (Art. 16) | all hosting services |
| **statement of reasons** to users whose content is removed or restricted (Art. 17); report suspected serious crimes (Art. 18) | all hosting services |
| internal complaint system, out-of-court dispute settlement, trusted flaggers, measures against misuse, dark-pattern ban (Art. 25), ad transparency, recommender transparency, protection of minors (Arts. 20–28) | online platforms; **micro and small enterprises exempt** (Art. 19), except the Art. 24(3) duty |
| trader traceability (KYBC) and compliance by design for marketplaces (Arts. 30–32) | online marketplaces; **micro and small enterprises exempt** (Art. 29) |

Micro/small exemptions end 12 months after the company outgrows the size. Dark patterns remain illegal for everyone under consumer and data protection law even where Art. 25 doesn't apply.

**US DMCA safe harbour** for user-uploaded content: designate an agent with the US Copyright Office (online, renewed every 3 years; fee USD 6, rising to **USD 25 from 5 January 2027**), publish the agent's contact and a takedown and counter-notice procedure, and terminate repeat infringers.

**US TAKE IT DOWN Act** (enforced by the FTC since 19 May 2026): platforms hosting user content must publish a clear notice-and-removal process for nonconsensual intimate images (including AI-generated ones) and remove reported images, and known identical copies, **within 48 hours** of a valid request.

**Other:** the UK Online Safety Act (illegal-content and child-safety duties, "highly effective" age assurance for services with pornography or other harmful content since July 2025); Germany's and Austria's platform laws where applicable; the EU terrorist-content regulation (one-hour removal on order).

## 7. Notices and disputes

- Publish a contact for legal notices (email and postal address) and for intellectual-property complaints.
- Keep a log of notices, takedowns, counter-notices and statements of reason.
- For a regulator letter, a lawsuit, a chargeback wave or a takedown of significant content, stop and involve a lawyer.

## 8. Checklist

- [ ] Terms accepted by clickwrap where they bind users; version recorded; previous versions archived.
- [ ] No clause that strips mandatory consumer rights (guarantee, withdrawal, home courts, liability for gross negligence or injury).
- [ ] Pre-contract information, payment-labelled order button, no pre-ticked extras.
- [ ] 14-day withdrawal information and model form; **withdrawal button** for online contracts with consumers in the EU.
- [ ] Subscriptions: terms before payment, express consent, reminders where required, online cancellation as easy as sign-up (German cancellation button).
- [ ] All-in prices; 30-day lowest prior price on reductions; no fake strike-through prices.
- [ ] Imprint complete for each EU market; VAT number on the Italian homepage; no ODR link; no § 5 TMG.
- [ ] Legal pages translated for each target market.
- [ ] UGC: DSA contact point, notice-and-action, statements of reason; DMCA agent; TAKE IT DOWN process.
