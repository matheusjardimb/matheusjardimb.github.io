# My Personal portfolio

This project contains my resume and portfolio, which can be seen live at https://matheusjardimb.com.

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

## Deployment

Every pull request and push to `main` runs [ci.yml](.github/workflows/ci.yml): `just check` (the same recipe as the
pre-push hook), lychee, and on pull requests Lighthouse CI against `site/` (scores, including accessibility, and byte
budgets). It also runs weekly, to catch dead external links and stale fallback dates.

Every push to `main` also runs [deploy.yml](.github/workflows/deploy.yml): it runs `just check`, then `just build`, which
copies `site/` to `_site/` and stamps the dates that would otherwise go stale (sitemap `lastmod`, `humans.txt`, the no-JS
fallback durations) from git history, and publishes `_site/` to GitHub Pages.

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
