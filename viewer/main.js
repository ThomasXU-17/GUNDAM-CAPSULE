import { Viewer } from './scene.js';
import { applyPitch, mechanism, showSeats } from './pitch.js';
import { Changeover, removing } from './changeover.js';
import { Guide } from './guide.js';
import { showPartActions } from './part-actions.js';
import { destination } from './guide-link.js';
import { download, encode, savePage, unpack } from './files.js';
import { gallery } from './plate.js';
import { photoPanel } from './photos.js';
import { label } from './labels.js';
import { language, setLanguage, t, ViewerError } from './i18n.js';
import { isReleaseTag } from './version.mjs';

const $ = id => document.getElementById(id);
const all = selector => [...document.querySelectorAll(selector)];
const data = id => JSON.parse($(id).textContent);
const pressed = (node, active) => node.setAttribute('aria-pressed', String(active));
const icon = (node, name) => node.querySelector('use').setAttribute('href', '#' + name);
const models = data('models'), record = data('record'), start = data('start');
const guide = new Guide();
guide.routes=new Changeover(guide,models,async({mode:target,cursor})=>{
  if (busy) return;
  if (target!==mode) return load(target,null,{walk:true,light,cursor:{...cursor,ghost:guide.ghost,hands:guide.hands}});
  guide.useOrder(cursor.taking,cursor.change);
  guide.select(cursor.step,cursor);
});
const plate = gallery($('sheet'), $('plate'));
const photos = $('referencePhotos') && photoPanel($('referencePhotos'));
const coarse = matchMedia('(pointer: coarse)');
const standalone = !!models.Local;
let viewer, mode, local, light = 'soft', still = false, busy = false, noGL = false, notice;
const current = () => local || models[mode];
const filename = () => local ? local.name : 'RX-78-2-' + mode + '-' + record.version;
const buttons = new Map();

let noticeKey, noticeKit;
function updateNote() {
  $('note').textContent = noticeKey ? t(noticeKey, { kit: noticeKit && t(noticeKit) }) : '';
}

function note(key, time = 3400, kit) {
  clearTimeout(notice);
  noticeKey = key;
  noticeKit = kit;
  updateNote();
  $('note').hidden = !key;
  if (key && time) notice = setTimeout(() => { $('note').hidden = true; }, time);
}

function setBusy(value) {
  busy = value;
  for (const b of [...buttons.values(), $('save'), $('open'), $('return'), $('still'), $('live'), $('walk')]) {
    b.disabled = busy || (b === $('live') && noGL);
  }
}

for (const key of Object.keys(record.sources || {})) {
  if (!models[key]) continue;
  const b = document.createElement('button');
  b.innerHTML = '<small aria-hidden="true">0' + (buttons.size + 1) + '</small><img alt=""><span></span><svg><use href="#check"/></svg>';
  b.querySelector('img').src = 'data:image/webp;base64,' + models[key].thumb;
  b.onclick = () => {
    const change=guide.open && guide.change;
    const cursor=change?{change,step:0,taking:removing(change,key),ghost:guide.ghost,hands:guide.hands}:undefined;
    if (key !== mode) load(key,null,{still,light,walk:guide.open,cursor});
  };
  buttons.set(key, b);
  $('choices').append(b);
}

function updateText() {
  if (!mode) return;
  $('save').title = t(photos && !local ? 'savePhotos' : 'saveTitle');
  $('kitName').textContent = t(local ? 'local' : mode);
  $('count').textContent = local ? '' : t('count', { n: current().ids.length });
  document.title = local ? local.name + ' · ' + t('live') : 'RX-78-2 · ' + t(mode) + ' · ' + record.version;
  $('plate').alt = local ? '' : 'RX-78-2 ' + t('plateAlt', { kit: t(mode), version: record.version });
  const touch = coarse.matches;
  const instructions = [t(touch ? 'touch' : 'mouse')];
  if (!local) instructions.push(t(touch ? 'tap' : 'pick'));
  $('tip').querySelector('span').textContent = still ? t(touch ? 'plateTouch' : 'plateTip') : instructions.join(' · ');
}

// Change only labels. Leave the camera, visibility, active sheet and search untouched.
function changeLanguage(lang) {
  setLanguage(lang);
  buttons.forEach((button, key) => {
    button.querySelector('span').textContent = t(key);
    button.title = t(key) + ' · ' + t('shortCount', { n: models[key].ids.length });
  });
  if (noGL) $('live').title = t('noWebGL');
  $('spin').querySelector('span').textContent = t(viewer?.orbit.autoRotate ? 'stop' : 'spin');
  updateText();
  updateNote();
  guide.translate();
  fullState();
  reflectParts();
}

