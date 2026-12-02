import { defineConfig } from 'astro/config';
import { readFileSync } from 'node:fs';
const site = JSON.parse(readFileSync(new URL('./data/site.json', import.meta.url), 'utf8'));

export default defineConfig({
  site: new URL(site.url).origin,
  base: site.base_path,
  output: 'static',
  trailingSlash: 'always',
});
