// Browser smoke tests for the actual distributable, including file:// and no WebGL.
import { chromium } from 'playwright-core';
import { strict as assert } from 'node:assert';
import { mkdirSync, mkdtempSync, readdirSync, readFileSync } from 'node:fs';
import { createServer } from 'node:http';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { root, read, block, verify, digest, manifestDigest, instructions } from './snapshot.mjs';
import { site } from './site.mjs';
import { guideTest, paper } from './guide-test.mjs';
import { kinematicTest } from './kinematic-test.mjs';
import { compareTags, isReleaseTag } from './version.mjs';

const review = process.argv.includes('--review');
assert.ok(!review || !(process.argv.includes('--release') || process.argv.includes('--draft-guide')));
const file = review ? 'cache/viewer/review/index.html' :
  process.argv.includes('--release') ? 'release/index.html' : 'exports/index.html';
const hosted = process.argv.includes('--hosted');
const work = join(root, 'cache/viewer/tests');
mkdirSync(work, { recursive: true });
const html = read(file).toString('utf8');
const record = block(html, 'record');
const draft=process.argv.includes('--draft-guide');
assert.ok(!(draft && process.argv.includes('--release')));
verify(record.version, html, draft);
const sheet = read('manifests/Combined.json').toString('utf8').replace(/\r\n/g, '\n');
assert.equal(manifestDigest(Buffer.from(sheet.replace(/\n/g, '\r\n'))), digest(sheet));
assert.notEqual(manifestDigest(Buffer.from(sheet + ' ')), digest(sheet));
for (const tag of ['v1', 'v0.1', '0.1.0', 'v0.01.0', 'v01.0.0', 'v0.1.00', 'v0.1.0-rc', 'v0.1.0/..']) {
  assert.ok(!isReleaseTag(tag), tag);
}
const ordered = ['v0.1.0', 'v0.1.2', 'v0.1.10', 'v0.2.0', 'v0.10.0', 'v1.0.0', 'v10.0.0'];
assert.deepEqual([...ordered].reverse().sort(compareTags), ordered);
assert.equal(compareTags('v0.1.0', 'v0.1.0'), 0);
await kinematicTest(block(html,'models'),instructions(draft).probes,
  block(html,'library'),JSON.parse(read('manifests/Parts.json')).meshes);
const browser = await chromium.launch({
  ...(process.env.CHROME ? { executablePath: process.env.CHROME } : { channel: 'chrome' }),
  headless: true, args: ['--enable-unsafe-swiftshader']
});
const errors = [];
const external = [];
const start = pathToFileURL(join(root, file)).href;
const chinese = '[data-lang="zh-CN"]';
const english = '[data-lang="en"]';

async function open(url = start, options = {}, noGL = false) {
  const page = await browser.newPage({ offline: true, viewport: { width: 1440, height: 900 }, ...options });
  page.setDefaultTimeout(hosted ? 120000 : 30000);
  page.on('pageerror', error => errors.push(error.message));
  page.on('request', request => {
    if (/^https?:/i.test(request.url())) external.push(request.url());
  });
  if (noGL) await page.addInitScript(disableWebGL);
  await page.goto(url);
  await ready(page);
  return page;
}

function disableWebGL() {
  const context = HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext = function(type, ...args) {
    return type === 'webgl2' ? null : context.call(this, type, ...args);
  };
}

async function ready(page) {
  await page.waitForFunction(() => !document.querySelector('#save').disabled && !!document.querySelector('#kitName').textContent);
  await page.evaluate(() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(() => done(true)))));
}

async function download(page, selector, name) {
  const [dl] = await Promise.all([page.waitForEvent('download'), page.click(selector)]);
  const filename = join(work, name);
  await dl.saveAs(filename);
  return filename;
}

