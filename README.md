# Python for Interviews

A self-contained, executable course for relearning Python for a Jane Street
cybersecurity loop: 17 org-mode lessons, every code block run by real CPython
3.14 (Pyodide/WebAssembly) in the browser, no server and no network calls at
runtime.

The site is built on the didact literate-programming framework from
`../didact` (commit `12d1de6`), trimmed to one kernel: Python. The navigator
rail carries a `Contents | Pages` switch, a side toggle, and a hide/reveal
control (both persisted in `localStorage`); block headers keep Run prominent
and fold reset/revert/copy into icon buttons; running panel sections collapse
by clicking their label. Run on any block fills the panel rail with the
Python x-ray — executed lines with hit counts, flow summary, frames,
traceback, grouped variables, and declared-vs-observed types. The build-time
Typst content layer typesets `$...$` math and `#+BEGIN_SRC typst :results svg`
diagrams into the page without shipping an engine to the browser
(`docs/typst-web.md`).

## Run it

```sh
pnpm install
pnpm dev        # http://localhost:5173
pnpm build      # static site in apps/site/dist
pnpm typecheck
pnpm test
pnpm typst:check   # compile every formula/diagram in the pages
pnpm verify     # every Python block against local CPython + lesson lint
```

`pnpm dev` and `pnpm build` first run `scripts/sync-vendors.mjs`, which copies
the five Pyodide files (~13 MB) from `node_modules` into
`apps/site/public/vendor-python/`. Those files are build inputs, not tracked.

Deploying: serve `apps/site/dist` from any static host. Vite is configured with
`base: './'`, so a subdirectory works. There is no backend; the WASM engine is
fetched same-origin on the first Run.

## What is here

| page | trains |
|------|--------|
| `start` | the four questions before code, one full naive→optimal ladder, a 14-day plan |
| `python-reflexes` | container costs, string/bytes APIs, aliasing, heapq/bisect, fast parsing |
| `complexity` | operation counting, amortization, the quadratic string builder, constraint budgets |
| `strings-fundamentals` | counting, two pointers, anagrams, RLE, rotation, unicode |
| `strings-patterns` | KMP, Z, Rabin-Karp, trie, Aho-Corasick, regex backtracks |
| `bits-bytes` | masks, XOR tricks, endianness, hexdump, base64, CRC, constant-time compare |
| `arrays-windows` | prefix sums, difference arrays, two pointers, sliding windows, Kadane, matrices |
| `hashing` | frequency, anagram keys, prefix+hash, LRU, a HashMap from scratch, hash flooding |
| `stacks-queues` | monotonic stacks/deques, min stack, RPN, nested parsing |
| `linked-lists` | reversal, k-groups, Floyd, merge sort, copy-with-random |
| `trees-heaps` | five traversals, BST validation, LCA/diameter, heaps and medians |
| `graphs` | BFS/DFS templates, multi-source, 0-1 BFS, topo sort, union-find, Dijkstra |
| `sorting-binary-search` | sorts by hand, Timsort keys, binary-search templates, binary search on the answer |
| `dp` | recursion→memo→table, coin change orders, knapsack, LCS/edit distance, LIS→nlogn |
| `security-strings` | log parsing, IP/CIDR, URL decoding, IOC matching, ReDoS, unicode, constant time |
| `drills` | 24 timed interview problems with tested solutions |
| `interview-playbook` | what Jane Street scores, the 45-minute script, differential testing, security-round moves |

Each lesson follows the same ladder: problem → naive code and its cost →
insight → optimal code with its invariant → asserts → interview notes →
time-boxed drills. Static ASCII diagrams carry pointer state, window bounds,
tree layout, and DP dependency structure where prose alone is slower to read.

## Authoring

Read `CONTENT.md` before editing a page. It defines the supported org subset,
the Python-block rules (fresh namespace, stdlib only, deterministic output,
canned `#+RESULTS:` must match stdout), and the pedagogy contract.

```sh
pnpm verify                                        # lint + run every block
python3 scripts/verify_lessons.py strings-patterns # one page
```

The verifier executes every Python block in a fresh CPython and diffs stdout
against the canned `#+RESULTS:` block. Timing blocks intentionally have no
`#+RESULTS:`; the verifier runs them for exceptions only.

Add a page: drop `<stem>.org` into `apps/site/src/pages/` and add `<stem>` to
`PAGE_ORDER` in `apps/site/src/main.ts`.

## Layout

```
packages/core            org parser, block runtime, navigator rail, theme (from didact)
packages/kernel-python   Pyodide session, x-ray toolkit + vendored engine loader
apps/site                the site: index.html, main.ts, src/pages/*.org
apps/site/typst          build-time Typst math/diagram pipeline (Node only)
docs/languages.md        syntax modes and the Python x-ray
docs/typst-web.md        Typst content-layer authoring and operations
scripts/sync-vendors.mjs copies the engine into public/
scripts/verify_lessons.py runs every lesson block against local CPython
```

Third-party licenses: `packages/kernel-python/THIRD-PARTY.md`.
