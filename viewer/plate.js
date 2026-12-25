// The Cycles contact sheet remains available even if a browser has no WebGL 2.
export function gallery(sheet, image) {
  let zoom = 1, x = 0, y = 0, w = 0, h = 0;
  const pointers = new Map();
  const clamp = (n, extent) => Math.max(-extent, Math.min(extent, n));
  function layout() {
    const width = sheet.clientWidth, height = sheet.clientHeight;
    if (!width || !height) return;
    const space = width < 600 ? 12 : 42;
    const base = Math.min(width - space, (height - 170) * 14 / 9);
    w = base * zoom;
    h = w * 9 / 14;
    x = clamp(x, Math.max(0, (w - width) / 2 + 24));
    y = clamp(y, Math.max(0, (h - height) / 2 + 105));
    image.style.width = w + 'px';
    image.style.transform = 'translate(calc(-50% + ' + x + 'px),calc(-50% + ' + (y - 21) + 'px))';
  }
  function scale(factor, cx = 0, cy = 0) {
    const next = Math.max(1, Math.min(12, zoom * factor));
    x = cx - (cx - x) * next / zoom;
    y = cy - (cy - y) * next / zoom;
    zoom = next;
    if (zoom === 1) x = y = 0;
    layout();
  }
  const reset = () => scale(1 / zoom);
  sheet.addEventListener('wheel', e => {
    e.preventDefault();
    scale(Math.exp(-e.deltaY * .0015), e.offsetX - sheet.clientWidth / 2, e.offsetY - sheet.clientHeight / 2 + 21);
  }, { passive: false });
  sheet.addEventListener('dblclick', e => {
    if (zoom > 1) reset();
    else scale(2.6, e.offsetX - sheet.clientWidth / 2, e.offsetY - sheet.clientHeight / 2 + 21);
  });
  sheet.onpointerdown = e => {
    sheet.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId, e);
  };
  sheet.onpointermove = e => {
    const last = pointers.get(e.pointerId);
    if (!last) return;
    pointers.set(e.pointerId, e);
    if (pointers.size === 2) {
      const other = [...pointers.values()].find(p => p.pointerId !== e.pointerId);
      const distance = p => Math.hypot(other.clientX - p.clientX, other.clientY - p.clientY);
      scale(distance(e) / Math.max(1, distance(last)));
    } else {
      x += e.clientX - last.clientX;
      y += e.clientY - last.clientY;
      layout();
    }
  };
  sheet.onlostpointercapture = e => pointers.delete(e.pointerId);
  new ResizeObserver(layout).observe(sheet);
  return { reset, scale };
}
