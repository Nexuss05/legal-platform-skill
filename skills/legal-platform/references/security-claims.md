# Security claims and the security baseline the law expects

Two sides: **don't claim what you can't prove** (false claims are deceptive advertising and a breach of trust that regulators punish), and **do the security the law requires anyway** (GDPR Art. 32 "appropriate technical and organisational measures", US state laws, FTC Act § 5).

## 1. Claims to remove or prove

Ask the user, in one batch, for the evidence behind every claim found. No current evidence → remove or rewrite.

| Claim found | Evidence needed | If there's none |
|---|---|---|
| "SOC 2 compliant / certified", SOC 2 badge | a current SOC 2 **Type I or Type II report** from a licensed CPA firm, covering the product shown, with its period. (SOC 2 is an attestation report, not a certification.) | remove. If an audit is under way: "SOC 2 Type II audit in progress, expected Q3 2027" only if true |
| "ISO 27001 certified", ISO badge | a valid certificate from an **accredited** certification body, with the scope covering this product, not expired | remove. "Aligned with ISO 27001 controls" only if you can show the work, and still risky |
| "HIPAA compliant / certified", HIPAA seal | there is **no official HIPAA certification**. You can say you sign Business Associate Agreements and describe safeguards only if true. The FTC acted against SkyMed (2020) for a fake HIPAA seal and against BetterHelp (2023), whose staff called it "HIPAA certified" | remove the seal and "certified"; rewrite as facts ("We sign BAAs with covered entities on the Business plan") if true |
| "PCI DSS compliant / certified / Level 1" | your own Attestation of Compliance (AOC) or SAQ for your level. Using Stripe/Adyen/PayPal makes **them** PCI Level 1, not you | rewrite: "Payments are processed by Stripe, a PCI DSS Level 1 certified provider; we never store card numbers" |
| "GDPR certified", "GDPR approved" | no general GDPR certificate exists in practice (Art. 42 schemes are rare and specific) | remove; "GDPR compliant" only if the audit in this skill passes, and prefer describing measures |
| "CCPA certified", "Privacy Shield certified" | neither exists today | remove; Privacy Shield was invalidated in 2020 (the EU–US Data Privacy Framework replaced it, and only for listed companies) |
| "Bank-level", "bank-grade", "military-grade encryption" | meaningless as stated; implies a standard you can't define | name the measure: "TLS 1.2+ in transit, AES-256 at rest" |
| "100% secure", "unhackable", "your data can never be lost" | impossible to substantiate | remove |
| "End-to-end encrypted" | only if the provider cannot read the content (keys only on users' devices) | "Encrypted in transit and at rest" if the server can decrypt |
| "We never share your data" | false if processors receive it | "We don't sell your data. We share it only with providers that help us run the service (list)" |
| Penetration test badges, "audited by X" | the report, recent, by that firm, covering this product | remove or date it ("Penetration tested by X in March 2026") |
| Security vendor badges (Norton Secured, McAfee, "Trusted Site") | an active subscription that allows the seal | remove |
| Cyber Essentials (UK), TISAX, FedRAMP, StateRAMP, C5, ENS, HDS, CSA STAR | the certificate or authorisation with scope and date | remove |

Rules for true claims: name the scope (which product, which entity), the date or period, and link to a trust page or offer the report under NDA. Don't use the certifying body's logo unless its rules allow it (AICPA's SOC logo, accredited bodies' marks). Re-check yearly: certificates expire.

`legal_scan.py` flags these strings in code, content and metadata.

## 2. Baseline measures (expected by law for any product with personal data)

- **Transport:** HTTPS everywhere, TLS 1.2+; HSTS; redirect HTTP to HTTPS; no mixed content.
- **Authentication:** passwords hashed with Argon2id, bcrypt or scrypt (never MD5/SHA-1/plain); rate limiting and lockout; MFA available for users and **mandatory for admins and production access**; secure password reset (single-use, expiring tokens); session cookies `Secure`, `HttpOnly`, `SameSite`.
- **Authorisation:** server-side checks on every request; no IDOR (users reading others' records by changing an ID); database row-level security where the client talks to the database (Supabase RLS, Firebase rules).
- **Secrets:** never in client code or repos (`sk_live_`, `service_role`, private keys, `NEXT_PUBLIC_`/`VITE_` variables with secrets); stored in the host's secret manager; rotated if they ever leaked.
- **Data:** encryption at rest (most managed databases do it by default; confirm); minimal data; no personal data in logs, URLs or analytics events; backups encrypted and tested.
- **Dependencies:** `npm audit`, Dependabot/Renovate, patching critical vulnerabilities promptly.
- **Headers:** `Content-Security-Policy`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy`, frame protection (`frame-ancestors`).
- **Input:** validation and output encoding against XSS and injection; parameterised queries; file-upload checks.
- **Access:** least privilege for staff and services; offboarding; audit logs of admin actions.
- **People and process:** a breach procedure (`data-rights.md` §5); confidentiality for staff; DPAs with processors.
- **Payments:** use a hosted checkout or the provider's embedded fields so card data never touches your servers (keeps you in PCI DSS SAQ A). SAQ A eligibility (since the January 2025 update) requires that your payment page isn't susceptible to script attacks: keep third-party scripts off checkout pages and use a strict CSP.

## 3. Security contact and disclosure

- Publish `/.well-known/security.txt` (RFC 9116; template `templates/security.txt`): `Contact` and `Expires` are required (keep `Expires` less than a year away); `Policy`, `Preferred-Languages`, `Canonical` recommended. Serve it over HTTPS.
- A short vulnerability-disclosure policy: how to report, what's in scope, a promise not to pursue good-faith researchers, response times.
- Don't threaten researchers; respond and fix.

## 4. Product security laws that may apply

- **EU Cyber Resilience Act** (Regulation 2024/2847): applies to **products with digital elements** placed on the EU market, including downloadable software and mobile/desktop apps sold commercially. **Standalone SaaS is out of scope**, unless it's the remote data processing a product needs to work. Manufacturers must report actively exploited vulnerabilities and severe incidents through ENISA's platform **since 11 September 2026** (also for products already on the market); the main obligations (secure by design, vulnerability handling, security updates, CE marking, documentation) apply from **11 December 2027**. Free and open-source software not monetised is largely excluded.
- **EU Product Liability Directive** (2024/2853): software, SaaS included, is a "product". For products placed on the market after **9 December 2026**, producers can be liable for damage caused by defects, including missing security updates. Few member states had transposed it by then; check the national law.
- **NIS2** (Directive 2022/2555, national laws): risk-management and incident-reporting duties for medium and large entities in listed sectors (including cloud, data centres, managed services, online marketplaces, search engines, social networks) and some small ones in critical roles.
- **DORA** for financial entities and their ICT providers; **HIPAA Security Rule** for covered entities and business associates; **GLBA Safeguards Rule** for US financial institutions (including many fintechs); state laws such as the NY SHIELD Act.

## 5. Security page (optional, recommended for B2B)

Only facts: hosting provider and region, encryption, access controls, MFA, backups, logging, vulnerability management, incident response, sub-processors link, certifications **with scope and date** (only real ones), how to report a vulnerability, how to request the report under NDA.

## 6. Checklist

- [ ] Every certification, audit, compliance or security claim has current evidence, or has been removed/rewritten (with the user's OK).
- [ ] No "bank-level", "military-grade", "100% secure", "unhackable", "GDPR certified", "HIPAA certified".
- [ ] Payment claims point to the provider's PCI status; card data never touches your servers.
- [ ] HTTPS/HSTS, password hashing, MFA for admins, server-side authorisation, RLS where relevant, secrets out of client code.
- [ ] Security headers; dependency scanning; encrypted backups tested.
- [ ] `security.txt` and disclosure policy published.
- [ ] CRA reporting readiness for downloadable software/apps sold in the EU; NIS2/sector laws checked.
