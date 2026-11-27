import { defineConfig } from 'vite';
import typstPlugin from './typst/vite.ts';

// Engine assets are static files under apps/site/public/vendor-python/,
// copied from the kernel's node_modules by scripts/sync-vendors.mjs, so the
// kernel's default vendor base `<page-base>/vendor-python/` resolves in dev
// and dist with base './' and no bundler magic.
//
// `typstPlugin` pre-renders prose math and static Typst diagrams into
// `virtual:didact-typst`, so no Typst engine ships to the client.

export default defineConfig({
  base: './',
  plugins: [typstPlugin()],
  resolve: {
    alias: {
      '@didact/core': new URL('../../packages/core/src', import.meta.url)
        .pathname,
      '@didact/kernel-python': new URL(
        '../../packages/kernel-python/src',
        import.meta.url,
      ).pathname,
    },
  },
});
