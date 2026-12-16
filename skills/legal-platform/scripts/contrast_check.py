#!/usr/bin/env python3
"""WCAG 2.x contrast checker.

  Pairs:   python3 contrast_check.py "#777" "#fff" ["rgb(0 0 0 / 60%)" "white" ...]
  Suggest: python3 contrast_check.py "#8a8a8a" "#ffffff" --suggest [--target 4.5]
  Scan:    python3 contrast_check.py --scan <dir> [--target 4.5] [--json]

Pair mode prints the ratio and pass/fail for AA (4.5:1 text, 3:1 large text and UI parts) and AAA (7:1, 4.5:1).
--suggest proposes the closest colour with the same hue that reaches the target, darker or lighter.
--scan reads CSS/SCSS/Less and <style> blocks in HTML/Vue/Svelte/Astro, resolves custom properties (var(--x)),
and reports rules that set both a text colour and a background colour that fail the target.
It can't see inherited or layered backgrounds, images, gradients, dark-mode overrides or utility classes
(Tailwind): check the live page with browser/a11y-quick-audit.js for computed colours.

Colour formats: #rgb #rgba #rrggbb #rrggbbaa, rgb()/rgba(), hsl()/hsla(), oklch(), oklab(), CSS named colours.
Needs: Python 3.8+ (standard library only). Exit status 1 if any pair/rule fails the target.
"""
import argparse
import colorsys
import json
import math
import os
import re
import sys
from pathlib import Path

NAMED = {
    "aliceblue": "f0f8ff", "antiquewhite": "faebd7", "aqua": "00ffff", "aquamarine": "7fffd4", "azure": "f0ffff",
    "beige": "f5f5dc", "bisque": "ffe4c4", "black": "000000", "blanchedalmond": "ffebcd", "blue": "0000ff",
    "blueviolet": "8a2be2", "brown": "a52a2a", "burlywood": "deb887", "cadetblue": "5f9ea0", "chartreuse": "7fff00",
    "chocolate": "d2691e", "coral": "ff7f50", "cornflowerblue": "6495ed", "cornsilk": "fff8dc", "crimson": "dc143c",
    "cyan": "00ffff", "darkblue": "00008b", "darkcyan": "008b8b", "darkgoldenrod": "b8860b", "darkgray": "a9a9a9",
    "darkgreen": "006400", "darkgrey": "a9a9a9", "darkkhaki": "bdb76b", "darkmagenta": "8b008b",
    "darkolivegreen": "556b2f", "darkorange": "ff8c00", "darkorchid": "9932cc", "darkred": "8b0000",
    "darksalmon": "e9967a", "darkseagreen": "8fbc8f", "darkslateblue": "483d8b", "darkslategray": "2f4f4f",
    "darkslategrey": "2f4f4f", "darkturquoise": "00ced1", "darkviolet": "9400d3", "deeppink": "ff1493",
    "deepskyblue": "00bfff", "dimgray": "696969", "dimgrey": "696969", "dodgerblue": "1e90ff", "firebrick": "b22222",
    "floralwhite": "fffaf0", "forestgreen": "228b22", "fuchsia": "ff00ff", "gainsboro": "dcdcdc", "ghostwhite": "f8f8ff",
    "gold": "ffd700", "goldenrod": "daa520", "gray": "808080", "green": "008000", "greenyellow": "adff2f",
    "grey": "808080", "honeydew": "f0fff0", "hotpink": "ff69b4", "indianred": "cd5c5c", "indigo": "4b0082",
    "ivory": "fffff0", "khaki": "f0e68c", "lavender": "e6e6fa", "lavenderblush": "fff0f5", "lawngreen": "7cfc00",
    "lemonchiffon": "fffacd", "lightblue": "add8e6", "lightcoral": "f08080", "lightcyan": "e0ffff",
    "lightgoldenrodyellow": "fafad2", "lightgray": "d3d3d3", "lightgreen": "90ee90", "lightgrey": "d3d3d3",
    "lightpink": "ffb6c1", "lightsalmon": "ffa07a", "lightseagreen": "20b2aa", "lightskyblue": "87cefa",
    "lightslategray": "778899", "lightslategrey": "778899", "lightsteelblue": "b0c4de", "lightyellow": "ffffe0",
    "lime": "00ff00", "limegreen": "32cd32", "linen": "faf0e6", "magenta": "ff00ff", "maroon": "800000",
    "mediumaquamarine": "66cdaa", "mediumblue": "0000cd", "mediumorchid": "ba55d3", "mediumpurple": "9370db",
    "mediumseagreen": "3cb371", "mediumslateblue": "7b68ee", "mediumspringgreen": "00fa9a",
    "mediumturquoise": "48d1cc", "mediumvioletred": "c71585", "midnightblue": "191970", "mintcream": "f5fffa",
    "mistyrose": "ffe4e1", "moccasin": "ffe4b5", "navajowhite": "ffdead", "navy": "000080", "oldlace": "fdf5e6",
    "olive": "808000", "olivedrab": "6b8e23", "orange": "ffa500", "orangered": "ff4500", "orchid": "da70d6",
    "palegoldenrod": "eee8aa", "palegreen": "98fb98", "paleturquoise": "afeeee", "palevioletred": "db7093",
    "papayawhip": "ffefd5", "peachpuff": "ffdab9", "peru": "cd853f", "pink": "ffc0cb", "plum": "dda0dd",
    "powderblue": "b0e0e6", "purple": "800080", "rebeccapurple": "663399", "red": "ff0000", "rosybrown": "bc8f8f",
    "royalblue": "4169e1", "saddlebrown": "8b4513", "salmon": "fa8072", "sandybrown": "f4a460", "seagreen": "2e8b57",
    "seashell": "fff5ee", "sienna": "a0522d", "silver": "c0c0c0", "skyblue": "87ceeb", "slateblue": "6a5acd",
    "slategray": "708090", "slategrey": "708090", "snow": "fffafa", "springgreen": "00ff7f", "steelblue": "4682b4",
    "tan": "d2b48c", "teal": "008080", "thistle": "d8bfd8", "tomato": "ff6347", "turquoise": "40e0d0",
    "violet": "ee82ee", "wheat": "f5deb3", "white": "ffffff", "whitesmoke": "f5f5f5", "yellow": "ffff00",
    "yellowgreen": "9acd32",
}


