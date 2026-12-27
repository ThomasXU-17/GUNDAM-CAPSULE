import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, writeFileSync, renameSync } from 'node:fs';
import { join } from 'node:path';
import assert from 'node:assert/strict';
import { build } from 'esbuild';
import sharp from 'sharp';
import { library } from './library.mjs';
import { root, modes, json, read, sources, instructions, digest, verify, checkHistory, block, git } from './snapshot.mjs';
import { spare, inventory } from './guide-data.mjs';
import { compareTags } from './version.mjs';

const args = process.argv.slice(2);
const version = args.find(a => !a.startsWith('--'));
const freeze = args.includes('--milestone');
const draft = args.includes('--draft-guide');
const review = args.includes('--review');
const localPhotos = args.includes('--local-photos');
assert.ok(!localPhotos || !(freeze || review || draft), 'Local photos require a separate private build');
assert.ok(!(draft && freeze), 'A draft cannot replace the release');
const data = instructions(draft);
const inputs = sources(version, data);
const cache = join(root, 'cache/viewer');
assert.ok(!review || !(freeze || draft), 'A review requires the checked guide and a separate output');
const directory = localPhotos ? 'cache/viewer/local-photos'
  : freeze ? 'release' : review ? 'cache/viewer/review' : 'exports';
const output = join(root, directory, 'index.html');
if (freeze || existsSync(join(root, '.git'))) checkHistory(version);
if (freeze && existsSync(output)) {
  const old = block(read('release/index.html').toString(), 'record').version;
  assert.ok(compareTags(version, old) > 0, 'Use a new version after ' + old);
  assert.equal(git('status', '--porcelain', '--', 'release/index.html').toString().trim(), '',
    'Keep the current release in Git before replacing it.');
}
mkdirSync(cache, { recursive: true });
mkdirSync(join(root, directory), { recursive: true });

function exportScenes() {
  const defaults = [
    'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe',
    '/Applications/Blender.app/Contents/MacOS/Blender'
  ];
  const blender = process.env.BLENDER || defaults.find(p => existsSync(p)) || 'blender';
  console.log('Exporting Blender checkpoints…');
  execFileSync(blender, ['--background', '--factory-startup', '--disable-autoexec',
    '--python-exit-code', '1', '--python', 'viewer/export.py', '--', cache],
    { cwd: root, stdio: ['ignore', 'inherit', 'inherit'], windowsHide: true });
}

async function packGuide(mode) {
  const guide = data.guide.modes[mode], photos = {}, stock = data.stock[mode];
  for (const step of [{ id:inventory(mode) },...guide.steps]) {
    const regions = data.originals.get(step.id);
    photos[step.id] = await Promise.all(regions.map(async ({ path, top, width, height }) => {
      const image = await sharp(read(path)).extract({ left: 0, top, width, height })
        .webp({ quality: 86, effort: 5 }).toBuffer();
      return image.toString('base64');
    }));
  }
  const id = spare(mode);
  return { guide, photos, stock, ...(id ? {extra:{id}} : {}) };
}

async function pack(mode) {
  const ids = json('manifests/' + mode + '.json').filter(p => p.installed).map(p => p.id).sort();
  const thumb = await sharp(join(cache, mode + '.png')).trim({ threshold: 2 })
    .webp({ quality: 94 }).toBuffer();
  const plate = await sharp(read('previews/' + version + '/' + mode + '.png'))
    .webp({ quality: 89, effort: 5 }).toBuffer();
  console.log(mode, ids.length, 'parts,', plate.length, 'plate bytes');
  return { ...await packGuide(mode), pitch:data.pitch[mode], sections:data.sections.modes[mode], scale:data.sections.mm_per_bu,
    ids, thumb: thumb.toString('base64'), plate: plate.toString('base64') };
}

async function makeData() {
  if (!freeze && args.includes('--ui-only')) {
    const cacheData = json('cache/viewer/payload.json');
    // Local drafts may update choreography without rerendering all four kits.
    if (draft) {
      for (const mode of modes) {
        const cached = cacheData.record.sources[mode];
        cached.guide.instructions = data.source.instructions;
        cached.guide.sections = data.source.sections;
        cached.guide.mates = data.source.mates;
        cached.guide.preparation = data.source.preparation;
        cached.guide.focus = data.source.focus;
        cacheData.models[mode].sections = data.sections.modes[mode];
        cacheData.models[mode].scale = data.sections.mm_per_bu;
        cacheData.models[mode].guide = data.guide.modes[mode];
        cacheData.record.packed[mode] = digest(JSON.stringify(cacheData.models[mode]));
      }
    }
    assert.deepEqual(cacheData.record.sources, inputs);
    assert.equal(cacheData.record.version, version);
    return cacheData;
  }
  exportScenes();
  const record = { version, sources: inputs, packed: {}, views: json('configs/render.json').views };
  const models = {};
  for (const mode of modes) {
    models[mode] = await pack(mode);
    record.packed[mode] = digest(JSON.stringify(models[mode]));
  }
  const packed = await library(cache, models, json);
  record.geometry = digest(Buffer.from(packed, 'base64'));
  const output = { record, models, packed };
  writeFileSync(join(cache, 'payload.json'), JSON.stringify(output));
  return output;
}

// Keep private originals out of the shared model cache and public builds.
function packReferences() {
  const photos = execFileSync(process.env.PYTHON || 'python', ['-B', '-X', 'utf8', '-m', 'references.script.export.viewer'], {
    cwd: root, encoding: 'utf8', maxBuffer: 256 * 1024 * 1024, windowsHide: true
  });
  return '<script type="application/json" id="referencePhotos">' + photos.replace(/</g, '\\u003c') + '</script>';
}

const references = localPhotos ? packReferences() : '';
const { record, models, packed } = await makeData();
const bundle = await build({
  entryPoints: [join(root, 'viewer/main.js')], bundle: true, write: false, format: 'iife',
  minify: true, legalComments: 'none', target: 'es2022'
});
const fonts = ['barlow-condensed', 'chakra-petch'];
const modules = file => read('viewer/node_modules/' + file);
const licenses = ['three/LICENSE', 'meshoptimizer/LICENSE.md', ...fonts.map(f => '@fontsource/' + f + '/LICENSE')];
const css = read('viewer/style.css').toString().replace(/__FONT_(\d)__/g, (_, index) => {
  const f = fonts[index];
  return modules('@fontsource/' + f + '/files/' + f + '-latin-700-normal.woff2').toString('base64');
});
const blocks = {
  TITLE: 'RX-78-2 · GUNDAM CAPSULE · ' + version,
  REFERENCES: references,
  CSS: css, JS: bundle.outputFiles[0].text.replace(/<\/script/gi, '<\\/script'),
  LIBRARY: JSON.stringify(packed), RECORD: JSON.stringify(record), MODELS: JSON.stringify(models), START: '{}',
  LICENSES: licenses.map(f => f + '\n' + modules(f).toString()).join('\n\n')
};
const html = read('viewer/template.html').toString().replace(/__([A-Z]+)__/g, (_, key) => {
  assert.ok(key in blocks, key);
  return blocks[key];
});
verify(version, html, draft);
const temp = join(cache, 'index-' + process.pid + '.html');
writeFileSync(temp, html);
renameSync(temp, output);
console.log(directory + '/index.html', (Buffer.byteLength(html) / 1048576).toFixed(2), 'MiB');
