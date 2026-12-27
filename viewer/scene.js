import * as T from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'meshoptimizer/meshopt_decoder.module.js';
import { validate } from './files.js';
import { ViewerError } from './i18n.js';
import { showSeats } from './pitch.js';
import { studio, contact, drawAxes } from './studio.js';

const V = T.Vector3;
const clamp = T.MathUtils.clamp;
const manager = new T.LoadingManager();
manager.setURLModifier(url => {
  if (/^(blob:|data:)/i.test(url)) return url;
  throw new ViewerError('external');
});
const loader = new GLTFLoader(manager).setMeshoptDecoder(MeshoptDecoder);
const vector = ([x, y, z]) => new V(x, z, -y);
const views = { front: [0, -1, 0], side: [1, 0, 0], back: [0, 1, 0], top: [0, -.00001, 1] };

function dispose(group) {
  if (!group) return;
  group.removeFromParent();
  const resources = new Set();
  group.traverse(o => {
    if (o.geometry) resources.add(o.geometry);
    for (const m of [].concat(o.material || [])) {
      resources.add(m);
      for (const t of Object.values(m)) if (t?.isTexture) resources.add(t);
    }
  });
  resources.forEach(r => {
    r.dispose();
    if (r.isTexture) r.image?.close?.();
  });
}

function partsOf(object, ids) {
  const parts = new Map();
  if (!ids) return parts;
  const center = new V();
  object.traverse(node => {
    const data = node.userData;
    if (!data.part_id) return;
    const origin = vector(data.assembly_xyz);
    center.add(origin);
    parts.set(data.part_id, {
      node, origin, home: node.position.clone(), restRotation: node.quaternion.clone(), id: data.part_id,
      name: data.item.replaceAll('_', ' '), kit: data.capsule
    });
  });
  if (parts.size !== ids.length || ids.some(id => !parts.has(id))) {
    throw new ViewerError('mismatch');
  }
  // Use the assembly origin for the same explosion vector as scripts/assembly.py.
  center.divideScalar(parts.size);
  for (const part of parts.values()) {
    const delta = part.origin.sub(center);
    const shift = Math.abs(delta.x) < .2 ? .17 * (part.node.userData.manual_number % 4) : 0;
    part.offset = delta.multiply(new V(2.65, 1.64, 2.65));
    part.offset.z += shift;
  }
  return parts;
}

// Cache projected part bounds. Slider updates then need just two corners per part.
function projectedBox(node, rotation) {
  const box = new T.Box3(), point = new V();
  node.traverse(o => {
    if (!o.isMesh) return;
    const mat = new T.Matrix4().multiplyMatrices(rotation, o.matrixWorld);
    const attr = o.geometry.attributes.position;
    for (let i = 0; i < attr.count; i++) {
      box.expandByPoint(point.fromBufferAttribute(attr, i).applyMatrix4(mat));
    }
  });
  return box;
}

export class Viewer {
  constructor(canvas, axis, onOrbit, onPick) {
    this.canvas = canvas;
    this.axis = axis;
    this.parts = new Map();
    this.extras = new Map();
    this.hidden = new Set();
    this.originals = new Map();
    this.scene = new T.Scene();
    this.camera = new T.OrthographicCamera(-1, 1, 1, -1, .01, 60);
    this.camera.position.set(0, 0, 15);
    this.renderer = new T.WebGLRenderer({ canvas, alpha: true, antialias: true, stencil: true, powerPreference: 'high-performance' });
    this.stencil = !!this.renderer.getContext().getContextAttributes()?.stencil;
    this.renderer.toneMapping = T.NeutralToneMapping;
    this.renderer.setPixelRatio(clamp(devicePixelRatio || 1, 1.35, 2));
    this.illuminate = studio(this.scene, this.renderer);
    this.orbit = new OrbitControls(this.camera, canvas);
    this.orbit.enableDamping = true;
    this.orbit.dampingFactor = .15;
    this.orbit.rotateSpeed = .78;
    this.orbit.autoRotateSpeed = 1.35;
    this.orbit.minZoom = .25;
    this.orbit.maxZoom = 15;
    this.orbit.addEventListener('change', () => this.redraw());
    this.orbit.addEventListener('start', () => onOrbit());
    const down = new T.Vector2();
    let click = false;
    canvas.addEventListener('pointerdown', e => {
      click = e.button === 0 && e.isPrimary;
      down.set(e.clientX, e.clientY);
    });
    canvas.addEventListener('pointermove', e => {
      if (Math.hypot(e.clientX - down.x, e.clientY - down.y) > 5) click = false;
    });
    canvas.addEventListener('pointerup', e => {
      if (!click || !this.parts.size || (this.isolated && !this.guide)) return;
      click = false;
      const r = canvas.getBoundingClientRect();
      const ray = new T.Raycaster();
      ray.setFromCamera({ x: (e.clientX - r.left) * 2 / r.width - 1,
        y: 1 - (e.clientY - r.top) * 2 / r.height }, this.camera);
      const visible = [...this.parts.values(), ...this.extras.values()].filter(p => p.node.visible && !this.pinSeats?.keys.has(p.id)).map(p => p.node);
      const cut = this.guide?.cutaway;
      let hit = (cut ? cut.pick(ray, visible) : ray.intersectObjects(visible, true)[0])?.object;
      while (hit && !hit.userData.part_id) hit = hit.parent;
      onPick(hit?.userData.part_id || null);
    });
    new ResizeObserver(() => this.resize()).observe(canvas.parentElement);
    document.addEventListener('visibilitychange', () => this.redraw());
  }