function updateKit() {
  $('app').classList.toggle('local', !!local);
  $('version').hidden = !!local;
  $('return').hidden = !local || standalone;
  $('heading').querySelector('h1').textContent = local ? local.name : 'RX-78-2';
  $('partCount').textContent = current().ids?.length || '';
  buttons.forEach((b, key) => pressed(b, key === mode));
  $('sheet').hidden = true;
  $('filter').value = '';
  showCatalog(false);
}

function showCatalog(show) {
  $('settings').hidden = show;
  $('catalog').hidden = !show;
  if (show) {
    listParts();
    if (!coarse.matches) $('filter').focus();
  }
}

function renderMode(usePlate, walk = false, cursor) {
  walk = !!walk && !local;
  if (walk && !guide.open) parkNeck();
  if (usePlate) pausePitch();
  if (guide.open && !walk) guide.end();
  still = !!usePlate && !local && !walk;
  if (viewer) viewer.paused = still;
  if (still) {
    spin(false);
    $('plate').src = 'data:image/webp;base64,' + current().plate;
    showCatalog(false);
  }
  $('sheet').hidden = !still;
  $('controls').hidden = still || walk;
  $('plateInfo').hidden = !still;
  $('stage').classList.toggle('still', still);
  pressed($('walk'), walk);
  pressed($('live'), !still && !walk);
  if (walk && !guide.open) {
    spin(false);
    showCatalog(false);
    guide.start(noGL ? null : viewer, mode, current(), cursor);
  }
  pressed($('still'), still);
  updateText();
  if (still) plate.reset();
  else viewer?.resize();
  reflectParts();
}

function chooseLight(value) {
  light = value;
  $('stage').dataset.light = value;
  all('#lights button').forEach(b => pressed(b, b.dataset.light === value));
  viewer?.illuminate(value);
  viewer?.redraw();
}

function markAngle(value) {
  all('#presets button').forEach(b => pressed(b, value === b.dataset.angle));
}

function spin(value) {
  if (!viewer) return;
  viewer.orbit.autoRotate = value;
  $('spin').querySelector('span').textContent = t(value ? 'stop' : 'spin');
  icon($('spin'), value ? 'pause' : 'turn');
  pressed($('spin'), value);
  if (value) markAngle(null);
  viewer.redraw();
}

function setView(angle) {
  if (!viewer?.group || busy) return;
  spin(false);
  viewer.setView(angle);
  markAngle(angle);
}

// In the live view the mating faces are engaged. The booklet and exploded
// view always take over from a neutral head, including after a saved pose.
let pitchFrame = 0;
function pausePitch() {
  cancelAnimationFrame(pitchFrame);
  pitchFrame = 0;
  pressed($('playPitch'),false);
  icon($('playPitch'),'play');
}

function showPitch(degrees) {
  const rig=current()?.pitch;
  if (!rig || !viewer?.group || guide.open || viewer.amount) return;
  const {angle,strokes}=applyPitch(viewer,rig,degrees);
  $('pitch').value=angle.toFixed(1);
  const [lo,hi]=rig.limits;
  const centre=100*(-lo)/(hi-lo), cursor=100*(angle-lo)/(hi-lo);
  $('pitch').style.setProperty('--lo', Math.min(centre,cursor)+'%');
  $('pitch').style.setProperty('--hi', Math.max(centre,cursor)+'%');
  $('degrees').textContent=Number(angle.toFixed(1))+'°';
  const display=n=>(n>=.005?'+':'')+(Math.abs(n)<.005?0:n).toFixed(2)+' mm';
  $('frontStroke').textContent=display(strokes[0]);
  $('rearStroke').textContent=display(strokes[2]);
}

function detail(on) {
  if (!viewer || !!viewer.linkage===on) return;
  viewer.linkage=on ? mechanism(current().pitch) : null;
  // Restore any selected transparent seat before releasing its inspection material.
  const selected=on ? null : viewer.selected;
  viewer.highlight(null);
  showSeats(viewer,on ? current().pitch : null);
  if (selected) viewer.highlight(selected);
  pressed($('linkage'),on);
  viewer.showParts();
  viewer.setView('hero');
  markAngle('hero');
  reflectParts();
}

