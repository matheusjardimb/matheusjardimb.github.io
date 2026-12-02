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
check: fmt-check conflicts big-files

# Serve the repo locally (the v2 draft needs a server: it uses /-rooted paths)
serve port=port:
    @echo "current site: http://localhost:{{port}}/"
    @echo "v2 draft:     http://localhost:{{port}}/v2/"
    @echo "avatar test:  http://localhost:{{port}}/test/"
    python3 -m http.server {{port}}

# Format every file with prettier
fmt:
    npm run --silent format

# Check formatting without writing (what CI runs)
fmt-check:
    npm run --silent format:check

# Fail if any tracked file has leftover merge-conflict markers (mirrors the CI check)
conflicts:
    @! git grep -nE '^(<{7}|>{7})( |$)' -- . || { echo "Merge-conflict markers found above."; exit 1; }
    @echo "No merge-conflict markers."

# Rebuild the avatar frames from the raw photos, kept outside the repo (needs python3 + Pillow + numpy)
avatar photos out="assets/images/avatar":
    python3 scripts/avatar.py {{photos}} {{out}}

# Screenshot a page at desktop and mobile sizes (needs `just serve` running)
shot path="v2/" port=port:
    google-chrome --headless=new --hide-scrollbars --window-size=1440,1000 --virtual-time-budget=4000 --screenshot=shot-desktop.png http://localhost:{{port}}/{{path}}
    google-chrome --headless=new --hide-scrollbars --window-size=390,1700 --virtual-time-budget=4000 --screenshot=shot-mobile.png http://localhost:{{port}}/{{path}}

# Promote the v2 draft to the live homepage (keeps a backup of the old one)
promote:
    cp index.html index.old.html
    cp v2/index.html index.html
    @echo "v2 is now index.html (old page saved as index.old.html)"

# Fail if the branch history has files GitHub would reject (> 100 MB)
big-files:
    #!/usr/bin/env sh
    big=$(git rev-list --objects HEAD | git cat-file --batch-check='%(objecttype) %(objectname) %(objectsize) %(rest)' \
      | awk '$1 == "blob" && $3 > 100*1024*1024 { printf "  %.0f MB  %s\n", $3/1024/1024, $4 }')
    if [ -n "$big" ]; then
      echo "Files over GitHub's 100 MB limit in this branch's history:"; echo "$big"; exit 1
    fi
    echo "No files over 100 MB."
