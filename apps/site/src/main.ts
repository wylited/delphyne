// Thin composition layer (see docs/architecture.md in the parent project):
// everything — org parsing, block runtimes, machine panel, theme — lives in
// @didact/core. This site supplies one page list and one kernel.
import { mountSite } from '@didact/core';
import type { PageSpec } from '@didact/core';
import { pythonKernel } from '@didact/kernel-python';
// Pre-rendered prose math and static diagrams; compiled from the org pages
// by apps/site/typst/vite.ts.
import typstArtifacts from 'virtual:didact-typst';

// Nav order, by page file stem (not alphabetical, not glob order).
const PAGE_ORDER = [
  'start',
  'python-basics',
  'strings-api',
  'collections-api',
  'heapq-bisect-itertools',
  'classes-oop',
  'arrays-windows',
  'hashing',
  'stacks-queues',
  'linked-lists',
  'trees-heaps',
  'graphs',
  'dp',
  'drills',
] as const;

// Every lesson is one .org file in src/pages; the nav title comes from its
// #+TITLE: line (the file stem is the fallback).
const sources = import.meta.glob('./pages/*.org', {
  query: '?raw',
  import: 'default',
  eager: true,
}) as Record<string, string>;

const pages: PageSpec[] = [];
for (const name of PAGE_ORDER) {
  const orgSource = sources[`./pages/${name}.org`];
  if (orgSource === undefined) {
    console.warn(`apps/site: page "${name}" is in PAGE_ORDER but ./pages/${name}.org does not exist — skipped`);
    continue;
  }
  pages.push({
    title: orgSource.match(/^#\+TITLE:\s*(.+)$/m)?.[1]?.trim() || name,
    orgSource,
    file: `${name}.org`,
  });
}
for (const path of Object.keys(sources)) {
  if (PAGE_ORDER.includes(path.replace(/^\.\/pages\/|\.org$/g, '') as never)) continue;
  console.warn(`apps/site: ${path} is not in PAGE_ORDER — page not shown (add its stem to PAGE_ORDER in src/main.ts)`);
}
if (pages.length === 0) throw new Error('apps/site: no pages resolved — check src/pages/*.org and PAGE_ORDER');

const root = document.getElementById('root');
if (!root) throw new Error('apps/site: #root not found');

// the lesson list is the primary way around the course; the in-page
// contents are one click away (and always reachable by scrolling)
mountSite({
  root,
  kernels: [pythonKernel],
  pages,
  brand: 'Delphyne',
  // Shares the wylited.github.io origin with the didact showcase, so site
  // state (nav choice, progress, drafts) needs its own storage namespace.
  storagePrefix: 'delphyne',
  navView: 'pages',
  typst: { artifacts: typstArtifacts },
});