class Color:
    __slots__ = ("r", "g", "b", "a")

    def __init__(self, r, g, b, a=1.0):
        self.r, self.g, self.b, self.a = r, g, b, a   # r,g,b in 0..1 (sRGB, gamma-encoded)

    def hex(self):
        return "#" + "".join(f"{max(0, min(255, round(c * 255))):02x}" for c in (self.r, self.g, self.b))

    def over(self, bg):
        a = self.a
        return Color(self.r * a + bg.r * (1 - a), self.g * a + bg.g * (1 - a), self.b * a + bg.b * (1 - a), 1.0)


def _num(tok, scale=1.0, pct_scale=None):
    tok = tok.strip()
    if tok.endswith("%"):
        return float(tok[:-1]) / 100.0 * (pct_scale if pct_scale is not None else scale)
    if tok in ("none", ""):
        return 0.0
    return float(tok) * scale


def _hue(tok):
    tok = tok.strip().lower()
    for unit, f in (("deg", 1), ("grad", 0.9), ("rad", 180 / math.pi), ("turn", 360)):
        if tok.endswith(unit):
            return float(tok[: -len(unit)]) * f
    return float(tok) if tok not in ("none", "") else 0.0


def _split(args):
    args = args.replace(",", " ").replace("/", " / ")
    parts = args.split()
    alpha = None
    if "/" in parts:
        i = parts.index("/")
        alpha = parts[i + 1] if i + 1 < len(parts) else None
        parts = parts[:i]
    elif len(parts) == 4:
        alpha = parts[3]
        parts = parts[:3]
    a = _num(alpha, 1.0) if alpha is not None else 1.0
    return parts, a


