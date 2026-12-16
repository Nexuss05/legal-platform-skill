# Accessibility: WCAG 2.2 AA, European Accessibility Act, ADA

Target **WCAG 2.2 level AA** for every public product. It's the standard courts and regulators measure against, and it's what most laws point to (directly or through EN 301 549).

## 1. Which rules apply

| Rule | Who | Standard |
|---|---|---|
| **European Accessibility Act** (Directive 2019/882; Italy D.Lgs. 82/2022; Germany BFSG; France, Spain… national laws), in force since **28 June 2025** | businesses providing to consumers in the EU: **e-commerce** (any website or app selling goods or services online to consumers), consumer banking, e-books and their software, electronic communications, access to audiovisual media services, and websites/apps/e-tickets of air, bus, rail and waterborne passenger transport. **Microenterprises providing services** (fewer than 10 people **and** turnover or balance sheet up to €2 million) are exempt for services | EN 301 549 (V3.2.1, which maps to WCAG 2.1 AA, remains the reference until the new V4.1.1, published September 2026 and aligned with WCAG 2.2, is cited in the Official Journal). Build to WCAG 2.2 AA to cover both |
| EAA information duty (Art. 13 and Annex V) | the same providers | publish, in the terms or an equivalent document (an accessibility statement), how the service meets the accessibility requirements. Italy: AgID guidelines of March 2026 include a model statement for economic operators |
| Web Accessibility Directive (2016/2102) and national laws (Italy Legge Stanca 4/2004) | public bodies; in Italy also private companies with average turnover over €500 million in the last three years | WCAG 2.1 AA via EN 301 549; accessibility statement and feedback mechanism |
| **US ADA Title III** | businesses open to the public; courts widely apply it to websites and apps; thousands of lawsuits a year | no regulation; settlements and courts use WCAG 2.1/2.2 AA |
| US ADA Title II (DOJ rule, 2024) | state and local governments | WCAG 2.1 AA; deadlines moved by DOJ in April 2026 to **26 April 2027** (population 50,000+) and **26 April 2028** (smaller entities and special districts) |
| US Section 504 (HHS rule) | recipients of HHS funding (e.g. healthcare providers) | WCAG 2.1 AA; for recipients with 15+ employees by 11 May 2027 |
| US Section 508 | federal agencies and their vendors | WCAG 2.0 AA via the 508 standards |
| UK Equality Act 2010; public sector regulations 2018 | service providers (reasonable adjustments); public bodies | WCAG 2.2 AA for the public sector |
| Canada (ACA, AODA in Ontario) | federal entities; Ontario organisations with 50+ employees | WCAG 2.0 AA (AODA) |

Even where no law strictly applies, inaccessible checkout, sign-up or cookie banners exclude users and attract complaints. Treat AA as the baseline.

## 2. The checks that matter most

Ordered by how often they fail and how much they block users.

### Contrast (1.4.3, 1.4.11)
- Text: **4.5:1** against its background; large text (24 px regular, or about 18.66 px bold and above): **3:1**.
- Non-text: icons, input borders, focus indicators, chart lines and other UI parts needed to understand or operate: **3:1** against adjacent colours.
- Placeholder text, disabled-looking but active buttons, light grey captions and text over images fail most often. Text over images needs an overlay or a solid backdrop.
- Check with `python3 scripts/contrast_check.py "#777777" "#ffffff"` (pairs) or `--scan <dir>` (CSS rules), and on the live page with `scripts/browser/a11y-quick-audit.js` (computed colours, real backgrounds).
- **Fix while keeping the brand:** darken the text colour (or lighten the background) along the same hue until it passes; `contrast_check.py --suggest` proposes the nearest passing shade. Don't rely on colour alone to convey meaning (1.4.1): add text, icons or underlines.

