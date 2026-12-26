// Native saddle kinematics in glTF coordinates (X, Z, -Y). All lengths
// remain in design units until displayed. No vertex or scale changes.
import { Matrix4, Vector3, MathUtils, Quaternion } from 'three';

const point = ([x,y,z]) => new Vector3(x,z,-y);
function place(a,b,rotation) {
  const move = b.clone().sub(a.clone().applyQuaternion(rotation));
  return new Matrix4().makeRotationFromQuaternion(rotation).setPosition(move);
}

export function solvePitch(rig,degrees) {
  const angle = MathUtils.clamp(Number.isFinite(degrees) ? degrees : 0, ...rig.limits);
  const tilt = new Quaternion().setFromAxisAngle(new Vector3(1,0,0), MathUtils.degToRad(angle));
  const pivot = point(rig.pivot);
  const plate = place(pivot,pivot,tilt);
  const poses = new Map([...rig.head,'Frame_15'].map(id => [id,plate]));
  const strokes = [];
  for (const link of rig.links) {
    const top = point(link.top), foot = point(link.foot), axis = point(link.axis), pin = point(link.pin);
    const ball = top.clone().applyMatrix4(plate);
    const lower = foot.clone().addScaledVector(pin, pin.dot(ball.clone().sub(foot)));
    const delta = lower.clone().sub(ball);
    const alpha = Math.atan2(pin.dot(new Vector3().crossVectors(axis,delta)),axis.dot(delta));
    const rotation = new Quaternion().setFromAxisAngle(pin,alpha);
    poses.set(link.rod,place(top,ball,rotation));
    poses.set(link.sleeve,place(foot,lower,rotation));
    strokes.push((delta.length()-link.length)*rig.mm_per_bu);
  }
  return {angle,poses,strokes};
}

export function applyPitch(viewer,rig,degrees) {
  const result = solvePitch(rig,degrees);
  const rotation = new Quaternion();
  for (const [id,matrix] of result.poses) {
    const part = viewer.parts.get(id);
    part.node.position.copy(part.home);
    part.node.quaternion.copy(part.restRotation);
    if (result.angle) {
      part.node.position.applyMatrix4(matrix);
      part.node.quaternion.premultiply(rotation.setFromRotationMatrix(matrix));
    }
    part.node.updateMatrix();
  }
  viewer.group.updateMatrixWorld(true);
  viewer.renderer.shadowMap.needsUpdate = true;
  viewer.redraw();
  return result;
}

// Show the real receiver meshes faintly around the four pins. These
// meshes stay in their installed pose. Only the inspection material changes.
export function showSeats(viewer,rig) {
  const previous=viewer.pinSeats;
  if (previous) {
    for (const [mesh,material,casts] of previous.saved) {
      mesh.material.dispose();
      mesh.material=material;
      mesh.castShadow=casts;
    }
    viewer.pinSeats=null;
  }
  if (!rig) return;
  const keys=new Set(['Frame_03_C','Frame_03_B']);
  if (rig.step==='M36') {
    keys.add('Cockpit_07');
    keys.add('Cockpit_08');
  }
  const saved=[];
  for (const key of keys) viewer.parts.get(key).node.traverse(mesh=>{
    if (!mesh.isMesh) return;
    saved.push([mesh,mesh.material,mesh.castShadow]);
    mesh.material=mesh.material.clone();
    mesh.material.transparent=true;
    mesh.material.opacity=.16;
    mesh.material.depthWrite=false;
    mesh.castShadow=false;
  });
  viewer.pinSeats={saved,keys};
}

export function mechanism(rig) {
  return new Set(['Frame_03_Neck','Frame_06','Frame_15',...rig.links.flatMap(l =>
    [l.rod,l.sleeve,...(l.sleeve.startsWith('Frame_21_') ? ['Frame_21_Foot_'+l.rod.at(-1)] : [])])]);
}
