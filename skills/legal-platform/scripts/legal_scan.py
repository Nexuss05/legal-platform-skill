#!/usr/bin/env python3
"""Static legal-compliance scan for a website, web app or mobile app repository.

Finds, with file:line evidence:
  - trackers, pixels, embeds and third-party fonts, and whether a consent tool is present;
  - false or risky security/compliance claims (SOC 2, ISO 27001, HIPAA, PCI, "GDPR certified", "bank-level"...);
  - outdated legal references (Privacy Shield, § 5 TMG, TTDSG, EU ODR link, "by continuing to browse");
  - dark patterns (fake countdowns, random scarcity, resetting deadlines, confirmshaming, pre-ticked consent);
  - accessibility defects (img without alt, html without lang, outline:none, positive tabindex,
    clickable divs, blocked zoom, autoplay, icon-only buttons without a name);
  - social proof and client logos to verify, commercial fonts, fonts without licence files;
  - marketing email templates without unsubscribe, missing List-Unsubscribe headers;
  - secrets in client code; fingerprinting; AI, payments and accounts that bring extra duties;
  - missing legal pages, account deletion, data export, security.txt.

A match is a lead, not a verdict: open each hit and read the context (see references/audit.md).

Usage:
  python3 legal_scan.py <repo> [--json] [--min-severity low] [--examples 8] [--fail-on high]
Needs: Python 3.8+ (standard library only).
Exit status: 1 if any finding is at or above --fail-on (default: high), else 0.
"""
import argparse
import bisect
import json
import os
import re
import sys
from pathlib import Path

SEVERITIES = ["info", "low", "medium", "high", "critical"]
SEV_RANK = {s: i for i, s in enumerate(SEVERITIES)}

SKIP_DIRS = {
    "node_modules", ".git", ".hg", ".svn", "dist", "build", ".next", ".nuxt", ".output", "out", "coverage",
    "vendor", "Pods", ".venv", "venv", "env", "__pycache__", ".svelte-kit", ".turbo", ".vercel", ".netlify",
    ".cache", "target", "DerivedData", ".expo", ".gradle", ".idea", ".vscode", "bower_components", "jspm_packages",
    ".parcel-cache", ".angular", "storybook-static", ".docusaurus", "tmp", ".tmp", "logs",
}
TEXT_EXTS = {
    ".html", ".htm", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".vue", ".svelte", ".astro", ".php", ".erb",
    ".ejs", ".hbs", ".handlebars", ".mustache", ".njk", ".liquid", ".twig", ".jinja", ".jinja2", ".j2", ".py",
    ".rb", ".md", ".mdx", ".json", ".yml", ".yaml", ".css", ".scss", ".sass", ".less", ".swift", ".kt", ".java",
    ".dart", ".xml", ".strings", ".xcstrings", ".mjml", ".txt", ".toml", ".cshtml", ".razor", ".blade.php",
}
FONT_EXTS = {".woff", ".woff2", ".ttf", ".otf", ".eot"}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".svg", ".webp", ".gif", ".avif"}
LOCKFILES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "bun.lockb", "Podfile.lock", "pubspec.lock",
             "composer.lock", "Gemfile.lock", "poetry.lock", "Cargo.lock", "go.sum"}
MAX_BYTES = 2_000_000
CODE_EXTS = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".vue", ".svelte", ".astro", ".html", ".htm", ".php",
             ".erb", ".ejs", ".hbs", ".handlebars", ".njk", ".liquid", ".twig", ".jinja", ".jinja2", ".j2", ".dart",
             ".swift", ".kt", ".java", ".py", ".rb", ".mjml", ".cshtml", ".razor"}
MARKUP_EXTS = {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte", ".astro", ".php", ".erb", ".ejs", ".hbs",
               ".handlebars", ".njk", ".liquid", ".twig", ".jinja", ".jinja2", ".j2", ".mdx", ".mjml", ".cshtml",
               ".razor"}
STYLE_EXTS = {".css", ".scss", ".sass", ".less"}

# ---------------------------------------------------------------------------------------------------------------
# Trackers and third parties: (regex, vendor, category)
TRACKERS = [
    (r"googletagmanager\.com|\bgtag\s*\(|google-analytics\.com|\bga\(\s*['\"]create|react-ga4?\b|react-gtm-module|@next/third-parties/google", "Google Analytics / Tag Manager", "analytics/marketing"),
    (r"doubleclick\.net|googlesyndication\.com|adsbygoogle|googleadservices\.com", "Google Ads / AdSense", "marketing"),
    (r"connect\.facebook\.net|\bfbq\s*\(|react-facebook-pixel|react-native-fbsdk|facebook_app_events", "Meta Pixel / SDK", "marketing"),
    (r"analytics\.tiktok\.com|\bttq\.(load|track|page)", "TikTok Pixel", "marketing"),
    (r"snap\.licdn\.com|_linkedin_partner_id|px\.ads\.linkedin\.com", "LinkedIn Insight Tag", "marketing"),
    (r"bat\.bing\.com|\buetq\b", "Microsoft Ads (UET)", "marketing"),
    (r"ct\.pinterest\.com|\bpintrk\s*\(", "Pinterest Tag", "marketing"),
    (r"sc-static\.net/scevent|\bsnaptr\s*\(", "Snap Pixel", "marketing"),
    (r"static\.ads-twitter\.com|\btwq\s*\(", "X (Twitter) Pixel", "marketing"),
    (r"static\.hotjar\.com|@hotjar/browser|\bhotjar\b", "Hotjar", "analytics"),
    (r"clarity\.ms|@microsoft/clarity", "Microsoft Clarity", "analytics"),
    (r"cdn\.segment\.com|@segment/analytics|analytics\.load\(", "Segment", "analytics/marketing"),
    (r"mixpanel", "Mixpanel", "analytics"),
    (r"@amplitude/|amplitude\.(init|getInstance)|cdn\.amplitude\.com", "Amplitude", "analytics"),
    (r"posthog", "PostHog", "analytics"),
    (r"heap(analytics)?\.(load|com)|cdn\.heapanalytics", "Heap", "analytics"),
    (r"fullstory|fs\.js|edge\.fullstory\.com", "FullStory", "analytics (session replay)"),
    (r"logrocket", "LogRocket", "analytics (session replay)"),
    (r"mouseflow|smartlook|crazyegg|luckyorange", "Session replay / heatmap", "analytics (session replay)"),
    (r"widget\.intercom\.io|@intercom/messenger|react-use-intercom|\bIntercom\(\s*['\"]boot", "Intercom", "functional"),
    (r"js\.hs-scripts\.com|js\.hs-analytics\.net|hs-banner|@hubspot", "HubSpot", "marketing"),
    (r"client\.crisp\.chat|crisp-sdk-web", "Crisp chat", "functional"),
    (r"embed\.tawk\.to", "Tawk.to chat", "functional"),
    (r"js\.driftt\.com|widget\.drift\.com", "Drift chat", "functional"),
    (r"static\.zdassets\.com|zopim", "Zendesk widget", "functional"),
    (r"youtube\.com/embed|youtube\.com/iframe_api|react-youtube", "YouTube embed", "marketing"),
    (r"youtube-nocookie\.com/embed", "YouTube (nocookie) embed", "functional (still contacts Google)"),
    (r"player\.vimeo\.com", "Vimeo embed", "functional"),
    (r"maps\.googleapis\.com|google\.com/maps/embed|@react-google-maps|google-map-react", "Google Maps", "functional"),
    (r"google\.com/recaptcha|recaptcha/api\.js|react-google-recaptcha|grecaptcha", "Google reCAPTCHA", "necessary? (Google processing; disclose)"),
    (r"firebase/analytics|getAnalytics\s*\(|@react-native-firebase/analytics|firebase_analytics", "Firebase / Google Analytics for apps", "analytics"),
    (r"appsflyer", "AppsFlyer", "marketing (attribution)"),
    (r"react-native-adjust|com\.adjust\.sdk|adjust_sdk", "Adjust", "marketing (attribution)"),
    (r"branch\.io|react-native-branch", "Branch", "marketing (attribution)"),
    (r"use\.typekit\.net|p\.typekit\.net", "Adobe Fonts", "third-party font (IP sent to Adobe)"),
]
COOKIELESS = [
    (r"plausible\.io|plausible-tracker|next-plausible", "Plausible"),
    (r"usefathom\.com|fathom-client", "Fathom"),
    (r"simpleanalytics", "Simple Analytics"),
    (r"umami", "Umami"),
    (r"@vercel/analytics|@vercel/speed-insights", "Vercel Analytics"),
    (r"cloudflareinsights\.com|beacon\.min\.js", "Cloudflare Web Analytics"),
]
CONSENT_TOOLS = [
    (r"consent\.cookiebot\.com|cookiebot", "Cookiebot"),
    (r"cdn\.cookielaw\.org|onetrust|optanon", "OneTrust"),
    (r"iubenda", "iubenda"),
    (r"usercentrics", "Usercentrics"),
    (r"cookieyes|cdn-cookieyes", "CookieYes"),
    (r"didomi", "Didomi"),
    (r"\bklaro\b", "Klaro"),
    (r"osano", "Osano"),
    (r"termly", "Termly"),
    (r"complianz", "Complianz"),
    (r"axeptio", "Axeptio"),
    (r"cookie-script\.com", "Cookie-Script"),
    (r"quantcast\.mgr|choice\.quantcast", "Quantcast Choice"),
    (r"tarteaucitron", "tarteaucitron"),
    (r"vanilla-cookieconsent|orestbida", "CookieConsent (orestbida)"),
    (r"cookiehub", "CookieHub"),
    (r"openCookieSettings|cc_consent", "custom banner (legal-platform template)"),
    (r"type=[\"']text/plain[\"'][^>]*data-category|data-category=[^>]*type=[\"']text/plain", "script blocking via type=text/plain"),
    (r"gtag\(\s*['\"]consent['\"]", "Google Consent Mode"),
    (r"Customer\s*Privacy\s*API|customerPrivacy\.setTrackingConsent", "Shopify Customer Privacy API"),
]
BANNER_ONLY = [(r"react-cookie-consent", "react-cookie-consent (shows a banner but does not block scripts by itself)")]

