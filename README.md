# Python for Interviews

A self-contained, executable Python interview course for programmers who
already know how to code: 14 org-mode lessons built around exact API
signatures, cross-language traps, and interleaved interactive micro-drills.
Every code block runs in CPython (Pyodide/WebAssembly) in the browser with no
server and no network calls at runtime.

The site is built on the didact literate-programming framework from
`../didact`, trimmed to one kernel: Python. Run on any block fills the panel
rail with the Python x-ray — executed lines with hit counts, flow summary,
frames, traceback, grouped variables, and declared-vs-observed types.

## Run it

```sh
pnpm install
pnpm dev           # http://localhost:5173
pnpm build         # static site in apps/site/dist
pnpm typecheck
pnpm test
pnpm typst:check   # compile every formula/diagram in the pages
pnpm verify        # every Python block against local CPython + lesson lint
```

`pnpm dev` and `pnpm build` first run `scripts/sync-vendors.mjs`, which copies
the five Pyodide files (~13 MB) from `node_modules` into
`apps/site/public/vendor-python/`. Those files are build inputs, not tracked.

Deploying: serve `apps/site/dist` from any static host. Vite is configured with
`base: './'`, so a subdirectory works.

## Curriculum

### Part 1 — Python Interview APIs

| page | trains |
|------|--------|
| `start` | how to use the course, constraint-to-Big-O table, quick warm-up drill |
| `python-basics` | `//` vs truncation, `enumerate`/`zip`, slicing, `nums[:] = ...`, 2D aliasing, `nonlocal`, bitwise ops |
| `strings-api` | `split`/`strip`/`join`, `find`/`replace`/`startswith`, `ord`/`chr`, `str.maketrans`/`translate`, core string patterns |
| `collections-api` | `list.sort` vs `sorted`, `dict`/`set` ops, `defaultdict` & `Counter` traps, `deque` |
| `heapq-bisect-itertools` | `heapq` min/max-heaps & tie-breaking, `bisect` & `first_true`, `lru_cache`, `cmp_to_key`, `accumulate`, `groupby` |
| `classes-oop` | `__init__`/`self`/`__slots__`, dunder methods, `@dataclass` (`frozen`/`order`/`field`), explicit OOP `Graph` |

### Part 2 — High-Frequency Interview Patterns

| page | trains |
|------|--------|
| `arrays-windows` | prefix sums + hash map, two pointers, variable sliding window, interval merging |
| `hashing` | complement lookup, canonical-key grouping, start-only set scan, LRU Cache |
| `stacks-queues` | bracket matching, Min Stack, monotonic stack (NGE & histogram), monotonic deque |
| `linked-lists` | dummy heads, iterative reversal, fast/slow pointers, remove nth from end |
| `trees-heaps` | recursive vs explicit-stack DFS, level-order BFS, BST bounds, merge-k with `heapq` |
| `graphs` | adjacency lists & grid BFS, Kahn's topo sort, Union-Find, Dijkstra with lazy deletion |
| `dp` | `@lru_cache` to rolling 1D, Coin Change loop orders, 2D string DP, `O(n log n)` LIS |
| `drills` | six topic-shuffled interactive drills to test cold API and pattern recall |

Each Part 1 section leads with exact signatures, return values, minimal I/O,
and false-friend traps, followed immediately by a short interactive
`#+EXERCISE:` block. Each Part 2 section pairs a concise invariant and runnable
solution with an immediate interactive drill.

## Authoring

Read `CONTENT.md` before editing a page.

```sh
pnpm verify                                   # lint + run every block
python3 scripts/verify_lessons.py strings-api # one page
```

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

## Updating the didact framework

`packages/core` and `packages/kernel-python` are vendored from a didact
checkout (`../didact` by default, or `DIDACT_DIR`). The repo stays standalone:
`pnpm install`, `pnpm build` and `pnpm test` never need didact.

With a clean working tree and didact at the commit to adopt:

```sh
pnpm didact:sync      # copy core + kernel-python source and package files
pnpm install
pnpm test
pnpm didact:check     # verify the copies match .didact-version
```

The sync owns `src/`, `vendor/`, `package.json` and `THIRD-PARTY.md`; this
repo owns `test/`, `lesson/`, `apps/site/` and the typst pipeline. Edit the
framework in didact and sync, not in the vendored copies.
