# Authoring contract — Python for Interviews

Read this before writing a page. The site is a hand-written org renderer, not
Emacs: only the subset below exists. A block that uses unsupported syntax will
render as literal text or vanish.

## 1. File and org subset

One lesson per file: `apps/site/src/pages/<stem>.org`. The stem must be in
`PAGE_ORDER` in `apps/site/src/main.ts`.

Supported nodes only:

- `#+TITLE: ...` — exactly one, first non-blank line. Becomes `<h1>`.
- `#+SUBTITLE: ...` — optional, one line.
- `* Heading` / `** Subheading` — the page contents rail is built from these.
  Use `*` for major sections and `**` for subsections. Never `***`.
- Plain paragraphs — separate with one blank line. Consecutive non-blank lines
  are joined with spaces, so hard-wrap anywhere; do not rely on line breaks.
- `- item` or `+ item` lists. One line per item; indented continuation lines
  are appended. No nested lists, no numbered lists (`1.`).
- Tables: first row is the header, a `|---+---|` separator is optional.
- `#+BEGIN_SRC python` / `#+END_SRC` — executable, editable block.
- `#+NAME: slug` immediately before a block (required and unique for exercises).
- `#+RESULTS:` followed by `: `-prefixed lines — canned output shown before Run.
- `#+EXERCISE: Title` and `#+CHECK: PASS: N/N` immediately before an exercise
  `#+BEGIN_SRC python` block, followed by `#+BEGIN_HINT`…`#+END_HINT` and
  `#+BEGIN_SOLUTION`…`#+END_SOLUTION` (the solution block includes its own
  `#+RESULTS:` block with `: PASS: N/N`).
- `#+BEGIN_SRC text` / `#+BEGIN_SRC diagram` — static listing. `diagram` blocks
  must be at most 76 columns wide and use spaces only (no tabs).
- `#+CAPTION: ...` immediately before a block captions that block's figure.
- `#+BEGIN_SRC typst :results svg` — static Typst diagram compiled at build time.
- `#+BEGIN_COMMENT` … `#+END_COMMENT` hides every line in between.

Inline markup, applied per paragraph/list item/table cell:

- `*bold*`, `/italic/`, `=code=`, `~verbatim~`. Never use Markdown backticks
  `` `...` ``, and use `~...~` (not `=...=`) whenever inline code contains `=`.
- `$...$` inline math and `$$...$$` display math (Typst, NOT LaTeX):
  - Never use LaTeX backslashes (`\le`, `\log`, `\times`, `\text`) or `{}`
    grouping (`2^{53}` -> `2^(53)`).
  - Quote any multi-letter variable name inside `$...$` (`$"text"$`,
    `$"coins"$`) unless it is a built-in Typst math word (`log`, `min`, `max`,
    `abs`, `binom`, `alpha`, `Sigma`, `infinity`, `times`, `dot`).
  - Never put `|` inside an org table cell `| ... |` — use `$abs(a)$` instead
    of `$|a|$`.
- `[[slug]]` links another page; `[[*Heading]]` links a heading on this page.
  Never use Markdown links `[text](url)`.
- No images, footnotes, LaTeX, blockquotes (`>`), numbered lists (`1.`), or `#`
  comment lines outside source blocks.

## 2. Python block rules

Each block is a standalone program in a fresh namespace.

1. **Deterministic output.** No wall-clock text, no unseeded `random`, no
   object addresses, no set-iteration-order output.
2. **Stdlib only.** Pyodide has no numpy/pandas and no network.
3. **Python 3.9-compatible.** No `match`, no `zip(strict=)`, no
   `itertools.pairwise`, no `X | Y` union type annotations (use `typing.List`,
   `typing.Dict`, `typing.Optional`, `typing.Tuple`).
4. **Fast.** Finish in under 1 s locally (under ~2 s in Pyodide).
5. **Never call `input()`.** Use literals in source.
6. **Exact `#+RESULTS:`.** Every non-exercise Python block (and every
   `#+BEGIN_SOLUTION` block) ends with `#+RESULTS:` byte-identical to stdout.
   Starter `#+EXERCISE:` blocks omit `#+RESULTS:` and print `TODO` when run
   unmodified.

## 3. Pedagogy contract (API-first + interleaved micro-drills)

Audience: an experienced programmer who already knows how to code and wants to
learn Python's interview APIs, traps, and core DSA patterns fast and retain
them.

Target **220–380 lines per page**. Keep every page tight, concrete, and active:

- **Open directly** in 1–2 sentences stating what APIs or patterns the page
  trains. No filler intros, no redundant summary sections, no "How to explain
  this out loud" scripts, and no niche CPython trivia.
- **API-first sections (Part 1):**
  1. Show the exact **signature, parameters, and return value** (explicitly flag
     `returns None` for in-place mutators like `list.sort()` and
     `heapq.heapify(x)`).
  2. Show a **minimal runnable I/O example** covering every common call form.
  3. Call out the **false-friend trap** (where C++/Java intuition breaks, e.g.,
     `-7 // 2 == -4`, `split(" ")` vs `split()`, `defaultdict` read-inserts-key,
     `heapq` min-heap).
  4. Immediately follow with a short, focused **`#+EXERCISE:` micro-drill**
     (5–15 lines to write, self-checking `PASS: N/N`, hint, and verified
     solution).
- **Pattern sections (Part 2):**
  1. **Problem + constraints** in 2 lines.
  2. **Key invariant + Python primitive** in 2–3 sentences with exact complexity.
  3. **Clean runnable solution** tested on edge cases.
  4. **Immediate `#+EXERCISE:` micro-drill** right after each core pattern
     (3–4 interactive exercises per page).

## 4. Verification

Run both scripts on every edited page:

```
python3 scripts/lint_lessons.py <stem>
python3 scripts/verify_lessons.py <stem>
```