AI_PKGS = r"openai|@anthropic-ai/sdk|ai|@ai-sdk/[\w-]+|@google/genai|@google/generative-ai|replicate|elevenlabs|@mistralai/mistralai|cohere-ai|groq-sdk|langchain|@langchain/[\w-]+|ollama"
AI_SDKS = r"""(?:from\s+|require\(\s*|import\s+)['"](""" + AI_PKGS + r""")['"]|^\s*"(""" + AI_PKGS + r""")"\s*:|^\s*(?:from|import)\s+(openai|anthropic|google\.genai|langchain)\b"""
PAYMENTS = r"""['"](stripe|@stripe/[\w-]+|@paddle/[\w-]+|@lemonsqueezy/[\w-]+|@paypal/[\w-]+|braintree[\w-]*|react-native-purchases|react-native-iap|purchases_flutter|in_app_purchase|@revenuecat/[\w-]+)['"]|import\s+StoreKit\b|js\.stripe\.com|checkout\.stripe\.com|paddle\.js"""
EMAIL_PKGS = r"resend|nodemailer|@sendgrid/mail|postmark|mailgun\.js|mailgun-js|@aws-sdk/client-sesv?2|@mailchimp/[\w-]+|@getbrevo/brevo|sib-api-v3-sdk|@react-email/[\w-]+|react-email|mjml|loops"
EMAIL_SDKS = r"""(?:from\s+|require\(\s*|import\s+)['"](""" + EMAIL_PKGS + r""")['"]|^\s*"(""" + EMAIL_PKGS + r""")"\s*:"""
ACCOUNTS = r"createUserWithEmailAndPassword|\bsignUp\s*\(|registerUser\s*\(|/sign-?up\b|/register\b|NextAuth\s*\(|@clerk/|@auth0/|supabase\.auth|firebase/auth|passport\.use\(|ASAuthorizationAppleIDProvider|GoogleSignIn"
ACCOUNT_DELETION = r"deleteUser\s*\(|delete[-_ ]?account|deleteAccount|account/delete|delete my account|close (my|your) account|elimina(re)? (il )?(tuo |mio )?account|cancella(re)? (il )?(tuo |mio )?account|konto l[oö]schen|supprimer (mon|votre) compte|eliminar (mi|tu) cuenta|auth\.admin\.deleteUser|user\.delete\(\)"
DATA_EXPORT = r"export (my|your) data|download (my|your) data|data export|exportUserData|exportData|takeout|scarica (i )?(tuoi|miei) dati|esporta (i )?(tuoi|miei) dati|daten exportieren|t[ée]l[ée]charger (mes|vos) donn[ée]es"

LEGAL_PAGES = {
    "privacy": r"privacy|informativa|datenschutz|confidentialit|privacidad|privacybeleid",
    "terms": r"terms|\btos\b|termini|condizioni|\bagb\b|nutzungsbedingungen|conditions-g|cgu|cgv|condiciones|t-and-c|terms-of-(use|service)",
    "cookies": r"cookie-?polic|cookies-?polic|politica-cookie|cookie-richtlinie|politique-cookies|cookie\b",
    "imprint": r"imprint|impressum|legal-notice|legal_notice|note-legali|note_legali|mentions-legales|aviso-legal|colofon",
    "accessibility": r"accessibility|accessibilita|barrierefreiheit|accessibilite|accesibilidad|dichiarazione-accessibilita",
}