function parkNeck() {
  pausePitch();
  if (!current()?.pitch || !viewer || guide.open) return;
  detail(false);
  showPitch(0);
}

function movePitch(degrees) {
  if (!current()?.pitch || busy || guide.open || viewer.isolated) return;
  pausePitch();
  if (viewer.amount) split(0);
  showPitch(degrees);
}

$('pitch').oninput=e=>movePitch(Number(e.target.value));
$('lookUp').onclick=()=>movePitch(current().pitch.limits[0]);
$('lookDown').onclick=()=>movePitch(current().pitch.limits[1]);
$('centerPitch').onclick=()=>movePitch(0);
$('linkage').onclick=()=>{
  if (busy || !viewer || viewer.isolated) return;
  if (viewer.amount) split(0);
  detail(!viewer.linkage);
};
$('playPitch').onclick=()=>{
  if (pitchFrame) return pausePitch();
  if (busy || !current()?.pitch || guide.open || viewer.isolated) return;
  if (viewer.amount) split(0);
  const [min,max]=current().pitch.limits;
  const amplitude=(max-min)/2, centre=(max+min)/2;
  const phase=Math.acos(Math.max(-1,Math.min(1,(Number($('pitch').value)-centre)/amplitude)));
  const start=performance.now();
  const tick=now=>{
    if (busy || still || guide.open || viewer.isolated) return pausePitch();
    showPitch(centre+amplitude*Math.cos(phase+(now-start)*Math.PI/3200));
    pitchFrame=requestAnimationFrame(tick);
  };
  pressed($('playPitch'),true);
  icon($('playPitch'),'pause');
  pitchFrame=requestAnimationFrame(tick);
};

function split(value) {
  if (value && !guide.open) parkNeck();
  $('amount').value = value;
  $('amount').style.setProperty('--value', value + '%');
  $('percent').textContent = value + '%';
  viewer?.spread(value);
}

function reflectParts() {
  const part = viewer?.parts.get(viewer.selected);
  $('selected').hidden = still || guide.open || !part;
  photos?.select(!local && !$('selected').hidden && viewer.isolated ? part : null);
  $('amount').disabled = !!viewer?.isolated;
  for (const el of all('#neck button,#pitch')) el.disabled=!!viewer?.isolated;
  if (part) {
    $('partCode').textContent = part.id;
    $('partName').textContent = label(part);
    $('partName').title = label(part);
    const key = part.node.userData.geometry_id;
    const peers = key ? Array.from(viewer.parts.values()).filter(p => p.node.userData.geometry_id === key) : [];
    $('master').hidden = peers.length < 2 && key === part.id || !key;
    $('master').textContent = key ? t('master', { id: key }) : '';
    $('master').title = peers.map(p => p.id).join(' · ');
    $('isolate').querySelector('span').textContent = t(viewer.isolated ? 'rejoin' : 'isolate');
    $('hidePart').hidden = !!viewer.isolated;
    $('partGuide').hidden = local || !current().guide;
  }
  const count = viewer?.hidden.size;
  $('reveal').hidden = still || guide.open || !count || !!viewer?.isolated;
  $('reveal').textContent = t('reveal', { n: count || 0 });
  if (!$('catalog').hidden) listParts();
}

function select(id) {
  if (!viewer) return;
  if (guide.open) return guide.pick(id);
  spin(false);
  if (viewer.isolated) {
    viewer.isolate(null);
    markAngle('hero');
  }
  if (id) viewer.hidden.delete(id);
  viewer.showParts();
  viewer.highlight(id);
  reflectParts();
}

function togglePart(id) {
  detail(false);
  if (!id) return;
  if (viewer.hidden.has(id)) viewer.hidden.delete(id);
  else {
    if (viewer.hidden.size === viewer.parts.size - 1) return note('oneVisible');
    viewer.hidden.add(id);
  }
  select(null);
}

