#!/usr/bin/env python3
"""Dependency and asset licence check.

Reads, without network access:
  - npm/yarn/pnpm projects: installed node_modules/**/package.json (best), or package-lock.json v2/v3;
  - Python: installed packages in a project virtualenv (.venv/venv/env: *.dist-info/METADATA);
  - PHP: composer.lock;
  - Rust/Go/Swift/CocoaPods/Flutter: lists what it can't read and the tool to use instead;
  - font files and whether a licence file sits next to them.
Classifies each licence: permissive, weak copyleft, strong copyleft, network copyleft (AGPL),
source-available (SSPL, BUSL, Elastic, Commons Clause…), non-commercial, unknown/missing.

Usage:
  python3 license_scan.py <repo> [--json] [--include-dev] [--notices THIRD_PARTY_NOTICES.md] [--fail-on never]
Exit status 1 if a production dependency is network/strong copyleft, source-available, non-commercial
or has no licence (override with --fail-on never). Needs Python 3.8+ (standard library only).
It reads the licence the package *declares*; check unusual cases by reading the package's LICENSE file.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

PERMISSIVE = {
    "MIT", "MIT-0", "ISC", "BSD-2-CLAUSE", "BSD-3-CLAUSE", "BSD-3-CLAUSE-CLEAR", "0BSD", "APACHE-2.0", "APACHE 2.0",
    "ZLIB", "UNLICENSE", "CC0-1.0", "WTFPL", "PYTHON-2.0", "PSF-2.0", "BSL-1.0", "BLUEOAK-1.0.0", "X11", "CC-BY-3.0",
    "CC-BY-4.0", "OFL-1.1", "UPL-1.0", "ARTISTIC-2.0", "POSTGRESQL", "NCSA", "AFL-2.1", "AFL-3.0", "UNICODE-DFS-2016",
    "UNICODE-3.0", "W3C", "HPND", "PUBLIC DOMAIN", "MPL-2.0-NO-COPYLEFT-EXCEPTION", "ZPL-2.1", "BSD", "APACHE",
    "APACHE LICENSE 2.0", "APACHE SOFTWARE LICENSE", "MIT LICENSE", "BSD LICENSE", "ISC LICENSE",
}
WEAK = {"LGPL-2.0", "LGPL-2.1", "LGPL-3.0", "LGPL-2.0-ONLY", "LGPL-2.1-ONLY", "LGPL-3.0-ONLY", "LGPL-2.1-OR-LATER",
        "LGPL-3.0-OR-LATER", "LGPL-2.0-OR-LATER", "MPL-1.1", "MPL-2.0", "EPL-1.0", "EPL-2.0", "CDDL-1.0", "CDDL-1.1",
        "CPL-1.0", "MS-RL", "OSL-3.0", "EUPL-1.1", "EUPL-1.2", "CC-BY-SA-3.0", "CC-BY-SA-4.0", "LGPL"}
STRONG = {"GPL-2.0", "GPL-3.0", "GPL-2.0-ONLY", "GPL-3.0-ONLY", "GPL-2.0-OR-LATER", "GPL-3.0-OR-LATER", "GPL",
          "GPL-2.0+", "GPL-3.0+", "GPLV2", "GPLV3"}
NETWORK = {"AGPL-3.0", "AGPL-3.0-ONLY", "AGPL-3.0-OR-LATER", "AGPL", "AGPLV3", "OSL-3.0-NETWORK"}
SOURCE_AVAILABLE = {"SSPL-1.0", "BUSL-1.1", "BSL-1.1", "ELASTIC-2.0", "ELV2", "COMMONS-CLAUSE", "POLYFORM-SHIELD-1.0.0",
                    "POLYFORM-SMALL-BUSINESS-1.0.0", "FSL-1.0-MIT", "FSL-1.1-MIT", "FSL-1.1-APACHE-2.0", "CONFLUENT-COMMUNITY-1.0",
                    "REDIS-SOURCE-AVAILABLE", "RSAL"}
NONCOMMERCIAL = {"CC-BY-NC-4.0", "CC-BY-NC-3.0", "CC-BY-NC-SA-4.0", "CC-BY-NC-ND-4.0", "POLYFORM-NONCOMMERCIAL-1.0.0",
                 "CC-BY-NC", "CC-BY-NC-SA", "CC-BY-ND-4.0"}
RANK = {"permissive": 0, "weak-copyleft": 1, "unknown": 2, "strong-copyleft": 3, "source-available": 4,
        "network-copyleft": 5, "non-commercial": 6, "none": 7}
FAILING = {"strong-copyleft", "network-copyleft", "source-available", "non-commercial", "none", "unknown"}
NOTES = {
    "weak-copyleft": "Changes to the library itself must be shared under its licence when distributed; LGPL needs relinking (hard for static iOS apps).",
    "strong-copyleft": "Distributing software that includes it (apps, desktop, downloadable code, browser JS) requires offering the combined work under the GPL with source. Fine only server-side and not distributed.",
    "network-copyleft": "AGPL: users interacting over a network must be offered the source of the (modified) program. Risky in closed SaaS: replace, isolate unmodified, or buy a commercial licence.",
    "source-available": "Not open source: restricts hosting/competing use. Read the terms against the business model.",
    "non-commercial": "Can't be used in a commercial product.",
    "none": "No licence declared: all rights reserved. Ask the author, read the repo, or replace.",
    "unknown": "Licence string not recognised: read the package's LICENSE file and classify it by hand.",
}
LICENSE_FILES = re.compile(r"^(licen[cs]e|copying|notice|ofl|unlicense)(\.|-|$)", re.I)
FONT_EXTS = {".woff", ".woff2", ".ttf", ".otf", ".eot"}
SKIP = {".git", "dist", "build", ".next", "out", "coverage", ".svelte-kit", ".turbo", ".vercel", ".cache"}


def norm(lic):
    if lic is None:
        return None
    if isinstance(lic, dict):
        lic = lic.get("type") or lic.get("name")
    if isinstance(lic, list):
        parts = [norm(x) for x in lic if norm(x)]
        return " OR ".join(parts) if parts else None
    lic = str(lic).strip()
    return lic or None


def classify_one(tok):
    t = tok.strip().strip("()").upper().replace(" ", "-") if tok else ""
    t2 = t.replace("-", " ")
    if not t or t in {"UNLICENSED", "NONE", "NOASSERTION", "UNKNOWN"}:
        return "none"
    if t.startswith("SEE-LICENSE-IN") or t.startswith("SEE LICENSE IN") or t == "CUSTOM" or t.startswith("LICENSEREF"):
        return "unknown"
    if t in NETWORK or "AGPL" in t or "AFFERO" in t:
        return "network-copyleft"
    if t in NONCOMMERCIAL or "-NC" in t or "NONCOMMERCIAL" in t or "NON-COMMERCIAL" in t:
        return "non-commercial"
    if t in SOURCE_AVAILABLE or any(x in t for x in ("SSPL", "BUSL", "ELASTIC-LICENSE", "COMMONS-CLAUSE", "POLYFORM", "BUSINESS-SOURCE")):
        return "source-available"
    if t in WEAK or t.startswith("LGPL") or "LESSER" in t or t.startswith("MPL") or t.startswith("EPL") or t.startswith("EUPL") or t.startswith("CDDL") or "CC-BY-SA" in t:
        return "weak-copyleft"
    if t in STRONG or t.startswith("GPL") or ("GENERAL-PUBLIC" in t and "LESSER" not in t) or "GNU-GPL" in t:
        return "strong-copyleft"
    if t in PERMISSIVE or t2 in PERMISSIVE or any(t.startswith(x) for x in ("MIT", "BSD", "APACHE", "ISC", "CC0", "ZLIB", "PYTHON", "PSF", "UNLICENSE", "0BSD", "BLUEOAK", "OFL", "CC-BY-4", "CC-BY-3", "PUBLIC-DOMAIN")):
        return "permissive"
    return "unknown"


def classify(expr):
    """SPDX-ish expression: OR → most permissive option; AND/WITH → most restrictive."""
    if not expr:
        return "none"
    if re.match(r"\s*see licen[cs]e in|https?://", expr, re.I):
        return "unknown"
    e = expr.replace("(", " ").replace(")", " ")
    if re.search(r"\bOR\b|/", e):
        opts = [o for o in re.split(r"\bOR\b|/", e) if o.strip()]
        return min((classify(o) for o in opts), key=lambda c: RANK[c])
    if re.search(r"\bAND\b", e):
        return max((classify(o) for o in re.split(r"\bAND\b", e) if o.strip()), key=lambda c: RANK[c])
    e = re.split(r"\bWITH\b", e)[0]
    return classify_one(e.strip())


def license_text(pkg_dir):
    try:
        for f in sorted(pkg_dir.iterdir()):
            if f.is_file() and LICENSE_FILES.match(f.name):
                return f.read_text(encoding="utf-8", errors="ignore")[:20000]
    except OSError:
        pass
    return None


def npm_from_node_modules(root, dev_names):
    deps = {}
    nm = root / "node_modules"
    if not nm.is_dir():
        return deps
    for dp, dns, fns in os.walk(nm):
        dns[:] = [d for d in dns if d not in {".bin", ".cache", ".pnpm-store"} and not d.startswith(".")]
        if "package.json" in fns:
            p = Path(dp) / "package.json"
            try:
                data = json.loads(p.read_text(encoding="utf-8", errors="ignore"))
            except (OSError, ValueError):
                continue
            name, ver = data.get("name"), data.get("version")
            if not name or not ver or Path(dp) == nm:
                continue
            # only real package roots (directly under node_modules or @scope)
            parent = Path(dp).parent
            if parent.name != "node_modules" and not (parent.name.startswith("@") and parent.parent.name == "node_modules"):
                continue
            lic = norm(data.get("license") or data.get("licenses"))
            repo = data.get("repository")
            if isinstance(repo, dict):
                repo = repo.get("url")
            key = f"{name}@{ver}"
            if key not in deps:
                deps[key] = {"ecosystem": "npm", "name": name, "version": ver, "license": lic, "repository": repo or data.get("homepage"),
                             "dev": name in dev_names, "path": str(Path(dp).relative_to(root)), "_dir": Path(dp)}
    return deps


def npm_lock(root):
    lock = root / "package-lock.json"
    deps, dev = {}, set()
    if not lock.exists():
        return deps, dev
    try:
        data = json.loads(lock.read_text(encoding="utf-8", errors="ignore"))
    except ValueError:
        return deps, dev
    for path, info in (data.get("packages") or {}).items():
        if not path or "node_modules/" not in path:
            continue
        name = info.get("name") or path.rsplit("node_modules/", 1)[1]
        if info.get("dev") or info.get("devOptional"):
            dev.add(name)
        deps[f"{name}@{info.get('version')}"] = {"ecosystem": "npm", "name": name, "version": info.get("version"),
                                                  "license": norm(info.get("license")), "repository": info.get("resolved"),
                                                  "dev": bool(info.get("dev")), "path": path, "_dir": None}
    return deps, dev


def python_venv(root):
    deps = {}
    for venv in (".venv", "venv", "env", ".env"):
        base = root / venv
        if not base.is_dir():
            continue
        for meta in base.glob("lib/python*/site-packages/*.dist-info/METADATA"):
            try:
                text = meta.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            head = text.split("\n\n", 1)[0]
            name = re.search(r"(?m)^Name:\s*(.+)$", head)
            ver = re.search(r"(?m)^Version:\s*(.+)$", head)
            expr = re.search(r"(?m)^License-Expression:\s*(.+)$", head)
            lic = re.search(r"(?m)^License:\s*(.+)$", head)
            classifiers = re.findall(r"(?m)^Classifier:\s*License :: (?:OSI Approved :: )?(.+)$", head)
            value = (expr and expr.group(1)) or (classifiers and " OR ".join(c.replace(" License", "").strip() for c in classifiers)) or (lic and lic.group(1)[:80])
            if name:
                deps[f"{name.group(1).strip()}@{ver.group(1).strip() if ver else '?'}"] = {
                    "ecosystem": "pypi", "name": name.group(1).strip(), "version": ver.group(1).strip() if ver else "?",
                    "license": value, "repository": None, "dev": False, "path": str(meta.parent.relative_to(root)), "_dir": meta.parent}
    return deps


def composer(root):
    deps = {}
    lock = root / "composer.lock"
    if not lock.exists():
        return deps
    try:
        data = json.loads(lock.read_text(encoding="utf-8", errors="ignore"))
    except ValueError:
        return deps
    for section, dev in (("packages", False), ("packages-dev", True)):
        for p in data.get(section, []):
            deps[f"{p.get('name')}@{p.get('version')}"] = {"ecosystem": "composer", "name": p.get("name"), "version": p.get("version"),
                                                           "license": norm(p.get("license")), "repository": (p.get("source") or {}).get("url"),
                                                           "dev": dev, "path": "composer.lock", "_dir": root / "vendor" / str(p.get("name"))}
    return deps


def unread_ecosystems(root):
    hints = []
    checks = [
        ("Cargo.lock", "Rust: run `cargo install cargo-about && cargo about generate` or `cargo deny check licenses`"),
        ("go.sum", "Go: run `go install github.com/google/go-licenses@latest && go-licenses report ./...`"),
        ("Package.resolved", "Swift PM: use LicensePlist (`license-plist`) to generate the iOS licence screen"),
        ("Podfile.lock", "CocoaPods: use LicensePlist or the acknowledgements plist CocoaPods generates"),
        ("pubspec.lock", "Flutter: `flutter pub deps` + `showLicensePage()`; or the `flutter_oss_licenses` package"),
        ("build.gradle", "Android: `com.google.android.gms:oss-licenses-plugin` or AboutLibraries"),
        ("build.gradle.kts", "Android: `com.google.android.gms:oss-licenses-plugin` or AboutLibraries"),
        ("Gemfile.lock", "Ruby: `gem install license_finder && license_finder`"),
        ("requirements.txt", "Python without a local venv: `pip install pip-licenses && pip-licenses --format=markdown` inside the project's environment"),
        ("pyproject.toml", "Python without a local venv: `pip-licenses` inside the project's environment"),
        ("yarn.lock", "Yarn without node_modules: run `yarn install` first, or `npx license-checker-rseidelsohn --production`"),
        ("pnpm-lock.yaml", "pnpm: run `pnpm licenses list --prod`"),
    ]
    for fname, hint in checks:
        for dp, dns, fns in os.walk(root):
            dns[:] = [d for d in dns if d not in SKIP and d != "node_modules" and not d.startswith(".")]
            if fname in fns:
                hints.append((str((Path(dp) / fname).relative_to(root)), hint))
                break
    return hints


def fonts(root):
    out = {}
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP and d != "node_modules" and not d.startswith(".")]
        f = [n for n in fns if Path(n).suffix.lower() in FONT_EXTS]
        if f:
            here = Path(dp)
            lic = [n for n in fns if LICENSE_FILES.match(n)] or [n.name for n in here.parent.iterdir() if n.is_file() and LICENSE_FILES.match(n.name)]
            out[str(here.relative_to(root))] = {"files": sorted(f), "license_files": sorted(lic)}
    return out


def project_license(root):
    pj = root / "package.json"
    info = {}
    if pj.exists():
        try:
            data = json.loads(pj.read_text(encoding="utf-8", errors="ignore"))
            info["package.json"] = {"license": data.get("license"), "private": data.get("private")}
            info["_dev"] = set((data.get("devDependencies") or {}).keys())
        except ValueError:
            pass
    info["LICENSE file"] = [p.name for p in root.iterdir() if p.is_file() and LICENSE_FILES.match(p.name)]
    return info


def write_notices(path, deps):
    lines = ["# Third-party notices", "", "This product includes the following third-party software.", "",
             "| Component | Version | Licence | Source |", "|---|---|---|---|"]
    prod = sorted((d for d in deps if not d["dev"]), key=lambda d: d["name"].lower())
    for d in prod:
        lines.append(f"| {d['name']} | {d['version']} | {d['license'] or 'UNKNOWN'} | {d.get('repository') or ''} |")
    lines += ["", "## Licence texts", ""]
    for d in prod:
        text = license_text(d["_dir"]) if d.get("_dir") else None
        lines.append(f"### {d['name']} {d['version']} ({d['license'] or 'UNKNOWN'})")
        lines.append("")
        if text:
            lines.append("```")
            lines.append(text.strip())
            lines.append("```")
        else:
            lines.append(f"Licence: {d['license'] or 'UNKNOWN'}. Full text: see the package source.")
        lines.append("")
    Path(path).write_text("\n".join(lines), encoding="utf-8")
    return len(prod)


def main():
    ap = argparse.ArgumentParser(description="Dependency and font licence check")
    ap.add_argument("root")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--include-dev", action="store_true", help="also flag devDependencies (normally not distributed)")
    ap.add_argument("--notices", metavar="FILE", help="write a THIRD_PARTY_NOTICES markdown file for production dependencies")
    ap.add_argument("--fail-on", default="flagged", choices=["flagged", "never"])
    args = ap.parse_args()
    root = Path(args.root).resolve()
    if not root.is_dir():
        sys.exit(f"not a directory: {root}")

    proj = project_license(root)
    lock_deps, dev_lock = npm_lock(root)
    dev_names = dev_lock | proj.get("_dev", set())
    deps = npm_from_node_modules(root, dev_names)
    if not deps:
        deps = lock_deps
    else:  # node_modules may lack dev info: use the lockfile's flags
        for k, d in deps.items():
            if k in lock_deps:
                d["dev"] = lock_deps[k]["dev"]
    deps.update(python_venv(root))
    deps.update(composer(root))
    items = list(deps.values())
    for d in items:
        d["class"] = classify(d["license"])

    flagged = [d for d in items if d["class"] in FAILING and (args.include_dev or not d["dev"])]
    weak = [d for d in items if d["class"] == "weak-copyleft" and (args.include_dev or not d["dev"])]
    counts = {}
    for d in items:
        counts[d["class"]] = counts.get(d["class"], 0) + 1
    hints = unread_ecosystems(root)
    font_info = fonts(root)

    if args.notices:
        n = write_notices(args.notices, items)
        notice_msg = f"wrote {args.notices} ({n} production components)"
    else:
        notice_msg = None

    if args.json:
        clean = [{k: v for k, v in d.items() if not k.startswith("_")} for d in items]
        print(json.dumps({"root": str(root), "project": {k: v for k, v in proj.items() if not k.startswith("_")},
                          "counts": counts, "flagged": [{k: v for k, v in d.items() if not k.startswith("_")} for d in flagged],
                          "weak_copyleft": [{k: v for k, v in d.items() if not k.startswith("_")} for d in weak],
                          "dependencies": clean, "not_read": [{"file": f, "how": h} for f, h in hints], "fonts": font_info,
                          "notices": notice_msg}, indent=2, default=str))
    else:
        print(f"# Licence scan: {root}")
        pl = proj.get("package.json", {})
        bits = []
        if pl:
            bits.append(f"package.json license: {pl.get('license') or 'not set'}" + (" (private)" if pl.get("private") else ""))
        bits.append(f"LICENSE file: {', '.join(proj['LICENSE file']) or 'none'}")
        print("Project licence: " + "; ".join(bits))
        if pl and not pl.get("license") and not pl.get("private") and not proj["LICENSE file"]:
            print("  No licence and not private: if the code is proprietary, set \"private\": true (and \"license\": \"UNLICENSED\") so it can't be published by mistake.")
        print(f"Dependencies read: {len(items)} · " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items(), key=lambda x: RANK[x[0]])))
        if not items:
            print("No installed dependencies found to read (install them first, or see 'Not read' below).")
        by_class = {}
        for d in flagged:
            by_class.setdefault(d["class"], []).append(d)
        for cls in sorted(by_class, key=lambda c: -RANK[c]):
            print()
            print(f"## {cls} ({len(by_class[cls])})" + ("" if args.include_dev else " — production dependencies"))
            print(NOTES[cls])
            for d in sorted(by_class[cls], key=lambda x: x["name"])[:60]:
                print(f"- {d['name']}@{d['version']}: {d['license'] or 'no licence declared'}" + (" (dev)" if d["dev"] else ""))
        if weak:
            print()
            print(f"## weak-copyleft ({len(weak)}) — usually fine if unmodified and dynamically linked")
            print(NOTES["weak-copyleft"])
            for d in sorted(weak, key=lambda x: x["name"])[:40]:
                print(f"- {d['name']}@{d['version']}: {d['license']}")
        if hints:
            print()
            print("## Not read (use these tools)")
            for f, h in hints:
                print(f"- `{f}`: {h}")
        if font_info:
            print()
            print("## Fonts in the repo")
            for d, info in font_info.items():
                lic = ", ".join(info["license_files"]) or "NO LICENCE FILE"
                print(f"- `{d}/`: {len(info['files'])} files ({', '.join(info['files'][:4])}{'…' if len(info['files']) > 4 else ''}) · licence: {lic}")
            print("  Confirm each font's licence allows web/app embedding (desktop licences don't).")
        print()
        print("Attribution: permissive licences still require shipping their notices (web page/file, app 'Open-source licences' screen).")
        if notice_msg:
            print(notice_msg)
        elif items:
            print("Generate the notices file with --notices THIRD_PARTY_NOTICES.md")
    if args.fail_on == "flagged" and flagged:
        sys.exit(1)


if __name__ == "__main__":
    main()