async function checkSite() {
  const destination = join(mkdtempSync(join(work, 'pages-')), 'site');
  const version = record.version;
  // A minimal earlier/later test fixture exercises numeric ordering and links.
  // Only the genuine viewer is ever opened as a model.
  const sample = version === 'v0.1.0' ? 'v0.10.0' : 'v0.1.0';
  const fixture = '<script type="application/json" id="record">{"version":"' + sample +
    '"}</script><script type="application/json" id="published">[]</script>';
  site(destination, [version, sample, version, 'v1', 'v0.1', '../'], tag => tag === version ? html : fixture);
  assert.deepEqual(readdirSync(destination).sort(), ['index.html', version, sample].sort());
  const [latest, previous] = [version, sample].sort((a, b) => compareTags(b, a));
  const prefix = '/GUNDAM-CAPSULE/';
  const server = createServer((request, response) => {
    const url = request.url;
    if (![prefix, prefix + version + '/', prefix + sample + '/'].includes(url)) {
      response.writeHead(404).end();
      return;
    }
    response.setHeader('Content-Type', 'text/html; charset=utf-8');
    response.end(readFileSync(join(destination, url.slice(prefix.length), 'index.html')));
  });
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  const base = 'http://127.0.0.1:' + server.address().port + prefix;
  const page = await browser.newPage();
  try {
    if (hosted) await page.addInitScript(disableWebGL);
    await page.goto(base);
    await page.waitForURL(base + latest + '/');
    await page.goto(base + version + '/');
    await ready(page);
    assert.equal(await page.textContent('#version'), version);
    await page.click('#version');
    assert.deepEqual(await page.locator('#history a').allTextContents(), [latest, previous]);
    assert.equal(await page.textContent('#history [aria-current]'), version);
    await page.locator('#history a:not([aria-current])').click();
    await page.waitForURL(base + sample + '/');
    console.log('PASS versioned HTTP pages, archive links and latest redirect');
  } finally {
    await page.close();
    server.close();
  }
}

function triangle() {
  // Tiny, uncompressed glTF 2.0 binary with one triangle for the local-file path.
  const spec = JSON.stringify({
    asset: { version: '2.0' }, scene: 0, scenes: [{ nodes: [0] }], nodes: [{ mesh: 0 }],
    meshes: [{ primitives: [{ attributes: { POSITION: 0 } }] }],
    buffers: [{ byteLength: 36 }], bufferViews: [{ buffer: 0, byteLength: 36 }],
    accessors: [{ bufferView: 0, componentType: 5126, count: 3, type: 'VEC3', min: [-1, -1, 0], max: [1, 1, 0] }]
  });
  const json = Buffer.from(spec.padEnd(Math.ceil(spec.length / 4) * 4, ' '));
  const bin = Buffer.from(new Float32Array([-1, -1, 0, 1, -1, 0, 0, 1, 0]).buffer);
  const header = (...fields) => Buffer.from(Uint32Array.from(fields).buffer);
  return Buffer.concat([header(0x46546c67, 2, 28 + json.length + bin.length, json.length, 0x4e4f534a),
    json, header(bin.length, 0x004e4942), bin]);
}

// Hosted runners rasterize WebGL on the CPU. Exercise a real, stationary scene
// without repeatedly taking screenshots while orbit damping is still active.
async function hostedTest() {
  const p = await open(start, { viewport: { width: 390, height: 700 }, hasTouch: true });
  assert.equal(await p.getAttribute('#live', 'aria-pressed'), 'true');
  assert.equal(await p.getAttribute('html', 'lang'), 'zh-CN');
  assert.equal(await p.textContent('#count'), record.sources.Combined.installed + ' 个零件');
  await p.tap(english);
  assert.equal(await p.textContent('#count'), record.sources.Combined.installed + ' parts');
  assert.equal(await p.getAttribute('html', 'lang'), 'en');
  await p.close();
  console.log('PASS offline WebGL scene and bilingual touch controls');
  const gallery = await open(start, {}, true);
  for (const [i, kit] of ['Combined', 'Armor', 'Frame', 'Cockpit'].entries()) {
    await gallery.click('#choices button:nth-child(' + (i + 1) + ')');
    await ready(gallery);
    assert.equal(await gallery.textContent('#count'), record.sources[kit].installed + ' 个零件');
    await gallery.locator('#plate').evaluate(img => img.decode());
    assert.deepEqual(await gallery.locator('#plate').evaluate(img => [img.naturalWidth, img.naturalHeight]), [4200, 2700]);
  }
  await gallery.close();
  console.log('PASS all four offline render sheets');
}

