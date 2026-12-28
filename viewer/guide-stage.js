import * as T from 'three';
import { Drag } from './guide-drag.js';
import { Cutaway, jointSection } from './cutaway.js';
import { frame, displacement, travel, localBounds, Flexures } from './kinematics.js';

const V = T.Vector3, M = T.Matrix4, Box = T.Box3;
const clamp = T.MathUtils.clamp;
const point = ([x,y,z]) => new V(x,z,-y);
const allParts = viewer => new Map([...viewer.parts, ...viewer.extras]);

export class GuideStage {
  constructor(viewer, overlay, book, guide) {
    this.v = viewer;
    this.overlay = overlay;
    this.marks = document.getElementById('mateMarks');
    this.mateIndex=-1;
    this.springs = book.springs;
    this.views = book.views;
    this.live = { pose: viewer.pose(), selected: viewer.selected };
    viewer.highlight(null);
    this.parts = new Map();
    for (const [id,part] of allParts(viewer)) {
      const node = part.node;
      const rest = new M().compose(part.home,node.quaternion,node.scale);
      this.parts.set(id,{ nodePart:part, node, rest, box:localBounds(part), wasVisible:node.visible });
      node.matrixAutoUpdate = false;
    }
    this.materials = new Map();
    viewer.group.updateMatrixWorld(true);
    this.root = viewer.group.matrixWorld.clone();
    viewer.guide = this;
    this.motionMarks = true;
    this.reversed = false;
    this.overview = false;
    this.ghost = guide.ghost;
    this.xray = new T.MeshStandardMaterial({color:0x7891b8,opacity:.095,transparent:true,
      depthWrite:false,roughness:.72,metalness:.05});
    this.drag = new Drag(this,guide);
  }

  show(shot, progress=0, sequence=null) {
    const hold=sequence && this.sequence===sequence && !this.pair &&
      (sequence.view!=='byShot' || shot.view===this.shot.view);
    this.releaseCut();
    this.pair=null;
    this.mateIndex=-1;
    this.marks.style.visibility='hidden';
    this.sequence=sequence;
    this.drag.cancel();
    this.flex?.dispose();
    this.restoreColors();
    const finish=shot.atEnd || [];
    this.shot = shot;
    this.selected = null;
    const shown = new Set(shot.shown);
    this.moving = new Set(shot.runs.flatMap(r => r.moving));
    this.locks = (shot.locks || []).map(key => this.springs[key]);
    for (const [id,item] of this.parts) {
      item.node.visible = shown.has(id);
      if (!item.node.visible) continue;
      item.initial = frame(shot.pose[id]).multiply(item.rest);
      const run=finish.find(r=>r.moving.includes(id));
      if (run) item.initial.premultiply(displacement(run,1));
      item.node.matrix.copy(item.initial);
      item.node.matrixWorldNeedsUpdate = true;
    }
    this.flex = new Flexures(this.parts,this.locks);
    this.tint();
    this.buildTracks();
    this.seek(progress);
    if (!hold) this.fit();
  }

  buildTracks() {
    const runs=this.pair ? this.shot.runs.filter(r=>r.moving.includes(this.pair.a)) : this.shot.runs;
    this.traces=runs.map(run=>this.trace(this.pair?{...run,moving:[this.pair.a]}:run));
    const first=this.overlay.querySelector('g');
    while (first.nextElementSibling) first.nextElementSibling.remove();
    this.paths=this.traces.map((_,i)=>{
      const group=i ? this.overlay.appendChild(first.cloneNode(true)) : first;
      return group.querySelectorAll('path[data-trace]');
    });
  }

  releaseCut() {
    this.cutaway?.dispose();
    this.cutaway=null;
  }

  setCut(cut,flip=false) {
    this.drag.cancel();
    this.releaseCut();
    this.overview=false;
    if (cut) this.cutaway=new Cutaway(this,cut,flip);
    this.marks.style.visibility=cut?'hidden':'';
    this.tint();
    this.buildTracks();
    this.fit();
    this.v.renderer.shadowMap.needsUpdate=true;
  }

  setMate(index) {
    this.drag.cancel();
    this.releaseCut();
    this.pair=this.shot.mates?.[index] || null;
    const cut=jointSection(this.drag.guide.model.sections,this.shot,this.pair);
    this.blue=cut?.keys[0] || this.pair?.a;
    this.mateIndex=this.pair?index:-1;
    this.marks.style.visibility=this.pair?'':'hidden';
    this.selected=null;
    this.overview=false;
    this.tint();
    this.buildTracks();
    this.fit();
    this.v.renderer.shadowMap.needsUpdate=true;
  }

