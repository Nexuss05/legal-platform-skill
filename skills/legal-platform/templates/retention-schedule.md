<!--
TEMPLATE: retention schedule. Keep in the repo as legal/retention-schedule.md.
Each row must have an enforcement mechanism (job, TTL or vendor setting) and an owner.
Periods marked * depend on national law: confirm with the user / their accountant.
-->

# Retention schedule

Last reviewed: [[YYYY-MM-DD]] · Owner: [[NAME/ROLE]]

| Data category | System(s) | Retention | End action | Legal basis for the period | Enforced by | Verified on |
|---|---|---|---|---|---|---|
| Account profile | [[db.users, auth]] | account life + 30 days | delete | contract | `jobs/purge-deleted-users` daily | [[date]] |
| User content | [[db.posts, storage users/<id>/]] | with account | delete / anonymise public posts | contract / terms | same job | |
| Orders & invoices* | [[db.orders, invoicing tool]] | [[10 years (IT) / 8–10 years (DE) / 6 years (UK)]] | anonymise personal fields | legal obligation | `jobs/anonymise-orders` monthly | |
| Unverified sign-ups | [[db.pending_signups]] | 30 days | delete | — | daily job | |
| Access & server logs | [[hosting logs]] | 90 days | delete | legitimate interest | provider retention setting | |
| Security/audit logs | [[...]] | 12 months | delete | legitimate interest | [[...]] | |
| Analytics | [[GA4 / PostHog]] | 14 months | delete | consent | vendor setting | |
| Marketing list | [[ESP]] | until unsubscribe; 24 months without engagement | delete; keep suppression hash | consent | ESP automation | |
| Suppression list | [[ESP]] | while marketing continues | — | legitimate interest | — | |
| Consent & terms records* | [[db.consents]] | processing duration + [[limitation period]] | delete | legal claims | yearly job | |
| Support tickets | [[helpdesk]] | 24 months after closure | delete | legitimate interest | vendor setting | |
| Contact-form messages | [[inbox/db]] | 12 months after reply | delete | legitimate interest | [[...]] | |
| Job applications | [[ATS]] | 6–12 months after decision | delete | consent / legitimate interest | [[...]] | |
| Backups | [[db backups]] | 35 days rolling | overwrite | — | provider setting | |
| Privacy request log | [[db.privacy_requests]] | 3 years | delete | legal claims | yearly job | |

First production run of any new deletion job: dry run with counts → user approval → run → log result.