async function fullTest() {
  const p = await open();
  const pressed = id => p.getAttribute(id, 'aria-pressed');
  assert.equal(await pressed('#live'), 'true');
  assert.equal(await p.textContent('#count'), record.sources.Combined.installed + ' 个零件');
  assert.equal(await p.getAttribute('html', 'lang'), 'zh-CN');
  assert.equal(await pressed(chinese), 'true');
  const desktop = await p.screenshot({ path: join(work, 'Desktop.png') });
  await p.click(english);
  assert.equal(await p.getAttribute('html', 'lang'), 'en');
  assert.equal(await pressed(english), 'true');
  assert.equal(await p.textContent('#count'), record.sources.Combined.installed + ' parts');
  assert.equal(await p.getAttribute('#capture', 'aria-label'), 'Save current view as PNG');
  assert.deepEqual(await p.locator('#choices span').allTextContents(), ['Combined', 'Armor', 'Frame', 'Cockpit']);
  await p.screenshot({ path: join(work, 'English.png') });
  await p.click('#version');
  assert.equal(await p.textContent('#infoTitle'), 'RX-78-2 · Version ' + record.version);
  assert.match(await p.textContent('#checks'), new RegExp(record.sources.Combined.installed + ' parts'));
  await p.click('#info button');
  await p.click('#still');
  await p.click('#more');
  const scale = await p.locator('#plate').evaluate(el => el.style.width);
  await p.click(chinese);
  assert.equal(await p.locator('#plate').evaluate(el => el.style.width), scale);
  assert.equal(await pressed('#still'), 'true');
  await p.click('#live');
  console.log('PASS initial 3D scene, language switching and render gallery');
  await p.mouse.move(535, 395);
  await p.mouse.down();
  await p.mouse.move(695, 435, { steps: 6 });
  await p.mouse.up();
  await p.mouse.wheel(0, -320);
  await p.waitForTimeout(450);
  assert.notDeepEqual(await p.screenshot(), desktop);
  await p.click('#home');
  await p.click('#spin');
  assert.equal(await pressed('#spin'), 'true');
  await p.click(english);
  assert.equal(await p.textContent('#spin'), 'Stop rotation');
  await p.click(chinese);
  await p.click('#spin');
  await p.click('[data-angle=front]');
  await p.mouse.click(535, 276);
  await p.waitForSelector('#selected');
  assert.match(await p.textContent('#partCode'), /^Armor_/);
  await p.click('#isolate');
  assert.equal(await p.isDisabled('#amount'), true);
  await p.click(english);
  assert.equal(await p.textContent('#isolate'), 'Show assembly');
  assert.equal(await p.isDisabled('#amount'), true);
  await p.click('#isolate');
  await p.click('#browse');
  assert.equal(await p.getAttribute('#filter', 'placeholder'), 'Search by ID or name');
  await p.fill('#filter', '天线');
  assert.ok((await p.locator('#rows').innerText()).includes('V-Fin Antenna'));
  if (record.sources.Combined.library) {
    await p.fill('#filter', 'Frame_17_Front_L');
    assert.equal(await p.locator('#rows>div').count(), 4);
    await p.locator('#rows>div').last().locator('button').first().click();
    assert.equal(await p.textContent('#master'), 'Master Frame_17_Front_L');
    assert.ok(await p.isVisible('#master'));
  }
  await p.fill('#filter', 'Armor_15');
  assert.equal(await p.locator('#rows>div').count(), 1);
  await p.click('#rows button:first-child');
  assert.equal(await p.textContent('#partName'), 'V-Fin Antenna');
  await p.click(chinese);
  assert.equal(await p.inputValue('#filter'), 'Armor_15');
  assert.equal(await p.textContent('#partName'), 'V 字天线');
  await p.fill('#filter', 'V Fin');
  assert.ok((await p.locator('#rows').innerText()).includes('V 字天线'));
  await p.click('#hidePart');
  assert.equal(await p.textContent('#reveal'), '恢复隐藏 (1)');
  await p.click('#reveal');
  await p.click('#back');
  await p.fill('#amount', '100');
  await ready(p);
  await p.screenshot({ path: join(work, 'Exploded.png') });
  await p.click('#home');
  assert.equal(await p.inputValue('#amount'), '0');
  console.log('PASS rotation, selection, part search, hiding and reset');
  if (!draft) {
    await p.click('#lookUp');
    assert.equal(await p.inputValue('#pitch'),'-6');
    assert.match(await p.textContent('#frontStroke'),/^\+/);
    assert.match(await p.textContent('#rearStroke'),/^-/);
    await p.click('#linkage');
    assert.equal(await p.getAttribute('#linkage','aria-pressed'),'true');
    await p.click('#lookDown');
    assert.equal(await p.inputValue('#pitch'),'6');
    assert.match(await p.textContent('#rearStroke'),/^\+/);
    await p.screenshot({ path: join(work, 'Struts.png') });
    const trial=await download(p,'#save','Pitch.html');
    const again=await open(pathToFileURL(trial).href);
    assert.equal(await again.inputValue('#pitch'),'6');
    assert.equal(await again.getAttribute('#linkage','aria-pressed'),'true');
    await again.close();
    await p.click('#playPitch');
    await p.waitForFunction(()=>+document.getElementById('pitch').value<5);
    await p.click('#centerPitch');
    assert.equal(await p.inputValue('#pitch'),'0');
    await p.fill('#pitch','-2.3');
    await p.fill('#amount','30');
    assert.equal(await p.inputValue('#pitch'),'0');
    assert.equal(await p.getAttribute('#linkage','aria-pressed'),'false');
    await p.click('#lookUp');
    assert.equal(await p.inputValue('#amount'),'0');
    await p.click('#walk');
    assert.equal(await p.inputValue('#pitch'),'0');
    await p.click('#live');
    await p.click('#home');
    const phone=await open(start+'#pitch/Frame/struts',{
      reducedMotion:'reduce',hasTouch:true,viewport:{width:390,height:844}
    });
    assert.equal(await phone.textContent('#kitName'),'内构');
    assert.equal(await phone.getAttribute('#linkage','aria-pressed'),'true');
    assert.equal(await phone.getAttribute('#playPitch','aria-pressed'),'false');
    await phone.tap(english);
    await phone.tap('#lookDown');
    assert.equal(await phone.inputValue('#pitch'),'6');
    assert.match(await phone.textContent('#rearStroke'),/^\+/);
    await phone.close();
    console.log('PASS four-strut inspection, saved pitch, mobile links and neutral handoff to the guide');
  }
  for (const [index, kit] of ['Combined', 'Armor', 'Cockpit', 'Frame'].entries()) {
    const slot = [1, 2, 4, 3][index];
    await p.click('#choices button:nth-child(' + slot + ')');
    await ready(p);
    assert.equal(await p.textContent('#count'), record.sources[kit].installed + ' 个零件');
    assert.equal(await pressed('#live'), 'true');
    const neck = !draft && ['Frame','Combined'].includes(kit);
    assert.equal(await p.isVisible('#neck'),neck);
    if (neck) {
      await p.click('#lookDown');
      assert.equal(await p.inputValue('#pitch'),'6');
      assert.match(await p.textContent('#frontStroke'),/^-/);
      await p.click('#linkage');
      await p.click('#home');
      assert.equal(await p.inputValue('#pitch'),'0');
      assert.equal(await pressed('#linkage'),'false');
    }
    await p.click('#still');
    await p.locator('#plate').evaluate(img => img.decode());
    assert.deepEqual(await p.locator('#plate').evaluate(img => [img.naturalWidth, img.naturalHeight]), [4200, 2700]);
    await p.click('#more');
    await p.click('#home');
    await p.click('#live');
    console.log('PASS ' + kit + ' model and plate');
  }
  await p.click('[data-angle=back]');
  await p.click('button[data-light=warm]');
  await p.fill('#amount', '47');
  await p.click('#browse');
  await p.fill('#filter', 'Frame_01_L');
  await p.click('#rows button:first-child');
  await p.click('#back');
  await p.click(english);
  const png = await download(p, '#capture', 'Capture.png');
  assert.ok(readFileSync(png).byteLength > 40000);
  const saved = await download(p, '#save', 'Saved.html');
  const savedPage = await open(pathToFileURL(saved).href);
  assert.equal(await savedPage.textContent('#version'), record.version);
  assert.equal(await savedPage.textContent('#kitName'), 'Frame');
  assert.equal(await savedPage.textContent('#partName'), 'Left Shoulder Rotor');
  await savedPage.click(chinese);
  assert.equal(await savedPage.textContent('#kitName'), '内构');
  assert.equal(await savedPage.getAttribute('#stage', 'data-light'), 'warm');
  assert.equal(await savedPage.inputValue('#amount'), '47');
  assert.equal(await savedPage.textContent('#partCode'), 'Frame_01_L');
  assert.equal(await savedPage.getAttribute('[data-angle=back]', 'aria-pressed'), 'true');
  await savedPage.close();
  console.log('PASS PNG capture and saved offline viewer state');
  await p.setInputFiles('#file', { name: 'Broken.glb', mimeType: 'model/gltf-binary', buffer: Buffer.alloc(4) });
  await p.getByText('Choose a valid GLB 2.0 model.').waitFor();
  await p.click(chinese);
  assert.equal(await p.textContent('#note'), '请选择有效的 GLB 2.0 模型。');
  await p.setInputFiles('#file', { name: 'Test.glb', mimeType: 'model/gltf-binary', buffer: triangle() });
  await p.waitForSelector('#app.local');
  await p.click(english);
  assert.equal(await p.textContent('#kitName'), 'Local GLB');
  const custom = await download(p, '#save', 'Local.html');
  const customHTML = readFileSync(custom).toString();
  assert.deepEqual(Object.keys(block(customHTML, 'models')), ['Local']);
  assert.equal(block(customHTML, 'library'), null);
  const embedded = await open(pathToFileURL(custom).href);
  assert.equal(await embedded.textContent('h1'), 'Test');
  assert.equal(await embedded.textContent('#kitName'), 'Local GLB');
  await embedded.click(chinese);
  assert.equal(await embedded.textContent('#kitName'), '本地 GLB');
  assert.ok(!await embedded.isVisible('#return'));
  await embedded.close();
  await p.click('#return');
  await ready(p);
  assert.equal(await p.textContent('#kitName'), 'Combined');
  await p.click(chinese);
  assert.equal(await p.textContent('#kitName'), '合体');
  await p.close();
  console.log('PASS Chinese/English controls, bilingual part search, offline 3D, assemblies, plates, selection, share and GLB import');
  const phone = await open(start, { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  await phone.screenshot({ path: join(work, 'Mobile.png'), fullPage: true });
  assert.ok(await phone.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  await phone.tap(english);
  await phone.screenshot({ path: join(work, 'MobileEnglish.png'), fullPage: true });
  for (const width of [320, 375, 390, 600, 768, 920, 1101, 1280]) {
    await phone.setViewportSize({ width, height: 844 });
    assert.ok(await phone.evaluate(() => {
      const rect = selector => document.querySelector(selector).getBoundingClientRect();
      const nav = rect('#walk'), langs = rect('.languages');
      return document.documentElement.scrollWidth <= innerWidth &&
        (nav.right <= langs.left || nav.top >= langs.bottom) && rect('#save').right <= innerWidth &&
        rect('#home').right <= innerWidth && rect('.identity').right <= rect('.actions').left &&
        rect('#save').right > innerWidth - 60;
    }), 'English control layout at ' + width + 'px');
  }
  await phone.setViewportSize({ width: 390, height: 844 });
  await phone.tap(chinese);
  await phone.tap('#choices button:nth-child(2)');
  await ready(phone);
  assert.equal(await phone.textContent('#kitName'), '外甲');
  await phone.tap('#browse');
  const first = '#rows>div:first-child button:first-child';
  assert.equal(await phone.textContent(first+' small'), 'Armor_01_Arm_L');
  await phone.tap(first);
  assert.equal(await phone.textContent('#partCode'), 'Armor_01_Arm_L');
  await phone.tap('#browse');
  await phone.fill('#filter','Armor_01_C');
  assert.equal(await phone.locator('#rows>div').count(),1);
  await phone.tap(first);
  assert.equal(await phone.textContent('#partCode'), 'Armor_01_C');
  await phone.close();
}

try {
  if (hosted) await hostedTest();
  else if (!process.argv.includes('--guide-only')) await fullTest();
  await guideTest({open,ready,download,work,start,hosted,draft});
  const fallback = await open(start, {}, true);
  assert.equal(await fallback.getAttribute('#still', 'aria-pressed'), 'true');
  assert.ok(await fallback.isDisabled('#live'));
  await fallback.click(english);
  assert.match(await fallback.textContent('#note'), /WebGL 2 is unavailable/);
  await fallback.click(chinese);
  await fallback.click('#choices button:nth-child(3)');
  await fallback.locator('#plate').evaluate(img => img.decode());
  assert.equal(await fallback.textContent('#kitName'), '内构');
  await paper(fallback);
  await fallback.close();
  assert.deepEqual(external, []);
  assert.deepEqual(errors, []);
  console.log('PASS touch viewport, no-WebGL fallback, no network requests or uncaught exceptions');
  await checkSite();
} finally {
  await browser.close();
}