# ---------------------------------------------------------------------------------------------------------------
# Line-level rules: id, area, severity, regex, title, fix, file filter ("code"|"markup"|"style"|"any"|"content")
LINE_RULES = [
    # Security and compliance claims
    ("claim-soc2", "security-claims", "high", r"\bSOC[\s-]?2\b", "SOC 2 claim",
     "Keep only with a current SOC 2 report for this product (name type and period); otherwise remove. SOC 2 is an attestation, not a certification.", "content"),
    ("claim-iso27001", "security-claims", "high", r"ISO[\s/-]?(IEC[\s-]?)?27001", "ISO 27001 claim",
     "Keep only with a valid accredited certificate whose scope covers this product; otherwise remove.", "content"),
    ("claim-hipaa", "security-claims", "high", r"HIPAA[\s-]+(compliant|certified|certification|approved|secure|seal)|(certified|compliant)\s+(for\s+)?HIPAA", "HIPAA compliance/certification claim",
     "There is no official HIPAA certification. Remove 'certified'/seals; state facts only if true (e.g. 'we sign BAAs').", "content"),
    ("claim-pci", "security-claims", "medium", r"PCI([\s-]DSS)?[\s-]+(compliant|certified|level\s*1)", "PCI DSS claim",
     "If a payment provider handles cards, say so ('payments processed by Stripe, a PCI DSS Level 1 provider'); claim your own compliance only with your AOC/SAQ.", "content"),
    ("claim-gdpr-cert", "security-claims", "high", r"GDPR[\s-]+(certified|approved|certification|seal)|certified\s+GDPR", "'GDPR certified/approved' claim",
     "No general GDPR certificate exists in practice. Remove; describe concrete measures instead.", "content"),
    ("claim-gdpr-compliant", "security-claims", "medium", r"(fully\s+)?GDPR[\s-]+(compliant|ready)|100\s?%\s+GDPR|CCPA[\s-]+(compliant|certified)", "'GDPR/CCPA compliant' claim",
     "Only if the audit passes; prefer describing measures (EU hosting, DPA available, data export and deletion).", "content"),
    ("claim-superlative-security", "security-claims", "medium", r"(bank|military)[\s-]+(level|grade)|\bunhackable\b|hack[\s-]?proof|\bimpenetrable\b|100\s?%\s+(secure|safe|private|protected)|never be (hacked|breached)", "Unsubstantiated security superlative",
     "Name the actual measure ('TLS 1.2+ in transit, AES-256 at rest') instead.", "content"),
    ("claim-e2ee", "security-claims", "low", r"end[\s-]to[\s-]end[\s-]encrypt", "'End-to-end encrypted' claim",
     "True only if the server cannot read the content (keys only on user devices). Otherwise say 'encrypted in transit and at rest'.", "content"),
    ("claim-overlay", "accessibility", "medium", r"(fully|100\s?%)\s+(accessible|ADA[\s-]compliant|WCAG[\s-]compliant)|accessibe|userway|audioeye|equalweb|\bmaxaccess\b", "Accessibility compliance claim or overlay widget",
     "Overlays don't make a site compliant (FTC accessiBe order, 2025). Remove the claim; fix the code; publish an honest accessibility statement.", "content"),
    # Outdated legal references
    ("outdated-privacy-shield", "privacy", "medium", r"Privacy\s+Shield", "Reference to EU–US Privacy Shield",
     "Invalidated in 2020. Use the EU–US Data Privacy Framework (certified vendors only) or Standard Contractual Clauses.", "content"),
    ("outdated-safe-harbor", "privacy", "low", r"\bSafe\s+Harbou?r\b.{0,60}(EU|U\.S\.|US|transfer|framework)|(EU|U\.S\.|US)[\s-]+Safe\s+Harbou?r", "Reference to EU–US Safe Harbor",
     "Invalidated in 2015. Replace with the current transfer mechanism. (DMCA 'safe harbor' is unrelated and fine.)", "content"),
    ("outdated-tmg", "terms-commerce", "medium", r"§\s*5\s*TMG|Telemediengesetz|\bTTDSG\b|§\s*25\s*TTDSG", "Outdated German law reference (TMG/TTDSG)",
     "Since 14 May 2024: Impressum under § 5 DDG; cookie consent under § 25 TDDDG.", "content"),
    ("outdated-odr", "terms-commerce", "medium", r"ec\.europa\.eu/consumers/odr|online dispute resolution platform|piattaforma (ODR|di risoluzione delle controversie online)|OS-Plattform|plateforme (de )?RLL|plataforma (de )?resoluci[oó]n de litigios en l[ií]nea", "Link or reference to the EU ODR platform",
     "The ODR platform closed and the duty to link to it ended on 20 July 2025 (Reg. 2024/3228). Remove the link and sentence.", "content"),
    ("outdated-95-46", "privacy", "low", r"95/46(/EC|/CE)?", "Reference to Directive 95/46/EC",
     "Repealed in 2018. Refer to the GDPR (Regulation (EU) 2016/679).", "content"),
    ("cookie-browse-consent", "cookies", "high", r"(by|if you)\s+continu\w*\s+(to\s+)?(brows|us|navigat)\w*.{0,80}(agree|consent|accept)|by\s+using\s+(this|our)\s+(site|website).{0,40}(agree|consent|accept).{0,40}cookie|(continuando|proseguendo)\s+(la|con la|nella|a)?\s*navigazione.{0,80}(acconsent|consenso|accett)|en\s+poursuivant\s+votre\s+navigation|wenn\s+Sie\s+(die\s+)?(Seite|Website)\s+weiter\s+(nutzen|besuchen)", "Consent by browsing/scrolling",
     "Continuing to browse is not consent in the EU/UK. Use a banner with Accept/Reject (templates/cookie-consent.html).", "content"),
    ("privacy-no-data-claim", "privacy", "medium", r"we (do not|don'?t|never) collect any (personal )?(data|information)|non raccogliamo (alcun|nessun) dat", "'We don't collect any data' statement",
     "False if there are server logs, analytics, forms or embeds (IP addresses are personal data). Describe what is really collected.", "content"),
    ("policy-by-using-agree", "privacy", "low", r"by using (this|our) (site|website|service|app),? you (agree|consent) to (this|our) privacy (policy|notice)", "'By using this site you agree to this privacy policy'",
     "A privacy policy is information, not a contract. Remove; ask for consent with a real action where it's needed.", "content"),
    # Dark patterns
    ("dp-countdown", "dark-patterns", "medium", r"(offer|sale|deal|discount|price|promo)\w*\s+(ends|expires|ending)\s+(in|soon)|expires\s+in\s+\{?|\bhurry\b|last chance|(offerta|sconto|promo)\w*\s+(scade|termina|finisce)|affrettati|ultima occasione|nur noch heute|angebot endet", "Countdown or urgency message",
     "Allowed only for a real, server-side deadline that is the same for everyone and actually ends the offer. Remove fake or resetting timers.", "content"),
    ("dp-countdown-code", "dark-patterns", "low", r"\bcount[-_ ]?down", "Countdown timer in the code",
     "Check what it counts down to. Fine for games, OTP or redirects; for offers it must be one real, server-side end date for everyone.", "content"),
    ("dp-evergreen-timer", "dark-patterns", "high", r"deadline\s*funnel|deadlinefunnel|evergreen[\s_-]*(timer|countdown|deadline)|sendtric|motionmail|countdownmail|mailtimers", "Evergreen / per-visitor countdown service",
     "Per-visitor timers restart for each person, so the deadline is usually not real (UCPD Annex I No. 7). Use one real end date for everyone, or remove.", "content"),
    ("dp-scarcity", "dark-patterns", "medium", r"(only|just)\s+(\{[^}]*\}|\$?\w+|\d+)\s+(left|remaining)( in stock)?|(selling|going)\s+fast|almost\s+(gone|sold out)|\d+\s+(people|others|persons|users|visitors)\s+(are\s+)?(viewing|looking|watching|bought|purchased)|solo\s+(\d+|\{[^}]*\})\s+(rimast|disponibil|pezzi)|(persone|utenti)\s+stanno\s+(guardando|visualizzando)|nur noch \d+", "Scarcity or live-activity message",
     "Show only real inventory or real recent events, or nothing.", "content"),
    ("dp-confirmshaming", "dark-patterns", "high", r"no,?\s*thanks?,?\s*i\s*(don'?t|do not)\s*(want|like|care|need|love)|i\s*(prefer|'d rather|would rather)\s*(to\s*)?pay(ing)?\s*(full|more)|i\s*don'?t\s*(want|like)\s*(to\s*)?(save|saving|money|discounts?|deals?|free)|no,?\s*(grazie,?\s*)?(preferisco\s+pagare|non\s+voglio\s+risparmiare)|nein,?\s*ich\s*m[oö]chte\s*(nicht\s*sparen|den\s*vollen\s*Preis)", "Confirmshaming copy",
     "Use a neutral decline such as 'No thanks' or 'Not now'.", "content"),
    ("dp-ratings-hardcoded", "marketing", "medium", r"★★★★★|⭐⭐⭐⭐⭐|\brated\s+[45]\.\d|\b[45]\.\d\s*(/|out of)\s*5\b|[\"']ratingValue[\"']\s*:\s*[\"']?[45]|\b\d{1,3}(,\d{3})*\+?\s+(5[- ]star|five[- ]star)\s+reviews", "Star rating or review count in the code",
     "Must come from a real, current source you can show (and say how reviews are verified in the EU). Never hard-code ratings.", "content"),
    ("social-proof-logos", "ip-licenses", "medium", r"trusted\s+by|used\s+by\s+(teams|companies|people|thousands|over|more)|our\s+(clients|customers)\b|as\s+seen\s+(on|in)|featured\s+in|loved\s+by|join\s+\d[\d,.]*\+?\s*(companies|teams|businesses|customers)|scelto\s+da|i\s+nostri\s+clienti|ci\s+hanno\s+scelto|vertrauen\s+uns|ils\s+nous\s+font\s+confiance", "Client-logo / social-proof section",
     "Every logo or named client needs written permission on file; media logos only for real coverage.", "content"),
    # Fonts from CDNs
    ("font-google-cdn", "cookies", "high", r"fonts\.googleapis\.com|fonts\.gstatic\.com", "Google Fonts loaded from Google's CDN",
     "Sends visitors' IP addresses to Google (LG München I, 2022). Self-host the files (Fontsource, next/font, google-webfonts-helper).", "any"),
    # Secrets
    ("secret-stripe-live", "security-claims", "critical", r"sk_live_[0-9A-Za-z]{10,}|rk_live_[0-9A-Za-z]{10,}", "Stripe live secret key in the repo",
     "Revoke and rotate the key now; move it to the server's secret manager.", "any"),
    ("secret-aws", "security-claims", "critical", r"\bAKIA[0-9A-Z]{16}\b", "AWS access key ID in the repo",
     "Rotate the key; use the host's secret manager.", "any"),
    ("secret-private-key", "security-claims", "critical", r"-----BEGIN (RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY-----", "Private key in the repo",
     "Remove from the repo and history; rotate.", "any"),
    ("secret-public-env", "security-claims", "high", r"\b(NEXT_PUBLIC|VITE|EXPO_PUBLIC|REACT_APP|PUBLIC|NUXT_PUBLIC)_[A-Z0-9_]*(SECRET|PRIVATE|SERVICE_ROLE|SERVICE_KEY|ADMIN)[A-Z0-9_]*", "Secret exposed through a public (client-side) env variable",
     "Variables with these prefixes are bundled into client code. Rename without the public prefix and use them only on the server.", "any"),
    # Personal-data collection
    ("pd-fingerprint", "privacy", "high", r"@fingerprintjs|fingerprintjs|clientjs|\bthumbmarkjs\b|evercookie", "Device fingerprinting library",
     "Fingerprinting needs consent like cookies in the EU/UK; disclose it, or remove it.", "code"),
    ("pd-geolocation", "privacy", "info", r"navigator\.geolocation|CLLocationManager|ACCESS_FINE_LOCATION|expo-location|geolocator", "Location access",
     "State the purpose in the privacy policy; ask in context; precise location is sensitive data in US state laws.", "code"),
    ("pd-camera-mic", "privacy", "info", r"getUserMedia|NSCameraUsageDescription|NSMicrophoneUsageDescription|expo-camera|expo-av", "Camera/microphone access",
     "Purpose in the policy; recordings of people may need consent.", "code"),
    # Accessibility (line-level)
    ("a11y-positive-tabindex", "accessibility", "medium", r"tab[iI]ndex\s*=\s*[\"'{]?\s*[1-9]", "Positive tabindex",
     "Breaks the natural focus order. Use tabindex=\"0\" or rely on DOM order.", "markup"),
    ("a11y-zoom-blocked", "accessibility", "high", r"user-scalable\s*=\s*(no|0)|maximum-scale\s*=\s*1(\.0+)?\b", "Zoom disabled in the viewport meta tag",
     "Remove user-scalable=no and maximum-scale=1 (WCAG 1.4.4).", "any"),
]

