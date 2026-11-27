# Typst content layer (build time)

This fork ships the didact **content pipeline** for Typst, not the executable
Typst kernel: formulas and static diagrams are compiled once when the site is
built (or on a Vite dev reload), and the browser only performs lookups.

| | this repo |
|---|---|
| code | `apps/site/typst/{engine,prerender,check,vite,cli}.ts` |
| runs | Node, once at build/dev |
| output | `virtual:didact-typst` → `TypstArtifacts` |
| state | one serialized compiler for the whole build |
| shipped engine | none |
| blocks | `#+BEGIN_SRC typst :results svg` / `:file x.svg` only |

The course prose and its `diagram` blocks are plain ASCII on purpose; Typst is
available when a figure needs real geometry, packages, or typeset math.

## Which layer does a block get?

`isTypstDiagram` in `packages/core/src/typst-source.ts` decides from the
`#+BEGIN_SRC` header alone:

| header | owner |
|---|---|
| `#+BEGIN_SRC typst :results svg` | static diagram, build pipeline |
| `#+BEGIN_SRC typst :file <path>` | static diagram, build pipeline (same handling) |
| `#+BEGIN_SRC typst` (no header) | read-only listing: this repo registers no Typst kernel |
| any other language | untouched by the Typst layer |

`renderDocument` emits `<figure class="lw-figure lw-diagram">` with the SVG for
a static diagram; without a `:results svg`/`:file` header the block goes
through the normal read-only branch. The pipeline never ships to the browser.

## Artifact contract

Produced by `prerenderOrgPages` in `apps/site/typst/prerender.ts`, typed in
`packages/core/src/typst-source.ts`:

```ts
interface TypstArtifacts {
  math: Record<string, TypstMathArtifact>; // TypstMathArtifact = { mathml, svg }
  diagrams: Record<string, string>;        // self-contained <svg>
  mathCss: string;                         // Typst's MathML layout CSS
}
```

| artifact | key | value |
|---|---|---|
| `math` | `mathKey(src, display)` = `"I:"`/`"D:"` + `normalizeTypst(src)` | `{ mathml, svg }` |
| `diagrams` | `diagramKey(src)` = `normalizeTypst(block code)` | `<svg>…</svg>` |
| `mathCss` | none, one string | Typst's MathML layout CSS, taken from the first HTML compile |

`normalizeTypst` is `src.trim()` only; keys must not collapse inner whitespace
(two blocks can differ only inside a string literal). Both sides call the same
function, never reimplement it.

Lookup and fallback (`packages/core/src/render.ts`):

| site | found | missing |
|---|---|---|
| inline/display math | `span.lw-math` gets `mathml`, or `svg` when `typst.math === 'svg'` or the browser lacks `MathMLElement` | `span.lw-math.lw-math-missing` with literal `$src$` (display: `$$src$$`) |
| diagram | `figure.lw-figure.lw-diagram` with the SVG, plus `figcaption` when the block has `#+CAPTION:` | `pre.lw-diagram-missing` reading `Figure unavailable.` and a `console.error` naming the block's first line |

`mathCss` is injected once per mounted document by `packages/core/src/site.ts`.
`engine.ts` keeps the first non-empty payload, and compiles a trivial `$ x $`
if a page set has no math at all.

## Authoring rules

| syntax | meaning |
|---|---|
| `$…$` | inline math, compiled at build time; recognised in the title, subtitle, headings, paragraphs, list items, table cells, and `#+CAPTION:` |
| `$$…$$` | display math (a convention: the renderer gives it a block wrapper wherever it appears) |
| `=code=` / `~verbatim~` | literal; a `$` inside never becomes math |
| `\$` | literal dollar |
| unmatched `$`, `$ x $` (space inside) | literal text, no compile |
| `#+CAPTION: text` | attached to the next `#+BEGIN_SRC` block of any language; rendered as `<figcaption>` only for static diagrams |
| `:results svg` | static diagram |
| `:file x.svg` | static diagram (the path is otherwise ignored) |
| `#+BEGIN_COMMENT` … `#+END_COMMENT` | hides every line between the markers at parse time |
| `// …` / `/* … */` | Typst comments inside a `#+BEGIN_SRC typst` block |

A diagram block owns its own layout. `compileDiagram` prepends

```typ
#set page(width: auto, height: auto, margin: 6pt)
```

so a block that says nothing is tightly cropped. Widen the gutter with
`#set page(margin: 18pt)` only when a figure needs air — a set rule merges, so
width and height stay `auto`. `#set text(size: …)` is the one line worth
keeping when labels need to be smaller or larger. A block must produce exactly
one page: a `#pagebreak()` fails the build with
`typst produced N SVG pages for one figure`. The formula SVG fallback uses the
same auto-size rule with `margin: 0pt` and `fill: none`, and removes Typst's
page-sized white background path.

Responsive rule (in `engine.ts`): the SVG width in points is converted at
96 dpi (`pt * 4/3`); above **680 px** the `width`/`height` attributes are
replaced with `width="100%"` and `style="height:auto"`. Narrow diagrams keep
their intrinsic size.

Package APIs are not wrapped; pin `@preview/name:version` imports in the org
source (they are part of the page text, not a lockfile).

## Build cache and mirrors

Package archives are cached on disk at `apps/site/.typst-cache/` (git-ignored).
One file per archive URL, named from the URL path, so
`https://packages.typst.org/preview/fletcher-0.5.8.tar.gz` becomes
`preview_fletcher-0.5.8.tar.gz`. Only `res.ok` responses are stored, a cached
file that does not decompress as a complete gzip stream counts as a miss,
writes are atomic (temp file plus rename), and a failing read/write logs one
warning instead of failing the build. A package download failure throws with
the URL and HTTP status, after one retry for 5xx and network errors.

| variable | effect |
|---|---|
| `TYPST_PACKAGE_BASE_URL` | mirror base for archives and `packageBaseUrl` (default `https://packages.typst.org`) |
| `TYPST_NO_PACKAGE_CACHE=1` | skip cache reads and writes; the fetch wrapper and in-flight dedupe stay |

Artifacts are memoized in the process: a running dev server does not recompile
unchanged blocks, and the cache is keyed by URL, not by version constraint.

## Commands

```sh
pnpm typst:check               # compile every formula/diagram in src/pages
node apps/site/typst/cli.ts <pagesDir> --out <dir>   # also write each SVG
pnpm build                     # prerender + Vite build
```

`pnpm typecheck` typechecks the Node-side pipeline through
`apps/site/tsconfig.typst.json`; `pnpm test` runs the pipeline's tests with the
rest of the suite.

When the artifact set is empty the site still builds: the pipeline compiles one
trivial formula to obtain Typst's MathML layout CSS (≈1.5 KB) and ships an
empty `math`/`diagrams` map.