function listParts() {
  const term = $('filter').value.trim().toLowerCase();
  const fragment = document.createDocumentFragment();
  let number = 0;
  for (const id of current().ids || []) {
    const part = viewer.parts.get(id);
    const name = label(part), hidden = viewer.hidden.has(id);
    const names = [id, part.node.userData.geometry_id, label(part, 'zh-CN'), label(part, 'en'), part.name, part.node.name, t(part.kit, {}, 'zh-CN')];
    if (!names.join(' ').toLowerCase().includes(term)) continue;
    number++;
    const row = document.createElement('div');
    row.classList.toggle('active', id === viewer.selected);
    row.classList.toggle('muted', hidden);
    const title = document.createElement('button');
    title.innerHTML = '<small></small><span></span>';
    title.querySelector('small').textContent = id;
    title.querySelector('span').textContent = name;
    title.title = name;
    title.onclick = () => {
      select(id);
      if (innerWidth <= 900) {
        showCatalog(false);
        $('stage').scrollIntoView({ block: 'start' });
      }
    };
    const eye = document.createElement('button');
    eye.className = 'icon';
    eye.title = t(hidden ? 'show' : 'hide') + ' ' + id;
    eye.setAttribute('aria-label', eye.title);
    eye.innerHTML = '<svg><use href="#' + (hidden ? 'hidden' : 'eye') + '"/></svg>';
    eye.onclick = () => togglePart(id);
    row.append(title, eye);
    fragment.append(row);
  }
  if (!number) {
    const empty = document.createElement('p');
    empty.textContent = t('empty');
    fragment.append(empty);
  }
  $('matchCount').textContent = number + ' / ' + viewer.parts.size;
  $('rows').replaceChildren(fragment);
}

function restoreParts() {
  viewer.hidden.clear();
  select(null);
}

function reset() {
  if (photos?.isOpen()) return setView('hero');
  if (guide.open) return guide.stage?.fit();
  if (still) return plate.reset();
  if (!viewer?.group) return;
  parkNeck();
  restoreParts();
  split(0);
  setView('hero');
}

async function load(key, custom = null, state = {}) {
  if (busy) return;
  pausePitch();
  const item = custom || models[key];
  setBusy(true);
  guide.pause();
  note('loading', 0, custom ? 'localModel' : key);
  spin(false);
  try {
    if (!viewer && !noGL) {
      try {
        viewer = new Viewer($('view'), $('axis'), () => { if (guide.open) return guide.pause(); spin(false); markAngle(null); }, select);
      } catch (e) {
        console.warn('WebGL 2 unavailable', e);
        noGL = true;
        $('live').title = t('noWebGL');
        $('open').hidden = true;
      }
    }
    if (noGL && custom) throw new ViewerError('needWebGL');
    if (!noGL) {
      const buffer = custom ? await unpack(item.glb, false) : viewer.library ? null : await unpack(data('library'));
      await viewer.load(buffer, item.ids, record.views?.[key], key, item.extra);
    }
    guide.end(true);
    local = custom;
    mode = key;
    updateKit();
    chooseLight(state.light || light);
    $('neck').hidden = !item.pitch || noGL;
    pressed($('linkage'),false);
    if (item.pitch && viewer) [$('pitch').min,$('pitch').max]=item.pitch.limits;
    split(state.amount || 0);
    if (item.pitch && viewer && !state.amount) {
      showPitch(state.walk ? 0 : (state.pitch || 0));
      if (state.linkage && !state.walk && !state.isolated) detail(true);
    }
    if (viewer) {
      for (const id of state.hidden || []) if (viewer.parts.has(id)) viewer.hidden.add(id);
      viewer.showParts();
      if (state.selected && viewer.parts.has(state.selected)) {
        if (state.isolated) viewer.isolate(state.selected);
        else viewer.highlight(state.selected);
      }
      if (state.pose) viewer.restore(state.pose);
      markAngle(state.manualView ? null : state.pose?.angle || 'hero');
    }
    renderMode(state.still || noGL, state.walk, state.cursor);
    if (state.photo) photos?.open(state.photo);
    if (state.spin && !still && !guide.open) spin(true);
    note(noGL && !guide.open ? 'fallback' : '', 6000);
  } catch (error) {
    console.error(error);
    if (!mode && item.plate) {
      mode = key;
      updateKit();
      renderMode(true);
      $('live').disabled = noGL = true;
    }
    note(error instanceof ViewerError ? error.message : 'loadError', mode ? 6000 : 0);
  } finally {
    setBusy(false);
    if (queued!==undefined) queueMicrotask(()=>navigate());
  }
}