### Text alternatives (1.1.1)
- Every meaningful `<img>`, `<svg>` and icon has an equivalent: `alt="Red running shoe, side view"`. Describe the content and function, not "image of".
- Decorative images: `alt=""` (empty, not missing) or CSS backgrounds; decorative SVG `aria-hidden="true"`.
- Linked images and icon buttons: the alt or `aria-label` says where it goes or what it does (`aria-label="Close"`, `alt="Example home"`).
- Complex images (charts, diagrams): a short alt plus a text description or data table nearby.
- CMS and user uploads: an alt field in the upload form, required for editors; for user-generated images, a prompt to add one.
- Frameworks: Next.js `<Image alt="…">` is required by type; React Native `accessibilityLabel`; Flutter `semanticLabel`; SwiftUI `.accessibilityLabel`; Android `contentDescription`.

### Keyboard (2.1.1, 2.1.2, 2.4.3, 2.4.7, 2.4.11)
- Everything that works with a mouse works with the keyboard: links, buttons, menus, dialogs, carousels, sliders, drag-and-drop (with an alternative), custom selects, date pickers, the cookie banner, the chat widget.
- Use native elements: `<button>` for actions, `<a href>` for navigation. A `<div onClick>` needs `role="button"`, `tabindex="0"` and Enter/Space handlers, so prefer `<button>`.
- **No keyboard traps:** you can always Tab out (or Escape out of a dialog).
- **Logical focus order** that follows the visual order; no positive `tabindex`.
- **Visible focus** on every focusable element. Never `outline: none` without a replacement:
  ```css
  :focus-visible { outline: 3px solid #1a5fff; outline-offset: 2px; }
  ```
  The indicator needs 3:1 contrast against its surroundings.
- **Focus not obscured** (2.4.11, new in 2.2): sticky headers, cookie banners and chat bubbles must not cover the focused element.
- **Dialogs:** move focus into the dialog on open, keep it inside while open, return it to the trigger on close, close on Escape; use `<dialog>` or `role="dialog"` with `aria-modal="true"` and a label.
- **Skip link** as the first focusable element: `<a class="skip" href="#main">Skip to content</a>`.

### Forms (1.3.1, 3.3.1, 3.3.2, 4.1.2, 3.3.7, 3.3.8)
- Every input has a visible `<label for>` (placeholder is not a label). Group radios and checkboxes with `<fieldset><legend>`.
- Required fields marked in text, not only with colour or an asterisk without explanation.
- Errors: identified in text, next to the field, linked with `aria-describedby`, announced (`role="alert"` or a focused summary), with a suggestion for fixing.
- `autocomplete` attributes on personal-data fields (`email`, `given-name`, `tel`, `street-address`, `cc-number`), so browsers and assistive tech can fill them (1.3.5).
- **Redundant entry** (3.3.7, new in 2.2): don't make users re-type information they already gave in the same process (offer "same as shipping address").
- **Accessible authentication** (3.3.8, new in 2.2): no cognitive tests (puzzles, transcribing characters) without an alternative; **allow paste** in password and code fields and support password managers; magic links, passkeys and WebAuthn are good options. Image CAPTCHAs need an alternative.

