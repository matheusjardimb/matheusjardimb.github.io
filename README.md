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

This project was heavily inspired
by [github.com/codewithsadee/vcard-personal-portfolio](https://github.com/codewithsadee/vcard-personal-portfolio).

And, just like the original, this project is **free to use**, without license restrictions.

Favicon files were generated via [favicon.io](https://favicon.io/favicon-generator/).
