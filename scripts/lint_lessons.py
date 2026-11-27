#!/usr/bin/env python3
"""Lint lesson pages for constructs the org renderer does not support.

Matches the @didact/core org subset (packages/core/src/org.ts): headings,
allowed directives (including CAPTION, EXERCISE, CHECK, HINT/SOLUTION folds,
and COMMENT blocks), source block headers (such as `:results svg`), unclosed
blocks, markdown leftovers, and orphan RESULTS lines.

Usage:
    python3 scripts/lint_lessons.py [page-stem ...]
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

PAGES = Path(__file__).resolve().parent.parent / "apps/site/src/pages"
ALLOWED_DIRECTIVES = {
    "TITLE",
    "SUBTITLE",
    "NAME",
    "CAPTION",
    "EXERCISE",
    "CHECK",
    "BEGIN_SRC",
    "END_SRC",
    "RESULTS",
    "BEGIN_HINT",
    "END_HINT",
    "BEGIN_SOLUTION",
    "END_SOLUTION",
    "BEGIN_COMMENT",
    "END_COMMENT",
}
BEGIN = re.compile(r"^#\+BEGIN_SRC\s+(\S+)(?:\s+(.*))?$", re.I)
END = re.compile(r"^#\+END_SRC\s*$", re.I)
RESULTS = re.compile(r"^#\+RESULTS:", re.I)


def lint(path: Path) -> list[str]:
    lines = path.read_text().splitlines()
    problems: list[str] = []
    in_src = False
    in_comment = False
    lang = ""
    src_line = 0
    saw_title = False
    saw_results = False
    python_blocks = 0

    for n, line in enumerate(lines, 1):
        stripped = line.strip()
        if not saw_title and stripped.startswith("#+TITLE:"):
            saw_title = True

        if in_comment:
            if stripped.upper() == "#+END_COMMENT":
                in_comment = False
            continue

        if in_src:
            if END.match(stripped):
                in_src = False
            elif lang == "diagram":
                if "\t" in line:
                    problems.append(f"{n}: diagram block uses a tab; align with spaces")
                if len(line) > 76:
                    problems.append(f"{n}: diagram line is {len(line)} columns; max 76")
            continue

        if stripped.upper() == "#+BEGIN_COMMENT":
            in_comment = True
            continue

        m = BEGIN.match(stripped)
        if m:
            in_src = True
            lang = m.group(1).lower()
            src_line = n
            saw_results = False
            if lang == "python":
                python_blocks += 1
            continue
        if END.match(stripped):
            problems.append(f"{n}: #+END_SRC without #+BEGIN_SRC")
            continue
        if RESULTS.match(stripped):
            saw_results = True
            continue

        if stripped.startswith("#"):
            directive = re.match(r"^#\+([A-Za-z_]+)", stripped)
            if directive is None or directive.group(1).upper() not in ALLOWED_DIRECTIVES:
                problems.append(f'{n}: directive/comments are dropped by the renderer: "{stripped[:40]}"')
            continue

        if re.match(r"^\*{3,}\s", stripped):
            problems.append(f"{n}: heading deeper than ** will not render as a heading")
        if re.match(r"^\d+[.)]\s", stripped):
            problems.append(f"{n}: numbered lists are unsupported; use '- '")
        if re.search(r"\[[^\]]+\]\([^)]+\)", stripped):
            problems.append(f"{n}: markdown links are unsupported; use [[slug]] or plain URL")
        if stripped.startswith("|"):
            if re.match(r"^[-+|: ]+$", stripped):
                continue
            cells = stripped.strip("|").split("|")
            if len(cells) < 2:
                problems.append(f"{n}: single-column table row")
        if stripped.startswith(">"):
            problems.append(f"{n}: blockquotes are unsupported")
        if stripped.startswith(":"):
            if not saw_results:
                problems.append(f"{n}: ':' output line is outside a #+RESULTS: block")

    if in_src:
        problems.append(f"{src_line}: unclosed #+BEGIN_SRC ({lang})")
    if not saw_title:
        problems.append("missing #+TITLE: line")
    if python_blocks == 0:
        problems.append("no python blocks")
    return problems


def main() -> int:
    wanted = set(sys.argv[1:])
    paths = sorted(PAGES.glob("*.org"))
    if wanted:
        paths = [p for p in paths if p.stem in wanted]
    if not paths:
        print("no pages matched", file=sys.stderr)
        return 1

    total = 0
    for path in paths:
        problems = lint(path)
        total += len(problems)
        status = "ok" if not problems else f"{len(problems)} warnings"
        print(f"{path.name:32} {status}")
        for problem in problems:
            print("  " + problem)
    print(f"\n{total} warnings")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
