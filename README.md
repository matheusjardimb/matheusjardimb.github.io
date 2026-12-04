# My Personal portfolio

[![CI](https://github.com/matheusjardimb/matheusjardimb.github.io/actions/workflows/ci.yml/badge.svg)](https://github.com/matheusjardimb/matheusjardimb.github.io/actions/workflows/ci.yml)

This project contains my resume and portfolio, which can be seen live at https://matheusjardimb.com.

<p align="center">
  <img src=".github/avatar.gif" width="320" alt="The avatar's photo turns to look at a cursor circling it, and smiles when the cursor reaches the face" />
</p>

## Contact

You can reach me via [LinkedIn](https://www.linkedin.com/in/matheusjardimb/).

## Editing this page

This project is a plain HTML page with no framework or bundler. Everything that gets published lives in
[site/](site/); the rest of the repo is tooling. Common commands live in the [justfile](justfile) (install
[just](https://github.com/casey/just), then run `just` to list them). You also need Node (version in
[.nvmrc](.nvmrc)) and [uv](https://docs.astral.sh/uv/) for the Python scripts and ruff.

```bash
just setup   # npm ci + enable the git hooks in .githooks/
just serve   # preview at http://localhost:8000
just fmt     # format with prettier
just check   # what CI checks: prettier, html-validate, ruff, ... (pre-push runs this)
just links   # check every link with lychee (CI also runs it weekly)
just build   # the deployable copy in _site/, as CI publishes it
```

The pre-commit hook checks formatting of staged files; the pre-push hook runs `just check`.

When you change the resume, update [site/llms.txt](site/llms.txt) too: it repeats the page's content as plain text for
AI crawlers, and nothing checks that the two match.

## How the avatar works

There is no video or 3D: it is nine photos of me, taken from the same spot while I looked in different directions
(center, up, mildly up, down, right, up-right, down-right), plus a smile, plus a photo of my daughter Ada.

1. **Building the frames.** [scripts/avatar.py](scripts/avatar.py) (`just avatar <photos_dir>`) aligns every photo on
   the base of the neck, found with a simple skin/hair mask against the white wall, so the head stays in place when the
   frames swap. It crops them to the same size and exports WebP files to
   [site/assets/images/avatar/](site/assets/images/avatar/). The left-facing frames are never exported: the page
   mirrors the right-facing ones with `scaleX(-1)`.
2. **Choosing a frame.** Each frame has a gaze direction (`dx`, `dy`). On every mouse move the page measures the
   vector from the face to the cursor, scales it by distance (a cursor close to the face means a small turn), and shows
   the frame whose direction is closest. With the cursor on the face, or over the "Copy email" button, it smiles.
   Hovering or focusing Ada's name swaps in her photo.
3. **Swapping without flicker.** All frames are stacked `<img>`s; only one is opaque. The outgoing frame stays visible
   underneath while the next one fades in over 90 ms, and a frame that hasn't loaded yet is never shown.
4. **Loading.** Only the center frame is in the HTML (with `fetchpriority="high"`, so it is the fast LCP image and
   the page works without JS). The others load on the first pointer interaction.
5. **Touch screens and idle time.** With no mouse, or after 4 s without moving it, the face glances around on its own
   now and then. `prefers-reduced-motion` turns off the fade.

The GIF above is recorded from the real page with `just avatar-gif` ([scripts/avatar_gif.py](scripts/avatar_gif.py)).

## Deployment

Every pull request and push to `main` runs [ci.yml](.github/workflows/ci.yml): `just check` (the same recipe as the
pre-push hook), lychee, and on pull requests Lighthouse CI against `site/` (scores, including accessibility, and byte
budgets), plus a check that every SHA-pinned action matches the tag in its `# vX.Y.Z` comment
(`just pins`). It also runs weekly, to catch dead external links and tags that were moved.

Every push to `main` also runs [deploy.yml](.github/workflows/deploy.yml): it runs `just check`, then `just build`, which
copies `site/` to `_site/` and stamps the dates that would otherwise go stale (sitemap `lastmod` and `humans.txt` from
git history; the no-JS fallback durations and `security.txt`'s `Expires` from today's date), and publishes `_site/` to
GitHub Pages.

## License

**Only the code is open source.** The [MIT license](LICENSE) covers the code (HTML, CSS, JavaScript, scripts and
config) and nothing else. Feel free to reuse it for your own page.

**The photos and personal content are not free to use.** All photos and images of me and my family (including my
daughter), the avatar images, and the resume text are © Matheus Jardim, all rights reserved. They are not covered by
the MIT license. Do not copy, reuse, modify, redistribute or use them to train AI models without my written
permission. If you fork this project, replace them with your own.

Third-party material keeps its own license:

- **Fonts** (Fraunces, Inter): SIL Open Font License 1.1, see [site/assets/fonts/](site/assets/fonts/).
- **Company and institution logos** belong to their respective owners.

Favicon files were generated via [favicon.io](https://favicon.io/favicon-generator/).