  async load(buffer, ids, direction, mode, extra) {
    let object;
    if (ids) {
      if (!this.library) {
        validate(buffer);
        const gltf = await loader.parseAsync(buffer, '');
        this.library = new Map(gltf.scenes.map(s => [s.name, s]));
      }
      // Clone transforms and visibility only. All modes use the same vertex buffers.
      object = this.library.get(mode)?.clone(true);
    } else {
      validate(buffer);
      object = (await loader.parseAsync(buffer, '')).scene;
    }
    if (!object) throw new ViewerError('noScene');
    const temporary = extra && object.children.find(n =>
      n.userData.part_id === extra.id && n.userData.guide_only);
    if (extra && !temporary) throw new ViewerError('mismatch');
    if (temporary) object.remove(temporary);
    const box = new T.Box3().setFromObject(object, true);
    const size = box.getSize(new V()), extent = Math.max(...size.toArray());
    if (!Number.isFinite(extent) || extent <= 0) {
      dispose(object);
      throw new ViewerError('noMesh');
    }
    const parts = partsOf(object, ids);
    let extras = new Map();
    if (temporary) {
      extras = partsOf(temporary, [extra.id]);
      for (const item of extras.values()) item.node.visible = false;
      object.add(temporary);
    }
    const group = new T.Group();
    // Preserve one world scale across all four kits. Only the camera fits each kit.
    this.scale = ids ? .25 : 2.4 / extent;
    group.scale.setScalar(this.scale);
    group.position.copy(box.getCenter(new V())).multiplyScalar(-this.scale);
    group.add(object);
    object.traverse(o => {
      if (o.isLight) o.visible = false;
      if (o.isMesh) o.castShadow = o.receiveShadow = true;
      if (ids && o.isMesh && o.material.name === 'glass') {
        o.material.transmission = 0;
        o.material.transparent = true;
        o.material.opacity = .24;
        o.material.depthWrite = false;
      }
    });
    this.guide?.dispose(true);
    this.highlight(null);
    showSeats(this,null);
    if (this.shared) this.group.removeFromParent();
    else dispose(this.group);
    this.shared = !!ids;
    if (!this.shared && this.library) {
      for (const scene of this.library.values()) dispose(scene);
      this.library = null;
    }
    dispose(this.shadow);
    this.group = group;
    this.scene.add(group);
    this.linkage = null;
    this.parts = parts;
    this.extras = extras;
    this.direction = direction || [.8, -1.65, .48];
    this.hidden.clear();
    this.amount = 0;
    this.isolated = null;
    this.shadow = null;
    try {
      const base = mode === 'Combined' && parts.get('Cockpit_01')?.node;
      this.shadow = contact(this.scene, this.renderer, -size.y * this.scale / 2, base);
      this.scene.add(this.shadow);
    } catch (e) { console.warn('Shadow unavailable', e); }
    this.setView('hero');
  }

  // Bounds in camera space give the long antennae and small detail parts equal margins.
  measure() {
    this.rotation = this.camera.quaternion.clone();
    const inv = this.rotation.clone().invert();
    const mat = new T.Matrix4().makeRotationFromQuaternion(inv);
    this.group.updateMatrixWorld(true);
    this.bounds = [];
    if (this.parts.size) {
      for (const part of this.parts.values()) {
        if (this.isolated && part.id !== this.isolated) continue;
        if (this.linkage && !this.linkage.has(part.id)) continue;
        const offset = part.offset.clone().multiplyScalar(this.scale).applyQuaternion(inv);
        const box = projectedBox(part.node, mat);
        box.translate(offset.clone().multiplyScalar(-this.amount));
        this.bounds.push({ box, offset });
      }
    } else {
      this.bounds.push({ box: new T.Box3().setFromObject(this.group, true).applyMatrix4(mat), offset: new V() });
    }
  }