  drawMate(width,height,camera) {
    const locate=(key,values)=>{
      const item=this.parts.get(key);
      const p=point(values);
      if (values.length>3) p.addScaledVector(point(values.slice(3)),this.squeezed||0);
      // Convert from neutral BU through the live transform. Do not double
      // apply the stored checkpoint transform or the viewer's scale.
      p.applyMatrix4(item.rest.clone().invert()).applyMatrix4(item.node.matrixWorld).project(camera);
      return [(p.x+1)*width*.5,(1-p.y)*height*.5];
    };
    const m=this.pair;
    const first=locate(m.a,m.first), second=locate(m.b,m.second);
    const [[x,y],[s,t]]=m.a===this.blue?[first,second]:[second,first];
    const dot=this.marks.querySelector('#mateTip');
    dot.setAttribute('cx',x);
    dot.setAttribute('cy',y);
    this.marks.querySelector('#mateSeat').setAttribute('transform','translate('+s+','+t+')');
    this.marks.querySelector('#mateLine').setAttribute('d','M'+x+','+y+'L'+s+','+t);
  }

  seek(progress) {
    const runs = this.shot.runs;
    if (runs.length) {
      const { u, squeeze } = travel(progress,this.shot.cycle,runs[0]);
      this.u=u;
      this.squeezed=squeeze;
      this.flex.set(squeeze);
      for (const run of runs) {
        const law = displacement(run,u);
        for (const id of run.moving) {
          const part = this.parts.get(id);
          part.node.matrix.multiplyMatrices(law,part.initial);
          part.node.matrixWorldNeedsUpdate = true;
        }
      }
    }
    this.v.renderer.shadowMap.needsUpdate = true;
    this.v.redraw();
  }

  restoreColors() {
    for (const [o,[original,shadow]] of this.materials) {
      if (o.material!==this.xray) o.material.dispose();
      o.material = original;
      o.castShadow = shadow;
    }
    this.materials.clear();
  }

  tint(id=null) {
    this.restoreColors();
    this.selected = id;
    const mates=this.pair && new Set([this.pair.a,this.pair.b]);
    for (const key of this.shot.shown)
      this.parts.get(key).node.visible=!mates || this.overview || (this.ghost && !this.cutaway) || mates.has(key);
    const highlighted = mates || (id ? new Set([id]) : (this.motionMarks || this.drag.guide.hands) ? this.moving : []);
    if (this.ghost && (this.moving.size || id)) {
      for (const [key,item] of this.parts) {
        if (!item.node.visible || key===id || (mates || this.moving).has(key)) continue;
        item.node.traverse(o=>{
          if (!o.isMesh) return;
          this.materials.set(o,[o.material,o.castShadow]);
          o.material=this.xray;
          o.castShadow=false;
        });
      }
    }
    for (const key of highlighted) {
      this.parts.get(key).node.traverse(o => {
        if (!o.isMesh) return;
        this.materials.set(o,[o.material,o.castShadow]);
        o.material = o.material.clone();
        o.material.emissive.setHex((mates?key!==this.blue:id) ? 0xe88416 : 0x1a6ace);
        o.material.emissiveIntensity = id===key ? .68 : mates ? .39 : .27;
      });
    }
    this.cutaway?.clip();
    this.v.redraw();
  }

