#!/usr/bin/env python3
"""Check (or fix) the fallback text in the pages' live date spans.

The page's JS overwrites these spans on load; the text inside them is what
no-JS visitors and crawlers see. This recomputes each value exactly like the
JS does and fails if the fallback is more than MAX_LAG months behind.

  <span data-since="2024-02">2 yrs 11 mos</span>   inclusive months, "x yrs y mos"
  <span data-years-since="2010-05">16</span>       full years

The units follow the page's <html lang>: "yrs/mos" in English, "anos/meses"
in Portuguese (site/pt/).

Usage: check_dates.py [--fix] [file ...]   (stdlib only; default: both pages)
"""

import re
import sys
from datetime import date
from pathlib import Path

MAX_LAG = 3  # months a fallback may trail today before the check fails
DEFAULT_PATHS = ["site/index.html", "site/pt/index.html"]

# Same wording as the page's JS (T.yr / T.mo).
UNITS = {
    "en": (lambda n: f"{n} yr{'s' if n > 1 else ''}", lambda n: f"{n} mo{'s' if n > 1 else ''}"),
    "pt-BR": (
        lambda n: f"{n} ano{'s' if n > 1 else ''}",
        lambda n: f"{n} {'meses' if n > 1 else 'mês'}",
    ),
}
LANG = re.compile(r'<html\s+lang="([^"]+)"')

SPAN = re.compile(
    # Prettier may wrap the tag, so allow whitespace around the attribute and ">".
    r'(<span\s+data-(?P<kind>since|years-since)="(?P<y>\d{4})-(?P<m>\d{2})"\s*>)'
    r"(?P<text>[^<]*)"
    r"(?=</span)"
)


def months_between(y, m, today):
    return (today.year - y) * 12 + today.month - m


def value(kind, y, m, today, lang):
    """What the page's JS shows on `today`."""
    if kind == "years-since":
        return str(months_between(y, m, today) // 12)
    months = months_between(y, m, today) + 1
    yrs, mos = divmod(months, 12)
    yr, mo = UNITS[lang]
    return " ".join(p for p in (yrs and yr(yrs), mos and mo(mos)) if p)


def months_ago(today, k):
    idx = today.year * 12 + today.month - 1 - k
    return date(idx // 12, idx % 12 + 1, 1)


def main():
    args = sys.argv[1:]
    fix = "--fix" in args
    paths = [a for a in args if a != "--fix"] or DEFAULT_PATHS
    failed = False
    for path in paths:
        failed |= process(path, fix)
    if failed:
        sys.exit(1)


def process(path, fix):
    """Check or fix one page; True if its fallbacks are stale."""
    today = date.today()
    html = Path(path).read_text(encoding="utf-8")
    lang_match = LANG.search(html)
    lang = lang_match[1] if lang_match else "en"
    if lang not in UNITS:
        sys.exit(f"{path}: no date wording for lang={lang!r}")
    stale = []

    def check(match):
        kind, y, m = match["kind"], int(match["y"]), int(match["m"])
        text = match["text"].strip()
        current = value(kind, y, m, today, lang)
        accepted = {value(kind, y, m, months_ago(today, k), lang) for k in range(MAX_LAG + 1)}
        if text not in accepted:
            stale.append(f'  data-{kind}="{y}-{m:02d}": "{text}", expected "{current}"')
        return match[1] + current if fix else match[0]

    new_html, count = SPAN.subn(check, html)
    if count == 0:
        sys.exit(f"{path}: no data-since / data-years-since spans found")

    if fix:
        if new_html != html:
            Path(path).write_text(new_html, encoding="utf-8")
            print(f"Updated the fallback dates in {path}.")
        else:
            print(f"Fallback dates in {path} are already current.")
    elif stale:
        print(f"Fallback dates in {path} are more than {MAX_LAG} months old:")
        print("\n".join(stale))
        print("Run `just dates` to update them.")
        return True
    else:
        print(f"Fallback dates in {path} are current ({count} checked).")
    return False


if __name__ == "__main__":
    main()
