// sync-vendors.mjs — materialize the Pyodide engine assets for serving.
//
// The engine is an npm dependency of packages/kernel-python (version and
// integrity pinned by pnpm-lock.yaml); the repo carries only source and
// license text. This copies the five files the browser fetches at engine
// boot into apps/site/public/vendor-python/ so Vite serves them verbatim in
// dev and dist. Run automatically by `pnpm dev` / `pnpm build`; safe to run
// repeatedly (a file is skipped when its size already matches — sources are
// lockfile-pinned, so equal size means the same pinned file).
import { cpSync, existsSync, mkdirSync, statSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');

const GROUPS = [
  {
    dest: 'apps/site/public/vendor-python',
    srcs: [
      'packages/kernel-python/node_modules/pyodide/pyodide.js',
      'packages/kernel-python/node_modules/pyodide/pyodide.asm.mjs',
      'packages/kernel-python/node_modules/pyodide/pyodide.asm.wasm',
      'packages/kernel-python/node_modules/pyodide/python_stdlib.zip',
      'packages/kernel-python/node_modules/pyodide/pyodide-lock.json',
    ],
  },
];

let failed = false;
for (const { dest: destRel, srcs } of GROUPS) {
  const destDir = resolve(root, destRel);
  mkdirSync(destDir, { recursive: true });
  for (const srcRel of srcs) {
    const src = resolve(root, srcRel);
    if (!existsSync(src)) {
      console.error(`sync-vendors: ${srcRel} missing — run pnpm install first`);
      failed = true;
      continue;
    }
    const destFile = resolve(destDir, srcRel.split('/').at(-1));
    if (existsSync(destFile) && statSync(destFile).size === statSync(src).size) continue;
    cpSync(src, destFile);
    console.log(`sync-vendors: ${srcRel} -> ${destFile.slice(root.length + 1)}`);
  }
}
if (failed) process.exitCode = 1;