  // Fit the entire swept volume, not a single frame. Use the original
  // local bounds of each primitive, ignoring hidden and future parts.
  measure(rot) {
    if (this.cutaway) {
      const {origin,width}=this.cutaway;
      const centre=origin.clone().applyMatrix4(rot);
      const all=new Box().setFromCenterAndSize(centre,new V(width*1.14,width*.84,width));
      this.bounds={all,motion:all,rot:rot.clone().invert()};
      return;
    }
    const root = rot.clone().multiply(this.root);
    const all = new Box(), detail = new Box(), motion = new Box();
    const close=this.pair&&!this.overview;
    const shots=close?[this.shot]:this.sequence?.actions || [this.shot];
    const focus = new Set(shots.flatMap(a=>a.focus || []));
    let initial;
    const include = (id,op) => {
      if (close && id!==this.pair.a && id!==this.pair.b) return;
      const part = this.parts.get(id);
      const m = root.clone();
      if (op) m.multiply(op);
      const b = part.box.clone().applyMatrix4(m.multiply(initial.get(id)));
      all.union(b);
      if (op) motion.union(b);
      if (focus.has(id)) detail.union(b);
    };
    for (const shot of shots) {
      initial=new Map(shot.shown.map(k=>[k,frame(shot.pose[k]).multiply(this.parts.get(k).rest)]));
      const moving=new Set(shot.runs.flatMap(run=>run.moving));
      for (const key of shot.shown) if (!moving.has(key)) include(key);
      for (const run of shot.runs) {
        const n = run.center ? Math.max(6,Math.ceil(Math.abs(run.stop-run.start)/18)) : 1;
        for (let i=0; i<=n; i++) {
          const m = displacement(run,i/n);
          run.moving.forEach(id => include(id,m));
        }
      }
    }
    this.closeUp=!!focus.size;
    if (!detail.isEmpty()) detail.union(motion);
    this.bounds = { all, motion:detail.isEmpty()?motion:detail, rot:rot.clone().invert() };
  }

  fit() {
    const v = this.v;
    const view=this.sequence?.view;
    const look = this.cutaway?.eye || point(this.views[view && view!=='byShot' ? view : this.shot.view]).normalize();
    v.orbit.enableDamping = false;
    v.orbit.update();
    v.orbit.target.set(0,0,0);
    v.camera.position.copy(look).multiplyScalar(15);
    v.camera.zoom = 1;
    v.orbit.update();
    this.measure(new M().makeRotationFromQuaternion(v.camera.quaternion.clone().invert()));
    this.focus = null;
    this.resize();
    v.orbit.enableDamping = true;
  }

  resize() {
    if (!this.bounds) return;
    const v = this.v, c=v.camera;
    const { width:w, height:h } = v.canvas.parentElement.getBoundingClientRect();
    if (!w || !h) return;
    const small = w<=580 || h<490;
    const top = small ? 61 : 92;
    const bottom = small ? 94 : 123;
    const useW = w*(small ? .88 : .85);
    const useH = Math.max(84,(h-top-bottom)*.95);
    const { all, motion, rot } = this.bounds;
    const span = b => {
      const size = b.getSize(new V());
      return Math.max(size.x/useW,size.y/useH,.00001);
    };
    const size = span(all);
    let fit = size, target = all.getCenter(new V());
    if (!this.pair && !this.overview && !motion.isEmpty()) {
      const detail = span(motion);
      fit = Math.min(size, Math.max(detail*(this.closeUp?1.12:1.52),size*(this.closeUp ? .26 : .46)));
      // Place small pins near the middle but leave room to see the opening.
      if (fit < size) {
        target = motion.getCenter(new V());
        const margin = new V(useW*fit*.5,useH*fit*.5,0);
        for (const axis of ['x','y']) {
          const lo=all.min[axis]+margin[axis], hi=all.max[axis]-margin[axis];
          if (hi > lo) target[axis] = clamp(target[axis],lo,hi);
          else target[axis] = (lo+hi)/2;
        }
      }
    }
    v.canvas.parentElement.classList.toggle('detailShot', !!this.cutaway || fit < size*.96);
    const centre = target.applyMatrix4(rot);
    const delta = centre.clone().sub(this.focus || new V());
    this.focus = centre;
    v.orbit.target.add(delta);
    c.position.add(delta);
    c.left=-w*fit/2;
    c.right=-c.left;
    c.top=h*fit/2;
    c.bottom=-c.top;
    c.setViewOffset(w,h,0,(bottom-top)/2,w,h);
    c.updateProjectionMatrix();
    if (v.width!==w || v.height!==h) {
      v.renderer.setSize(w,h,false);
      v.width=w;
      v.height=h;
    }
    v.orbit.update();
    v.redraw();
  }