ENTITY_SKIP_FOR_CONTENT = {".lock"}


class Finding:
    __slots__ = ("rule", "area", "severity", "title", "fix", "path", "line", "snippet")

    def __init__(self, rule, area, severity, title, fix, path=None, line=None, snippet=""):
        self.rule, self.area, self.severity, self.title, self.fix = rule, area, severity, title, fix
        self.path, self.line, self.snippet = path, line, snippet

    def as_dict(self):
        return {k: getattr(self, k) for k in self.__slots__}


def iter_files(root, skip_self):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".") or d == ".well-known"]
        dp = Path(dirpath)
        if skip_self and (dp == skip_self or skip_self in dp.parents):
            dirnames[:] = []
            continue
        for name in filenames:
            yield dp / name


def ext_of(p):
    name = p.name.lower()
    if name.endswith(".blade.php"):
        return ".blade.php"
    return p.suffix.lower()


def is_minified(p, text):
    if ".min." in p.name:
        return True
    lines = text.count("\n") + 1
    return len(text) > 20000 and len(text) / lines > 1000


def line_index(text):
    starts = [0]
    for m in re.finditer("\n", text):
        starts.append(m.end())
    return starts


def lineno(starts, offset):
    return bisect.bisect_right(starts, offset)


def snippet_at(text, starts, ln, width=160):
    start = starts[ln - 1]
    end = text.find("\n", start)
    s = text[start:end if end != -1 else len(text)].strip()
    s = re.sub(r"(sk_live_|rk_live_|AKIA)[0-9A-Za-z]{4,}", lambda m: m.group(1) + "****", s)
    return (s[:width] + "…") if len(s) > width else s


def file_kind_ok(kind, ext):
    if kind == "any":
        return True
    if kind == "code":
        return ext in CODE_EXTS
    if kind == "markup":
        return ext in MARKUP_EXTS or ext in {".js", ".ts"}
    if kind == "style":
        return ext in STYLE_EXTS
    if kind == "content":
        return ext not in STYLE_EXTS
    return True


