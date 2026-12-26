// No npm dependencies. The tag workflow checks the exact files it is about to publish.
import { createHash } from 'node:crypto';
import { gunzipSync } from 'node:zlib';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { join } from 'node:path';
import assert from 'node:assert/strict';
import { isReleaseTag } from './version.mjs';
import { guideInputs, checkGuide } from './guide-data.mjs';

export const root = fileURLToPath(new URL('../', import.meta.url));
export const read = file => readFileSync(join(root, file));
export const json = file => JSON.parse(read(file).toString('utf8').replace(/^\uFEFF/, ''));
export const modes = ['Combined', 'Armor', 'Frame', 'Cockpit'];
export const digest = bytes => createHash('sha256').update(bytes).digest('hex');
// JSON is tracked as LF in Git. Hash the canonical bytes, including in a
// Windows working tree rebuilt by a program using platform-native newlines.
// The binary library, checkpoints, plates and viewer payloads use exact bytes.
export const manifestDigest = bytes => digest(bytes.toString('utf8').replace(/\r\n/g, '\n'));
export const git = (...args) => execFileSync('git', args,
  { cwd: root, maxBuffer: 256 * 1024 * 1024, windowsHide: true });

// A historical plate is valid only with the exact models it was rendered from.
// A new, uncommitted preview directory will acquire that reference at commit time.
export function checkHistory(version) {
  assert.ok(isReleaseTag(version), 'Expected a release tag like v0.1.0');
  const folder = 'previews/' + version;
  const commit = git('log', '-1', '--format=%H', '--diff-filter=A', '--', folder + '/Combined.png').toString().trim();
  if (commit) {
    const changed = git('diff', '--name-only', commit, '--', folder, 'checkpoints', 'manifests', 'assets/Parts.blend').toString().trim();
    assert.ok(!changed, 'Files differ from the original ' + version + ' snapshot. Check out the matching revision or generate a new version.\n' + changed);
  }
}

export const instructions = draft => guideInputs({ json, read, digest, manifestDigest }, draft);

export function sources(version, data = instructions()) {
  assert.ok(isReleaseTag(version), 'Expected a release tag like v0.1.0');
  const assets = json('manifests/assets.json');
  const shared = {};
  if (assets.some(row => row.parts_sha256)) {
    shared.library = digest(read('assets/Parts.blend'));
    shared.masters = manifestDigest(read('manifests/Parts.json'));
    const index = json('manifests/Parts.json');
    assert.equal(shared.library, index.sha256, 'Mismatched Parts.blend. Run scripts/verify.py.');
    for (const mode of modes) {
      assert.equal(assets.find(row => row.scene === mode).parts_sha256, shared.library, mode);
      for (const part of json('manifests/' + mode + '.json')) {
        assert.equal(part.geometry_id, index.shared_instances[part.id] || part.id, part.id);
        assert.ok(index.meshes[part.geometry_id], 'Missing master ' + part.geometry_id);
      }
    }
  }
  return Object.fromEntries(modes.map(mode => {
    const info = assets.find(a => a.scene === mode);
    const checkpoint = digest(read('checkpoints/' + mode + '.blend'));
    assert.equal(checkpoint, info.sha256, mode + ' has changed. Run scripts/verify.py.');
    return [mode, {
      checkpoint, guide: data.source,
      ...shared,
      parts: manifestDigest(read('manifests/' + mode + '.json')),
      plate: digest(read('previews/' + version + '/' + mode + '.png')),
      installed: info.installed
    }];
  }));
}

export function block(html, id) {
  const start = '<script type="application/json" id="' + id + '">';
  const i = html.indexOf(start);
  assert.ok(i >= 0, 'Missing ' + id);
  return JSON.parse(html.slice(i + start.length, html.indexOf('</script>', i)));
}

// Check the GLB header from the actual page, including guide-only placements.
// The Chrome suite also decodes every primitive and checks for collapsed triangles.
function checkLibrary(text, checksum, models) {
  const bytes = Buffer.from(text, 'base64');
  assert.equal(digest(bytes), checksum, 'Shared geometry payload changed');
  const glb = gunzipSync(bytes);
  assert.equal(glb.toString('ascii', 0, 4), 'glTF');
  assert.equal(glb.readUInt32LE(4), 2);
  assert.equal(glb.readUInt32LE(8), glb.length);
  assert.equal(glb.toString('ascii', 16, 20), 'JSON');
  const doc = JSON.parse(glb.subarray(20, 20 + glb.readUInt32LE(12)));
  const { meshes, shared_instances } = json('manifests/Parts.json');
  assert.deepEqual(doc.meshes.map(m => m.name).sort(), Object.keys(meshes).sort());
  assert.deepEqual(doc.scenes.map(s => s.name), modes);
  assert.equal(doc.scenes[doc.scene].name, 'Combined');
  for (const mesh of doc.meshes) {
    let indices = 0;
    for (const p of mesh.primitives) {
      const pos = doc.accessors[p.attributes.POSITION];
      const view = doc.bufferViews[pos.bufferView];
      assert.equal(pos.componentType, 5126, mesh.name + ' must use Float32 positions');
      assert.equal(view.extensions?.EXT_meshopt_compression?.filter || 'NONE', 'NONE');
      assert.equal(p.mode ?? 4, 4);
      indices += doc.accessors[p.indices].count;
    }
    assert.equal(indices, 3 * meshes[mesh.name].faces, mesh.name);
  }
  const used = new Set();
  for (const scene of doc.scenes) {
    const model = models[scene.name], ids = [], temporary = [];
    for (const i of scene.nodes) {
      assert.ok(!used.has(i), 'Unexpected shared node ' + i);
      used.add(i);
      const n = doc.nodes[i], {part_id, geometry_id, guide_only} = n.extras;
      assert.equal(geometry_id, shared_instances[part_id] || part_id);
      assert.equal(doc.meshes[n.mesh].name, geometry_id);
      assert.deepEqual(n.scale || [1,1,1], [1,1,1], part_id + ' must use a rigid placement');
      (guide_only ? temporary : ids).push(part_id);
    }
    assert.deepEqual(ids.sort(), model.ids);
    assert.deepEqual(temporary, model.extra ? [model.extra.id] : []);
  }
  assert.equal(used.size, doc.nodes.length);
}

export function verify(version, html, draft = false) {
  const data = instructions(draft);
  const record = block(html, 'record');
  assert.equal(record.version, version);
  assert.deepEqual(record.sources, sources(version, data), 'The tagged files do not match the viewer.');
  const models = block(html, 'models');
  checkLibrary(block(html, 'library'), record.geometry, models);
  for (const mode of modes) {
    const item = models[mode];
    assert.equal(digest(JSON.stringify(item)), record.packed[mode], mode + ' payload changed');
    assert.deepEqual(item.ids, json('manifests/' + mode + '.json')
      .filter(p => p.installed).map(p => p.id).sort());
    assert.equal(item.ids.length, record.sources[mode].installed);
    checkGuide(mode, item, data);
  }
  console.log('Verified ' + version + ' · ' + modes.map(m => m + ' ' + models[m].ids.length).join(' / '));
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const version = process.argv[2];
  checkHistory(version);
  const file = process.argv.includes('--review') ? 'cache/viewer/review/index.html' : 'release/index.html';
  verify(version, read(file).toString('utf8'));
}