  // The arrow is an annotation projected from the moving group. At a hinge
  // trace the far edge, so a concentric wheel still shows a circular arc.
  trace(run) {
    if (!run) return [];
    const box = new Box();
    for (const key of run.moving) {
      const item = this.parts.get(key);
      box.union(item.box.clone().applyMatrix4(item.initial));
    }
    const p = box.getCenter(new V());
    if (this.cutaway) {
      // Trace motion at the lock. The centroid of the full part can be
      // several screen widths away in the section view.
      const {origin,basis,width}=this.cutaway;
      p.copy(origin);
      if (run.center) p.addScaledVector(basis,width*.21);
      p.applyMatrix4(this.root.clone().invert());
      p.applyMatrix4(displacement(run,this.pair.at==='start'?0:1).invert());
    }
    if (run.center && !this.cutaway) {
      const c = point(run.center), axis = point(run.axis);
      const radius = p.clone().sub(c).cross(axis).length();
      const size = box.getSize(new V());
      if (radius < .17*size.length()) {
        const radial = new V(0,1,0).cross(axis);
        if (radial.length()<.1) radial.set(1,0,0).cross(axis);
        p.addScaledVector(radial.normalize(), .44*Math.max(size.x,size.y,size.z));
      }
    }
    const n = run.center ? 39 : 1;
    return Array.from({length:n+1},(_,i) => p.clone().applyMatrix4(displacement(run,i/n)).applyMatrix4(this.root));
  }

  arrows() {
    const { width:w,height:h,camera } = this.v;
    const layer = this.overlay;
    if (this.pair && !this.cutaway && w) this.drawMate(w,h,camera);
    if ((!this.motionMarks && !this.drag.guide.hands) || !this.traces.length || !w) {
      this.drag.render([]);
      layer.style.visibility = 'hidden';
      return;
    }
    layer.style.visibility = '';
    for (const [i,track] of this.traces.entries()) {
      const projected=track.map(q=>{
        const p=q.clone().project(camera);
        return new T.Vector2((1+p.x)*w/2,(1-p.y)*h/2);
      });
      const points=i ? projected : this.drag.render(projected).slice();
      const d=this.arrowPath(points,w,h);
      this.paths[i].forEach(p=>p.setAttribute('d',d));
    }
  }

  arrowPath(points,w,h) {
    if (this.reversed) points.reverse();
    const a = points[0], b=points.at(-1);
    if (points.length===2 && !this.drag.guide.hands) {
      const v = b.clone().sub(a);
      const len = v.length();
      if (len < 2) return '';
      v.normalize();
      const offset = new T.Vector2(-v.y,v.x);
      const sign = offset.dot(a.clone().sub(new T.Vector2(w/2,h/2)))<0?-1:1;
      const gap = Math.min(66,w*.08)*sign;
      a.addScaledVector(offset,gap);
      b.addScaledVector(offset,gap);
      if (len<40) a.addScaledVector(v,len-40);
      if (len>140) a.addScaledVector(v,len-140);
    }
    if (!this.drag.guide.hands) {
      // Keep the arrowhead clear of the instruction and transport controls.
      // A long stroke may leave the close-up, a hook may only turn five
      // degrees. Scale the annotation uniformly without moving either part.
      const bounds=new T.Box2().setFromPoints(points);
      const extent=bounds.getSize(new T.Vector2()), centre=bounds.getCenter(new T.Vector2());
      if (extent.length()<.5) return '';
      const compact=w<=580 || h<490;
      const top=Math.min(h*.3,compact?84:124);
      const bottom=Math.min(h*.33,compact?106:143);
      const room=new T.Vector2(Math.max(48,w-56),Math.max(44,h-top-bottom));
      const ratio=Math.min(room.x/extent.x,room.y/extent.y,Math.max(1,36/extent.length()));
      const half=extent.multiplyScalar(.5*ratio);
      const dest=centre.clone().clamp(new T.Vector2(28+half.x,top+half.y),
        new T.Vector2(w-28-half.x,h-bottom-half.y));
      for (const pt of points) pt.sub(centre).multiplyScalar(ratio).add(dest);
    }
    return 'M'+points.map(q=>q.x.toFixed(1)+','+q.y.toFixed(1)).join(' L');
  }

  dispose(replacing=false) {
    const v = this.v;
    // The GLB loader may have already torn down this stage during a kit switch.
    if (v.guide !== this) return;
    this.releaseCut();
    this.marks.style.visibility='hidden';
    this.drag.dispose();
    this.restoreColors();
    this.xray.dispose();
    this.flex?.dispose();
    for (const part of this.parts.values()) {
      part.node.matrixAutoUpdate = true;
      part.node.visible = part.wasVisible;
      part.node.updateMatrix();
    }
    v.guide = null;
    v.canvas.parentElement.classList.remove('detailShot');
    v.renderer.shadowMap.needsUpdate = true;
    if (replacing) return;
    v.highlight(this.live.selected);
    v.restore(this.live.pose);
  }
}