def _lin_to_srgb(c):
    c = max(0.0, min(1.0, c))
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def _oklab_to_srgb(L, a, b):
    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    bl = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
    return _lin_to_srgb(r), _lin_to_srgb(g), _lin_to_srgb(bl)


def parse_color(s):
    if s is None:
        return None
    s = s.strip().lower().rstrip(";").replace("!important", "").strip()
    if s in NAMED:
        s = "#" + NAMED[s]
    if s == "transparent":
        return Color(0, 0, 0, 0)
    m = re.fullmatch(r"#([0-9a-f]{3,8})", s)
    if m:
        h = m.group(1)
        if len(h) in (3, 4):
            h = "".join(c * 2 for c in h)
        if len(h) not in (6, 8):
            return None
        r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
        a = int(h[6:8], 16) / 255 if len(h) == 8 else 1.0
        return Color(r, g, b, a)
    m = re.fullmatch(r"(rgba?|hsla?|oklch|oklab)\((.*)\)", s)
    if not m:
        return None
    fn, args = m.group(1), m.group(2)
    try:
        parts, a = _split(args)
        if fn.startswith("rgb"):
            r, g, b = (_num(p, 1 / 255, 1.0) if not p.endswith("%") else _num(p, 1.0) for p in parts)
            return Color(r, g, b, a)
        if fn.startswith("hsl"):
            h = _hue(parts[0]) / 360.0
            sat = _num(parts[1], 0.01, 1.0)
            lig = _num(parts[2], 0.01, 1.0)
            r, g, b = colorsys.hls_to_rgb(h % 1.0, lig, sat)
            return Color(r, g, b, a)
        if fn == "oklch":
            L = _num(parts[0], 1.0, 1.0)
            C = _num(parts[1], 1.0, 0.4)
            H = math.radians(_hue(parts[2]))
            r, g, b = _oklab_to_srgb(L, C * math.cos(H), C * math.sin(H))
            return Color(r, g, b, a)
        if fn == "oklab":
            L = _num(parts[0], 1.0, 1.0)
            A = _num(parts[1], 1.0, 0.4)
            B = _num(parts[2], 1.0, 0.4)
            r, g, b = _oklab_to_srgb(L, A, B)
            return Color(r, g, b, a)
    except (ValueError, IndexError):
        return None
    return None


def luminance(c):
    def ch(v):
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(c.r) + 0.7152 * ch(c.g) + 0.0722 * ch(c.b)


def ratio(fg, bg):
    white = Color(1, 1, 1)
    if bg.a < 1:
        bg = bg.over(white)
    if fg.a < 1:
        fg = fg.over(bg)
    l1, l2 = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def suggest(fg, bg, target, change="fg"):
    """Closest colour with the same hue and saturation (HSL) that reaches the target.
    change="fg": adjust the text colour (darker or lighter, whichever is closer).
    change="bg": adjust the background, moving it away from the text (lighter if it is the lighter one)."""
    if bg.a < 1:
        bg = bg.over(Color(1, 1, 1))
    if fg.a < 1:
        if change == "bg":
            return None  # a translucent text colour changes with the background: fix the text instead
        fg = fg.over(bg)
    if change == "bg":
        base, other = bg, fg
        directions = (1,) if luminance(bg) >= luminance(fg) else (-1,)
    else:
        base, other = fg, bg
        directions = (-1, 1)
    h, l, s = colorsys.rgb_to_hls(base.r, base.g, base.b)
    best = None
    for direction in directions:
        lig = l
        for _ in range(1001):
            lig += direction * 0.001
            if not 0 <= lig <= 1:
                break
            cand = parse_color(Color(*colorsys.hls_to_rgb(h, lig, s)).hex())  # snap to 8-bit
            if ratio(cand, other) >= target:
                dist = abs(lig - l)
                if best is None or dist < best[0]:
                    best = (dist, cand)
                break
    return best[1] if best else None


