# Intellectual property: logos, testimonials, images, fonts, code, AI assets

Everything on the site or in the app that you didn't create needs a licence or a permission you can show. Ask for the evidence in one batch; whatever has none gets replaced or removed (with the user's OK).

## 1. Client logos, partner logos and brand names

- **"Trusted by", "Our clients", "Used by teams at", "As seen in"** imply a relationship and an endorsement. Use a company's logo only with **written permission** (an email from someone authorised is enough; a clause in the customer contract allowing reference use is better). Without it, the brand owner can claim trademark infringement, false endorsement (US Lanham Act § 43(a)) or unfair competition, and many enterprise contracts forbid publicity without consent.
- Follow the brand's logo guidelines (clear space, colours, no modification).
- "Works with Slack", "Available on the App Store", "Pay with Visa": use the official badge or mark under that company's partner/brand guidelines, which usually allow factual compatibility statements. Apple's and Google's store badges have their own rules (official artwork, no modification, link to the listing).
- Media logos ("As seen in Forbes") only if you were really covered there, ideally linked to the article; some publishers require permission for logo use.
- Remove logos of former clients when the permission or relationship ends, if the agreement says so.
- **Product name and domain:** before launch, search trademark registers (EUIPO eSearch, WIPO Global Brand Database, USPTO, the national office) in the classes you'll use. A name already registered for similar goods/services is a real risk (rebrand costs more after launch).

## 2. Testimonials, case studies, people

- Written consent from the person (and their company, if named) to use their name, photo, role and quote; keep it on file; remove on request.
- Real and accurate: no edited meaning, no invented people, no stock photos presented as customers (`marketing.md` §4).
- Photos and videos of identifiable people need a **model release** for commercial use, including your own team and event attendees.

## 3. Images, illustrations, icons, video and music

| Source | Typical licence | Watch out for |
|---|---|---|
| Paid stock (Getty, Shutterstock, Adobe Stock, iStock) | royalty-free for commercial use within limits | **editorial-only** images can't be used in marketing; limits on print runs, merchandise, templates for resale; keep the licence/invoice |
| Unsplash, Pexels, Pixabay | free licences allowing commercial use | no guarantee of model or property releases; trademarks or people in the picture may still need permission; can't compile into a competing image service |
| Creative Commons | depends on the variant | **BY** needs attribution (title, author, source, licence link); **NC** forbids commercial use (a business site is commercial); **ND** forbids modification (cropping can count); **SA** requires sharing adaptations under the same licence |
| Icon sets (Font Awesome, Material Symbols, Heroicons, Lucide, Phosphor, Feather) | mostly open licences (MIT, Apache 2.0, ISC; Font Awesome Free icons are CC BY 4.0, with attribution included in the files) | Pro sets need a paid licence per project/team; keep licence notices |
| Illustrations (unDraw, Storyset, Blush, Humaaans) | varies; some require attribution or limit use in templates/apps | read each one |
| Screenshots of other products | copyright and trademark of that company | fine for factual comparison or review in many places, not as decoration or to imply endorsement |
| Music and sound | sync licence for video, public-performance rights | "royalty-free" ≠ free; YouTube Audio Library and Epidemic Sound terms differ |
| Maps, satellite imagery | provider terms (Google, Mapbox, OpenStreetMap ODbL with attribution "© OpenStreetMap contributors") | attribution must stay visible |
| Images found on Google, Pinterest, Instagram | **no licence** | never use |

Keep a credits file (`legal/asset-credits.md`) with each asset, its source, licence, licence ID/invoice and any attribution, and show required attributions on the site (a "Credits" section or near the image).

## 4. Fonts

- **A desktop licence doesn't cover the web or apps.** Commercial fonts need a **webfont licence** (often by page views or domains) to be served on a website, and an **app/embedding licence** to be bundled in a mobile or desktop app. Families often bought only as desktop: Helvetica Neue, Gotham, Proxima Nova, Avenir, Futura, Circular, Graphik, Brandon Grotesque, Gilroy, Sofia Pro. Ask for the invoice and licence that covers web and app use.
- **Apple's SF Pro/SF Compact/New York** may only be used to design and develop for Apple platforms; not as a web font on a general website or in Android apps.
- **Google Fonts** are open (mostly SIL Open Font License 1.1, some Apache 2.0): free for commercial use, embedding and self-hosting; keep the licence file with the fonts; don't sell the fonts on their own; Reserved Font Names apply to modified versions. **In the EU, self-host them** instead of loading from `fonts.googleapis.com` (`cookies.md` §6). Use `google-webfonts-helper`, Fontsource (`npm i @fontsource/inter`) or `next/font/google` (downloads at build time and self-hosts).
- **Adobe Fonts** are licensed only while the Creative Cloud subscription is active and served from Adobe's servers (privacy: they're loaded from `use.typekit.net`; disclose in the policy or consider alternatives).
- `license_scan.py` lists font files in the repo and whether a licence file sits next to them; `legal_scan.py` flags CDN font loading and commercial family names.

## 5. Code: open-source licences

Run `python3 scripts/license_scan.py <repo>` (add `--notices THIRD_PARTY_NOTICES.md` to generate the notices file). Then:

