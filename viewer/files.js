import { ViewerError } from './i18n.js';

// Only embedded models and self-contained GLBs are read. Never resolve a network URI.
export function validate(buffer) {
  const view = new DataView(buffer);
  if (buffer.byteLength < 24 || view.getUint32(0, true) !== 0x46546c67 ||
      view.getUint32(4, true) !== 2 || view.getUint32(8, true) !== buffer.byteLength ||
      view.getUint32(16, true) !== 0x4e4f534a) throw new ViewerError('invalidGlb');
  const doc = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 20, view.getUint32(12, true))));
  if ([...(doc.images || []), ...(doc.buffers || [])].some(e => e.uri && !/^data:/i.test(e.uri))) {
    throw new ViewerError('external');
  }
  if (doc.extensionsRequired?.some(e => ['KHR_draco_mesh_compression', 'KHR_texture_basisu'].includes(e))) {
    throw new ViewerError('compression');
  }
}

export function encode(buffer) {
  const bytes = new Uint8Array(buffer), chunks = [];
  for (let i = 0; i < bytes.length; i += 24576) {
    chunks.push(btoa(String.fromCharCode(...bytes.subarray(i, i + 24576))));
  }
  return chunks.join('');
}

export async function unpack(text, compressed = true) {
  const str = atob(text), bytes = new Uint8Array(str.length);
  for (let i = 0; i < str.length; i++) bytes[i] = str.charCodeAt(i);
  if (!compressed) return bytes.buffer;
  return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}

export function download(blob, filename) {
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename.replace(/[<>:"/\\|?*]/g, '-');
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 30000);
}

// Capture the clean interface once, before the viewer touches its controls or canvas.
const byId = id => document.getElementById(id);
const head = document.head.outerHTML;
const controls = document.querySelector('.symbols').outerHTML + byId('app').outerHTML;

export function savePage(state, name, local) {
  const json = (id, data) => '<script type="application/json" id="' + id + '">' +
    JSON.stringify(data).replace(/</g, '\\u003c') + '</script>';
  const page = [
    '<!doctype html><html lang="' + document.documentElement.lang + '">', head, '<body>', controls,
    local ? json('record', {}) : byId('record').outerHTML, json('start', state),
    local ? json('library', null) : byId('library').outerHTML,
    local ? json('models', { Local: local }) : byId('models').outerHTML,
    local ? '' : byId('referencePhotos')?.outerHTML || '',
    byId('runtime').outerHTML, byId('licenses').outerHTML, '</body></html>'
  ];
  download(new Blob(page, { type: 'text/html;charset=utf-8' }), name + '.html');
}
