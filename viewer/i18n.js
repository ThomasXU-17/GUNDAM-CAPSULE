// The distribution always opens in Chinese. A saved view can specify its own language.
const messages = {
  language: ['界面语言', 'Language'],
  version: ['查看版本信息', 'View version details'],
  mode: ['查看方式', 'View mode'],
  live: ['交互模型', '3D model'],
  gallery: ['渲染图集', 'Renders'],
  github: ['GitHub 项目仓库', 'GitHub repository'],
  open: ['导入 GLB', 'Import GLB'],
  openTitle: ['打开本机的 GLB 模型', 'Open a GLB model from this device'],
  save: ['保存网页', 'Save page'],
  saveTitle: ['将模型和当前视角保存为离线 HTML', 'Save the model and current view as an offline HTML file'],
  stage: ['模型展示区', 'Model viewer'],
  canvas: ['三维模型，可拖动旋转、滚轮缩放、右键平移。方向键旋转，按 0 复位。',
    'Drag to rotate, scroll to zoom, or right-drag to pan. Use the arrow keys to rotate and press 0 to reset.'],
  capture: ['保存当前视图', 'Save current view as PNG'],
  fullscreen: ['全屏', 'Full screen'],
  exitFullscreen: ['退出全屏', 'Exit full screen'],
  selected: ['所选零件', 'Selected part'],
  clear: ['取消选择', 'Clear selection'],
  isolate: ['单独查看', 'Isolate'],
  master: ['母件 {id}', 'Master {id}'],
  rejoin: ['返回装配', 'Show assembly'],
  hide: ['隐藏', 'Hide'],
  show: ['显示', 'Show'],
  reveal: ['恢复隐藏 ({n})', 'Show hidden ({n})'],
  spin: ['自动旋转', 'Auto-rotate'],
  stop: ['停止旋转', 'Stop rotation'],
  zoomOut: ['缩小', 'Zoom out'],
  zoomIn: ['放大', 'Zoom in'],
  reset: ['复位', 'Reset'],
  resetView: ['复位视图', 'Reset view'],
  assemblies: ['装配形态', 'Assembly'],
  Combined: ['合体', 'Combined'],
  Armor: ['外甲', 'Armor'],
  Frame: ['内构', 'Frame'],
  Cockpit: ['驾驶舱', 'Cockpit'],
  local: ['本地 GLB', 'Local GLB'],
  count: ['{n} 个零件', '{n} parts'],
  shortCount: ['{n} 件', '{n} parts'],
  presets: ['预设视角', 'Camera views'],
  hero: ['默认', 'Default'],
  front: ['正面', 'Front'],
  side: ['侧面', 'Side'],
  back: ['背面', 'Rear'],
  top: ['俯视', 'Top'],
  lights: ['环境光照', 'Lighting'],
  soft: ['柔光', 'Soft'],
  warm: ['暖阳', 'Warm'],
  cool: ['冷光', 'Cool'],
  split: ['零件拆解', 'Exploded view'],
  parts: ['零件清单', 'Parts list'],
  settings: ['返回设置', 'Back to settings'],
  search: ['查找编号或名称', 'Search by ID or name'],
  empty: ['没有匹配的零件', 'No matching parts'],
  restore: ['显示全部零件', 'Show all parts'],
  return: ['返回发布版模型', 'Back to release models'],
  plateTitle: ['Blender Cycles 七视图', 'Blender Cycles renders'],
  plateAlt: ['{kit} · {version} 七视图', '{kit} · {version} · Seven rendered views'],
  plateInfo: ['前方斜视、正面、侧面、背面、俯视、局部特写和后方斜视。拖动可平移，双击可放大或还原。',
    'Seven views show the front, side, rear, top, two three-quarter angles and a close-up. Drag to pan. Double-click to zoom in or reset.'],
  downloadPlate: ['下载图集 · 4200 × 2700', 'Download · 4200 × 2700'],
  plateTip: ['拖动平移 · 双击缩放', 'Drag to pan · Double-click to zoom'],
  plateTouch: ['拖动平移 · 双指缩放', 'Drag to pan · Pinch to zoom'],
  touch: ['单指旋转 · 双指缩放', 'Drag to rotate · Pinch to zoom'],
  mouse: ['拖动旋转 · 滚轮缩放 · 右键平移', 'Drag to rotate · Scroll to zoom · Right-drag to pan'],
  pick: ['点选零件', 'Click a part'],
  tap: ['点选零件', 'Tap a part'],
  close: ['关闭', 'Close'],
  release: ['版本', 'Version'],
  checks: ['四套装配的装入件数和工程 SHA-256 前缀', 'Installed parts and the first 12 characters of each Blender file’s SHA-256 hash.'],
  disclaimer: ['本项目使用相对尺寸，隐藏结构按装配图推定。网页模型用于展示和拆件查看，未验证制造公差或打印可行性。',
    'The models use relative dimensions. Hidden structures are inferred from assembly drawings. You can inspect the parts here, but manufacturing tolerances and 3D printability have not been verified.'],
  releases: ['查看 GitHub 上的所有发行版 ↗', 'View all releases on GitHub ↗'],
  loading: ['正在加载{kit}…', 'Loading {kit}…'],
  localModel: ['本地模型', 'local model'],
  saved: ['已生成包含当前视图的离线网页。', 'Saved an offline page with the current view.'],
  oneVisible: ['至少保留一个可见零件。', 'Keep at least one part visible.'],
  noWebGL: ['浏览器未启用 WebGL 2', 'WebGL 2 is unavailable in this browser'],
  fallback: ['此浏览器无法使用 WebGL 2，已切换到渲染图集。', 'WebGL 2 is unavailable. Showing rendered views instead.'],
  needWebGL: ['当前设备无法使用 WebGL 2，请在支持硬件加速的浏览器中打开。', 'This model needs WebGL 2. Open it in a browser with hardware acceleration enabled.'],
  invalidFile: ['请选择内嵌资源的 GLB 文件。', 'Choose a GLB file with embedded assets.'],
  readError: ['无法读取本地模型。', 'Could not read the local model.'],
  loadError: ['模型加载失败。', 'Could not load the model.'],
  invalidGlb: ['请选择有效的 GLB 2.0 模型。', 'Choose a valid GLB 2.0 model.'],
  external: ['请把外部贴图和网格一并打包进 GLB。', 'Embed all textures and meshes in the GLB file.'],
  compression: ['请先关闭 Draco 或 KTX2 压缩，再导出 GLB。', 'Export the GLB with Draco and KTX2 compression disabled.'],
  mismatch: ['模型与分件清单不一致。', 'The model does not match the parts list.'],
  noScene: ['GLB 中没有场景。', 'The GLB does not contain a scene.'],
  noMesh: ['没有可显示的模型。', 'The model contains no visible geometry.']
};

export class ViewerError extends Error {}

export let language = 'zh-CN';

export function t(key, values = {}, lang = language) {
  return messages[key][lang === 'en' ? 1 : 0].replace(/\{(\w+)\}/g, (_, name) => values[name]);
}

export function setLanguage(value) {
  language = value === 'en' ? 'en' : 'zh-CN';
  document.documentElement.lang = language;
  for (const el of document.querySelectorAll('[data-text]')) el.textContent = t(el.dataset.text);
  for (const [key, attribute] of [['title', 'title'], ['aria', 'aria-label'], ['placeholder', 'placeholder']]) {
    for (const el of document.querySelectorAll('[data-' + key + ']')) {
      el.setAttribute(attribute, t(el.dataset[key]));
    }
  }
  for (const button of document.querySelectorAll('[data-lang]')) {
    button.setAttribute('aria-pressed', String(button.dataset.lang === language));
  }
}
