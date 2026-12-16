# Data lifecycle: retention, data requests, deletion, consent records, breaches

Saying "we respect your rights" is not enough: the product needs working paths to export and delete data, and jobs that really delete it on schedule.

## 1. Retention schedule

Every data category in the data map gets a period, or a precise criterion, and an action at the end (delete or anonymise). Propose defaults, then let the user confirm: tax and employment periods depend on the country.

| Category | Proposed default | Basis / note |
|---|---|---|
| Account profile | while the account is active; delete or anonymise within 30 days after account deletion | contract. Optional: warn, then delete accounts inactive for 24 months |
| Content the user created | deleted with the account, or anonymised ("Deleted user") if the terms say public posts stay | say which in the terms and the deletion screen |
| Orders, invoices, accounting records | as tax law requires: **Italy** 10 years from the last entry (art. 2220 c.c.), longer while a tax assessment is open (art. 22 DPR 600/1973); **Germany** 10 years for books, inventories and annual accounts, **8 years for accounting vouchers** (Buchungsbelege, since 1 Jan 2025), 6 years for business letters; **France** 10 years (Code de commerce); **Spain** 6 years (commercial code); **UK** 6 years; **US** usually 3–7 years (IRS) | legal obligation. Keep only what the law needs; restrict access |
| Payment card data | never stored by you; the payment provider tokenises it | PCI DSS (`security-claims.md`) |
| Fraud and chargeback evidence | 18 months after the transaction | card-scheme dispute windows can reach about 540 days |
| Server and access logs | 30–90 days; security/audit logs 6–12 months | legitimate interest. Italy: system-administrator access logs kept at least 6 months (Garante, 2008) |
| Product analytics | 14 months maximum; shorter if possible (set it in GA4, Mixpanel, Amplitude, PostHog) | consent |
| Marketing list (consented) | until unsubscribe or consent withdrawal; remove after 24 months of no engagement | consent. Italian practice: 24 months for marketing and 12 for profiling from the last interaction |
| Unsubscribe / suppression list | as long as you send marketing (store the email or a hash) | needed to honour the opt-out |
| Proof of consent (marketing, cookies, terms acceptance) | as long as the processing lasts, plus the limitation period for claims (commonly 5–10 years, check the country) | Art. 7(1) burden of proof |
| Support tickets and chats | 24 months after closure | legitimate interest / contract |
| Contact-form messages | until answered, then 12 months | |
| Job applications | 6–12 months after the decision, longer only with consent | |
| Backups | rolling 30–35 days | deleted data disappears when backups expire; re-apply deletions after any restore |
| Abandoned carts, unverified sign-ups | 7–30 days | |

**Enforce it:**
- A scheduled job per category (cron, Vercel Cron, Supabase `pg_cron`, Cloud Scheduler, a queue worker) that deletes or anonymises rows older than the period and logs how many it touched. Example for Postgres:
  ```sql
  -- daily: purge unverified sign-ups after 30 days and old access logs after 90
  delete from auth_pending_signups where created_at < now() - interval '30 days';
  delete from access_logs where created_at < now() - interval '90 days';
  -- anonymise orders past the legal period instead of deleting accounting totals
  update orders set customer_name = null, email = null, address = null, phone = null
   where created_at < now() - interval '10 years' and email is not null;
  ```
- TTLs where the store supports them (Redis `EXPIRE`, DynamoDB TTL, MongoDB TTL indexes, S3 lifecycle rules, log retention settings in Vercel/Datadog/CloudWatch).
- The vendor's retention setting for analytics, email, support and session-replay tools.
- **First run on production is the user's click.** Run it as a dry run (count only) first, show the counts, then let them approve.
- Write the schedule into the privacy policy (periods per category) and keep `legal/retention-schedule.md` (`templates/retention-schedule.md`) in the repo.

## 2. Data subject requests

| Right | GDPR / UK GDPR | US state laws (CCPA and others) |
|---|---|---|
| Access (copy of the data) | yes, with purposes, recipients, retention, source | right to know (categories and specific pieces) |
| Portability (machine-readable export of data the user provided) | yes, structured and commonly used (JSON, CSV) | portable format required with access in most states |
| Rectification / correction | yes | yes (CA and most) |
| Erasure / deletion | yes, with exceptions (legal retention, legal claims, freedom of expression) | yes, with exceptions |
| Restriction | yes | |
| Objection (incl. absolute right to object to direct marketing) | yes | opt-out of sale/sharing, targeted ads, profiling |
| Withdraw consent | any time, as easy as giving it | |
| Appeal a refusal | to the supervisory authority | most non-California states require an internal appeal process |
| **Deadline** | **one month** from receipt, extendable by two more months for complex or numerous requests (tell the user within the first month) | CCPA: confirm receipt within 10 business days, answer within **45 calendar days**, extendable once by 45; most states 45 + 45 |
| Fee | free, unless manifestly unfounded or excessive | free (limited exceptions) |

Other markets: Brazil LGPD (simplified answer immediately, complete answer within 15 days), Quebec (30 days), Switzerland (30 days).

**UK complaints duty** (Data (Use and Access) Act 2025, in force since 19 June 2026): controllers must make it easy to complain about their use of personal data (for example an electronic complaint form), acknowledge complaints within 30 days, and respond without undue delay. Add a "Privacy complaint" option to the request form for UK users.

**Verification:** proportionate. For logged-in users, re-authentication is enough. Don't demand a copy of an ID card by default; ask for more only when the request is risky (deleting or exporting a large account) and the identity is doubtful. Requests from authorised agents (US) need proof of authorisation.

