import fs from 'node:fs/promises';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const runtime = process.env.RESEARCH_RUNTIME ?? 'C:/Users/sorry/.cache/codex-runtimes/codex-primary-runtime/dependencies';
const require = createRequire(path.join(runtime, 'node/package.json'));
const { PresentationFile, FileBlob } = await import(pathToFileURL(require.resolve('@oai/artifact-tool')).href);
const pptx = path.join(root, 'BAO_CAO_CHO_CO/BAO_CAO_NGHIEN_CUU.pptx');
const deck = await PresentationFile.importPptx(await FileBlob.load(pptx));
const build = path.join(root, '_audit/presentation_build');
const previews = path.join(build, 'final_previews');
await fs.mkdir(previews, { recursive: true });
const digest = bytes => createHash('sha256').update(bytes).digest('hex');
const checks = [];
for (let i = 0; i < deck.slides.items.length; i++) {
  const name = `slide-${String(i + 1).padStart(2, '0')}.png`;
  const png = await deck.export({ slide: deck.slides.items[i], format: 'png', scale: 1 });
  const bytes = Buffer.from(await png.arrayBuffer());
  await fs.writeFile(path.join(previews, name), bytes);
  const previous = await fs.readFile(path.join(build, 'previews', name));
  checks.push({ slide: i + 1, identical_to_authoring_preview: digest(bytes) === digest(previous), sha256: digest(bytes) });
}
const result = { pptx_sha256: digest(await fs.readFile(pptx)), slide_count: checks.length, checks };
await fs.writeFile(path.join(build, 'final_render_check.json'), JSON.stringify(result, null, 2));
console.log(JSON.stringify(result));
