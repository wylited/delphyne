# Syntax modes and the Python x-ray

This fork keeps one kernel (`python`), so this page covers two things: how the
block editor highlights Python, and how much the machine panel teaches when a
block runs. Status: 2026-11-20, synced from didact `cbd94a8`.

## 1. Syntax modes

`Kernel['editorSyntax']` → the CodeMirror extension `editorLanguage()` returns
(`packages/core/src/languages.ts`). Lezer = grammar package; Stream =
`StreamLanguage` over a legacy mode or one written in `asm.ts`/`modes.ts`.

| kernel | editorSyntax | underlying mode | verdict | reason |
| --- | --- | --- | --- | --- |
| `python` | `python` | Stream (legacy `python`) | good | no Lezer Python dependency offline; adequate for lesson blocks |

The `Kernel['editorSyntax']` union still carries the other didact ids —
`asm-intel`, `asm-riscv`, `asm-mips`, `c`, `cpp`, `javascript`, `lua`,
`octave`, `regexp`, `scheme`, `sql`, `typst`, `wat`, `plain` — because
`packages/kernel-python/src/types.ts` mirrors `packages/core/src/kernel.ts`
byte for byte. `languages.ts` resolves every id except `plain`; `modes.ts`
owns the four modes `@codemirror/legacy-modes` does not ship (SQL, regexp,
WAT, Typst). A kernel that is not registered costs nothing: syntax lookup is
data, not a bundle import.

Verification: `packages/core/test/languages.test.ts` scans every
`packages/kernel-*/src/kernel.ts` for `editorSyntax:`, asserts each id is in
the union and resolves to a non-null extension, and drives each written mode's
token function over representative lines asserting the exact token classes.

## 2. Panel depth

Teaching value of `Session.state()` when a block runs: fields with `tip` text,
listings with source-line mapping and row tips, and a panel for the
control-flow/state story of the language.

`python` is deep — Progress, Trace, Call stack, Traceback, grouped Variables,
failing-frame Locals, declared-vs-observed Types, console. The x-ray is
described in §3.

## 3. Python: the x-ray

`packages/kernel-python` no longer reports "no stepping, so just a console".
A run now installs a line hook (`sys.monitoring` where the interpreter has it,
else `sys.settrace`) over the block's own file and returns one rich snapshot:

| section | kind | what it says |
| --- | --- | --- |
| **Progress · running / last run** | `fields` | how many top-level statements the run covered, the line range, percent |
| **Trace · executed lines** | `html` | one row per line: hit count, the source text, the failing row marked, plus a flow sentence (`42 lines executed · loop at line 2: 5 iterations`) |
| **Call stack** | `listing` | frames while paused/at failure, innermost marked |
| **Traceback** | `listing` | failure story with the failing frame marked |
| **Variables · grouped** | `fields` | scalars / collections (`list · len 3 · 3 items`) / functions / classes / modules, in a fixed order, changed marking, previews that keep the length (not a bare `…`) |
| **Locals · failing frame** | `fields` | the innermost frame's locals at the exception |
| **Types · declared vs observed** | `fields` | annotations vs `type(value)`, mismatches marked (`n: int → float`) — the Python analogue of "this register changed" |
| **Console** | `console` | stdout/stderr verbatim, traceback appended once |

Engine side: `src/toolkit.py` (installed into the engine's global namespace as
`lw_*` entry points over `_lw_*` internals; verified against a host CPython in
`test/toolkit.test.ts`); rendering logic in `src/xray.ts`, unit-tested from
plain data in `test/panel.test.ts`. Nothing in this list is a separate console:
the program's own stdout/stderr stays one copyable block, so progress and
traceback chrome live in `fields`/`listing` panels. The block's source is
registered in `linecache` under `lesson.py`, which is what lets CPython put the
source line in a frame; the console traceback is formatted from the lesson's own
frames, so pyodide's `_base.py` internals do not appear in it.

Not done, deliberately: **single-stepping**. CPython's only external pause
points are code-object boundaries, and Pyodide is single-threaded, so a true
line stepper needs a worker + `setInterruptBuffer`/`Atomics` pause-resume.
The honest alternative — exec'ing one top-level statement per engine job —
changes line events and is all-or-nothing at statement granularity. `step()`
stays a no-op and `features.stepping` stays false.