$('open').onclick = () => $('file').click();
$('file').onchange = async () => {
  const file = $('file').files[0];
  $('file').value = '';
  if (!file) return;
  if (!/\.glb$/i.test(file.name)) return note('invalidFile');
  try {
    await load('Local', { glb: encode(await file.arrayBuffer()), name: file.name.slice(0, -4) });
  } catch { note('readError'); }
};
$('return').onclick = () => load('Combined');
$('save').onclick = () => {
  if (!mode) return;
  const live = guide.stage?.live;
  const state = { mode, language, light, still, walk:!!guide.open,
    cursor:guide.open ? guide.snapshot() : undefined,
    photo:photos?.snapshot(),
    pose: live?.pose || viewer?.pose(), amount: Number($('amount').value),
    pitch:current()?.pitch ? Number($('pitch').value) : undefined, linkage:!!viewer?.linkage,
    hidden: [...(viewer?.hidden || [])], selected: live?.selected || viewer?.selected, isolated: !!viewer?.isolated,
    spin: viewer?.orbit.autoRotate, manualView: !document.querySelector('#presets [aria-pressed=true]') };
  savePage(state, filename(), local);
  note(photos && !local ? 'savedPhotos' : 'saved');
};
$('getPlate').onclick = async () => {
  const bytes = await unpack(current().plate, false);
  download(new Blob([bytes], { type: 'image/webp' }), filename() + '.webp');
};
$('capture').onclick = () => {
  if (!viewer?.group) return;
  const canvas = document.createElement('canvas');
  canvas.width = $('view').width;
  canvas.height = $('view').height;
  const ctx = canvas.getContext('2d');
  const css = getComputedStyle($('stage'));
  const gradient = ctx.createRadialGradient(canvas.width / 2, canvas.height * .4, 0,
    canvas.width / 2, canvas.height * .4, Math.hypot(canvas.width, canvas.height) / 2);
  gradient.addColorStop(0, css.getPropertyValue('--core').trim());
  gradient.addColorStop(1, css.getPropertyValue('--edge').trim());
  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  viewer.render();
  ctx.drawImage($('view'), 0, 0);
  canvas.toBlob(blob => { if (blob) download(blob, filename() + '.png'); });
};

function zoom(factor) {
  if (still) return plate.scale(factor);
  if (!viewer?.group) return;
  viewer.camera.zoom = Math.min(15, Math.max(.25, viewer.camera.zoom * factor));
  viewer.camera.updateProjectionMatrix();
  viewer.orbit.update();
  viewer.redraw();
}