| Licence family | Examples | What it requires |
|---|---|---|
| **Permissive** | MIT, BSD-2/3-Clause, ISC, Apache-2.0, Zlib, 0BSD, Unlicense, CC0 | keep the copyright and licence notice in distributed copies (for web apps: in shipped JS bundles or a notices page; for mobile/desktop apps: an "Open-source licences" screen or file). Apache-2.0 also: include the NOTICE file contents, state significant changes, patent terms |
| **Weak copyleft** | LGPL-2.1/3.0, MPL-2.0, EPL-2.0 | changes to *those* files/libraries must be shared under the same licence when you distribute; LGPL needs dynamic linking or a way to relink (problematic for iOS static apps) |
| **Strong copyleft** | GPL-2.0, GPL-3.0 | if you **distribute** software that includes or links GPL code (an app, a desktop program, a downloadable plugin; JavaScript sent to browsers is generally treated as distributed too), the whole combined work must be offered under the GPL with source. Running GPL code on your own server without distributing it doesn't trigger it |
| **Network copyleft** | **AGPL-3.0** | if users **interact with modified AGPL software over a network**, you must offer them its source. Using an AGPL component inside a closed SaaS is a real risk: replace it, isolate it as an unmodified separate service, or buy a commercial licence |
| **Source-available / non-open** | SSPL, BUSL (Business Source), Elastic License 2.0, Commons Clause, PolyForm, "fair source" | restrict competing or hosted use; read the terms; often fine for internal use, not for offering the software as a service |
| **Non-commercial** | CC BY-NC, PolyForm Noncommercial, many "free for personal use" licences | can't be used in a commercial product |
| **No licence** | a repo or gist with no LICENSE file | all rights reserved: you have no right to use it. Ask the author or replace |
| **Stack Overflow snippets** | CC BY-SA (version depends on the date) | attribution and share-alike; trivial snippets are usually not copyrightable, larger ones are |

Other checks:
- **App stores and GPL:** GPL terms conflict with App Store terms in the view of some copyright holders (VLC 2011 precedent). Avoid GPL code in iOS apps unless the copyright holder grants an exception.
- **Your own project's licence:** if you publish the source, add a LICENSE file. If it's proprietary, say so (`"license": "UNLICENSED", "private": true` in `package.json`).
- **Paid components** (UI kits, templates, themes, charts, map tiles, AI model weights): check the licence tier covers the product (single site vs SaaS with paying users vs redistribution). Theme licences (ThemeForest Regular vs Extended) differ precisely on whether end users pay.
- **Model weights and datasets:** "open" model licences (Llama, Gemma, some Mistral, Stable Diffusion's OpenRAIL) have use restrictions and attribution duties; datasets often have non-commercial terms.

**Notices to ship:**
- Web: a `/licenses` or "Open-source licences" page, or a `THIRD_PARTY_NOTICES.txt` linked from the footer or the about page; keep license comments in bundles (`/*! … */` preserved by most minifiers; webpack `extractComments`).
- Mobile: iOS a Settings bundle or an in-app screen (e.g. LicensePlist, AboutLibraries); Android `play-services-oss-licenses` or AboutLibraries; Flutter `showLicensePage()`; React Native `react-native-legal` or a generated screen.
- Template: `templates/THIRD_PARTY_NOTICES.md`.

## 6. AI-generated assets and content

- **Ownership:** in the US, purely AI-generated material isn't protected by copyright (Copyright Office guidance and *Thaler v. Perlmutter*); human selection, arrangement and modification can be. In the EU, protection needs the author's own intellectual creation. Don't promise clients exclusive rights over raw AI output.
- **Tool terms:** use the generator under a plan that grants commercial use (and check indemnities offered by some providers).
- **Infringement:** outputs that reproduce recognisable characters, logos, artworks, celebrities' likenesses or a living artist's distinctive style can infringe copyright, trademark or personality rights. Don't prompt for them.
- **Labelling:** AI-generated or manipulated images, audio and video that look real ("deepfakes") must be disclosed under the EU AI Act Art. 50 (`ai-features.md`); platforms (Meta, YouTube, TikTok) also require labels.
- **People:** synthetic images of real, identifiable people need their consent; nonconsensual intimate imagery is illegal in many places (US TAKE IT DOWN Act; EU AI Act prohibition from 2 December 2026).

## 7. Copyright in your own content

- Footer copyright line: `© 2026 <legal entity>` (optional, but useful).
- Content written by freelancers or agencies: make sure the contract assigns or licenses the rights to the client (in Italy and much of the EU, moral rights stay with the author; get an express transfer of economic rights).
- Respect database rights and terms of service when scraping or reusing third-party data.

## 8. Checklist

- [ ] Written permission on file for every client/partner logo and testimonial; brand guidelines followed.
- [ ] Product name searched in trademark registers for the relevant classes.
- [ ] Every image, icon set, illustration, video and track has a licence that allows this commercial use; attributions shown; credits file kept.
- [ ] Every font licensed for web and/or app use; Google Fonts self-hosted in the EU; no SF Pro on the web.
- [ ] `license_scan.py` reviewed: no AGPL/GPL conflict, no non-commercial or unlicensed code, no restrictive source-available licence that conflicts with the business model.
- [ ] Open-source notices shipped (web page/file, app screen).
- [ ] AI-generated assets used under commercial terms, not imitating protected works or real people, labelled where required.
- [ ] Contracts with freelancers transfer rights.
