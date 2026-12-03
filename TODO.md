# TODO

## Features

- [ ] Add PT/EN version toggle

## 1. Broken today

- [x] Sitemap date: the date in sitemap.xml is fixed. Update it by hand after big changes, or have a just task set it.
- [x] Lighthouse workflow audits production, not the PR: drop `urls:` so `staticDistDir` is used, and add `assert:` (e.g. `preset: lighthouse:recommended` or per-category minimum scores) so it can actually fail
- [x] Fix `site.webmanifest`: empty `name`/`short_name`, icon paths missing `/assets/images/`, `theme_color` should match `--paper`; link it from `index.html`
- [x] Complete social previews: add `og:description`, `og:url`, `og:type`, `twitter:card`, `<link rel="canonical">`; replace the 520×630 WebP `og:image` with a 1200×630 PNG/JPG card
- [x] Align README and LICENSE: README says "no restrictions", LICENSE is MIT; state "code: MIT, content and photos: all rights reserved"
- [x] Invalid HTML: `<p class="tagline">` inside `<summary>`; change to `<span>` or move it out
- [x] Education list is out of order (2019–2021, 2022–2023, 2017–2019); make it reverse-chronological like Experience

## 2. Deployment & repo hygiene

- [x] Deploy only the site: move public files to `site/` and publish with `actions/upload-pages-artifact` + `actions/deploy-pages`, gated on CI (today `package.json`, `justfile`, `scripts/`, `/test/` are all public)
- [x] Merge workflows into one `ci.yml` that runs `just check` (via `extractions/setup-just`), so local and CI are identical (CI currently skips `big-files` and uses a third-party conflict finder)
- [x] Workflows: add `permissions: contents: read`, `concurrency`, run on push to `main`, remove nonexistent `develop`/`feature/**` triggers
- [x] Pin GitHub Actions to commit SHAs (Dependabot keeps them updated)
- [x] Add HTML validation (`html-validate`)
- [x] Add link checking (`lychee`), including a weekly scheduled run for the Udemy certificate links
- [x] Add accessibility checks (Lighthouse a11y assertion or `pa11y-ci`)
- [x] `package.json`: add `"private": true` and `"engines"`; add `.nvmrc` and `.editorconfig`
- [x] `scripts/avatar.py`: add PEP 723 inline metadata (Pillow, numpy) so `uv run scripts/avatar.py` works; lint/format with `ruff`
- [x] Delete the leftover local `.husky/` folder
- [ ] Squash the `wip` commit before merging `v2`; protect `main` (require CI); consider Conventional Commits

## 3. Performance & privacy

- [x] Self-host the fonts (Fraunces, Inter) as WOFF2 subsets and preload them instead of using Google Fonts
- [x] Replace Google Analytics (no consent banner, heaviest script) with GoatCounter, Plausible or Cloudflare Web Analytics
- [x] Put the `center` avatar frame in the HTML with `fetchpriority="high"` (faster LCP, works without JS); JS adds the other frames
- [x] Company logos: convert 150px PNGs (shown at 44px) to WebP/SVG at ~88px, add `width`/`height` and `loading="lazy"`

## 4. SEO & polish

- [ ] Add JSON-LD `Person` structured data with `sameAs` (LinkedIn, GitHub, Stack Overflow)
- [ ] Add `robots.txt`, `sitemap.xml` and a styled `404.html`
- [ ] Mark `/test/` as `noindex` (or stop publishing it)
- [ ] Add a print stylesheet (hide avatar/buttons/dialog, show link URLs) for "Save as PDF"
- [ ] Add `:focus-visible` styles for `.btn` and `summary`; check contrast of the small orange section labels
- [ ] Build the email address in JS instead of plain text in `data-copy`, to slow down scrapers
- [ ] README: add a GIF of the avatar following the cursor, a CI badge, and a short "How the avatar works" section
