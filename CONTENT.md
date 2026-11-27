# Authoring contract — Python for Interviews

Read this before writing a page. The site is a hand-written org renderer, not
Emacs: only the subset below exists. A block that uses unsupported syntax will
render as literal text or vanish.

## 1. File and org subset

One lesson per file: `apps/site/src/pages/<stem>.org`. The stem must already be
in `PAGE_ORDER` in `apps/site/src/main.ts`; do not edit that file.

Supported nodes only:

- `#+TITLE: ...` — exactly one, first non-blank line. Becomes `<h1>`.
- `#+SUBTITLE: ...` — optional, one line.
- `* Heading` / `** Subheading` — the page contents rail is built from these.
  Use `*` for major sections and `**` for subsections. Never `***`.
- Plain paragraphs — separate with one blank line. Consecutive non-blank lines
  are joined with spaces, so hard-wrap anywhere; do not rely on line breaks.
- `- item` or `+ item` lists. One line per item; indented continuation lines
  are appended. No nested lists, no numbered lists.
- Tables: first row is the header, a `|---+---|` separator is optional.
- `#+BEGIN_SRC python` / `#+END_SRC` — executable, editable block.
- `#+NAME: slug` immediately before a block (optional).
- `#+RESULTS:` followed by `: `-prefixed lines — the canned output shown
  before the reader presses Run.
- `#+BEGIN_SRC text` (or any non-registered language) renders as a static
  listing. Use `text` for source lists and `diagram` for ASCII diagrams:
  at most 76 columns, no tabs, alignment held with spaces. Never Python.
- `#+CAPTION: ...` immediately before a block captions that block's figure.
- `#+BEGIN_SRC typst :results svg` (or `:file x.svg`) is a **static Typst
  diagram**: the build compiles it once and inlines the SVG. Without
  `:results svg` / `:file` a `typst` block is a read-only listing — this site
  registers no Typst kernel. See `docs/typst-web.md` for layout rules.
- `#+BEGIN_COMMENT` … `#+END_COMMENT` hides every line in between.

Inline markup, applied per paragraph/list item/table cell:

- `*bold*`, `/italic/`, `=code=`, `~verbatim~`.
- `$...$` inline math and `$$...$$` display math are typeset by the build
  (Typst). `=code=` and `~verbatim~` stay literal, so `=$v0=` is not math;
  `\$` is a literal dollar.
- `[[python-reflexes]]` / `[[python-reflexes.org]]` links another page;
  `[[python-reflexes.org::*Heading]]` targets a heading there;
  `[[*Heading]]` targets the current page. Renderer links are `#/slug`
  routes, not raw URLs.
- Emphasis markers must not touch word characters: `=list.append=`, not
  `=foo=bar=`. Do not use `*` for multiplication immediately followed by a
  non-space character (it may become bold); write `n * log n` with spaces.
- No images, footnotes, LaTeX, blockquotes, or `#` comments inside prose
  (a line starting with `#` is dropped unless it is a directive).

## 2. Python block rules

Each block is a standalone program: a **fresh namespace**, no state shared with
any other block. Every import and helper it needs must be inside it.

1. **Deterministic output.** No wall-clock text, no unseeded `random`, no
   object addresses, no set-iteration-order output. Seed with
   `random.Random(0)` when random data helps.
2. **Stdlib only.** Pyodide here has no numpy/pandas and no network. `numpy`
   blocks will fail.
3. **Python 3.9-compatible** source so outputs can be verified on the
   authoring machine: no `match`, no `zip(strict=)`, no `itertools.pairwise`,
   no exception groups, no `tomllib`, no `int.bit_count` (3.10+).
   `dict |`, `str.removeprefix`, `functools.cache` are fine.
4. **Fast enough.** Pyodide is roughly 5–20× slower than CPython. Keep each
   block under ~2 s in the browser: total loop iterations under ~2,000,000 for
   simple integer work, far fewer for string slicing or nested loops. On the
   command line keep it under ~1 s.
