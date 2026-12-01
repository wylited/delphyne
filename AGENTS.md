# AGENTS.md — working in this repo

A standalone literate-Python course for interview preparation. Forked from
`../literate-website` (didact) with only the Pyodide Python kernel retained.
pnpm monorepo; packages ship source TS; only `apps/site` builds.

## Repo map

- `packages/core` — org parser, block runtime, navigator rail, panel host,
  textbook theme, syntax modes.
- `packages/kernel-python` — Pyodide-backed `Kernel`/`Session` implementation;
  `toolkit.py` + `xray.ts` build the run's x-ray panel.
- `apps/site` — the site: `src/pages/*.org` plus the kernel registry in
  `src/main.ts`.
- `apps/site/typst` — Node-only build pipeline: prerenders `$...$` math and
  `#+BEGIN_SRC typst :results svg` diagrams into `virtual:didact-typst`.
  No Typst engine ships to the browser; there is no executable Typst kernel
  in this fork. Authoring rules: `docs/typst-web.md`.
- `scripts/sync-vendors.mjs` — copies the five Pyodide files from
  `node_modules` into `apps/site/public/vendor-python/` on dev/build. The
  payload is git-ignored; `pnpm-lock.yaml` pins the engine.
- `scripts/verify_lessons.py` — executes every lesson block and diffs stdout
  against its `#+RESULTS:` block.

## Page contract

Read `CONTENT.md` before editing or adding a lesson. It defines the supported
org subset, the Python-block rules, and the pedagogy ladder. Summary:

- One page = one `.org` in `apps/site/src/pages/`; the stem must be in
  `PAGE_ORDER` in `apps/site/src/main.ts`.
- Blocks are independent programs: fresh namespace, stdlib only, Python
  3.9-compatible source, deterministic output, under ~2 s in Pyodide.
- Every correctness block has a `#+RESULTS:` block that matches stdout
  exactly. Timing blocks omit it.
- Every algorithmic section: problem → constraints → naive + complexity →
  insight → optimal + invariant → asserts → interview notes.
- End pages with `* Drill` and `* Interview notes`.

## Gates

```
pnpm verify                         # lint + all lesson blocks
pnpm typecheck                      # app + Typst pipeline
pnpm test
pnpm build
pnpm lint
pnpm typst:check                    # compile every math/diagram block
```

If pnpm blocks a postinstall (e.g. esbuild), run
`pnpm approve-builds --all -y`.

## Facts that bite

- Pyodide has no `input()`, no network, no numpy. Use literals and stdlib.
- Browser timings are noisy and 5–20× slower than CPython; only ratios are
  meaningful, and benchmark blocks must not claim exact numbers.
- `packages/kernel-python/src/types.ts` must stay byte-identical to
  `packages/core/src/kernel.ts` (enforced by `packages/core/test/mirror.test.ts`).
- `packages/kernel-python/src/toolkit.py` runs inside Pyodide and under a host
  CPython in `test/toolkit.test.ts`; keep it stdlib-only and 3.9-compatible.
  `xray.ts` is pure render logic — panels are tested without Pyodide.
- Syntax modes: `modes.ts` owns sql/regexp/WAT/Typst; all other ids resolve in
  `languages.ts`. A new id must be added to the kernel union mirror and
  `languages.test.ts` pins resolution. See `docs/languages.md`.
- The org renderer supports only the subset in `CONTENT.md`; anything else
  (images, footnotes, blockquotes, nested lists) silently renders wrongly.
- Prose math is Typst `$...$`/`$$...$$`, compiled at build time. A `typst`
  src block is a static diagram only with `:results svg` or `:file`; without
  one it renders read-only. The 79 `diagram` blocks are deliberate ASCII.
- No CDN: the engine is fetched same-origin from `vendor-python/`.

## Updating the didact framework

`packages/core` and `packages/kernel-python` are vendored from a didact
checkout (`../didact` by default, or `DIDACT_DIR`). The repo is standalone:
install, build and test never need didact.

With a clean working tree, run `pnpm didact:sync`, then `pnpm install`,
`pnpm test` and `pnpm didact:check`. The sync owns `src/`, `vendor/`,
`package.json` and `THIRD-PARTY.md`; this repo owns `test/`, `lesson/`,
`apps/site/` and the typst pipeline. Change the framework in didact and sync
it here; do not patch the vendored copies.
