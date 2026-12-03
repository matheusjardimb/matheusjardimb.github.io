#!/usr/bin/env python3
"""Check (or fix) the fallback text in site/index.html's live date spans.

The page's JS overwrites these spans on load; the text inside them is what
no-JS visitors and crawlers see. This recomputes each value exactly like the
JS does and fails if the fallback is more than MAX_LAG months behind.

  <span data-since="2024-02">2 yrs 11 mos</span>   inclusive months, "x yrs y mos"
  <span data-years-since="2010-05">16</span>       full years

Usage: check_dates.py [--fix] [file]   (stdlib only)
"""

import re
import sys
from datetime import date
from pathlib import Path

MAX_LAG = 3  # months a fallback may trail today before the check fails

SPAN = re.compile(
    # Prettier may wrap the tag, so allow whitespace around the attribute and ">".
    r'(<span\s+data-(?P<kind>since|years-since)="(?P<y>\d{4})-(?P<m>\d{2})"\s*>)'
    r"(?P<text>[^<]*)"
    r"(?=</span)"
)


def months_between(y, m, today):
    return (today.year - y) * 12 + today.month - m


def plural(n, unit):
    return f"{n} {unit}{'s' if n > 1 else ''}"


def value(kind, y, m, today):
    """What the page's JS shows on `today`."""
    if kind == "years-since":
        return str(months_between(y, m, today) // 12)
    months = months_between(y, m, today) + 1
    yrs, mos = divmod(months, 12)
    return " ".join(p for p in (yrs and plural(yrs, "yr"), mos and plural(mos, "mo")) if p)


def months_ago(today, k):
    idx = today.year * 12 + today.month - 1 - k
    return date(idx // 12, idx % 12 + 1, 1)


def main():
    args = sys.argv[1:]
    fix = "--fix" in args
    paths = [a for a in args if a != "--fix"]
    path = paths[0] if paths else "site/index.html"
    today = date.today()

    html = Path(path).read_text(encoding="utf-8")
    stale = []

    def check(match):
        kind, y, m = match["kind"], int(match["y"]), int(match["m"])
        text = match["text"].strip()
        current = value(kind, y, m, today)
        accepted = {value(kind, y, m, months_ago(today, k)) for k in range(MAX_LAG + 1)}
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
        sys.exit(1)
    else:
        print(f"Fallback dates are current ({count} checked).")


if __name__ == "__main__":
    main()