def verdicts(r):
    return {"AA text 4.5": r >= 4.5, "AA large 3": r >= 3, "UI parts 3": r >= 3, "AAA text 7": r >= 7, "AAA large 4.5": r >= 4.5}


# ------------------------------------------------------------------------- scan mode
STYLE_FILES = {".css", ".scss", ".sass", ".less"}
EMBED_FILES = {".html", ".htm", ".vue", ".svelte", ".astro", ".php", ".erb", ".hbs", ".njk", ".liquid", ".twig"}
SKIP = {"node_modules", ".git", "dist", "build", ".next", ".nuxt", "out", "coverage", "vendor", ".svelte-kit", ".output", ".cache"}


def css_sources(root):
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP and not d.startswith(".")]
        for fn in fns:
            p = Path(dp) / fn
            ext = p.suffix.lower()
            if ext in STYLE_FILES and ".min." not in fn:
                try:
                    yield p, p.read_text(encoding="utf-8", errors="ignore"), 0
                except OSError:
                    pass
            elif ext in EMBED_FILES:
                try:
                    t = p.read_text(encoding="utf-8", errors="ignore")
                except OSError:
                    continue
                for m in re.finditer(r"<style\b[^>]*>(.*?)</style>", t, re.S | re.I):
                    yield p, m.group(1), t.count("\n", 0, m.start(1))


def strip_comments(css):
    css = re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group(0)), css, flags=re.S)
    return re.sub(r"(?m)(^|[^:])//[^\n]*", lambda m: m.group(1) + " " * (len(m.group(0)) - len(m.group(1))), css)


def resolve(value, variables, depth=0):
    if value is None or depth > 10:
        return value
    def rep(m):
        name, fallback = m.group(1), m.group(2)
        v = variables.get(name)
        if v is None and fallback is not None:
            v = fallback
        return resolve(v, variables, depth + 1) if v is not None else m.group(0)
    return re.sub(r"var\(\s*(--[\w-]+)\s*(?:,\s*([^()]*(?:\([^()]*\))?[^()]*))?\)", rep, value).strip()


def scss_vars(css, variables):
    for m in re.finditer(r"(?m)^\s*\$([\w-]+)\s*:\s*([^;]+);", css):
        variables["$" + m.group(1)] = m.group(2).strip()


def scan(root, target):
    sources = list(css_sources(root))
    variables = {}
    for _, css, _ in sources:
        css = strip_comments(css)
        for m in re.finditer(r"(--[\w-]+)\s*:\s*([^;{}]+)", css):
            variables.setdefault(m.group(1), m.group(2).strip())   # first definition wins (usually :root light theme)
        scss_vars(css, variables)
    results = []
    for path, css, line_off in sources:
        css = strip_comments(css)
        for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", css):
            selector, body = m.group(1).strip(), m.group(2)
            decl = {}
            for d in re.finditer(r"(?:^|;)\s*([\w-]+)\s*:\s*([^;]+)", body):
                decl[d.group(1).lower()] = d.group(2).strip()
            fg_raw = decl.get("color")
            bg_raw = decl.get("background-color") or decl.get("background")
            if not fg_raw or not bg_raw:
                continue
            fg_v = resolve(fg_raw, variables)
            bg_v = resolve(bg_raw, variables)
            if bg_v and "$" in bg_v:
                bg_v = variables.get(bg_v.strip(), bg_v)
            if fg_v and "$" in fg_v:
                fg_v = variables.get(fg_v.strip(), fg_v)
            if bg_v and re.search(r"gradient|url\(", bg_v):
                continue
            if bg_v and not parse_color(bg_v):
                tok = re.search(r"#[0-9a-fA-F]{3,8}\b|(rgba?|hsla?|oklch|oklab)\([^)]*\)|\b[a-z]+\b", bg_v)
                bg_v = tok.group(0) if tok else bg_v
            fg, bg = parse_color(fg_v), parse_color(bg_v)
            if not fg or not bg or (fg.a == 0 or bg.a == 0):
                continue
            r = ratio(fg, bg)
            line = line_off + css.count("\n", 0, m.start(2)) + 1
            sel = " ".join(selector.split())[-90:]
            results.append({"file": str(path.relative_to(root)), "line": line, "selector": sel, "color": fg_raw,
                            "background": bg_raw, "ratio": round(r, 2), "pass": r >= target,
                            "suggest": (suggest(fg, bg, target).hex() if r < target and suggest(fg, bg, target) else None),
                            "suggest_background": (suggest(fg, bg, target, "bg").hex() if r < target and suggest(fg, bg, target, "bg") else None)})
    return results, len(sources)


