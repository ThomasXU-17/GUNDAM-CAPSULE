// Pages contains the standalone viewers and a redirect only. Never copy the repo.
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import assert from 'node:assert/strict';
import { block, git } from './snapshot.mjs';
import { compareTags, isReleaseTag } from './version.mjs';

export function site(directory, releases, getHTML) {
  const tags = [...new Set(releases)].filter(isReleaseTag).sort((a, b) => compareTags(b, a));
  assert.ok(tags.length, 'No published viewer releases');
  // A fresh directory keeps retired versions and unrelated files out of Pages.
  mkdirSync(directory);
  const marker = '<script type="application/json" id="published">[]</script>';
  const links = marker.replace('[]', JSON.stringify(tags));
  for (const tag of tags) {
    const html = getHTML(tag);
    assert.equal(block(html, 'record').version, tag, 'Mismatched tag ' + tag);
    assert.ok(html.includes(marker), 'Missing version picker for ' + tag);
    const folder = join(directory, tag);
    mkdirSync(folder);
    writeFileSync(join(folder, 'index.html'), html.replace(marker, links));
  }
  const latest = './' + tags[0] + '/';
  writeFileSync(join(directory, 'index.html'), '<!doctype html><html lang="zh-CN">' +
    '<meta charset="utf-8"><meta http-equiv="refresh" content="0;url=' + latest + '">' +
    '<title>GUNDAM CAPSULE</title><a href="' + latest + '">打开 ' + tags[0] + ' 模型 · <span lang="en">Open model</span></a></html>');
  console.log('Pages:', tags.join(', '));
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const [, , destination, list, verified] = process.argv;
  site(destination, readFileSync(list, 'utf8').trim().split(/\s+/),
    tag => verified ? readFileSync(join(verified, tag, 'index.html'), 'utf8')
      : git('show', 'refs/tags/' + tag + ':release/index.html').toString('utf8'));
}