5. **Never call `input()`**; there is no stdin. Put literals in the source.
6. **Print exactly what `#+RESULTS:` claims.** Every correctness block ends
   with a `#+RESULTS:` block whose `: ` lines are byte-identical to stdout.
   Timing/benchmark blocks are the exception: omit `#+RESULTS:` there, since
   recorded nanoseconds would be a lie. Prose tells the reader to run it.
7. **Test what you teach.** Solution blocks end with `assert`-based checks over
   edge cases (empty, single element, duplicates, negative numbers, unicode)
   and print `all N tests passed`. Do not test trivia.
8. **Recursion** stays under depth 900, or call
   `sys.setrecursionlimit(10_000)` in the block and say why.
9. Print with f-strings; keep numbers stable (`:.1f` for timings, `:.3f` for
   ratios). Do not print raw dict/set reprs when order is not guaranteed.

Canonical timing harness, copied into each benchmark block:

```python
from time import perf_counter

def bench(fn, *args, repeat=3):
    best = float('inf')
    for _ in range(repeat):
        t0 = perf_counter()
        fn(*args)
        best = min(best, perf_counter() - t0)
    return best
```

## 3. Page structure (pedagogy contract)

Target 220–420 lines per page. Every page opens with `#+TITLE:`,
`#+SUBTITLE:`, and 2–4 short paragraphs that state what the page trains and
why an interviewer cares.

Every algorithmic section follows the same ladder, in this order:

1. **The problem**, in one sentence, with an example small enough to check by
   hand and the constraints that decide the approach.
2. **Naive approach** — code that is obviously correct and too slow, plus its
   exact time/space complexity and *why* it is slow (which operation repeats).
3. **The insight** — the sentence you would say out loud in an interview. Name
   the data structure or invariant, not just the trick.
4. **Optimal approach** — code with names and invariants that survive a
   whiteboard, plus complexity and the edge case that breaks the naive mental
   model.
5. **Tests** — asserts that would catch the plausible bug.
6. **Interview notes** — the follow-up question, the trap, or the reason the
   interviewer asked it.

At least once per page include a short *"thinking → Python"* mapping: three or
four bullets translating the idea (not the code) into the exact Python
constructs (`dict` keyed by `(count, first_index)`, `deque` for FIFO, `bisect`
for a monotone predicate, `str.translate` for per-character maps).

End every page with:

- `* Drill` — 3–5 problems, statement + constraints + one example each, no
  solutions. Mark the intended time box (e.g. "12 minutes").
- `* Interview notes` — a table or short list of what is actually being
  tested on this page, the two most common self-inflicted bugs, and one
  follow-up an interviewer would ask.

Prose style: terse, second person, concrete. Explain *why* before *how*.
Define every term the first time. No marketing adjectives, no emoji, no
"simply/just/obviously", no summary paragraphs that repeat the section.

Security context: this site targets a Jane Street cybersecurity loop. Prefer
examples with logs, protocols, encodings, untrusted input, and performance
under adversarial sizes over toy story problems. Never invent claims about
Jane Street's actual process; frame it as "what this role's work looks like".

## 4. Research requirement

Per page, do at least one targeted search (Codeforces blogs, cp-algorithms,
StackOverflow, Python docs) on the page's hardest topic. Fold the finding into
the prose concretely (for example: "CPython's `str.find` uses a two-way
algorithm, so `needle in haystack` is not the naive loop; your own KMP matters
when you need every match or a streaming scan"). End with a
`#+BEGIN_SRC text` listing 2–4 sources as plain URLs, headed by
`* Sources` if you like.

## 5. Verification before you finish

For each Python block, run it locally:

```
python3 /tmp/block.py
```

Compare stdout to the `#+RESULTS:` lines exactly. Check every block imports
only stdlib and finishes in under a second locally. Do not run the project's
build, lint, or test gates — the orchestrator runs those once at the end.
