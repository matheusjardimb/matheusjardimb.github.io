# Useful commands for this site. Run `just` to list them.

port := "8000"

# List available recipes
default:
    @just --list

# Install dev dependencies and enable the git hooks
setup: && hooks
    npm ci

# Enable the git hooks in .githooks (pre-commit: format check; pre-push: just check)
hooks:
    git config core.hooksPath .githooks
    @echo "git hooks enabled from .githooks/"

# Disable the git hooks
unhooks:
    git config --unset core.hooksPath
    @echo "git hooks disabled"

# Everything CI checks, plus what GitHub would reject. Runs on pre-push.
check: fmt-check html-check py-check conflicts big-files

# Report whether the no-JS fallback dates in site/index.html and site/pt/index.html are more than 3 months old.
# Not part of `check`: `just build` stamps current values into what gets published, so stale
# ones in site/ never reach visitors and shouldn't fail CI or block a deploy.
dates-check:
    python3 scripts/check_dates.py

# Rewrite the no-JS fallback dates in both pages to today's values
dates:
    python3 scripts/check_dates.py --fix

# Build the deployable copy of site/ into _site/: dates stamped from git (what the deploy workflow publishes)
build:
    rm -rf _site && cp -r site _site
    scripts/stamp_dates.sh site _site
    python3 scripts/check_dates.py --fix _site/index.html _site/pt/index.html

# Serve site/ locally (needed: pages use /-rooted asset paths)
serve port=port:
    @echo "site: http://localhost:{{port}}/"
    python3 -m http.server {{port}} --directory site

# Format every file with prettier
fmt:
    npm run --silent format

# Check formatting without writing (what CI runs)
fmt-check:
    npm run --silent format:check

# Validate the HTML with html-validate (what CI runs)
html-check:
    npm run --silent lint:html

# Lint and format-check the Python scripts with ruff (needs uv)
py-check:
    uvx ruff check scripts/
    uvx ruff format --check scripts/

# Fix lint issues and format the Python scripts with ruff (needs uv)
py-fmt:
    uvx ruff check --fix scripts/
    uvx ruff format scripts/

# Check every link in site/ with lychee (needs lychee; CI also runs this weekly). Own-domain links are checked against site/.
links:
    lychee --config lychee.toml --root-dir "$PWD/site" --remap "https://matheusjardimb\.com/(.*) file://$PWD/site/\$1" site

# Check that each SHA-pinned action in .github/workflows matches the tag in its comment (needs network; CI runs it)
pins:
    python3 scripts/check_action_pins.py

# Fail if any tracked file has leftover merge-conflict markers (mirrors the CI check)
conflicts:
    @! git grep -nE '^(<{7}|>{7})( |$)' -- . || { echo "Merge-conflict markers found above."; exit 1; }
    @echo "No merge-conflict markers."

# Rebuild the avatar frames from the raw photos, kept outside the repo (needs uv: it installs Pillow + numpy)
avatar photos out="site/assets/images/avatar":
    uv run scripts/avatar.py {{photos}} {{out}}

# Record the README demo GIF (.github/avatar.gif) from the real page (needs uv; first run: uvx playwright install chromium)
avatar-gif:
    uv run scripts/avatar_gif.py

# Screenshot a page at desktop and mobile sizes (needs `just serve` running)
shot path="" port=port:
    google-chrome --headless=new --hide-scrollbars --window-size=1440,1000 --virtual-time-budget=4000 --screenshot=shot-desktop.png http://localhost:{{port}}/{{path}}
    google-chrome --headless=new --hide-scrollbars --window-size=390,1700 --virtual-time-budget=4000 --screenshot=shot-mobile.png http://localhost:{{port}}/{{path}}

# Rebuild the social preview card (site/assets/images/og-card.jpg) from scripts/og-card.html (needs uv for Pillow)
og:
    #!/usr/bin/env sh
    set -eu
    tmp=$(mktemp -d)
    trap 'rm -rf "$tmp"' EXIT
    google-chrome --headless=new --hide-scrollbars --window-size=1200,630 --virtual-time-budget=3000 --screenshot="$tmp/og.png" "file://$PWD/scripts/og-card.html"
    # JPEG q85: ~50 KB instead of ~220 KB as PNG, no visible difference on a photo
    uv run --quiet --with pillow python -c "from PIL import Image; Image.open('$tmp/og.png').convert('RGB').save('site/assets/images/og-card.jpg', quality=85, optimize=True, progressive=True)"

# Fail if the branch history has files GitHub would reject (> 100 MB)
big-files:
    #!/usr/bin/env sh
    big=$(git rev-list --objects HEAD | git cat-file --batch-check='%(objecttype) %(objectname) %(objectsize) %(rest)' \
      | awk '$1 == "blob" && $3 > 100*1024*1024 { printf "  %.0f MB  %s\n", $3/1024/1024, $4 }')
    if [ -n "$big" ]; then
      echo "Files over GitHub's 100 MB limit in this branch's history:"; echo "$big"; exit 1
    fi
    echo "No files over 100 MB."

# Rebuild favicon.ico and the PNG icons from site/assets/images/favicon.svg (needs python3 + cairosvg + Pillow)
favicon:
    python3 scripts/favicon.py
