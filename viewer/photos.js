import { t } from './i18n.js';

const $ = id => document.getElementById(id);
const clamp = (n, lo, hi) => Math.min(hi, Math.max(lo, n));

// The model canvas still owns its own resize observer, camera and input events.
function splitPane() {
  const host = $('workbench'), bar = $('photoDivider');
  let ratio = 45, stacked, min, max, length;
  function set(value) {
    ratio = clamp(value, min, max);
    host.style.setProperty('--model-share', ratio + '%');
    bar.setAttribute('aria-valuenow', Math.round(ratio));
  }
  function resize() {
    if (bar.hidden) return;
    stacked = getComputedStyle(host).flexDirection === 'column';
    length = stacked ? host.clientHeight : host.clientWidth;
    if (!length) return;
    const limit = Math.min(49, Math.ceil(100 * 288 / length));
    min = Math.max(25, limit);
    max = stacked ? 100 - Math.min(min, Math.max(25, Math.ceil(100 * 245 / length))) : 100 - min;
    bar.setAttribute('aria-orientation', stacked ? 'horizontal' : 'vertical');
    bar.setAttribute('aria-valuemin', min);
    bar.setAttribute('aria-valuemax', max);
    set(ratio);
  }
  new ResizeObserver(resize).observe(host);
  bar.onpointerdown = e => {
    if (e.button === 0) bar.setPointerCapture(e.pointerId);
  };
  bar.onpointermove = e => {
    if (!bar.hasPointerCapture(e.pointerId)) return;
    const rect = host.getBoundingClientRect();
    const p = stacked ? e.clientY - rect.top : e.clientX - rect.left;
    set(100 * p / length);
  };
  bar.ondblclick = () => set(45);
  bar.onkeydown = e => {
    const keys = { Home:min, End:max, ArrowLeft:ratio-3, ArrowRight:ratio+3, ArrowUp:ratio-3, ArrowDown:ratio+3 };
    if (Object.hasOwn(keys, e.key)) {
      e.preventDefault();
      set(keys[e.key]);
    }
  };
  return {
    show(visible, saved) {
      bar.hidden = $('photos').hidden = !visible;
      host.classList.toggle('photoCompare', visible);
      if (Number.isFinite(saved)) ratio = saved;
      resize();
    },
    share: () => ratio
  };
}

// The image and all of its regions share one rectangle. Pan is measured in
// fractions of that rectangle so the same point stays centred after a resize.
function photoViewer() {
  const viewport = $('photoViewport'), paper = $('photoPaper'), toggle = $('photoBoxes');
  const pointers = new Map();
  let photo, zoom, x, y, width, height, target, follow;
  function layout() {
    if (!photo) return;
    const w = viewport.clientWidth, h = viewport.clientHeight;
    if (!w || !h) return;
    const scale = Math.min(w / photo.width, h / photo.height) * zoom;
    width = photo.width * scale;
    height = photo.height * scale;
    // Keep the part centred through successive zoom steps, even when the
    // first step was clamped at an edge. Manual panning releases this lock.
    if (follow) [x, y] = target;
    const dx = Math.max(0, (1 - w / width) / 2);
    const dy = Math.max(0, (1 - h / height) / 2);
    x = clamp(x, -dx, dx);
    y = clamp(y, -dy, dy);
    Object.assign(paper.style, {
      width: width + 'px', height: height + 'px',
      transform: 'translate(' + (x - .5) * 100 + '%, ' + (y - .5) * 100 + '%)'
    });
    $('photoFit').textContent = Number(zoom.toFixed(1)) + '×';
    $('photoMinus').disabled = zoom <= 1;
    $('photoPlus').disabled = zoom >= 12;
  }
  function scale(factor, cx = 0, cy = 0) {
    if (!photo) return;
    const next = clamp(zoom * factor, 1, 12);
    x += cx / width * (zoom / next - 1);
    y += cy / height * (zoom / next - 1);
    zoom = next;
    layout();
  }
  function fit() {
    zoom = 1;
    x = y = 0;
    follow = true;
    layout();
  }
  function mark(on) {
    toggle.setAttribute('aria-pressed', on);
    paper.classList.toggle('marked', on);
  }
  function clear() {
    photo = null;
    pointers.clear();
    paper.hidden = true;
    paper.replaceChildren();
    $('photoError').hidden = true;
  }
  function show(item, boxes, alt) {
    clear();
    photo = item;
    const image = new Image();
    image.alt = alt;
    image.onload = () => {
      if (image.parentNode === paper) paper.hidden = false;
    };
    image.onerror = () => {
      if (image.parentNode !== paper) return;
      clear();
      $('photoError').hidden = false;
      $('photoMinus').disabled = $('photoPlus').disabled = true;
    };
    paper.append(image);
    for (const [left, top, w, h] of boxes) {
      const box = document.createElement('i');
      Object.assign(box.style, {
        left: 100 * left / item.width + '%', top: 100 * top / item.height + '%',
        width: 100 * w / item.width + '%', height: 100 * h / item.height + '%'
      });
      paper.append(box);
    }
    const [left, top, w, h] = boxes[0];
    target = [.5 - (left + w / 2) / item.width, .5 - (top + h / 2) / item.height];
    fit();
    image.src = item.src;
  }
  toggle.onclick = () => mark(!paper.classList.contains('marked'));
  $('photoFit').onclick = fit;
  $('photoPlus').onclick = () => {
    if (zoom === 1) follow = true;
    scale(1.5);
  };
  $('photoMinus').onclick = () => scale(1 / 1.5);
  function at(factor, e) {
    follow = false;
    const r = viewport.getBoundingClientRect();
    scale(factor, e.clientX - r.left - r.width / 2, e.clientY - r.top - r.height / 2);
  }
  viewport.addEventListener('wheel', e => {
    e.preventDefault();
    at(Math.exp(-e.deltaY * .002), e);
  }, { passive:false });
  viewport.ondblclick = e => zoom > 1 ? fit() : at(2.5, e);
  viewport.onpointerdown = e => {
    if (!photo || e.button !== 0) return;
    viewport.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId, e);
  };
  viewport.onlostpointercapture = e => pointers.delete(e.pointerId);
  viewport.onpointermove = e => {
    const prev = pointers.get(e.pointerId);
    if (!prev) return;
    pointers.set(e.pointerId, e);
    const other = [...pointers.values()].find(p => p.pointerId !== e.pointerId);
    if (other) {
      const distance = p => Math.hypot(other.clientX - p.clientX, other.clientY - p.clientY);
      at(distance(e) / Math.max(1, distance(prev)), other);
    } else {
      if (zoom === 1) return;
      follow = false;
      x += (e.clientX - prev.clientX) / width;
      y += (e.clientY - prev.clientY) / height;
      layout();
    }
  };
  new ResizeObserver(layout).observe(viewport);
  return { show, clear, mark };
}