  frameBounds() {
    const box = new T.Box3();
    for (const part of this.bounds) {
      const shift = part.offset.clone().multiplyScalar(this.amount);
      box.expandByPoint(part.box.min.clone().add(shift));
      box.expandByPoint(part.box.max.clone().add(shift));
    }
    const extent = box.getSize(new V());
    this.focus = box.getCenter(new V()).applyQuaternion(this.rotation);
    const { width: w, height: h } = this.canvas.parentElement.getBoundingClientRect();
    if (!w || !h) return;
    const small = w < 600;
    const stage = this.canvas.parentElement;
    const bottom = innerWidth <= 900 ? 96 : Math.max(114, .153 * h);
    const freeTop = Math.max(26, .052 * h);
    const projected = extent.x / Math.max(.000001, extent.y) * (h - bottom - freeTop);
    const compact = this.isolated || (!small && (w - projected) / 2 < Math.max(207, innerWidth * .226));
    stage.classList.toggle('compact', !!compact);
    const top = small ? 85 : compact ? 96 : freeTop;
    const fitH = Math.max(100, h - top - bottom);
    const span = Math.max(extent.x / (.86 * w), extent.y / fitH, .000001);
    this.camera.left = -w * span / 2;
    this.camera.right = w * span / 2;
    this.camera.top = h * span / 2;
    this.camera.bottom = -h * span / 2;
    this.camera.setViewOffset(w, h, 0, (bottom - top) / 2, w, h);
    this.camera.updateProjectionMatrix();
    if (this.width !== w || this.height !== h) {
      this.renderer.setSize(w, h, false);
      this.width = w;
      this.height = h;
    }
  }

  setView(angle = 'hero') {
    this.angle = angle;
    this.orbit.enableDamping = false;
    this.orbit.update();
    // Look between the front cylinders so the far rear rod stays in view.
    const hero = this.linkage ? [.26, -1, .20] : this.direction;
    const direction = vector(views[angle] || hero).normalize();
    this.orbit.target.set(0, 0, 0);
    this.camera.position.copy(direction).multiplyScalar(15);
    this.camera.zoom = 1;
    this.orbit.update();
    this.measure();
    this.frameBounds();
    this.orbit.target.copy(this.focus);
    this.camera.position.add(this.focus);
    this.orbit.update();
    this.orbit.enableDamping = true;
    this.redraw();
  }

  resize() {
    if (!this.group) return;
    if (this.guide) return this.guide.resize();
    this.frameBounds();
    this.redraw();
  }

  spread(percent) {
    if (!this.parts.size || this.isolated) return;
    this.amount = percent / 100;
    this.renderer.shadowMap.needsUpdate = true;
    const reach = 1.8 + this.amount * 3;
    const light = this.scene.children.find(o => o.isDirectionalLight && o.castShadow);
    Object.assign(light.shadow.camera, { left: -reach, right: reach, top: reach, bottom: -reach });
    light.shadow.camera.updateProjectionMatrix();
    for (const p of this.parts.values()) p.node.position.copy(p.home).addScaledVector(p.offset, this.amount);
    const previous = this.focus;
    this.frameBounds();
    const delta = this.focus.clone().sub(previous);
    this.camera.position.add(delta);
    this.orbit.target.add(delta);
    this.orbit.update();
    this.redraw();
  }

  highlight(id) {
    for (const [mesh, original] of this.originals) {
      mesh.material.dispose();
      mesh.material = original;
    }
    this.originals.clear();
    this.selected = id;
    if (id && !this.isolated) {
      this.parts.get(id).node.traverse(o => {
        if (!o.isMesh) return;
        this.originals.set(o, o.material);
        o.material = o.material.clone();
        o.material.emissive.setHex(0x1660f2);
        o.material.emissiveIntensity = .85;
      });
    }
    this.redraw();
  }

  showParts() {
    this.renderer.shadowMap.needsUpdate = true;
    for (const [id, part] of this.parts) {
      part.node.visible = this.isolated ? id === this.isolated :
        this.linkage ? this.linkage.has(id) || !!this.pinSeats?.keys.has(id) : !this.hidden.has(id);
    }
    this.redraw();
  }

  isolate(id) {
    this.isolated = id;
    this.showParts();
    this.highlight(id);
    this.setView('hero');
  }

  pose() {
    return { position: this.camera.position.toArray(), target: this.orbit.target.toArray(),
      zoom: this.camera.zoom, angle: this.angle };
  }

  restore(state) {
    this.setView(state.angle);
    this.camera.position.fromArray(state.position);
    this.camera.zoom = clamp(state.zoom, .25, 15);
    this.camera.updateProjectionMatrix();
    this.orbit.target.fromArray(state.target);
    this.orbit.update();
    this.redraw();
  }

  render() {
    if (this.shadow) {
      const elevation = (this.camera.position.y - this.orbit.target.y) / 15;
      this.shadow.visible = !this.guide && !this.linkage && !this.isolated && !this.hidden.size && this.amount < .15;
      this.shadow.material.opacity = clamp(elevation * 7, 0, 1) * (1 - this.amount / .15);
    }
    this.renderer.render(this.scene, this.camera);
    drawAxes(this.axis, this.camera);
    this.guide?.arrows();
  }

  redraw() {
    if (!this.group || this.pending || this.paused || document.hidden) return;
    this.pending = requestAnimationFrame(time => {
      this.pending = 0;
      if (this.paused || document.hidden) return;
      const delta = Math.min(.05, (time - (this.lastTime || time)) / 1000);
      this.lastTime = time;
      const moving = this.orbit.update(delta);
      this.render();
      if (moving || this.orbit.autoRotate) this.redraw();
    });
  }
}
