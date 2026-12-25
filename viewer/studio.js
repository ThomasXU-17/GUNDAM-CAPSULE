import * as T from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const profiles = {
  soft: { env: .58, exposure: .84, rotation: 1.15, lights: [
    [0xfff6ef, 2.43, -3, 5, 4], [0xcbe1ff, .73, 4, 2, 2], [0xe0edff, 2.65, 2, 4, -4]
  ] },
  warm: { env: .51, exposure: 1.08, rotation: 1.3, lights: [
    [0xffb56c, 3.65, -4, 3, 2], [0xffdcb2, .68, 3, 2, 4], [0xffce79, 4.1, 2, 2, -4]
  ] },
  cool: { env: .38, exposure: 1, rotation: 2.8, lights: [
    [0xb4d6ff, 2.4, 3, 3, 2], [0xe1f0ff, .76, -1, 3, 4], [0x78b4ff, 5, -4, 1, -3]
  ] }
};

export function studio(scene, renderer) {
  const generator = new T.PMREMGenerator(renderer);
  const room = new RoomEnvironment();
  scene.environment = generator.fromScene(room, .04).texture;
  room.dispose();
  generator.dispose();
  const lights = [new T.DirectionalLight(), new T.DirectionalLight(), new T.DirectionalLight()];
  scene.add(...lights, new T.HemisphereLight(0xfffcf5, 0x9cacc2, .18));
  const key = lights[0];
  key.castShadow = true;
  key.shadow.mapSize.setScalar(2048);
  Object.assign(key.shadow.camera, { left: -1.8, right: 1.8, top: 1.8, bottom: -1.8, near: .5, far: 14 });
  key.shadow.camera.updateProjectionMatrix();
  key.shadow.normalBias = .003;
  key.shadow.bias = -.00016;
  key.shadow.radius = 4;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.autoUpdate = false;
  return name => {
    const profile = profiles[name] || profiles.soft;
    scene.environmentIntensity = profile.env;
    scene.environmentRotation.y = profile.rotation;
    renderer.toneMappingExposure = profile.exposure;
    renderer.shadowMap.needsUpdate = true;
    lights.forEach((l, i) => {
      const [color, strength, x, y, z] = profile.lights[i];
      l.color.setHex(color);
      l.intensity = strength;
      l.position.set(x, y, z);
    });
  };
}

function canvas(size) {
  const c = document.createElement('canvas');
  c.width = c.height = size;
  return c.getContext('2d');
}

// Project the underside at its actual height. Close surfaces cast the densest shadow.
export function contact(scene, renderer, floor, base) {
  const n = 512, size = 4.5, half = size / 2;
  const camera = new T.OrthographicCamera(-half, half, half, -half, .01, 7);
  camera.position.set(0, -3, 0);
  camera.up.set(0, 0, 1);
  camera.lookAt(0, 0, 0);
  const shadow = new T.ShaderMaterial({
    side: T.DoubleSide, uniforms: { floor: { value: floor } },
    vertexShader: 'uniform float floor; varying float h; void main(){vec4 v=modelMatrix*vec4(position,1.); h=v.y-floor; gl_Position=projectionMatrix*viewMatrix*v;}',
    fragmentShader: 'varying float h; void main(){gl_FragColor=vec4(.045,.095,.17,exp(-max(h,0.)*4.));}'
  });
  const target = new T.WebGLRenderTarget(n, n), pixels = new Uint8Array(n * n * 4);
  try {
    scene.overrideMaterial = shadow;
    renderer.setRenderTarget(target);
    renderer.render(scene, camera);
    renderer.readRenderTargetPixels(target, 0, 0, n, n, pixels);
  } finally {
    scene.overrideMaterial = null;
    renderer.setRenderTarget(null);
    target.dispose();
    shadow.dispose();
  }
  const mask = canvas(n), ctx = canvas(n);
  mask.putImageData(new ImageData(new Uint8ClampedArray(pixels.buffer), n, n), 0, 0);
  for (const [blur, alpha, dx] of [[28, .42, 9], [10, .47, 3], [2, .54, 0]]) {
    ctx.filter = 'blur(' + blur + 'px)';
    ctx.globalAlpha = alpha;
    ctx.drawImage(mask.canvas, dx, 0);
  }
  // Keep the orientation marks concentric with the display plinth as the camera turns.
  if (base) {
    const bounds = new T.Box3().setFromObject(base, true);
    const mid = bounds.getCenter(new T.Vector3());
    const radius = bounds.getSize(new T.Vector3()).x * .68;
    const scale = n / size;
    ctx.filter = 'none';
    ctx.translate((mid.x + half) * scale, (mid.z + half) * scale);
    ctx.strokeStyle = '#577193';
    ctx.globalAlpha = .37;
    ctx.lineWidth = .65;
    ctx.beginPath();
    ctx.arc(0, 0, radius * scale, 0, Math.PI * 2);
    ctx.stroke();
    ctx.beginPath();
    for (let i = 0; i < 120; i++) {
      ctx.moveTo(radius * scale + 1.5, 0);
      ctx.lineTo(radius * scale + (i % 10 ? 3.5 : 7), 0);
      ctx.rotate(Math.PI / 60);
    }
    ctx.stroke();
  }
  const map = new T.CanvasTexture(ctx.canvas);
  map.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  map.colorSpace = T.SRGBColorSpace;
  const mesh = new T.Mesh(new T.PlaneGeometry(size, size), new T.MeshBasicMaterial({
    map, transparent: true, depthWrite: false, toneMapped: false
  }));
  mesh.rotation.x = -Math.PI / 2;
  mesh.position.y = floor - .002;
  return mesh;
}

// XYZ labels follow the Blender axes even though glTF uses Y up.
export function drawAxes(canvas, camera) {
  const ctx = canvas.getContext('2d');
  ctx.clearRect(0, 0, 200, 200);
  ctx.save();
  ctx.translate(100, 100);
  const q = camera.quaternion.clone().invert();
  const axes = [
    ['X', '#d94c50', new T.Vector3(1, 0, 0)],
    ['Y', '#1b9866', new T.Vector3(0, 0, -1)],
    ['Z', '#2164d9', new T.Vector3(0, 1, 0)]
  ];
  axes.forEach(([, , v]) => v.applyQuaternion(q));
  axes.sort((a, b) => a[2].z - b[2].z);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = 'bold 25px sans-serif';
  for (const [letter, color, v] of axes) {
    const x = v.x * 61, y = -v.y * 61;
    if (Math.hypot(x, y) < 13) continue;
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.lineTo(x, y);
    ctx.lineWidth = 4;
    ctx.strokeStyle = ctx.fillStyle = color;
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(x, y, 6, 0, 2 * Math.PI);
    ctx.fill();
    const offset = 1 + 21 / Math.hypot(x, y);
    ctx.fillText(letter, x * offset, y * offset);
  }
  ctx.fillStyle = '#536580';
  ctx.beginPath();
  ctx.arc(0, 0, 8, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
}
