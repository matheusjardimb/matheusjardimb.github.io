# My Personal portfolio

This project contains my resume and portfolio, which can be seen live at https://matheusjardimb.com.

## Contact

You can reach me via [LinkedIn](https://www.linkedin.com/in/matheusjardimb/).

## Editing this page

This project is a plain HTML page, so there's no build step. Common commands live in the
[justfile](justfile) (install [just](https://github.com/casey/just), then run `just` to list them).

```bash
just setup   # npm ci + enable the git hooks in .githooks/
just serve   # preview at http://localhost:8000
just fmt     # format with prettier
just check   # what CI checks (pre-push runs this)
```

The pre-commit hook checks formatting of staged files; the pre-push hook runs `just check`.

## License

**Only the code is open source.** The [MIT license](LICENSE) covers the code (HTML, CSS, JavaScript, scripts and
config) and nothing else. Feel free to reuse it for your own page.

**The photos and personal content are not free to use.** All photos and images of me and my family (including my
daughter), the avatar images, and the resume text are © Matheus Jardim, all rights reserved. They are not covered by
the MIT license. Do not copy, reuse, modify, redistribute or use them to train AI models without my written
permission. If you fork this project, replace them with your own.

Third-party material keeps its own license:

- **Fonts** (Fraunces, Inter): SIL Open Font License 1.1, see [assets/fonts/](assets/fonts/).
- **Company and institution logos** belong to their respective owners.

Favicon files were generated via [favicon.io](https://favicon.io/favicon-generator/).