export function photoPanel(payload) {
  const button = $('partPhotos'), strip = $('photoStrip'), credit = $('photoCredit');
  const split = splitPane(), viewer = photoViewer();
  let data, current, entries, index;
  const isOpen = () => !$('photos').hidden;
  const thumbs = new IntersectionObserver(changes => {
    for (const {target, isIntersecting} of changes) {
      if (!isIntersecting || !strip.contains(target)) continue;
      target.firstChild.src = data.images[target.dataset.id].src;
      thumbs.unobserve(target);
    }
  }, {root:strip, rootMargin:'0px 80px'});
  function select(part) {
    if (part !== current && isOpen()) close(false);
    current = part;
    button.hidden = !part;
    if (!part) return;
    data ??= JSON.parse(payload.textContent);
    entries = data.byGeometry[part.node.userData.geometry_id] || [];
    button.disabled = !entries.length;
    button.querySelector('span').textContent = t(entries.length ? 'photos' : 'noPhotos');
  }
  function display(i) {
    index = (i + entries.length) % entries.length;
    const {id, boxes} = entries[index], item = data.images[id];
    const line = [item.source, item.timecode?.replace(/\.000$/, ''), item.frame].filter(v => v != null).join(' · ');
    credit.firstChild.textContent = line;
    credit.lastChild.textContent = item.author || '';
    credit.title = [line, item.author].filter(Boolean).join(' · ');
    $('photoCount').textContent = (index + 1) + ' / ' + entries.length;
    viewer.show(item, boxes, current.id + ' · ' + line);
    const previous = strip.querySelector('[aria-current]');
    if (previous) {
      previous.tabIndex = -1;
      previous.removeAttribute('aria-current');
    }
    const active = strip.children[index];
    active.tabIndex = 0;
    active.setAttribute('aria-current', 'true');
    strip.scrollLeft = active.offsetLeft - (strip.clientWidth - active.offsetWidth) / 2;
  }
  function open(state) {
    if (!current || !entries.length || isOpen()) return;
    split.show(true, state?.share);
    button.setAttribute('aria-expanded', 'true');
    viewer.mark(true);
    for (const {id} of entries) {
      const thumb = document.createElement('button');
      thumb.tabIndex = -1;
      thumb.dataset.id = id;
      thumb.title = id;
      const image = new Image();
      image.alt = id;
      image.decoding = 'async';
      thumb.append(image);
      const i = strip.childElementCount;
      thumb.onclick = () => display(i);
      strip.append(thumb);
      thumbs.observe(thumb);
    }
    $('photoPrev').disabled = $('photoNext').disabled = entries.length === 1;
    display(Math.max(0, entries.findIndex(e => e.id === state?.id)));
    if (!state) $('photoViewport').focus({ preventScroll:true });
  }
  function close(focus = true) {
    split.show(false);
    button.setAttribute('aria-expanded', 'false');
    viewer.clear();
    thumbs.disconnect();
    strip.replaceChildren();
    if (focus) button.focus({ preventScroll:true });
  }
  button.onclick = () => isOpen() ? close() : open();
  $('photoClose').onclick = () => close();
  $('photoPrev').onclick = () => display(index - 1);
  $('photoNext').onclick = () => display(index + 1);
  $('photos').onkeydown = e => {
    if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
      e.preventDefault();
      display(index + (e.key === 'ArrowLeft' ? -1 : 1));
      if (strip.contains(e.target)) strip.children[index].focus({ preventScroll:true });
    }
  };
  return { select, open, close, isOpen, snapshot: () => isOpen() ? { id:entries[index].id, share:split.share() } : undefined };
}