def scan(root, args):
    root = Path(root).resolve()
    skip_self = Path(__file__).resolve().parent.parent if args.skip_self else None
    findings = []
    compiled = [(r[0], r[1], r[2], re.compile(r[3], re.I | re.M), r[4], r[5], r[6]) for r in LINE_RULES]
    once_per_file = set()
    trackers = [(re.compile(p, re.I), v, c) for p, v, c in TRACKERS]
    cookieless = [(re.compile(p, re.I), v) for p, v in COOKIELESS]
    consent = [(re.compile(p, re.I), v) for p, v in CONSENT_TOOLS]
    banner_only = [(re.compile(p, re.I), v) for p, v in BANNER_ONLY]
    re_ai, re_pay = re.compile(AI_SDKS, re.M), re.compile(PAYMENTS, re.I)
    re_email, re_acc = re.compile(EMAIL_SDKS, re.M), re.compile(ACCOUNTS, re.I)
    re_del, re_exp = re.compile(ACCOUNT_DELETION, re.I), re.compile(DATA_EXPORT, re.I)
    re_lu = re.compile(r"List-Unsubscribe", re.I)
    legal_re = {k: re.compile(v, re.I) for k, v in LEGAL_PAGES.items()}

    detected = {"trackers": {}, "cookieless": set(), "consent": set(), "banner_only": set(), "ai": set(),
                "payments": set(), "email_sdk": set()}
    flags = {"accounts": [], "deletion": False, "export": False, "list_unsub": False, "security_txt": False,
             "web": False, "legal": {k: [] for k in LEGAL_PAGES}, "font_dirs": {}, "logo_dirs": {}}
    files_scanned = 0

    for p in iter_files(root, skip_self):
        rel = p.relative_to(root).as_posix()
        ext = ext_of(p)
        low_rel = rel.lower()
        if p.name == "security.txt":
            flags["security_txt"] = True
        # legal pages by path
        for k, rx in legal_re.items():
            if rx.search(p.stem.lower()) or rx.search(low_rel.rsplit("/", 1)[0].split("/")[-1] if "/" in low_rel else ""):
                if ext in MARKUP_EXTS or ext in {".md", ".mdx", ".js", ".ts", ".html", ".php", ".py", ".rb", ".liquid"}:
                    flags["legal"][k].append(rel)
        if ext in FONT_EXTS:
            flags["font_dirs"].setdefault(str(p.parent.relative_to(root).as_posix()), []).append(p.name)
            continue
        if ext in IMAGE_EXTS:
            parts = [s.lower() for s in p.relative_to(root).parts[:-1]]
            if any(re.fullmatch(r"logos?|clients?|customers?|partners?|trusted(-by)?|brands?|press|as-seen-in|loghi|clienti", s) for s in parts):
                flags["logo_dirs"].setdefault(p.parent.relative_to(root).as_posix(), 0)
                flags["logo_dirs"][p.parent.relative_to(root).as_posix()] += 1
            continue
        if ext not in TEXT_EXTS or p.name in LOCKFILES or p.name.endswith(".map"):
            continue
        try:
            if p.stat().st_size > MAX_BYTES:
                continue
            text = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if not args.include_minified and is_minified(p, text):
            continue
        files_scanned += 1
        if ext in MARKUP_EXTS or ext in {".js", ".jsx", ".ts", ".tsx"}:
            flags["web"] = True
        starts = line_index(text)

        # detections
        for rx, vendor, cat in trackers:
            for m in rx.finditer(text):
                ln = lineno(starts, m.start())
                detected["trackers"].setdefault(vendor, {"category": cat, "hits": []})["hits"].append((rel, ln, snippet_at(text, starts, ln)))
                break
        for rx, v in cookieless:
            if rx.search(text):
                detected["cookieless"].add(v)
        for rx, v in consent:
            if rx.search(text):
                detected["consent"].add(v)
        for rx, v in banner_only:
            if rx.search(text):
                detected["banner_only"].add(v)
        if ext in CODE_EXTS or p.name in {"package.json", "pubspec.yaml", "requirements.txt", "pyproject.toml"}:
            for m in re_ai.finditer(text):
                detected["ai"].add(m.group(1) or m.group(2) or m.group(3) or "AI SDK")
            for m in re_pay.finditer(text):
                detected["payments"].add(m.group(0).strip("'\"")[:40])
            for m in re_email.finditer(text):
                detected["email_sdk"].add(m.group(1) or m.group(2))
        if ext in CODE_EXTS and re_acc.search(text):
            m = re_acc.search(text)
            flags["accounts"].append((rel, lineno(starts, m.start())))
        if re_del.search(text):
            flags["deletion"] = True
        if re_exp.search(text):
            flags["export"] = True
        if re_lu.search(text):
            flags["list_unsub"] = True
        # legal links in content
        for k, rx in legal_re.items():
            if k == "cookies":
                continue
            for m in re.finditer(r"href\s*=\s*[\"'{`]?\s*[\"'`]?([^\"'`}\s>]+)", text):
                if rx.search(m.group(1)):
                    flags["legal"][k].append(rel + " (link)")
                    break
        if re.search(r"href\s*=\s*[\"'{`]?\s*[\"'`]?[^\"'`}\s>]*cookie", text, re.I):
            flags["legal"]["cookies"].append(rel + " (link)")

        # line rules
        for rid, area, sev, rx, title, fix, kind in compiled:
            if not file_kind_ok(kind, ext):
                continue
            for m in rx.finditer(text):
                if rid == "dp-countdown-code" and rel in once_per_file:
                    break  # one lead per file is enough
                if rid == "dp-countdown-code":
                    once_per_file.add(rel)
                ln = lineno(starts, m.start())
                sn = snippet_at(text, starts, ln)
                if rid == "dp-countdown" and re.search(r"(shipping|delivery|spedizion|consegna|session|token|otp|code|captcha|password|reset|link)\b", sn, re.I):
                    sev2 = "low"
                else:
                    sev2 = sev
                if rid == "claim-pci" and re.search(r"stripe|adyen|paypal|braintree|square|mollie|checkout\.com|provider|processor", sn, re.I):
                    sev2 = "low"
                findings.append(Finding(rid, area, sev2, title, fix, rel, ln, sn))

        # multi-line / contextual rules
        findings.extend(contextual_rules(text, starts, rel, ext))

    findings.extend(document_rules(detected, flags, root))
    return findings, detected, flags, files_scanned


