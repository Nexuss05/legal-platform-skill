<p align="center">
  <img src="assets/banner-dither.png" alt="Legal Platform, a Claude Code skill to make websites, apps, SaaS and CRMs legally publishable: privacy policy, terms, cookie banner, consent, unsubscribe, retention, data requests, accessibility, licences and honest claims" width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue"></a>
  <img alt="Claude Code skill" src="https://img.shields.io/badge/Claude%20Code-skill%20%2B%20plugin-8A5CFF">
  <img alt="Rules" src="https://img.shields.io/badge/rules-GDPR%20%7C%20ePrivacy%20%7C%20CCPA%20%7C%20WCAG%202.2%20%7C%20EAA%20%7C%20DSA%20%7C%20AI%20Act-black">
</p>

# Legal Platform: an AI agent skill for making websites and apps legally publishable (Claude Code, Codex, Cursor, Copilot…)

**An [Agent Skill](https://agentskills.io) and Claude Code plugin that takes a website, web app, SaaS, CRM, e-commerce store, marketplace or mobile app from "it works" to "it can legally go live".** It audits the code and the live site, cites the evidence, then writes and wires up what is missing: legal pages, consent, data rights, accessibility fixes.

It was written as the companion to [App Store Release](https://github.com/Nexuss05/app-store-release-skill), and its rules were checked against the law in force in December 2026, including the changes that catch teams out: the EU withdrawal button, the end of the ODR link, the UK Data (Use and Access) Act, new US state privacy laws, the European Accessibility Act and the AI Act transparency duties.

| Areas | Laws and standards |
|---|---|
| Privacy policy, data map, processors, transfers | GDPR, UK GDPR + DUAA, Swiss FADP, LGPD, India DPDP |
| Cookie banner that really blocks trackers, Consent Mode v2, GPC | ePrivacy (Italy art. 122, Germany § 25 TDDDG), PECR, CCPA/CPRA + 20 US state laws |
| Terms of service, terms of sale, imprint, withdrawal button | EU consumer law (CRD art. 11a), § 5 DDG, Omnibus, DSA, DMCA |
| Separate marketing consent, one-click unsubscribe, SMS | CAN-SPAM, CASL, Gmail/Yahoo/Outlook sender rules, RFC 8058, TCPA |
| Retention schedule, access, export and account deletion | GDPR art. 5 and 15–22, US state rights, platform account-deletion rules |
| Contrast, alt text, keyboard, focus, forms, accessibility statement | WCAG 2.2 AA, EN 301 549, European Accessibility Act, ADA |
| Fake countdowns, invented scarcity, confirmshaming, hidden fees | UCPD, DSA art. 25, FTC Act, ROSCA, state auto-renewal laws |
| Client logos, testimonials, licences of images, fonts and code, AI features | Trademark and copyright, FTC reviews rule, GPL/AGPL, OFL, AI Act art. 50 |

## What it does

- **Pre-launch legal audit:**
  - scans code, templates, emails and config for trackers loading before consent, missing legal pages, pre-ticked boxes, fake urgency, unproven security badges, secrets in client code and more (`legal_scan.py`);
  - works for any stack: plain HTML, React, Next.js, Vue, Svelte, Astro, WordPress themes, Laravel, Django, Rails, React Native, Flutter, Swift;
  - returns a verdict (**Ready to publish**, **Ready after N fixes** or **Blocked**) and findings with `file:line` evidence, risk level and fix;
  - adds checklists per product type (marketing site, e-commerce, SaaS B2B, CRM, marketplace, mobile app, kids, health, fintech, games, AI products).
- **Legal pages that match the code:**
  - builds a data map first, so the privacy policy lists the data, purposes, processors and transfers the product really has;
  - templates for privacy policy, terms of service, cookie policy, legal notice / imprint, accessibility statement, sub-processor list and retention schedule;
  - never invents facts: anything it can't verify stays a visible `[[PLACEHOLDER]]` until you fill it in.
- **Cookie consent done right:**
  - a dependency-free, accessible banner (`cookie-consent.html`) with "Reject all" as prominent as "Accept all", granular categories, X and Escape = reject, click-to-load embeds, Consent Mode v2 and Global Privacy Control;
  - `consent-precheck.js` proves in a fresh browser that nothing non-essential loads before consent or after "Reject all".
- **Marketing that respects consent:**
  - separate, unticked marketing consent with a record of who agreed to what, when;
  - an email footer and `List-Unsubscribe` / `List-Unsubscribe-Post` headers for one-click unsubscribe;
  - honest reviews, ratings and green claims.
- **Data rights and retention:**
  - a retention period for every data category, enforced by deletion jobs (SQL examples included);
  - self-service export and account deletion, a request log, and the first steps after a data breach (72-hour notification).
- **Accessibility fixes, not overlays:**
  - contrast checks with the closest passing colour (`contrast_check.py`);
  - alt text, keyboard operability, visible focus, labels, target size, captions;
  - a live-page spot check with computed colours (`a11y-quick-audit.js`).
- **Licences and permissions:**
  - dependency licence scan with a ready `THIRD_PARTY_NOTICES.md` (`license_scan.py`): flags GPL, AGPL, non-commercial and unlicensed packages;
  - fonts, images, icons and client logos: what needs written permission or a different licence.
- **Honest claims:** removes SOC 2, ISO 27001, HIPAA, PCI DSS and "GDPR certified" badges you can't prove, and vague promises like "100% secure".
- **The complete "Ready to publish" checklist**, and what to keep doing after launch.

### Launch checks at a glance

<p align="center">
  <img src="assets/launch-checks.png" alt="Sixteen launch checks: privacy policy, terms of service, cookie banner, legal notice, marketing consent, unsubscribe, data retention, data requests, accessibility, dark patterns, pricing and subscriptions, logos and testimonials, licences, security claims, AI features and product-specific duties, each with the laws behind it" width="100%">
</p>

The skill checks every area shown above, with evidence for each finding, and re-runs the checks after each fix.

## Install

<p align="center"><img src="assets/install.png" alt="Install the skill in Claude Code, Claude.ai, Codex, Cursor, GitHub Copilot, Gemini CLI, Windsurf or ChatGPT" width="100%"></p>

### Option A: as a Claude Code plugin (recommended)

In Claude Code:
```
/plugin marketplace add Nexuss05/legal-platform-skill
/plugin install legal-platform@legal-platform-skill
```
Or from a terminal:
```bash
claude plugin marketplace add Nexuss05/legal-platform-skill
claude plugin install legal-platform@legal-platform-skill
```
Updates arrive with `/plugin marketplace update`.

### Option B: copy the skill folder

```bash
git clone https://github.com/Nexuss05/legal-platform-skill.git
mkdir -p ~/.claude/skills
cp -R legal-platform-skill/skills/legal-platform ~/.claude/skills/
```
Use `<project>/.claude/skills/` instead to enable it for one project only.

### Option C: Claude.ai (web and desktop apps)

1. Download `legal-platform.zip` from the [latest release](https://github.com/Nexuss05/legal-platform-skill/releases/latest). It contains the `legal-platform/` folder with `SKILL.md`, `references/`, `templates/` and `scripts/`.
2. In Claude, open the Skills settings (Customize → Skills), choose **Upload a skill** and select the zip. Code execution must be enabled.

The exact menu labels may change; see Anthropic's help article on using skills in Claude.

### Option D: OpenAI Codex plugin

```bash
codex plugin marketplace add Nexuss05/legal-platform-skill
```
Then open Codex, run `/plugins`, pick **Legal Platform** and install it. Start a new thread and use `$legal-platform`, or just ask to check that the project is legal to publish.

### Option E: Cursor, GitHub Copilot, Gemini CLI and other agents

The skill follows the open [Agent Skills](https://agentskills.io) format (`SKILL.md` + folders), which many coding agents read. The easiest way to install it into any of them is the [`skills`](https://github.com/vercel-labs/skills) CLI:

```bash
npx skills add Nexuss05/legal-platform-skill            # asks which agents you use
npx skills add Nexuss05/legal-platform-skill -g -a codex   # one agent, for all projects
```

Manual install is just copying `skills/legal-platform/` into the agent's skills folder:

| Agent | All projects | One project |
|---|---|---|
| OpenAI Codex | `~/.codex/skills/` | `.agents/skills/` |
| Cursor | `~/.cursor/skills/` | `.agents/skills/` |
| GitHub Copilot | `~/.copilot/skills/` | `.agents/skills/` |
| Gemini CLI | `~/.gemini/skills/` | `.agents/skills/` |
| Windsurf | `~/.codeium/windsurf/skills/` | `.windsurf/skills/` |
| OpenCode | `~/.config/opencode/skills/` | `.agents/skills/` |
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |

The paths come from the `skills` CLI and change as agents evolve, so check your agent's docs if one isn't picked up.

### Option F: ChatGPT, Gemini and any other AI (single file)

For assistants that don't read skill folders, download **[`dist/legal-platform.md`](dist/legal-platform.md)**. It is one self-contained file: the workflow, every reference and the templates. You can:
- add it as **knowledge** to a custom GPT, a Gemini Gem or a Claude Project;
- paste it into custom instructions or a rules file (`AGENTS.md`, `.cursor/rules/`, `.github/copilot-instructions.md`);
- attach it to a chat and say *"follow this playbook to make my site legal to publish"*.

The helper scripts need a tool that can run code; without them, the single file explains how to do the same checks by hand.

### Updating

Only the plugin installs (options A and D) can update themselves. Every other install is a fixed copy of the version you downloaded, so repeat the install when a new version is out:

| Installed with | How to update |
|---|---|
| A: Claude Code plugin | `/plugin marketplace update` |
| B: copied folder | `git pull` in the clone, then copy `skills/legal-platform` again |
| C: Claude.ai zip | download the new `legal-platform.zip` from the [latest release](https://github.com/Nexuss05/legal-platform-skill/releases/latest) and upload it in place of the old one |
| D: Codex plugin | update it from `/plugins` in Codex |
| E: `skills` CLI or manual copy | run the same `npx skills add` command again, or copy the folder again |
| F: single file | download `dist/legal-platform.md` again and replace the old file |

To hear about new versions, use **Watch → Custom → Releases** on this repository. Each release lists what changed.

## Use it

<p align="center"><img src="assets/use-it.png" alt="Example chat: asking Claude whether the site can go live; the skill replies with a legal audit and three fixes with file and line" width="100%"></p>

Just ask, for example:
- *"make this site legal to publish"*;
- *"can I put this app live? Audit it first"*;
- *"add a cookie banner that really blocks Google Analytics until consent"*;
- *"write the privacy policy and terms for this SaaS"*;
- *"add unsubscribe to our marketing emails"*;
- *"let users export and delete their data"*;
- *"fix the colour contrast and make everything work with the keyboard"*;
- *"check the licences of our fonts, images and npm packages"*.

The skill loads automatically when it fits the request. You can also call it directly: `/legal-platform` (as a plugin: `/legal-platform:legal-platform`).

On first use Claude asks for your **defaults**: legal entity and address, company register and VAT number, privacy contact, DPO or EU/UK representative, lead authority, target countries, languages, processors and governing law. Claude then asks where to keep them, so you're only asked once:
- data your site must show anyway (company name, registered office, VAT number, privacy email) can go in the project's `CLAUDE.md` or `AGENTS.md`;
- personal data, such as a sole trader's home address, tax code or personal phone, stays **out of the repository**: in Claude's memory, in your user-level `~/.claude/CLAUDE.md`, or in a `legal-defaults.local.md` file excluded from git.

Project files usually get committed, and in a public repository anyone can read them, even after you delete them (git history keeps them). The skill itself contains no personal data.

### What Claude will *not* do on its own

These stay with you, by design:
- deciding legal positions: lawful basis, whether a law applies to you, accepting a legal risk;
- inventing facts: company data, certifications, licences, logo permissions or dates it can't verify;
- publishing pages, deploying to production or sending email campaigns;
- deleting real user data or running production migrations;
- signing agreements (DPAs, licences) or contacting authorities and customers;
- handling secrets: API keys, service-role keys, passwords.

## Structure

```
.claude-plugin/               Claude Code plugin + marketplace manifests
.codex-plugin/, .agents/      Codex plugin + marketplace manifests (agents/openai.yaml: Codex UI)
dist/                         single-file version + zip (built by scripts/build-dist.sh)
skills/legal-platform/
  SKILL.md                    the workflow (always loaded)
  references/
    audit.md                  how to audit: evidence rules, risk levels, what to grep, report format
    privacy.md                GDPR, UK, US state laws, policy contents, processors, transfers, children
    cookies.md                consent rules, banner design, script gating, Consent Mode, GPC, testing
    data-rights.md            retention, access/export/deletion, request handling, breaches
    terms-commerce.md         terms, clickwrap, consumer law, subscriptions, pricing, imprint, DSA, DMCA
    marketing.md              marketing consent, email/SMS rules, unsubscribe, reviews, claims, contests
    dark-patterns.md          banned and risky design patterns and their fixes
    accessibility.md          WCAG 2.2 AA, EAA, ADA, checks, overlays, accessibility statement
    ip-licenses.md            logos, testimonials, images, fonts, open-source licences, AI assets
    security-claims.md        certification and security claims, baseline, security.txt, CRA
    ai-features.md            AI Act, disclosure, labelling, training on user data, US AI laws
    platform-types.md         checklists for e-commerce, SaaS, CRM, marketplace, apps, kids, health…
  templates/
    privacy-policy.md, terms-of-service.md, cookie-policy.md, legal-notice.md
    accessibility-statement.md, retention-schedule.md, subprocessors.md, THIRD_PARTY_NOTICES.md
    cookie-consent.html       accessible banner that blocks scripts and embeds until consent
    email-footer.html         marketing footer with unsubscribe, preferences and sender address
    security.txt              RFC 9116 contact file
  scripts/
    legal_scan.py             static legal scan of a repo (Python 3.8+, no dependencies)
    contrast_check.py         WCAG contrast pairs, CSS scan and closest passing colour
    license_scan.py           dependency and font licences, notices file
    browser/consent-precheck.js    what loads and is stored before consent (run in the browser)
    browser/a11y-quick-audit.js    WCAG spot check of the live page with computed styles
```
Claude reads only the reference files that apply to the project in front of it.

## Requirements

- Any project you can open with your agent: a repository, a site folder or a live URL.
- Python 3.8 or later for the scripts (standard library only, nothing to install).
- Optional, but recommended:
  - a browser tool for Claude (e.g. Claude in Chrome, the built-in browser or Playwright) for the live consent and accessibility checks;
  - Lighthouse or axe DevTools for a second accessibility opinion;
  - the [GitHub CLI](https://cli.github.com) for sending feedback;
  - a screen reader (VoiceOver, NVDA) for the final keyboard and screen-reader walk-through.

## Contributing

Issues and pull requests are welcome. Use the **Skill feedback** issue form for false alarms, missed issues, outdated laws or wrong fixes. Corrections with a source are especially useful when a law, a deadline, a threshold or an authority's guidance changes. `main` is protected: changes are merged after the maintainer's review. See [SECURITY.md](SECURITY.md) for reporting security problems privately.

## Disclaimer

Not legal advice, and not a substitute for a lawyer. The skill helps you find and fix common problems and drafts documents from templates; you decide the legal positions and remain responsible for what you publish. Laws, deadlines, thresholds and authority guidance change and differ by country: the rules here reflect December 2026, so check the official sources and get professional advice for high-risk products (health, finance, children, large-scale data, AI systems). Not affiliated with Anthropic, OpenAI, Google, Apple, the European Commission or any authority, standards body or vendor mentioned.

## License

MIT. See [LICENSE](LICENSE).

---

<sub>Keywords: make website legal, legal checklist before launch, website compliance audit, GDPR compliance checklist, GDPR website, privacy policy generator, terms of service template, terms and conditions, cookie banner, cookie consent, cookie policy, CMP, Google Consent Mode v2, Global Privacy Control, ePrivacy, CCPA, CPRA, US state privacy laws, UK GDPR, Data Use and Access Act, imprint, Impressum, legal notice, note legali, privacy policy Italia, informativa privacy, cookie banner Garante, CAN-SPAM, CASL, one-click unsubscribe, List-Unsubscribe, Gmail Yahoo bulk sender requirements, marketing consent, double opt-in, data retention policy, data subject access request, DSAR, right to erasure, account deletion, data export, WCAG 2.2, European Accessibility Act, EAA compliance, ADA website, accessibility statement, colour contrast checker, alt text, keyboard accessibility, dark patterns, fake countdown timer, Omnibus directive, DSA compliance, EU AI Act transparency, open-source license compliance, GPL AGPL, font licensing, third-party notices, SOC 2 claims, security.txt, SaaS compliance, CRM compliance, e-commerce compliance, Agent Skills, SKILL.md, Claude Code skill, Codex skill, Cursor skill, GitHub Copilot skill, Gemini CLI skill, ChatGPT instructions, Claude skill, Claude Code plugin, Anthropic.</sub>
