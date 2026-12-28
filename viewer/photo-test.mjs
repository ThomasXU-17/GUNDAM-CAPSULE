// Exercise the built single file with no access to a server or source folders.
import { chromium } from 'playwright-core';
import assert from 'node:assert/strict';
import { mkdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { root, block } from './snapshot.mjs';

const work = join(root, 'cache/viewer/local-photos');
const file = join(work, 'index.html');
const saved = join(work, 'tests', 'Saved.html');
mkdirSync(join(work, 'tests'), { recursive:true });
const browser = await chromium.launch({
  ...(process.env.CHROME ? { executablePath:process.env.CHROME } : { channel:'chrome' }),
  headless:true, args:['--enable-unsafe-swiftshader']
});
const errors = [];
async function open(path, viewport = {width:1440, height:900}, hasTouch = false) {
  const p = await browser.newPage({ viewport, hasTouch, offline:true });
  p.on('pageerror', e => errors.push(e.message));
  p.on('request', req => { if (/^https?:/.test(req.url())) errors.push(req.url()); });
  await p.goto(pathToFileURL(path).href);
  await p.waitForFunction(() => !document.querySelector('#save').disabled && document.querySelector('#kitName').textContent);
  return p;
}

async function isolate(p, id) {
  await p.click('#browse');
  await p.fill('#filter', id);
  await p.getByText(id, {exact:true}).and(p.locator('#rows small')).click();
  if (await p.isVisible('#back')) await p.click('#back');
  assert.equal(await p.textContent('#partCode'), id);
  assert.equal(await p.isVisible('#partPhotos'), false);
  assert.equal(await p.locator('#photoPaper img, #photoStrip button').count(), 0);
  await p.click('#isolate');
  assert.ok(await p.isVisible('#partPhotos'));
}

async function save(p, destination) {
  const [download] = await Promise.all([p.waitForEvent('download'), p.click('#save')]);
  if (destination) await download.saveAs(destination);
  const html = readFileSync(await download.path(), 'utf8');
  await download.delete();
  return html;
}

const ids = p => p.locator('#photoStrip button').evaluateAll(els => els.map(el => el.dataset.id));
const active = p => p.getAttribute('#photoStrip [aria-current]', 'data-id');
async function regions(p, expected) {
  await p.waitForSelector('#photoPaper img');
  const actual = await p.locator('#photoPaper img').evaluate(img => {
    const r = img.getBoundingClientRect();
    const sx = img.naturalWidth / r.width, sy = img.naturalHeight / r.height;
    return Array.from(img.parentElement.querySelectorAll('i'), el => {
      const b = el.getBoundingClientRect();
      return [(b.x-r.x)*sx, (b.y-r.y)*sy, b.width*sx, b.height*sy].map(Math.round);
    });
  });
  assert.deepEqual(actual.sort(), expected.sort());
}

async function drag(p, selector, dx, dy) {
  const r = await p.locator(selector).boundingBox();
  const x = r.x + r.width / 2, y = r.y + r.height / 2;
  await p.mouse.move(x,y);
  await p.mouse.down();
  await p.mouse.move(x+dx,y+dy,{steps:6});
  await p.mouse.up();
}

try {
  const p = await open(file);
  await isolate(p, 'Armor_26');
  assert.equal(await p.textContent('#partPhotos'), '实拍资料');
  // Compare a stationary non-default pose without residual orbit damping.
  await p.click('#presets [data-angle=side]');
  await p.click('#more');
  const before = block(await save(p), 'start').pose;
  assert.equal(before.angle, 'side');
  await p.click('#partPhotos');
  assert.deepEqual(await ids(p), [11040,11160,11220,11340,11430].map(n => 'VID-V2-0' + n));
  await regions(p, [[695,330,60,115]]);
  await p.keyboard.press('ArrowRight');
  assert.equal(await active(p), 'VID-V2-011160');
  await p.click('#photoBoxes');
  await p.click('#photoNext');
  assert.equal(await p.isVisible('#photoPaper i'), false);
  await p.click('#photoPrev');
  await p.click('#photoBoxes');
  await p.click('[data-id="VID-V2-011340"]');
  await regions(p, [[694,317,84,96]]);
  const width = async () => (await p.locator('#view').boundingBox()).width;
  const original = await width();
  await drag(p, '#photoDivider', 108, 0);
  assert.ok(await width() > original+90);
  await p.focus('#photoDivider');
  await p.keyboard.press('ArrowLeft');
  assert.ok(await width() < original+100);
  await p.click('#photoPlus');
  await p.click('#photoPlus');
  const box = () => p.locator('#photoPaper i').boundingBox();
  const zoomed = await box();
  await drag(p, '#photoViewport', 42, 0);
  assert.ok((await box()).x - zoomed.x > 35);
  await regions(p, [[694,317,84,96]]);
  const after = block(await save(p,saved), 'start');
  assert.equal(after.pose.zoom, before.zoom);
  for (const key of ['position','target']) after.pose[key].forEach((n,i) => assert.ok(Math.abs(n-before[key][i]) < .0001));
  assert.equal(after.photo.id, 'VID-V2-011340');
  const model = await p.locator('#view').screenshot();
  await drag(p, '#view', 60, 30);
  assert.ok(!model.equals(await p.locator('#view').screenshot()));
  await p.focus('#view');
  await p.keyboard.press('0');
  assert.equal(await active(p), 'VID-V2-011340');
  await p.click('#photoClose');
  assert.equal(await p.textContent('#isolate'), '返回装配');
  await p.click('#partPhotos');
  await p.click('#partGuide');
  await p.waitForSelector('#partDialog[open]');
  await p.keyboard.press('Escape');
  await p.waitForSelector('#partDialog', {state:'hidden'});
  assert.ok(await p.isVisible('#photos'));
  await p.click('#isolate');
  assert.equal(await p.isVisible('#photos'), false);
  assert.equal(await p.locator('#photoPaper img').count(), 0);
  console.log('PASS offline sources, visibility, photo zoom/pan, split, model pose, part guide and rejoin');

  for (const side of ['L','R']) {
    await isolate(p,'Frame_03_Link_'+side);
    assert.equal(await p.textContent('#partPhotos'), '暂无实拍');
    assert.ok(await p.isDisabled('#partPhotos'));
    await p.evaluate(() => document.getElementById('partPhotos').click());
    assert.equal(await p.isVisible('#photos'),false);
  }
  let left;
  for (const side of ['L','R']) {
    await isolate(p,'Frame_21_'+side);
    await p.click('#partPhotos');
    const frames = await ids(p);
    assert.equal(new Set(frames).size, 42);
    if (left) assert.deepEqual(frames,left);
    else left = frames;
  }
  await isolate(p,'Frame_21_Foot_R');
  await p.click('#partPhotos');
  assert.equal((await ids(p)).length,28);
  await p.click('[data-id="VID-V4-000150"]');
  await regions(p,[[513,409,42,40]]);
  // v0.3.9 split the pilot from the bucket. V2_05106 shows both,
  // while the reverse close-up and the handheld front show no bucket.
  await isolate(p,'Cockpit_02_A');
  await p.click('#partPhotos');
  const bucket = await ids(p);
  for (const id of ['VID-V1-004692','VID-V2-005214']) assert.ok(!bucket.includes(id));
  await p.click('[data-id="VID-V2-005106"]');
  await regions(p, [[464,246,134,308]]);
  await isolate(p,'Cockpit_02_H');
  await p.click('#partPhotos');
  const pilot = await ids(p);
  assert.equal(new Set(pilot).size,29);
  assert.deepEqual(['V1','V2','V3','V4'].map(key => pilot.filter(id => id.startsWith('VID-'+key+'-')).length),
    [12,7,2,8]);
  for (const [id,rect] of [
    ['VID-V1-004692',[290,482,179,438]],
    ['VID-V2-005106',[670,234,112,268]],
    ['VID-V2-005214',[647,209,130,166]],
    ['VID-V3-005490',[211,296,85,94]],
    ['VID-V4-000178',[332,256,61,98]]
  ]) {
    await p.click('[data-id="'+id+'"]');
    await regions(p,[rect]);
  }
  console.log('PASS independent seat and pilot, distinct same-frame regions, all four cameras');

  await isolate(p,'Cockpit_13_L');
  await p.click('#partPhotos');
  await p.click('[data-id="VID-V3-005490"]');
  for (let i=0; i<4; i++) await p.click('#photoPlus');
  await regions(p,[[54,602,61,48]]);
  const region = await box(), pane = await p.locator('#photoViewport').boundingBox();
  assert.ok(region.x >= pane.x && region.y >= pane.y && region.x+region.width <= pane.x+pane.width && region.y+region.height <= pane.y+pane.height);
  await p.setInputFiles('#file', join(root,'cache/viewer/Armor.glb'));
  await p.waitForSelector('#return');
  assert.equal(await p.isVisible('#photos'),false);
  assert.ok(!(await save(p)).includes('id="referencePhotos"'));
  await p.close();
  console.log('PASS shared shapes, separate feet, unconfirmed parts, edge boxes and GLB privacy');

  const phone = await open(saved, {width:390,height:844}, true);
  assert.equal(await phone.getAttribute('#presets [aria-pressed=true]','data-angle'), 'side');
  assert.equal(await active(phone),'VID-V2-011340');
  await regions(phone,[[694,317,84,96]]);
  const rect = selector => phone.locator(selector).boundingBox();
  assert.ok((await rect('#view')).y+(await rect('#view')).height < (await rect('#photos')).y);
  await phone.tap('[data-lang=en]');
  assert.equal(await phone.textContent('#partPhotos'),'Photos');
  assert.equal(await active(phone),'VID-V2-011340');
  for (const [width,height] of [[320,640],[768,1024],[921,640],[1280,800],[390,844]]) {
    await phone.setViewportSize({width,height});
    await phone.evaluate(() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))));
    const guide = await rect('#partGuide'), close = await rect('#clear'), card = await rect('#selected');
    assert.ok(guide.x + guide.width <= close.x && card.x + card.width <= (await rect('#corners')).x,
      'part controls overlap at ' + width);
  }
  await phone.tap('#photoBoxes');
  await phone.tap('#photoClose');
  await phone.tap('#partPhotos');
  assert.equal(await phone.getAttribute('#photoBoxes','aria-pressed'),'true');
  await phone.keyboard.press('Escape');
  assert.equal(await phone.textContent('#isolate'), 'Show assembly');
  await isolate(phone,'Frame_17_Front_R');
  await phone.tap('#partPhotos');
  const rods = 'VID-V1-002266';
  assert.equal((await ids(phone)).filter(id=>id===rods).length,1);
  await phone.tap('[data-id="'+rods+'"]');
  const boxes = [[114,631,93,159],[273,671,68,112],[448,700,43,67]];
  await regions(phone,boxes);
  await phone.tap('#photoPlus');
  await drag(phone,'#photoDivider',0,56);
  await regions(phone,boxes);
  await phone.setViewportSize({width:844,height:390});
  await regions(phone,boxes);
  assert.equal(await phone.getAttribute('#photoDivider','aria-orientation'),'vertical');
  // A corrupt or unsupported file must never leave the previous photo onscreen.
  await phone.evaluate(() => {
    const img = document.querySelector('#photoPaper img');
    img.src = 'data:image/png;base64,AA==';
  });
  await phone.waitForSelector('#photoError');
  assert.equal(await phone.locator('#photoPaper > *').count(),0);
  await phone.tap('#photoNext');
  await phone.waitForSelector('#photoPaper img');
  assert.equal(await phone.isVisible('#photoError'),false);
  await phone.close();
  assert.deepEqual(errors,[]);
  console.log('PASS saved page, English, mobile, rotated viewport, multi-box portrait, error recovery and no network');
} finally {
  await browser.close();
}
