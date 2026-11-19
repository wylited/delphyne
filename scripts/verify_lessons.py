#!/usr/bin/env python3
"""Verify every Python lesson block against local CPython.

Parses each apps/site/src/pages/*.org file, extracts `#+BEGIN_SRC python`
blocks and the `#+RESULTS:` block that follows (if any), executes each block
in a fresh interpreter, and:

  - fails if the block raises, calls input(), or times out;
  - fails if stdout differs from the canned RESULTS block;
  - treats timer blocks (no RESULTS) as run-only checks;
  - reports source line numbers so a fix is one edit away.

Usage:
    python3 scripts/verify_lessons.py [page-stem ...]
"""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

PAGES = Path(__file__).resolve().parent.parent / "apps/site/src/pages"
TIMEOUT = 30  # seconds; browser budget is ~2 s, local allow slack
BEGIN = re.compile(r"^#\+BEGIN_SRC\s+(\S+)", re.I)
END = re.compile(r"^#\+END_SRC\s*$", re.I)
RESULTS = re.compile(r"^#\+RESULTS:", re.I)


class Block:
    def __init__(self, path: Path, line: int, code: str, results: str | None):
        self.path = path
        self.line = line
        self.code = code
        self.results = results

    @property
    def where(self) -> str:
        return f"{self.path.name}:{self.line}"


def parse(path: Path) -> list[Block]:
    lines = path.read_text().splitlines()
    blocks: list[Block] = []
    i = 0
    while i < len(lines):
        m = BEGIN.match(lines[i].strip())
        if not m:
            i += 1
            continue
        lang = m.group(1).lower()
        start = i + 1
        code: list[str] = []
        i += 1
        while i < len(lines) and not END.match(lines[i].strip()):
            code.append(lines[i])
            i += 1
        i += 1  # consume #+END_SRC
        if lang != "python":
            continue
        # A #+RESULTS: block must follow (blank lines allowed).
        j = i
        while j < len(lines) and lines[j].strip() == "":
            j += 1
        canned: str | None = None
        if j < len(lines) and RESULTS.match(lines[j].strip()):
            j += 1
            out: list[str] = []
            while j < len(lines) and re.match(r"^\s*:\s?", lines[j]):
                out.append(re.sub(r"^\s*:\s?", "", lines[j]))
                j += 1
            canned = "\n".join(out)
            i = j
        blocks.append(Block(path, start, "\n".join(code), canned))
    return blocks


def run(block: Block) -> tuple[bool, str]:
    if "input(" in block.code:
        return False, "calls input(); there is no stdin"
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write(block.code + "\n")
        tmp = f.name
    started = time.perf_counter()
    try:
        proc = subprocess.run(
            [sys.executable, tmp],
            capture_output=True,
            text=True,
            timeout=TIMEOUT,
        )
    except subprocess.TimeoutExpired:
        return False, f"timed out after {TIMEOUT}s"
    finally:
        Path(tmp).unlink(missing_ok=True)
    elapsed = time.perf_counter() - started
    if elapsed > 2.0:
        print(f"  slow: {block.where} took {elapsed:.2f}s locally "
              f"(browser will be slower)", file=sys.stderr)
    if proc.returncode != 0:
        return False, f"exit {proc.returncode}\n{proc.stderr.strip()}"
    got = proc.stdout.rstrip("\n")
    if block.results is not None and got != block.results.rstrip("\n"):
        import difflib

        diff = "\n".join(
            difflib.unified_diff(
                block.results.rstrip("\n").splitlines(),
                got.splitlines(),
                fromfile="canned #+RESULTS",
                tofile="actual stdout",
                lineterm="",
            )
        )
        return False, "output mismatch\n" + diff
    if block.results is None and got:
        # Fine (benchmark), but note it for the summary.
        pass
    return True, got


def main() -> int:
    wanted = set(sys.argv[1:])
    paths = sorted(PAGES.glob("*.org"))
    if wanted:
        paths = [p for p in paths if p.stem in wanted]
    if not paths:
        print("no pages matched", file=sys.stderr)
        return 1

    total = exact = 0
    failures: list[str] = []
    for path in paths:
        blocks = parse(path)
        if not blocks:
            failures.append(f"{path.name}: no python blocks")
            continue
        page_fail = 0
        for block in blocks:
            total += 1
            ok, detail = run(block)
            if not ok:
                page_fail += 1
                failures.append(f"{block.where}: {detail}")
            elif block.results is not None:
                exact += 1
        status = "ok" if page_fail == 0 else f"{page_fail} FAILED"
        print(f"{path.name:32} {len(blocks):3} blocks  {status}")

    print(f"\n{total} blocks, {exact} with exact RESULTS, {len(failures)} failures")
    for f in failures:
        print("\n--- " + f)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
