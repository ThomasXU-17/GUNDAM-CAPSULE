import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, writeFileSync, renameSync } from 'node:fs';
import { join } from 'node:path';
import { gzipSync } from 'node:zlib';
import assert from 'node:assert/strict';
import { build } from 'esbuild';
import sharp from 'sharp';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { meshopt } from '@gltf-transform/functions';
import { MeshoptEncoder } from 'meshoptimizer';
import { root, modes, json, read, sources, digest, verify, checkHistory, block, git } from './snapshot.mjs';
import { compareTags } from './version.mjs';

const args = process.argv.slice(2);
const version = args.find(a => !a.startsWith('--'));
const freeze = args.includes('--milestone');
const inputs = sources(version);
const cache = join(root, 'cache/viewer');
const directory = freeze ? 'release' : 'exports';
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

const io = new NodeIO().registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({ 'meshopt.encoder': MeshoptEncoder });

async function pack(mode) {
  const doc = await io.read(join(cache, mode + '.glb'));
  await doc.transform(meshopt({ encoder: MeshoptEncoder, level: 'high', quantizePosition: 15 }));
  const nodes = doc.getRoot().listNodes();
  const ids = nodes.map(n => n.getExtras().part_id).sort();
  const expected = new Map(json('manifests/' + mode + '.json').filter(p => p.installed)
    .map(p => [p.id, p.geometry_id]));
  for (const node of nodes) {
    const item = node.getExtras();
    assert.equal(item.geometry_id, expected.get(item.part_id), mode + ' lost a master ID');
  }
  const bytes = gzipSync(await io.writeBinary(doc), { level: 9 });
  const thumb = await sharp(join(cache, mode + '.png')).trim({ threshold: 2 })
    .webp({ quality: 94 }).toBuffer();
  const plate = await sharp(read('previews/' + version + '/' + mode + '.png'))
    .webp({ quality: 89, effort: 5 }).toBuffer();
  console.log(mode, ids.length, 'parts,', bytes.length, 'compressed bytes,', plate.length, 'plate bytes');
  return { ids, glb: bytes.toString('base64'), thumb: thumb.toString('base64'), plate: plate.toString('base64') };
}

async function makeData() {
  if (!freeze && args.includes('--ui-only')) {
    const cacheData = json('cache/viewer/payload.json');
    assert.deepEqual(cacheData.record.sources, inputs);
    assert.equal(cacheData.record.version, version);
    return cacheData;
  }
  exportScenes();
  await MeshoptEncoder.ready;
  const record = { version, sources: inputs, packed: {}, views: json('configs/render.json').views };
  const models = {};
  for (const mode of modes) {
    models[mode] = await pack(mode);
    record.packed[mode] = digest(JSON.stringify(models[mode]));
  }
  writeFileSync(join(cache, 'payload.json'), JSON.stringify({ record, models }));
  return { record, models };
}

const { record, models } = await makeData();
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
  CSS: css, JS: bundle.outputFiles[0].text.replace(/<\/script/gi, '<\\/script'),
  RECORD: JSON.stringify(record), MODELS: JSON.stringify(models), START: '{}',
  LICENSES: licenses.map(f => f + '\n' + modules(f).toString()).join('\n\n')
};
const html = read('viewer/template.html').toString().replace(/__([A-Z]+)__/g, (_, key) => {
  assert.ok(key in blocks, key);
  return blocks[key];
});
verify(version, html);
const temp = join(cache, 'index-' + process.pid + '.html');
writeFileSync(temp, html);
renameSync(temp, output);
console.log(directory + '/index.html', (Buffer.byteLength(html) / 1048576).toFixed(2), 'MiB');
