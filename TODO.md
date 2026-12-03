# TODO

## Before merging `v2`

- [ ] Settings → Pages → Source: switch to "GitHub Actions" **before** merging (the repo root no longer has an `index.html`, so a branch deploy would publish a blank site); check the custom domain is still set there (Actions deploys ignore `CNAME`)
- [ ] Settings → Code security: enable "Private vulnerability reporting" (`security.txt` now points to its form)
- [ ] Squash the `wip` commits; protect `main` (require CI); consider Conventional Commits

## Features

- [ ] Add PT/EN version toggle: separate URLs (`/` and `/pt/`) with `hreflang` links, not a client-side text swap, so both languages get indexed
- [ ] Downloadable CV: generate `cv.pdf` from the print stylesheet with headless Chrome in the deploy workflow, and link it from the sidebar
- [ ] Back up the claims with links: patents on Google Patents, the Google award announcement, store/project pages
- [ ] Add 2–3 short testimonials (e.g. LinkedIn recommendations)
- [ ] Dark mode via `prefers-color-scheme` (the colours are already CSS variables)
- [ ] Optional: a "Writing / Talks / Teaching" section, if there is material for it

## Accessibility, privacy & contact

- [ ] Use real section headings: change each `<p class="eyebrow">` to `<h2 class="eyebrow">` (the page goes `h1` → `h3` today, so screen readers can't jump between sections)
- [ ] Remove the exact birth date and hour from the public JS (`new Date(1991, 6, 24, 15)`): show a whole-number age from the year only, or drop the age
- [ ] One-click contact: add a `mailto:` link built by the same JS as "Copy email", and one line on what you're open to (consulting, roles, talks)
- [ ] Add a "skip to content" link for keyboard users

## Repo & CI

- [ ] Link checking: `lychee.toml` now excludes Udemy (its bot protection answers 403 to CI) as well as LinkedIn, so the weekly run only checks GitHub and Stack Overflow, and the certificate links are no longer verified anywhere. Either accept that, or check them another way (e.g. an occasional manual `just links` with Udemy allowed, or `accept = [403]` for Udemy only)
- [ ] Optional: a monthly scheduled run of `deploy.yml`. The published no-JS fallback durations and `security.txt`'s `Expires` are stamped at build time, so they only stay current while deploys keep happening

## After launch

- [ ] Google Search Console: verify the domain and submit `sitemap.xml`
- [ ] Run the JSON-LD through Google's Rich Results Test