function fullState() {
  const isFull = !!document.fullscreenElement || $('workbench').classList.contains('enlarged');
  icon($('full'), isFull ? 'compress' : 'expand');
  $('full').title = t(isFull ? 'exitFullscreen' : 'fullscreen');
  $('full').setAttribute('aria-label', $('full').title);
}
$('full').onclick = async () => {
  try {
    if (document.fullscreenElement) await document.exitFullscreen();
    else if ($('workbench').classList.contains('enlarged')) $('workbench').classList.remove('enlarged');
    else await $('workbench').requestFullscreen();
  } catch { $('workbench').classList.toggle('enlarged'); }
  fullState();
};
document.addEventListener('fullscreenchange', fullState);
$('view').onkeydown = e => {
  if (!viewer || busy) return;
  const turn = Math.PI / 12;
  const keys = {
    ArrowLeft: () => viewer.orbit.rotateLeft(turn), ArrowRight: () => viewer.orbit.rotateLeft(-turn),
    ArrowUp: () => viewer.orbit.rotateUp(turn), ArrowDown: () => viewer.orbit.rotateUp(-turn),
    '+': () => zoom(1.2), '=': () => zoom(1.2), '-': () => zoom(1 / 1.2), '0': reset
  };
  if (Object.hasOwn(keys, e.key)) {
    e.preventDefault();
    spin(false);
    markAngle(null);
    keys[e.key]();
  }
};
document.addEventListener('keydown', e => {
  if (e.key !== 'Escape' || document.querySelector('dialog[open]')) return;
  if (photos?.isOpen()) return photos.close();
  if ($('workbench').classList.contains('enlarged')) {
    $('workbench').classList.remove('enlarged');
    fullState();
  } else if (!$('catalog').hidden) showCatalog(false);
  else select(null);
});
$('live').onclick = () => renderMode(false);
$('walk').onclick = () => renderMode(false,true);
$('still').onclick = () => renderMode(true);
$('spin').onclick = () => { if (viewer) spin(!viewer.orbit.autoRotate); };
$('more').onclick = () => zoom(1.25);
$('less').onclick = () => zoom(.8);
$('home').onclick = $('view').ondblclick = reset;
all('#presets button').forEach(b => { b.onclick = () => setView(b.dataset.angle); });
all('#lights button').forEach(b => { b.onclick = () => chooseLight(b.dataset.light); });
$('amount').oninput = e => split(Number(e.target.value));
$('browse').onclick = () => { if (viewer?.group) { pausePitch(); detail(false); showCatalog(true); } };
$('back').onclick = () => showCatalog(false);
$('filter').oninput = listParts;
$('clear').onclick = () => select(null);
$('isolate').onclick = () => {
  pausePitch();
  detail(false);
  viewer.isolate(viewer.isolated ? null : viewer.selected);
  markAngle('hero');
  reflectParts();
};
$('hidePart').onclick = () => togglePart(viewer.selected);
$('partGuide').onclick = $('gSelection').onclick = () => {
  const id=guide.open ? guide.stage?.selected : viewer?.selected;
  if (!id || !current().guide || local || busy) return;
  const part=guide.open ? guide.stage.parts.get(id).nodePart : viewer.parts.get(id);
  guide.pause();
  showPartActions(models,mode,id,label(part),async (target,cursor)=>{
    if (target!==mode) {
      await load(target,null,{walk:true,selected:id,cursor});
    } else if (guide.open) {
      guide.useOrder(cursor.taking);
      guide.select(cursor.step,cursor);
    } else {
      renderMode(false,true,cursor);
    }
    if (mode===target && guide.open && !Number.isInteger(cursor.pair) && guide.stage?.selected!==id)
      guide.pick(id);
  });
};
$('reveal').onclick = $('restore').onclick = restoreParts;
$('version').textContent = record.version || '';
if ($('published') && location.protocol !== 'file:') {
  for (const version of data('published')) {
    if (!isReleaseTag(version)) continue;
    const link = document.createElement('a');
    link.textContent = version;
    link.href = '../' + version + '/';
    if (version === record.version) link.setAttribute('aria-current', 'page');
    $('history').append(link);
  }
}
$('version').onclick = () => {
  guide.pause();
  $('infoTitle').textContent = 'RX-78-2 · ' + t('release') + ' ' + record.version;
  $('checks').replaceChildren();
  for (const [key, item] of Object.entries(record.sources)) {
    const row = document.createElement('div');
    row.innerHTML = '<span></span><b></b><code></code>';
    row.firstChild.textContent = t(key);
    row.querySelector('b').textContent = t('shortCount', { n: item.installed });
    row.lastChild.textContent = item.checkpoint.slice(0, 12);
    row.lastChild.title = item.checkpoint;
    $('checks').append(row);
  }
  $('info').showModal();
};
for (const button of all('[data-lang]')) button.onclick = () => changeLanguage(button.dataset.lang);
changeLanguage(start.language);

// Use the current embedded assets for file: and static hosting alike. The
// same file can be opened again with another fragment while a kit is loading.
let queued;
async function navigate(initial=false) {
  const here=location.hash;
  const pitchLink=/^#pitch\/(Frame|Combined)(\/struts)?$/.exec(here);
  if (pitchLink && !models.Local && models[pitchLink[1]]?.pitch) {
    if (busy) { queued=here; return; }
    queued=undefined;
    for (const d of document.querySelectorAll('dialog[open]')) d.close();
    await load(pitchLink[1],null,{linkage:!!pitchLink[2]});
    if (location.hash===here && !noGL && !matchMedia('(prefers-reduced-motion: reduce)').matches) $('playPitch').click();
    return;
  }
  const address=destination(here,models);
  if (!address && !initial) return;
  if (busy) { queued=location.hash; return; }
  queued=undefined;
  const state=address || start;
  if (address) {
    for (const d of document.querySelectorAll('dialog[open]')) d.close();
    if (initial && start.cursor?.checked) address.cursor.checked=start.cursor.checked;
    if (mode===address.mode && guide.open) {
      guide.useOrder(address.cursor.taking,address.cursor.change);
      guide.select(address.cursor.step,address.cursor);
    } else await load(address.mode,null,address);
  } else await load(state.mode || 'Combined',models.Local,state);
  if (here!==location.hash) return;
  if (guide.open && state.panel==='manual') guide.manual();
  if (guide.open && state.panel==='cut') guide.sections.open();
}
window.addEventListener('hashchange',()=>navigate());
navigate(true);
