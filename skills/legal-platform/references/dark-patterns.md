# Dark patterns: fake urgency, false scarcity and manipulative design

Designs that push users into choices they wouldn't otherwise make are illegal in many forms:
- **EU:** Unfair Commercial Practices Directive (UCPD), including its blacklist (Annex I); Consumer Rights Directive Art. 22 (no pre-ticked extra payments); GDPR (consent obtained by deception is invalid; EDPB Guidelines 03/2022 on deceptive design patterns); Digital Services Act Art. 25 for online platforms (micro and small enterprises are exempt from Art. 25, but not from the UCPD and GDPR).
- **US:** FTC Act § 5 (unfair and deceptive practices; the FTC's 2022 report "Bringing Dark Patterns to Light"); ROSCA for subscriptions; CPRA and other state privacy laws (consent obtained through dark patterns is not consent).
- **UK:** DMCC Act 2024 (the CMA can fine directly, up to 10% of global turnover), CPUTR blacklist carried over.
- **Watch:** the EU Digital Fairness Act proposal (November 2026) targets dark patterns and addictive design more explicitly.

The test is simple: **would a reasonable user be misled or pressured into a decision they wouldn't take with honest information?**

## Catalogue: detect, then fix

| Pattern | What it looks like | Why it's illegal | Fix |
|---|---|---|---|
| **Fake countdown** | timer that restarts on reload, per visitor, or when it hits zero; "offer ends in 09:59" with no real end | UCPD Annex I No. 7 (falsely stating that a product is available only for a very limited time) | remove it, or tie it to a **real, server-side end date** that is the same for everyone and stops the offer when it ends |
| **False scarcity** | "Only 2 left!" from `Math.random()` or a hard-coded number; "Selling fast" with no data | UCPD misleading action; FTC | show real stock from inventory, or nothing |
| **Fake social proof / activity** | "23 people are viewing this", "Maria from Milan just bought" generated or recycled | UCPD; FTC reviews rule bans fake indicators | show only real, recent, aggregated events, or remove |
| **Confirmshaming** | decline option worded to shame: "No thanks, I prefer paying full price" | UCPD aggressive/misleading; EDPB | neutral "No thanks" |
| **Pre-ticked boxes** | newsletter, insurance, donation, express shipping ticked by default | CRD Art. 22; GDPR consent; CPRA | unticked by default; opt-in |
| **Sneak into basket** | items or services added without the user choosing them | UCPD; CRD Art. 22 | user adds explicitly |
| **Drip pricing / hidden costs** | fees, taxes or mandatory extras revealed only at the last step | Price Indication Directive, UCPD; FTC fees rule (tickets, lodging); California SB 478 | total price including mandatory fees from the first price shown |
| **Fake discount** | strike-through "was €99" never charged; permanent "-70%" | Omnibus 30-day lowest-price rule; UCPD | prior price = lowest price of the previous 30 days; real end dates |
| **Roach motel** | easy sign-up, cancellation by phone only, hidden menus, endless "are you sure?" | ROSCA; California ARL; German § 312k BGB; UCPD | cancel online in as few steps as sign-up; one retention offer at most |
| **Forced continuity** | free trial converts silently; no reminder; card required with no disclosure | ROSCA; state ARLs; CRD | disclose terms before card entry; reminders where required; easy cancel before charge |
| **Nagging** | repeated pop-ups asking for consent, notifications or rating after the user said no | EDPB; Garante (don't re-ask before 6 months); DSA Art. 25 | respect the choice; re-ask only after a real change or a long interval |
| **Obstruction in privacy choices** | "Accept" one click, "Reject" buried in a second layer; toggles default on | GDPR; EDPB; CNIL fines | reject as easy as accept (`cookies.md`) |
| **Visual interference / trick wording** | low-contrast "No" link next to a big "Yes"; double negatives ("Uncheck to not receive") | UCPD; GDPR | equal-weight options; plain wording |
| **Disguised ads** | ads styled as content or search results without a label | UCPD Annex I No. 11 (advertorials) and 11a (paid ranking in search results); DSA Art. 26 | label "Ad" / "Sponsored" clearly |
| **Bait and switch** | advertised product or price unavailable, user pushed to another | UCPD Annex I No. 5–6 | advertise only what you can supply |
| **Hidden subscription** | a one-off purchase that also starts a subscription | ROSCA; CRD | separate, explicit consent to the recurring charge |
| **Privacy zuckering** | defaults that make profiles public or share data | GDPR Art. 25 (privacy by default); UK Children's Code | private by default |
| **Addictive loops aimed at minors** | infinite scroll, streaks, loot boxes, variable rewards for under-18s | DSA Art. 28 and Commission guidelines (platforms); UK Children's Code; loot-box rules in some countries | turn off for minors; disclose odds; time reminders |

## How to find them

1. `python3 scripts/legal_scan.py <repo>` flags: `countdown`/`timer`/`expires in`/`offer ends`/`hurry`; `only N left`; `people are viewing`; `Math.random()` near `stock`/`viewers`/`sold`; deadlines stored in `localStorage` (resetting per visitor); `checked`/`defaultChecked` on consent or add-on checkboxes; shaming decline copy.
2. Read each hit: is the deadline real and the same for everyone? Is the stock number from the inventory?
3. Walk the flows in the browser:
   - sign-up, then cancel: count the steps of each;
   - checkout: compare the first price shown with the final total;
   - reload a page with a timer, open it in a private window: does the timer reset?
   - decline the newsletter, the notifications, the cookies: are you asked again on the next page?
4. Read the copy of every "No" option and every checkbox.

## Fix patterns

- **Real deadline:**
  ```ts
  // server: one end date for the campaign, the same for everyone
  const CAMPAIGN_END = new Date('2026-12-31T23:59:59+01:00');
  // client: render remaining time from the server value, hide the offer when it ends
  if (Date.now() >= CAMPAIGN_END.getTime()) hideOffer(); else renderCountdown(CAMPAIGN_END);
  // never: localStorage.setItem('deadline', Date.now() + 15*60*1000)
  ```
  And actually end the price when the timer ends.
- **Real stock:** show `inventory.available` when it is low (e.g. `<= 5`); otherwise show nothing. Never randomise.
- **Neutral decline:** "No thanks" / "Not now" / "Continue without".
- **Cancellation:** Settings → Subscription → "Cancel subscription" → optional single offer → "Confirm cancellation" → confirmation screen and email. The same or fewer steps than signing up.
- **Equal choices:** same component, size and contrast for "Accept" and "Reject", "Yes" and "No".

## Checklist

- [ ] No countdown that isn't a real, shared, enforced deadline.
- [ ] No stock, viewer or purchase counters that aren't real data.
- [ ] No shaming decline copy; no trick wording.
- [ ] No pre-ticked boxes for consent, add-ons or donations.
- [ ] Total price from the first display; real reference prices.
- [ ] Cancellation online and no harder than sign-up.
- [ ] Choices respected without nagging.
- [ ] Ads labelled; defaults private.
