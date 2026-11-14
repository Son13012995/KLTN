import fs from 'node:fs/promises';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { parseArgs } from 'node:util';

const root = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const { values } = parseArgs({ options: { output: { type: 'string' } } });
const output = path.resolve(root, values.output ?? '_audit/after_cleanup/report_links.json');
const runtime = process.env.RESEARCH_RUNTIME ?? '';
const require = createRequire(path.join(runtime, 'node/package.json'));
const { marked } = await import(pathToFileURL(require.resolve('marked')).href);
const files = [path.join(root, 'README.md')];
for (const folder of ['archive/progress-reports', 'research/2026-09-07_duckworth-reproduction', 'research/2026-09-18_lp-mine-reproduction', 'src/demos', 'src/demos/duckworth']) {
  for (const entry of await fs.readdir(path.join(root, folder), { withFileTypes: true })) {
    if (entry.isFile() && entry.name.endsWith('.md')) files.push(path.join(root, folder, entry.name));
  }
}
const checked = [], broken = [];
for (const file of files) {
  const links = [];
  marked.walkTokens(marked.lexer(await fs.readFile(file, 'utf8')), token => {
    if (['link', 'image'].includes(token.type)) links.push(token.href);
  });
  for (const href of links) {
    if (/^(https?:|mailto:|#)/i.test(href)) continue;
    const decoded = decodeURIComponent(href.split('#')[0]);
    const target = path.isAbsolute(decoded) ? decoded : path.resolve(path.dirname(file), decoded);
    const item = { file: path.relative(root, file), href, target };
    try { await fs.access(target); checked.push(item); } catch { broken.push(item); }
  }
}
const result = { documents: files.length, checked_local_links: checked.length, broken };
await fs.mkdir(path.dirname(output), { recursive: true });
await fs.writeFile(output, JSON.stringify(result, null, 2));
console.log(JSON.stringify(result, null, 2));
if (broken.length) process.exitCode = 1;
