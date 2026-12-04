#!/usr/bin/env sh
# Stamp the "last updated" dates of a site build from git history, so nobody
# has to remember to bump them by hand.
#
#   sitemap.xml  <lastmod>      date of the last commit that changed index.html or pt/index.html
#   humans.txt   Last update:   date of the last commit that changed anything in the site
#   .well-known/security.txt  Expires:  one year after the build (RFC 9116 asks for under a year)
#
# Usage: scripts/stamp_dates.sh <source_dir> <build_dir>
#   source_dir  the tracked folder git history is read from (site)
#   build_dir   the copy that gets published and is edited in place (_site)
#
# Needs full history (actions/checkout with fetch-depth: 0).
set -eu

src=${1:?usage: stamp_dates.sh <source_dir> <build_dir>}
out=${2:?usage: stamp_dates.sh <source_dir> <build_dir>}

page=$(git log -1 --format=%cs -- "$src/index.html" "$src/pt/index.html")
site=$(git log -1 --format=%cs -- "$src")
if [ -z "$page" ] || [ -z "$site" ]; then
  echo "No commits found for $src/ (shallow clone, or not committed yet?)" >&2
  exit 1
fi

sed -i "s|<lastmod>[^<]*</lastmod>|<lastmod>$page</lastmod>|" "$out/sitemap.xml"
sed -i "s|^Last update: .*|Last update: $(echo "$site" | tr - /)|" "$out/humans.txt"
expires=$(python3 -c 'from datetime import date, timedelta; print(date.today() + timedelta(days=364))')
sed -i "s|^Expires: .*|Expires: ${expires}T00:00:00.000Z|" "$out/.well-known/security.txt"

# Fail loudly if a file stopped matching, instead of publishing a stale date.
[ "$(grep -c "<lastmod>$page</lastmod>" "$out/sitemap.xml")" -eq 2 ]
grep -q "^Last update: $(echo "$site" | tr - /)" "$out/humans.txt"
grep -q "^Expires: ${expires}T" "$out/.well-known/security.txt"
echo "Stamped sitemap.xml lastmod=$page, humans.txt last update=$site, security.txt expires=$expires"