RE_IMG = re.compile(r"<(img|Image)\b([^>]*?)/?>", re.I | re.S)
RE_HTML = re.compile(r"<html\b([^>]*)>", re.I)
RE_OUTLINE = re.compile(r"outline\s*:\s*(none|0)\b(?!\s*\d)", re.I)
RE_TW_OUTLINE = re.compile(r"(?<![\w:-])outline-none(?![\w-])")
RE_CLICK_DIV = re.compile(r"<(div|span|li|td|p|section|article)\b([^>]*?\bon[Cc]lick\s*=[^>]*?)>", re.S)
RE_MEDIA = re.compile(r"<(video|audio)\b([^>]*)>", re.I | re.S)
RE_BUTTON = re.compile(r"<button\b([^>]*)>(.*?)</button>", re.I | re.S)
RE_CHECKBOX = re.compile(r"<(input|Checkbox|checkbox|Switch|Toggle)\b([^>]*?)/?>", re.S)
RE_RANDOM = re.compile(r"Math\.random\s*\(\s*\)")
RE_LS_DEADLINE = re.compile(r"(localStorage|sessionStorage)\.(setItem|getItem)\(\s*['\"`][^'\"`]*(deadline|countdown|timer|expir|offer|promo|end_?time|ends?At)", re.I)
RE_FONTFACE = re.compile(r"@font-face\s*{[^}]*font-family\s*:\s*['\"]?([^;'\"]+)", re.I | re.S)
COMMERCIAL_FONTS = re.compile(r"helvetica\s*neue|gotham|proxima\s*nova|avenir|futura|circular|graphik|brandon|gilroy|sofia\s*pro|sf\s*pro|san\s*francisco|din\s*(next|pro)|museo\s*sans|freight|gt\s*(walsheim|america|sectra)|apercu|maison\s*neue|calibre|tiempos|canela", re.I)
CONSENT_WORDS = re.compile(r"newsletter|marketing|consent|consenso|offer|offert|promo|terms|termini|privacy|updates|partner|insurance|assicura|donat|protection|news|subscribe|iscriv|sms|whatsapp|third", re.I)


def contextual_rules(text, starts, rel, ext):
    out = []
    tagtext = text.replace("=>", "=_").replace(">=", "_=")  # same length: offsets stay valid
    in_markup = ext in MARKUP_EXTS or (ext in {".js", ".ts"} and "<" in text and "React" in text)
    if in_markup:
        for m in RE_IMG.finditer(tagtext):
            attrs = m.group(2)
            if re.search(r"\balt\s*=|\{\s*\.\.\.", attrs) or "aria-hidden" in attrs or 'role="presentation"' in attrs:
                continue
            if m.group(1) == "Image" and not re.search(r"\bsrc\s*=", attrs):
                continue
            ln = lineno(starts, m.start())
            out.append(Finding("a11y-img-alt", "accessibility", "medium", "Image without alt attribute",
                               "Add alt text describing the image, or alt=\"\" if purely decorative (WCAG 1.1.1).", rel, ln, snippet_at(text, starts, ln)))
        for m in RE_HTML.finditer(tagtext):
            if not re.search(r"\blang\s*=", m.group(1)):
                ln = lineno(starts, m.start())
                out.append(Finding("a11y-html-lang", "accessibility", "medium", "<html> without lang attribute",
                                   "Add lang=\"en\" (or the page language) so screen readers pronounce it correctly (WCAG 3.1.1).", rel, ln, snippet_at(text, starts, ln)))
        for m in RE_CLICK_DIV.finditer(tagtext):
            attrs = m.group(2)
            if re.search(r"\brole\s*=", attrs) and re.search(r"on[Kk]ey(Down|Up|Press)|tab[iI]ndex", attrs):
                continue
            ln = lineno(starts, m.start())
            out.append(Finding("a11y-click-div", "accessibility", "medium", "Click handler on a non-interactive element",
                               "Use <button> (actions) or <a href> (navigation); otherwise add role, tabindex=\"0\" and Enter/Space handlers (WCAG 2.1.1).", rel, ln, snippet_at(text, starts, ln)))
        for m in RE_MEDIA.finditer(tagtext):
            attrs = m.group(2)
            if re.search(r"\bauto[Pp]lay\b", attrs) and not re.search(r"\bmuted\b", attrs):
                ln = lineno(starts, m.start())
                sev = "high" if m.group(1).lower() == "audio" else "medium"
                out.append(Finding("a11y-autoplay", "accessibility", sev, "Autoplaying media with sound",
                                   "Don't autoplay audio; autoplay video only muted, with controls and a pause (WCAG 1.4.2, 2.2.2).", rel, ln, snippet_at(text, starts, ln)))
        for m in RE_BUTTON.finditer(tagtext):
            attrs, inner = m.group(1), m.group(2)
            if re.search(r"aria-label(ledby)?\s*=|\btitle\s*=|accessibilityLabel", attrs):
                continue
            visible = re.sub(r"<[^>]+>", "", inner)
            if "{" in visible or re.search(r"[A-Za-zÀ-ÿ0-9]", visible):
                continue
            if re.search(r"<(svg|i|img|Icon|\w+Icon)\b", inner) and not re.search(r"sr-only|visually-hidden|alt\s*=\s*[\"'][^\"']+", inner):
                ln = lineno(starts, m.start())
                out.append(Finding("a11y-icon-button", "accessibility", "medium", "Icon-only button without an accessible name",
                                   "Add aria-label=\"…\" (or visually hidden text) describing the action (WCAG 4.1.2).", rel, ln, snippet_at(text, starts, ln)))
        for m in RE_CHECKBOX.finditer(tagtext):
            tag, attrs = m.group(1), m.group(2)
            if tag.lower() == "input" and not re.search(r"type\s*=\s*[\"'{]?\s*[\"']?checkbox", attrs, re.I):
                continue
            pre = re.search(r"(?<![\w-])(checked|defaultChecked)(\s*=\s*(\{?\s*true\s*\}?|[\"']checked[\"']|[\"']true[\"']))?(?=[\s/>]|$)", attrs)
            if not pre or re.search(r"checked\s*=\s*\{\s*(false|[a-zA-Z_][\w.]*)\s*\}", attrs) and not re.search(r"\{\s*true\s*\}", attrs):
                continue
            ln = lineno(starts, m.start())
            window = "\n".join(text[starts[max(0, ln - 4)]: starts[min(len(starts) - 1, ln + 3)]].splitlines())
            if CONSENT_WORDS.search(attrs) or CONSENT_WORDS.search(window):
                out.append(Finding("dp-prechecked", "dark-patterns", "high", "Pre-ticked checkbox for consent or an add-on",
                                   "Consent and paid extras must be opt-in: unticked by default (GDPR Art. 7, CRD Art. 22).", rel, ln, snippet_at(text, starts, ln)))
    if ext in CODE_EXTS:
        for m in RE_RANDOM.finditer(text):
            ln = lineno(starts, m.start())
            window = text[starts[max(0, ln - 4)]: starts[min(len(starts) - 1, ln + 3)]]
            if re.search(r"stock|viewer|viewing|watching|\bsold\b|visitor|people|buyers|purchas|rimast|persone|scarcity|(spots?|seats?|items?|units?|pieces?)\s+left", window, re.I):
                out.append(Finding("dp-random-scarcity", "dark-patterns", "high", "Random number used near stock/viewer/sales copy",
                                   "Invented scarcity or social proof is a banned practice. Use real data or remove.", rel, ln, snippet_at(text, starts, ln)))
        for m in RE_LS_DEADLINE.finditer(text):
            ln = lineno(starts, m.start())
            out.append(Finding("dp-resetting-deadline", "dark-patterns", "high", "Per-visitor deadline stored in the browser",
                               "A deadline stored per visitor resets and is fake urgency. Use one server-side end date for everyone.", rel, ln, snippet_at(text, starts, ln)))
    if ext in STYLE_EXTS or ext in {".vue", ".svelte", ".astro", ".html", ".htm"}:
        has_focus_style = re.search(r":focus-visible|:focus\s*[{,]|:focus-within", text)
        for m in RE_OUTLINE.finditer(text):
            ln = lineno(starts, m.start())
            sel_start = text.rfind("}", 0, m.start())
            selector = text[sel_start + 1: m.start()].split("{")[0].strip()[-80:]
            soft = has_focus_style or "focus-visible" in selector
            out.append(Finding("a11y-outline-none", "accessibility", "low" if soft else "medium",
                               "Focus outline removed (a focus style exists in the file: check it covers this element)" if soft else "Focus outline removed",
                               "Provide a visible :focus-visible style with 3:1 contrast (WCAG 2.4.7).", rel, ln, snippet_at(text, starts, ln)))
        for m in RE_FONTFACE.finditer(text):
            fam = m.group(1).strip()
            if COMMERCIAL_FONTS.search(fam):
                ln = lineno(starts, m.start())
                out.append(Finding("font-commercial", "ip-licenses", "medium", f"Commercial font served as a webfont: {fam}",
                                   "Needs a webfont licence (desktop licences don't cover the web; SF Pro only for Apple platforms). Ask for the licence or switch to an open font.", rel, ln, snippet_at(text, starts, ln)))
    if ext in MARKUP_EXTS or ext in {".js", ".jsx", ".ts", ".tsx"}:
        for m in RE_TW_OUTLINE.finditer(text):
            ln = lineno(starts, m.start())
            line = snippet_at(text, starts, ln, 400)
            if re.search(r"focus(-visible)?:(ring|outline|border|shadow)", line):
                continue
            out.append(Finding("a11y-outline-none", "accessibility", "medium", "Tailwind outline-none without a focus style",
                               "Add focus-visible:ring-2 (or similar) with 3:1 contrast (WCAG 2.4.7).", rel, ln, line[:160]))
    # marketing email templates without unsubscribe
    low = rel.lower()
    if re.search(r"(^|/)(emails?|mails?|newsletters?|campaigns?|templates/(emails?|mail))(/|$)", low) and ext in {".html", ".htm", ".hbs", ".handlebars", ".mjml", ".tsx", ".jsx", ".liquid", ".njk", ".ejs", ".twig", ".erb", ".php", ".blade.php", ".mustache"}:
        if re.search(r"newsletter|promo|offer|discount|sale\b|% off|deal|coupon|offerta|sconto|saldi|angebot|rabatt|promotion|soldes|oferta|descuento", text, re.I) and not re.search(
                r"unsubscribe|opt[- ]?out|disiscri|cancella(re)? l'iscrizione|annulla(re)? (l')?iscrizione|abmelden|abbestellen|d[ée]sinscri|darse de baja|cancelar (la )?suscripci|preferenc|\{\{\s*unsubscribe|%unsubscribe|\*\|UNSUB\|\*", text, re.I):
            out.append(Finding("mkt-no-unsubscribe", "marketing", "high", "Marketing email template without an unsubscribe link",
                               "Add a visible unsubscribe link, preference link, sender identity and postal address (templates/email-footer.html).", rel, 1, "(whole template)"))
    return out


