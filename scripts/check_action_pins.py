#!/usr/bin/env python3
"""Check that every SHA-pinned action matches the tag named in its comment.

    - uses: actions/checkout@3d3c42e5...  # v7.0.1

passes only if the tag v7.0.1 of actions/checkout points at that commit. Annotated
tags are dereferenced (git ls-remote's `^{}` line), so the commit is compared, not
the tag object. The version is the first word of the comment; anything after it
is free text (`# v10.4.2, py-check runs ...`, `# 1.1.3 (v1.1.3 tag lacks dist/)`).

A pin with no version comment fails: the comment is what reviewers read. Local
(`./`) and docker (`docker://`) references are skipped.

Usage: check_action_pins.py [file ...]   (default: .github/workflows/*.yml|yaml)
Needs network access (git ls-remote). Stdlib only.
"""

import os
import re
import subprocess
import sys
from functools import cache
from pathlib import Path

USES = re.compile(
    r"^\s*(?:-\s*)?uses:\s*['\"]?"
    r"(?P<repo>[\w.-]+/[\w.-]+)(?:/[^@\s'\"]*)?"  # owner/repo, optional sub-path
    r"@(?P<ref>[^\s'\"#]+)['\"]?"
    r"(?:\s+#\s*(?P<version>[^\s,()]+))?"
)
SHA = re.compile(r"^[0-9a-f]{40}$")


@cache
def tags(repo):
    """Map each tag of github.com/<repo> to the commit it points at."""
    out = subprocess.run(
        ["git", "ls-remote", "--tags", f"https://github.com/{repo}.git"],
        capture_output=True,
        text=True,
        check=True,
        env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},  # fail, never prompt
    ).stdout
    commits = {}
    for line in out.splitlines():
        sha, ref = line.split("\t")
        name = ref.removeprefix("refs/tags/")
        if name.endswith("^{}"):
            commits[name[:-3]] = sha  # peeled annotated tag: the commit wins
        else:
            commits.setdefault(name, sha)
    return commits


def check(path):
    errors = []
    for n, line in enumerate(path.read_text().splitlines(), 1):
        m = USES.match(line)
        if not m:
            continue
        repo, ref, version = m["repo"], m["ref"], m["version"]
        where = f"{path}:{n}: {repo}@{ref[:12]}"
        if not SHA.match(ref):
            errors.append(f"{where}: not pinned to a full commit SHA")
        elif not version:
            errors.append(f"{where}: no '# <tag>' comment after the SHA")
        else:
            try:
                actual = tags(repo).get(version)
            except subprocess.CalledProcessError as e:
                errors.append(f"{where}: could not list tags: {e.stderr.strip()}")
                continue
            if actual is None:
                errors.append(f"{where}: tag {version!r} does not exist")
            elif actual != ref:
                errors.append(f"{where}: tag {version} is {actual}, not the pinned SHA")
    return errors


def main(argv):
    files = [Path(a) for a in argv] or sorted(
        p for p in Path(".github/workflows").glob("*") if p.suffix in (".yml", ".yaml")
    )
    errors = [e for f in files for e in check(f)]
    for e in errors:
        print(e)
    if errors:
        print(f"{len(errors)} action pin(s) don't match their tag comment.")
        return 1
    print(f"Every pinned action matches its tag comment ({len(files)} file(s)).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