def main():
    ap = argparse.ArgumentParser(description="WCAG contrast checker")
    ap.add_argument("colors", nargs="*", help="foreground background pairs")
    ap.add_argument("--scan", metavar="DIR", help="scan CSS in a folder")
    ap.add_argument("--target", type=float, default=4.5, help="ratio to require (default 4.5; use 3 for large text/UI)")
    ap.add_argument("--suggest", action="store_true", help="suggest the closest passing foreground colour")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    failed = False
    if args.scan:
        root = Path(args.scan).resolve()
        res, nsrc = scan(root, args.target)
        bad = [r for r in res if not r["pass"]]
        failed = bool(bad)
        if args.json:
            print(json.dumps({"sources": nsrc, "pairs_checked": len(res), "failing": bad}, indent=2))
        else:
            print(f"# Contrast scan: {root}")
            print(f"Style sources: {nsrc} · rules with colour + background: {len(res)} · failing {args.target}:1: {len(bad)}")
            for r in sorted(bad, key=lambda x: x["ratio"]):
                opts = ([f"text {r['suggest']}"] if r["suggest"] else []) + ([f"background {r['suggest_background']}"] if r.get("suggest_background") else [])
                sug = f" → try {' or '.join(opts)}" if opts else ""
                print(f"- `{r['file']}:{r['line']}` {r['selector']}: {r['color']} on {r['background']} = {r['ratio']}:1{sug}")
            print("Limits: no inherited/layered backgrounds, images, gradients, dark-mode or utility classes. "
                  "Check computed colours with browser/a11y-quick-audit.js.")
    if args.colors:
        if len(args.colors) % 2:
            sys.exit("give colours in foreground/background pairs")
        out = []
        for fg_s, bg_s in zip(args.colors[::2], args.colors[1::2]):
            fg, bg = parse_color(fg_s), parse_color(bg_s)
            if not fg or not bg:
                sys.exit(f"can't parse colour: {fg_s if not fg else bg_s}")
            r = ratio(fg, bg)
            v = verdicts(r)
            item = {"foreground": fg_s, "background": bg_s, "ratio": round(r, 2), **v}
            if args.suggest and r < args.target:
                s = suggest(fg, bg, args.target)
                item["suggest"] = s.hex() if s else None
                if s:
                    item["suggest_ratio"] = round(ratio(s, bg), 2)
                b = suggest(fg, bg, args.target, "bg")
                item["suggest_background"] = b.hex() if b else None
                if b:
                    item["suggest_background_ratio"] = round(ratio(fg, b), 2)
            if r < args.target:
                failed = True
            out.append(item)
        if args.json:
            print(json.dumps(out, indent=2))
        else:
            for it in out:
                marks = "  ".join(f"{k} {'✓' if it[k] else '✗'}" for k in verdicts(0))
                print(f"{it['foreground']} on {it['background']}: {it['ratio']}:1  {marks}")
                if it.get("suggest"):
                    print(f"  text colour for {args.target}:1 → {it['suggest']} ({it['suggest_ratio']}:1)")
                if it.get("suggest_background"):
                    print(f"  or background for {args.target}:1 → {it['suggest_background']} ({it['suggest_background_ratio']}:1)")
                if args.suggest and it["ratio"] < args.target and not it.get("suggest") and not it.get("suggest_background"):
                    print("  no colour with the same hue reaches the target; pick a different colour pair")
    if not args.scan and not args.colors:
        ap.print_help()
        sys.exit(2)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