**Deletion must reach every system** that holds the person's data. Keep a runbook (`legal/deletion-runbook.md`) listing each system and how to delete from it:

| System | How |
|---|---|
| Main database | `ON DELETE CASCADE` foreign keys, or soft delete then a purge job within the retention window |
| Auth provider | Supabase `auth.admin.deleteUser`, Firebase `deleteUser`, Auth0/Clerk user deletion API |
| File/object storage | delete the user's prefix (`users/<id>/`) and CDN-cached copies |
| Search indexes and caches | Algolia/Meilisearch/Elastic delete by ID; cache invalidation |
| Email/marketing platform | delete the contact; keep a hashed suppression entry |
| CRM, support tool | HubSpot/Salesforce/Intercom/Zendesk deletion APIs ("GDPR delete") |
| Analytics and session replay | GA4 user deletion API, Mixpanel/Amplitude/PostHog deletion APIs |
| Payment provider | delete the customer object if allowed; the provider keeps what its own legal duties require |
| AI providers | check their retention; use zero-retention options for sensitive data |
| Logs and backups | expire naturally within their retention; record the deletion so a restore doesn't bring the user back |

Tell processors and other recipients about rectifications and erasures (GDPR Art. 19; CCPA requires passing deletion on to service providers, contractors and third parties you sold/shared with).

## 3. Build it into the product

**Self-service (preferred):**
- **Settings → Privacy:**
  - "Download my data": re-authenticate, queue a job, email a link to a ZIP (JSON per entity + uploaded files + a README of fields), link expires in 7 days;
  - "Delete my account": re-authenticate, explain what is deleted, what is kept and why (invoices for tax law), and what happens to shared or public content; cancel or warn about active subscriptions (App Store and Google Play subscriptions must be cancelled by the user in the store: link to it); optional grace period of up to 30 days with a "restore" link; confirmation email;
  - "Edit profile" for correction;
  - marketing and notification preferences;
  - "Do not sell or share my personal information" / ad-personalisation toggle for US users.
- **Mobile apps:** Apple requires in-app account deletion for apps that allow account creation (guideline 5.1.1(v)); Google Play requires an in-app path **and** a web link where users can request deletion without reinstalling the app, declared in the Data safety form.

**For people without an account** (newsletter subscribers, leads in a CRM, form senders): a privacy request form or a dedicated email (`privacy@…`), linked from the privacy policy.

**Request log** (needed to prove deadlines were met):
```sql
create table privacy_requests (
  id uuid primary key default gen_random_uuid(),
  kind text not null check (kind in ('access','export','correct','delete','restrict','object','opt_out','appeal')),
  subject_ref text not null,          -- user id or hashed email, not the raw data
  channel text not null,              -- settings, form, email, agent
  received_at timestamptz not null default now(),
  verified_at timestamptz,
  due_at timestamptz not null,        -- received_at + 1 month (GDPR) / 45 days (US)
  completed_at timestamptz,
  outcome text,                       -- done, partially done (with legal reason), refused (with reason)
  notes text
);
```
Alert someone when `due_at` approaches. Keep the log itself only as long as needed to prove compliance.

## 4. Consent and acceptance records

Store, for each consent (marketing, cookies when you keep them server-side, special-category data, AI training) and for terms acceptance:
- who (user ID, or hashed email for non-users);
- what (purpose; the exact text version or a hash of it; the terms version);
- when (timestamp; and for double opt-in, the confirmation timestamp);
- how (page or form, method: checkbox, button, double opt-in link);
- state changes (withdrawal with timestamp).

```sql
create table consents (
  id bigserial primary key,
  subject_ref text not null,
  purpose text not null,              -- 'newsletter', 'marketing_sms', 'terms', 'ai_training', 'cookies'
  granted boolean not null,
  text_version text not null,         -- e.g. 'newsletter-2026-11-it' or a sha256 of the wording
  source text not null,               -- 'signup_form', 'checkout', 'preferences', 'double_optin'
  created_at timestamptz not null default now()
);
```
Never overwrite: append a new row when consent changes, so history is provable.

## 5. Breaches

- **GDPR:** document every personal-data breach internally (Art. 33(5)). Notify the supervisory authority **within 72 hours** of becoming aware, unless the breach is unlikely to result in a risk to people. Tell affected people **without undue delay** when the risk is high (Art. 34). Processors tell the controller without undue delay. UK and Swiss rules are similar. (The EU Digital Omnibus proposal to extend the deadline to 96 hours and notify only high-risk breaches was still a proposal in December 2026: 72 hours applies.)
- **US:** every state has a breach-notification law with its own triggers, deadlines (often 30–60 days) and duties to notify the attorney general; health apps outside HIPAA fall under the FTC Health Breach Notification Rule.
- **Be ready before launch:**
  - `legal/incident-runbook.md`: who decides, who to call (hosting, lawyer, insurer), how to contain, how to assess risk, templates for the authority and for users;
  - logging that lets you see what was accessed (and isn't itself full of personal data);
  - contact details of the lead authority and its online breach form.
- Sector rules may add duties (NIS2 for essential/important entities, the Cyber Resilience Act for products with digital elements: `security-claims.md`).

## 6. Checklist

- [ ] Retention period for every category in the data map; schedule in the policy and in `legal/retention-schedule.md`.
- [ ] Jobs or TTLs enforce each period; dry run shown to the user before the first production run.
- [ ] Export, correction, deletion and account deletion work from the product (in-app and web for mobile apps).
- [ ] Deletion runbook covers every system and processor; backups expire.
- [ ] Request channel for non-users; request log with due dates.
- [ ] Consent and terms-acceptance records are append-only and versioned.
- [ ] Incident runbook and breach register exist.
