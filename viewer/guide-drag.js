import * as T from 'three';
import { displacement, travel } from './kinematics.js';

const $ = id => document.getElementById(id);
const V = T.Vector2;
const clamp = T.MathUtils.clamp;

function project(points,v) {
  return points.map(q=>{
    const p=q.clone().project(v.camera);
    return new V((1+p.x)*v.width/2,(1-p.y)*v.height/2);
  });
}

// The dots are spaced by the physical path parameter. Invert the time law
// when the user takes over so resuming playback never changes the pose.
export function positionAt(track,u) {
  const at=clamp(u,0,1)*(track.length-1);
  const n=Math.min(track.length-2,Math.floor(at));
  return track[n].clone().lerp(track[n+1],at-n);
}

export function closest(track,point,u) {
  let best=Infinity, where=u;
  for (let i=0;i<track.length-1;i++) {
    const a=track[i], step=track[i+1].clone().sub(a);
    const t=clamp(point.clone().sub(a).dot(step)/Math.max(1.e-8,step.lengthSq()),0,1);
    const value=(i+t)/(track.length-1);
    // At the seam of a 360 degree orbit both ends project to the same point.
    // Prefer the nearby branch, but still allow a long swipe on a slide.
    const penalty=track.length>2?Math.abs(value-u)*5:0;
    const score=step.multiplyScalar(t).add(a).distanceTo(point)+penalty;
    if (score<best) { best=score; where=value; }
  }
  return where<.008 ? 0 : where>.992 ? 1 : where;
}

export function timeAt(shot,u) {
  if (u===0 || u===1) return u;
  let lo=0,hi=1;
  for (let i=0;i<20;i++) {
    const p=(hi+lo)*.5;
    if (travel(p,shot.cycle,shot.runs[0]).u<u) lo=p;
    else hi=p;
  }
  return (hi+lo)*.5;
}

// Keep the accessible handle reachable when looking down a bore or
// inspecting a hinge at high zoom. Only this overlay can be magnified.
function visible(points,v) {
  const w=v.width,h=v.height;
  const room=new V(Math.max(120,w-(w<600?94:72)),Math.max(82,h-(h<480?198:284)));
  const box=new T.Box2().setFromPoints(points);
  const size=box.getSize(new V()), centre=box.getCenter(new V());
  if (size.length()<3) return [new V(.32*w,h*.47),new V(.68*w,h*.47)];
  const factor=Math.min(room.x/size.x,room.y/size.y,Math.max(1,100/size.length()));
  const half=size.multiplyScalar(factor*.5);
  const origin=new V(w*.5-(w<600?16:0),h*.49);
  const margin=room.multiplyScalar(.5).sub(half);
  const target=centre.clone().clamp(origin.clone().sub(margin),origin.clone().add(margin));
  return points.map(p=>p.clone().sub(centre).multiplyScalar(factor).add(target));
}

export class Drag {
  constructor(stage,guide) {
    this.stage=stage;
    this.guide=guide;
    this.handle=$('gHandle');
    this.events=new AbortController();
    const o={capture:true,signal:this.events.signal};
    const canvas=stage.v.canvas;
    this.handle.addEventListener('keydown',e=>{
      if (this.handle.hidden) return;
      const steps={ArrowLeft:-.04,ArrowRight:.04,ArrowUp:.04,ArrowDown:-.04,Home:-1,End:1};
      if (!(e.key in steps)) return;
      e.preventDefault();
      e.stopPropagation();
      guide.pause();
      guide.seek(guide.number,clamp(guide.p+steps[e.key],0,1));
    },o);
    for (const el of [this.handle,canvas]) {
      el.addEventListener('pointerdown',e=>this.down(e),o);
      el.addEventListener('pointermove',e=>this.move(e),o);
      for (const type of ['pointerup','pointercancel','lostpointercapture']) {
        el.addEventListener(type,e=>{
          if (!this.gesture || this.gesture.pointer!==e.pointerId) return;
          e.stopImmediatePropagation();
          this.cancel();
        },o);
      }
    }
  }

  // For a direct grab the point under the cursor follows the actual
  // three-dimensional member, not the handle placed by the illustrator.
  hit(e) {
    const s=this.stage,v=s.v;
    const r=v.canvas.getBoundingClientRect(), ray=new T.Raycaster();
    ray.setFromCamera({x:2*(e.clientX-r.left)/r.width-1,y:1-2*(e.clientY-r.top)/r.height},v.camera);
    const nodes=[...s.parts].filter(([id,item])=>item.node.visible && (!s.ghost || s.moving.has(id)));
    const visible=nodes.map(pair=>pair[1].node);
    const hit=s.cutaway?s.cutaway.pick(ray,visible):ray.intersectObjects(visible,true)[0];
    let mesh=hit?.object;
    while (mesh && !mesh.userData.part_id) mesh=mesh.parent;
    const run=s.shot.runs.find(r=>r.moving.includes(mesh?.userData.part_id));
    if (!run) return null;
    const local=hit.point.clone().applyMatrix4(s.root.clone().invert())
      .applyMatrix4(displacement(run,s.u).invert());
    const n=run.center?64:1;
    const path=project(Array.from({length:n+1},(_,i)=>
      local.clone().applyMatrix4(displacement(run,i/n)).applyMatrix4(s.root)),v);
    return new T.Box2().setFromPoints(path).getSize(new V()).length()<12?this.path:path;
  }

  down(e) {
    if (this.handle.hidden || !this.guide.hands || this.gesture || !e.isPrimary || e.button!==0) return;
    const track=e.target.closest('#gHandle')?this.path:this.hit(e);
    if (!track) return;
    e.stopImmediatePropagation();
    e.preventDefault();
    this.guide.pause();
    this.stage.v.orbit.enabled=false;
    const u=this.stage.u;
    this.gesture={pointer:e.pointerId,element:e.currentTarget,u,track,
      grab:new V(e.clientX,e.clientY).sub(positionAt(track,u))};
    e.currentTarget.setPointerCapture(e.pointerId);
    this.handle.classList.add('pulling');
  }

  move(e) {
    const g=this.gesture;
    if (!g || g.pointer!==e.pointerId) return;
    e.stopImmediatePropagation();
    const pos=new V(e.clientX,e.clientY).sub(g.grab);
    g.u=closest(g.track,pos,g.u);
    this.guide.seek(this.guide.number,timeAt(this.stage.shot,g.u));
  }

  cancel() {
    const g=this.gesture;
    this.gesture=null;
    if (g?.element.hasPointerCapture(g.pointer)) g.element.releasePointerCapture(g.pointer);
    this.stage.v.orbit.enabled=true;
    this.handle.classList.remove('pulling');
  }

  render(points) {
    const s=this.stage;
    this.handle.hidden=!this.guide.hands || !points.length;
    if (this.handle.hidden) return points;
    this.path=visible(points,s.v);
    const p=positionAt(this.path,s.u);
    this.handle.style.left=p.x+'px';
    this.handle.style.top=p.y+'px';
    const end=s.reversed?s.u===0:s.u===1;
    this.handle.classList.toggle('seated',end);
    this.handle.querySelector('use').setAttribute('href',end?'#check':'#drag');
    this.handle.setAttribute('aria-valuenow',Math.round(s.u*100));
    return this.path;
  }

  dispose() {
    this.cancel();
    this.events.abort();
    this.handle.hidden=true;
  }
}