def document_rules(detected, flags, root):
    out = []
    trackers = detected["trackers"]
    consent = detected["consent"]
    if trackers:
        names = ", ".join(sorted(trackers))
        if not consent:
            sev = "critical" if any("marketing" in t["category"] for t in trackers.values()) else "high"
            out.append(Finding("cookies-no-consent-tool", "cookies", sev, "Third-party trackers/embeds found but no consent tool detected",
                               "In the EU/UK nothing non-essential may load before consent. Add a CMP or templates/cookie-consent.html and gate every script and embed. Vendors: " + names))
            for vendor, t in sorted(trackers.items()):
                for rel, ln, sn in t["hits"][:20]:
                    out.append(Finding("cookies-tracker", "cookies", "high", f"{vendor} ({t['category']})",
                                       "Load only after consent for its category (cookies.md).", rel, ln, sn))
        else:
            for vendor, t in sorted(trackers.items()):
                for rel, ln, sn in t["hits"][:20]:
                    out.append(Finding("cookies-tracker", "cookies", "medium", f"{vendor} ({t['category']}): verify it is gated by consent",
                                       "Confirm with consent-precheck.js in a fresh profile that it loads only after consent.", rel, ln, sn))
    if detected["banner_only"] and not (consent - {"Google Consent Mode"}):
        out.append(Finding("cookies-banner-only", "cookies", "high", "Cookie banner library that doesn't block scripts",
                           "; ".join(sorted(detected["banner_only"])) + ". Scripts still load before consent unless you gate them yourself."))
    # legal pages
    lp = flags["legal"]
    if flags["web"] or trackers:
        if not lp["privacy"]:
            out.append(Finding("pages-privacy-missing", "privacy", "high", "No privacy policy page or link found",
                               "Publish a privacy policy (templates/privacy-policy.md) and link it in the footer and at every collection point."))
        if not lp["terms"]:
            sev = "high" if (flags["accounts"] or detected["payments"]) else "low"
            out.append(Finding("pages-terms-missing", "terms-commerce", sev, "No terms of service page or link found",
                               "Needed where users create accounts or buy (templates/terms-of-service.md); accept with clickwrap."))
        if trackers and not lp["cookies"]:
            out.append(Finding("pages-cookies-missing", "cookies", "medium", "No cookie policy or cookie settings link found",
                               "Add a cookie policy (templates/cookie-policy.md) and a 'Cookie settings' link on every page."))
        if not lp["imprint"]:
            out.append(Finding("pages-imprint-missing", "terms-commerce", "medium", "No legal notice / imprint found",
                               "Required for businesses in the EU/UK (company name, address, register and VAT number). Italy: VAT number on the homepage. Germany: § 5 DDG."))
        if not lp["accessibility"]:
            out.append(Finding("pages-a11y-missing", "accessibility", "low", "No accessibility statement found",
                               "Required for EAA-covered services (e-commerce, banking, transport…) and public bodies; recommended otherwise."))
        if not flags["security_txt"]:
            out.append(Finding("security-txt-missing", "security-claims", "low", "No security.txt found",
                               "Publish /.well-known/security.txt (templates/security.txt)."))
    if flags["accounts"]:
        rel, ln = flags["accounts"][0]
        if not flags["deletion"]:
            out.append(Finding("rights-no-account-deletion", "data-rights", "high", "Accounts can be created but no account-deletion path found",
                               "Add 'Delete my account' in settings (in-app for mobile apps; plus a web link for Google Play).", rel, ln))
        if not flags["export"]:
            out.append(Finding("rights-no-export", "data-rights", "medium", "No data export ('download my data') found",
                               "Add a self-service export (JSON/CSV) or document the request process (data-rights.md).", rel, ln))
    if detected["email_sdk"] and not flags["list_unsub"]:
        out.append(Finding("mkt-no-list-unsubscribe", "marketing", "medium", "Email SDK in use but no List-Unsubscribe header found",
                           "For marketing/bulk email add List-Unsubscribe and List-Unsubscribe-Post (RFC 8058); Gmail/Yahoo require one-click unsubscribe. SDKs: " + ", ".join(sorted(detected["email_sdk"]))))
    if detected["ai"]:
        out.append(Finding("ai-features", "ai-features", "info", "AI SDKs in use: " + ", ".join(sorted(detected["ai"])),
                           "Disclose AI interactions, label generated media, list the provider as a processor, check no-training/retention settings (ai-features.md)."))
    if detected["payments"]:
        out.append(Finding("commerce-payments", "terms-commerce", "info", "Payments/subscriptions detected: " + ", ".join(sorted(detected["payments"]))[:200],
                           "Check terms of sale, all-in prices, order button wording, EU withdrawal button, subscription disclosures and online cancellation (terms-commerce.md)."))
    for d, names in sorted(flags["font_dirs"].items()):
        folder = root / d
        has_lic = any((folder / n).exists() for n in ["OFL.txt", "OFL", "LICENSE", "LICENSE.txt", "LICENSE.md", "license.txt"]) or \
            any(f.name.lower().startswith(("ofl", "license", "licence")) for f in folder.iterdir() if f.is_file()) or \
            any(f.name.lower().startswith(("ofl", "license", "licence")) for f in folder.parent.iterdir() if f.is_file())
        commercial = [n for n in names if COMMERCIAL_FONTS.search(n.replace("-", " "))]
        if commercial:
            out.append(Finding("font-commercial-file", "ip-licenses", "medium", "Commercial font files bundled: " + ", ".join(sorted(set(commercial)))[:200],
                               "Needs a web/app licence covering this use; keep the licence with the project.", d))
        if not has_lic:
            out.append(Finding("font-no-license-file", "ip-licenses", "low", f"Font files without a licence file ({len(names)} files)",
                               "Keep the font's licence (e.g. OFL.txt) next to the files, and confirm the licence allows web/app embedding.", d))
    for d, n in sorted(flags["logo_dirs"].items()):
        out.append(Finding("logos-folder", "ip-licenses", "medium", f"Folder of logos/client images ({n} files)",
                           "Each brand logo needs written permission (or a partner programme that allows it).", d))
    return out