### Structure and names (1.3.1, 2.4.2, 2.4.6, 3.1.1, 4.1.2)
- `<html lang="it">` (and `lang` on passages in other languages).
- A unique, descriptive `<title>` per page.
- One `<h1>`, then headings in order; landmarks (`<header>`, `<nav>`, `<main>`, `<footer>`).
- Links that make sense out of context ("Read the pricing details", not "click here").
- Custom widgets expose name, role and state (ARIA only when native HTML can't do it; follow the ARIA Authoring Practices patterns).
- **Consistent help** (3.2.6, new in 2.2): help links or contact options appear in the same place on every page.

### Pointer and touch (2.5.x)
- **Target size** at least **24 × 24 CSS px** (2.5.8, new in 2.2), or enough spacing around smaller targets. 44 × 44 is better for touch.
- **Dragging movements** (2.5.7, new in 2.2) have a single-pointer alternative (buttons to reorder, a tap on the slider track).
- Gestures (pinch, swipe, multi-finger) have simple alternatives.

### Media and motion (1.2.x, 1.4.2, 2.2.2, 2.3.1)
- Prerecorded video: **captions**; audio-only: transcript; audio description or a text alternative where visuals carry information.
- Live video: captions (AA).
- No audio that plays automatically for more than 3 seconds without a pause/stop control; autoplay video **muted** with controls.
- Carousels and animations that move for more than 5 seconds: a pause button.
- No content flashing more than three times per second.
- Respect `prefers-reduced-motion` for parallax and large animations.

### Zoom and reflow (1.4.4, 1.4.10, 1.4.12, 1.3.4)
- Text resizes to 200% without loss; layout reflows at 320 CSS px width without horizontal scrolling (except tables, maps).
- Don't block zoom: no `user-scalable=no` or `maximum-scale=1` in the viewport meta.
- Text spacing can be increased without breaking.
- Works in portrait and landscape.

### Time limits and status (2.2.1, 4.1.3)
- Session time-outs warn and let users extend (except where impossible, e.g. auctions).
- Status messages ("Added to cart", "3 results") announced with `role="status"` / `aria-live="polite"` without moving focus.

## 3. Overlays are not a fix

Accessibility overlay widgets (toolbars that claim to make a site compliant with one line of script) don't fix the underlying code, often break assistive technology, and have been cited in lawsuits. In April 2025 the FTC finalised an order requiring accessiBe to pay USD 1 million and stop claiming its AI tool makes any website WCAG-compliant. Don't present an overlay as compliance; fix the code. Remove claims like "This site is fully accessible thanks to …".

## 4. Testing

1. **Automated** (catches about a third of issues): `scripts/browser/a11y-quick-audit.js` on key pages; axe DevTools or `npx @axe-core/cli <url>`; Lighthouse accessibility; `eslint-plugin-jsx-a11y` in React projects; Pa11y in CI.
2. **Keyboard only:** unplug the mouse, Tab through home → sign-up → main feature → checkout/paywall → settings → cookie banner. Focus always visible, nothing unreachable, no trap.
3. **Screen reader spot check:** VoiceOver (macOS/iOS), NVDA (Windows) or TalkBack (Android) on the main flow: headings list, form labels, button names, error announcements.
4. **Zoom 200%** and **320 px width**.
5. **Contrast** of every text style and UI state (hover, disabled, error, focus).
6. **Mobile apps:** Accessibility Inspector (Xcode), Accessibility Scanner (Android), Dynamic Type / font scaling, VoiceOver/TalkBack.
7. Record results in the statement (§5) and fix what's found.

## 5. Accessibility statement

Required for EAA-covered services (as information on how requirements are met) and for public bodies; recommended for everyone. Template: `templates/accessibility-statement.md`. Contents:
- the standard targeted (WCAG 2.2 AA / EN 301 549) and the conformance status (full, partial, none);
- known limitations and alternatives (e.g. "older PDFs are not tagged; contact us for an accessible version");
- how the service meets the requirements (for the EAA: description of the service's accessibility features);
- how it was assessed (self-assessment, third-party audit) and the date;
- a feedback contact and the expected response time;
- the enforcement body for complaints (national market-surveillance authority for the EAA; e.g. AgID in Italy).

Link it in the footer ("Accessibility"). Never claim full conformance without testing.

## 6. Checklist

- [ ] Contrast passes for text (4.5:1 / 3:1 large) and UI parts (3:1), including states and text over images.
- [ ] Every meaningful image has alt text; decorative images `alt=""`; icon buttons named.
- [ ] Everything operable by keyboard; visible focus; no traps; focus not hidden by sticky elements; skip link.
- [ ] Every field labelled; errors in text and announced; autocomplete set; paste allowed in password/code fields.
- [ ] `lang`, titles, headings, landmarks, descriptive links.
- [ ] Targets at least 24 × 24 px; drag alternatives.
- [ ] Captions; no autoplay audio; pause for motion; no flashing; reduced motion respected.
- [ ] Zoom 200% and reflow at 320 px; zoom not blocked.
- [ ] No overlay presented as compliance; accessibility statement published where required.
