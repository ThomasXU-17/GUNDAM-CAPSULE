// All guide data uses world coordinates, Z up, in the original Blender units.
// glTF has Y up. The viewer group has a separate, uniform display scale.
import * as T from 'three';

const V = T.Vector3, M = T.Matrix4;
const toGL = new M().set(1,0,0,0, 0,0,1,0, 0,-1,0,0, 0,0,0,1);
const toBU = toGL.clone().invert();
const blender = values => new M().set(...values, 0,0,0,1);
const unit = ([x,y,z]) => new V(x,z,-y);
const clamp = T.MathUtils.clamp;
export const frame = values => values ? toGL.clone().multiply(blender(values)).multiply(toBU) : new M();
const shift = p => new M().makeTranslation(p.x,p.y,p.z);

// The guide follows the same piecewise-linear ramp as the native check.
// Easing changes time only. Deflection depends on actual outward travel,
// so reversing a shot at any point preserves the shape and the contact.
export function travel(p, cycle, run) {
  const ease = x => x*x*(3-2*x);
  if (!cycle) return { u:ease(p), squeeze:0, slope:0 };
  const stroke = Math.max(run.start,run.stop);
  const outward = !run.start;
  const t = ease(outward ? p : 1-p);
  // Slow down at a small latch on a long stroke.
  const weight = Math.min(1,3*cycle.at(-1)[0]/stroke);
  const ratio = t*(weight+(1-weight)*t);
  const u = outward ? ratio : 1-ratio;
  const distance = ratio*stroke;
  for (let i=1; i<cycle.length; i++) {
    const [b,y] = cycle[i];
    if (distance>b) continue;
    const [a,x] = cycle[i-1];
    return { u, squeeze:x+(y-x)*(distance-a)/(b-a), slope:(y-x)*(outward ? 1 : -1) };
  }
  return { u, squeeze:0, slope:0 };
}

export function displacement(run, u) {
  const amount = run.start + (run.stop-run.start)*u;
  const axis = unit(run.axis);
  if (!run.center) return shift(axis.multiplyScalar(amount));
  const p = unit(run.center);
  const angle = run.span ? Math.atan2(run.span,run.drop-amount) - Math.atan2(run.span,run.drop)
    : T.MathUtils.degToRad(amount);
  const m = shift(p).multiply(new M().makeRotationAxis(axis,angle)).multiply(shift(p.negate()));
  if (run.mobile) m.premultiply(new M().makeTranslation(0,amount,0));
  return m;
}

// Evaluate the same free-end profile as retainers.py, saddle.py and carriage.py.
// Clearance checks use the original Blender solids, independent of the viewer.
function deflect({ x,y,z }, spring) {
  const s = spring, r = Math.hypot(x,y);
  const amount = u => s.press * u*u*(3-u)*.5;
  if (s.type === 'cup') {
    if (r <= s.radius*.63 || r >= s.outer+.003 || z < -s.depth-.001 || z >= .67*s.radius) return;
    const d = amount(clamp((.67*s.radius-z)/(1.06*s.radius),0,1))/r;
    return new V(d*x,d*y,0);
  }
  let u;
  if (s.type === 'detent') {
    if (-x <= s.low || -x >= s.root || Math.abs(y)<s.inner || Math.abs(y)>s.outer || Math.abs(z)>=s.height) return;
    u = (s.root+x)/(s.root-s.crest);
  } else {
    if (z<=s.root || z>=s.end || r>=s.outer) return;
    u = (z-s.root)/(s.crest-s.root);
  }
  return new V(0,-Math.sign(y)*amount(clamp(u,0,1)),0);
}

function meshLocal(mesh, root) {
  const result = new M();
  for (let node = mesh; node !== root; node = node.parent) {
    node.updateMatrix();
    result.premultiply(node.matrix);
  }
  return result;
}

export function localBounds(part) {
  const box = new T.Box3();
  part.node.traverse(mesh => {
    if (!mesh.isMesh) return;
    if (!mesh.geometry.boundingBox) mesh.geometry.computeBoundingBox();
    box.union(mesh.geometry.boundingBox.clone().applyMatrix4(meshLocal(mesh,part.node)));
  });
  return box;
}

export class Flexures {
  constructor(parts, springs) {
    this.edits = [];
    const grouped = new Map();
    for (const spring of springs) {
      if (!grouped.has(spring.id)) grouped.set(spring.id,[]);
      grouped.get(spring.id).push(spring);
    }
    for (const [id, laws] of grouped) {
      const part = parts.get(id);
      part.node.traverse(mesh => {
        if (!mesh.isMesh) return;
        const original = mesh.geometry, attr = original.attributes.position;
        const rest = toBU.clone().multiply(part.rest).multiply(meshLocal(mesh,part.node));
        const changes = [];
        const point = new V();
        for (const s of laws) {
          const m = blender(s.frame).invert().multiply(rest);
          const inv = new T.Matrix3().setFromMatrix4(m).invert();
          for (let i=0; i<attr.count; i++) {
            const delta = deflect(point.fromBufferAttribute(attr,i).applyMatrix4(m),s);
            if (!delta || !delta.lengthSq()) continue;
            const d = delta.applyMatrix3(inv);
            changes.push([i,attr.getX(i),attr.getY(i),attr.getZ(i),d.x,d.y,d.z]);
          }
        }
        if (!changes.length) return;
        const positions = new T.BufferAttribute(new Float32Array(3*attr.count),3);
        for (let i=0; i<attr.count; i++) positions.setXYZ(i,attr.getX(i),attr.getY(i),attr.getZ(i));
        // Never write into the master mesh or the shared vertex buffers.
        mesh.geometry = original.clone();
        mesh.geometry.setAttribute('position',positions);
        this.edits.push({ mesh, original, positions, changes });
      });
    }
  }

  set(value) {
    if (this.last === value) return;
    this.last = value;
    for (const { positions, changes } of this.edits) {
      for (const [i,x,y,z,dx,dy,dz] of changes) positions.setXYZ(i,x+dx*value,y+dy*value,z+dz*value);
      positions.needsUpdate = true;
    }
  }

  dispose() {
    for (const { mesh, original } of this.edits) {
      mesh.geometry.dispose();
      mesh.geometry = original;
    }
    this.edits = [];
  }
}