def render_text(findings, detected, flags, files_scanned, root, examples, min_sev):
    keep = [f for f in findings if SEV_RANK[f.severity] >= SEV_RANK[min_sev]]
    counts = {s: sum(1 for f in keep if f.severity == s) for s in SEVERITIES}
    print(f"# Legal scan: {root}")
    print(f"Files scanned: {files_scanned} · Findings: {len(keep)} "
          f"(critical {counts['critical']}, high {counts['high']}, medium {counts['medium']}, low {counts['low']}, info {counts['info']})")
    print()
    print("## Detected")
    print(f"- Trackers/embeds: {', '.join(sorted(detected['trackers'])) or 'none'}")
    print(f"- Cookieless analytics: {', '.join(sorted(detected['cookieless'])) or 'none'}")
    print(f"- Consent tooling: {', '.join(sorted(detected['consent'])) or 'none'}")
    print(f"- AI SDKs: {', '.join(sorted(detected['ai'])) or 'none'}")
    print(f"- Payments: {', '.join(sorted(detected['payments']))[:120] or 'none'}")
    print(f"- Email SDKs: {', '.join(sorted(detected['email_sdk'])) or 'none'}")
    print(f"- Accounts: {'yes' if flags['accounts'] else 'not detected'} · deletion path: {'yes' if flags['deletion'] else 'no'} · export: {'yes' if flags['export'] else 'no'}")
    lp = flags["legal"]
    print("- Legal pages/links: " + ", ".join(f"{k} {'✓' if v else '✗'}" for k, v in lp.items()))
    for sev in reversed(SEVERITIES):
        group = [f for f in keep if f.severity == sev]
        if not group:
            continue
        print()
        print(f"## {sev.upper()}")
        by_rule = {}
        for f in group:
            by_rule.setdefault((f.area, f.title, f.fix), []).append(f)
        for (area, title, fix), items in by_rule.items():
            located = [i for i in items if i.path]
            print()
            print(f"### [{area}] {title}" + (f" ({len(located)} hits)" if len(located) > 1 else ""))
            print(f"Fix: {fix}")
            for i in located[:examples]:
                loc = f"{i.path}:{i.line}" if i.line else i.path
                print(f"- `{loc}`" + (f"  {i.snippet}" if i.snippet else ""))
            if len(located) > examples:
                print(f"- … and {len(located) - examples} more (use --json for all)")
    print()
    print("Leads, not verdicts: open each hit and read it in context (references/audit.md › Evidence rules).")
    print("Not checked statically: what loads at runtime, server-side retention, consent records, real contrast — use the browser scripts.")


def main():
    ap = argparse.ArgumentParser(description="Static legal-compliance scan (see references/audit.md).")
    ap.add_argument("root", help="repository or site folder to scan")
    ap.add_argument("--json", action="store_true", help="print findings as JSON")
    ap.add_argument("--min-severity", default="info", choices=SEVERITIES, help="hide findings below this level (default: info, i.e. show all)")
    ap.add_argument("--examples", type=int, default=8, help="max locations shown per finding type (text output)")
    ap.add_argument("--fail-on", default="high", choices=SEVERITIES + ["never"], help="exit 1 if a finding is at or above this level")
    ap.add_argument("--include-minified", action="store_true", help="also scan minified files")
    ap.add_argument("--no-skip-self", dest="skip_self", action="store_false", help="also scan this skill's own folder if it's inside the repo")
    args = ap.parse_args()
    if not Path(args.root).is_dir():
        sys.exit(f"not a directory: {args.root}")
    findings, detected, flags, n = scan(args.root, args)
    seen, unique = set(), []
    for f in findings:  # one hit per rule and line, even if the pattern matches twice
        key = (f.rule, f.path, f.line)
        if f.path and f.line and key in seen:
            continue
        seen.add(key)
        unique.append(f)
    findings = unique
    order = {s: i for i, s in enumerate(reversed(SEVERITIES))}
    findings.sort(key=lambda f: (order[f.severity], f.area, f.path or "", f.line or 0))
    if args.json:
        out = {
            "root": str(Path(args.root).resolve()), "files_scanned": n,
            "detected": {k: (sorted(v) if isinstance(v, set) else {vk: {"category": vv["category"], "hits": [{"path": h[0], "line": h[1]} for h in vv["hits"]]} for vk, vv in v.items()})
                         for k, v in detected.items()},
            "flags": {"accounts": bool(flags["accounts"]), "account_deletion": flags["deletion"], "data_export": flags["export"],
                      "list_unsubscribe": flags["list_unsub"], "security_txt": flags["security_txt"],
                      "legal_pages": {k: sorted(set(v))[:10] for k, v in flags["legal"].items()}},
            "findings": [f.as_dict() for f in findings if SEV_RANK[f.severity] >= SEV_RANK[args.min_severity]],
        }
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        render_text(findings, detected, flags, n, Path(args.root).resolve(), args.examples, args.min_severity)
    if args.fail_on != "never" and any(SEV_RANK[f.severity] >= SEV_RANK[args.fail_on] for f in findings):
        sys.exit(1)


if __name__ == "__main__":
    main()
