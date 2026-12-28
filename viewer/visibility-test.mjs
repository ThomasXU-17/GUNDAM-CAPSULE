// Orthographic occlusion probe for the authored cameras. Rasterize the moving
// silhouette twice, with and without its surroundings. Ignore clear glass,
// lighting, spring deflection and UI overlays. This is a framing regression,
// independent of the much more precise 3D interference checks.
import assert from 'node:assert/strict';
import * as T from 'three';
import { frame, displacement, localBounds } from './kinematics.js';
import { activities } from './activities.js';

const width=128, count=width*width;
const still=new Float32Array(count), moving=new Float32Array(count);
const samples=[0,.23,.5,.77,1];
const M=T.Matrix4, V=T.Vector3;

function rasterize({points,index},matrix,screen,q) {
  const e=matrix.elements;
  for (let i=0;i<points.length;i+=3) {
    const x=points[i], y=points[i+1], z=points[i+2];
    q[i]=x*e[0]+y*e[4]+z*e[8]+e[12];
    q[i+1]=x*e[1]+y*e[5]+z*e[9]+e[13];
    q[i+2]=x*e[2]+y*e[6]+z*e[10]+e[14];
  }
  for (let i=0;i<index.length;i+=3) {
    const a=3*index[i],b=3*index[i+1],c=3*index[i+2];
    const ax=q[a],ay=q[a+1],bx=q[b],by=q[b+1],cx=q[c],cy=q[c+1];
    const u=bx-ax,v=by-ay,s=cx-ax,t=cy-ay;
    const area=u*t-v*s;
    if (area<1.e-11) continue;  // only camera-facing triangles
    const x0=Math.max(0,Math.ceil(Math.min(ax,bx,cx))), x1=Math.min(width-1,Math.max(ax,bx,cx));
    if (x0>x1) continue;
    const y0=Math.max(0,Math.ceil(Math.min(ay,by,cy))), y1=Math.min(width-1,Math.max(ay,by,cy));
    if (y0>y1) continue;
    const z=q[a+2],du=(q[b+2]-z)/area,dv=(q[c+2]-z)/area;
    for (let y=y0;y<=y1;y++) {
      const h=y-ay;
      for (let x=x0;x<=x1;x++) {
        const k=x-ax, b1=k*t-h*s, b2=h*u-k*v;
        if (b1<0 || b2<0 || b1+b2>area) continue;
        const pixel=y*width+x, at=z+b1*du+b2*dv;
        if (at>screen[pixel]) screen[pixel]=at;
      }
    }
  }
}

function render(objects,cam,screen,scratch) {
  const tmp=new T.Box3();
  const outside=(box,m)=>{
    tmp.copy(box).applyMatrix4(m);
    return tmp.max.x<0 || tmp.max.y<0 || tmp.min.x>width || tmp.min.y>width;
  };
  screen.fill(-Infinity);
  for (const item of objects) {
    const m=cam.clone().multiply(item.global);
    if (outside(item.box,m)) continue;
    for (const p of item.prims) {
      if ((p.transparent && screen===still) || outside(p.box,m)) continue;
      rasterize(p,m,screen,scratch);
    }
  }
}

function measure(shot,parts,[x,y,z],scratch) {
  const fixed=[], poses=samples.map(()=>[]);
  const bounds=new T.Box3();
  const rot=new M().lookAt(new V(x,z,-y),new V(),new V(0,1,0)).transpose();
  for (const key of shot.shown) {
    const item=parts.get(key), base=frame(shot.pose[key]).multiply(item.rest);
    const run=shot.runs.find(r=>r.moving.includes(key));
    if (!run) fixed.push({...item,global:base});
    else for (const [i,u] of samples.entries()) {
      const global=displacement(run,u).multiply(base);
      poses[i].push({...item,global});
      bounds.union(item.box.clone().applyMatrix4(rot.clone().multiply(global)));
    }
  }
  const size=bounds.getSize(new V()), centre=bounds.getCenter(new V());
  const scale=(width-4)/Math.max(size.x,size.y);
  const cam=new M().makeTranslation(width/2-scale*centre.x,width/2-scale*centre.y,0)
    .multiply(new M().makeScale(scale,scale,1)).multiply(rot);
  render(fixed,cam,still,scratch);
  return poses.map(pose=>{
    render(pose,cam,moving,scratch);
    let visible=0,total=0;
    for (let i=0;i<count;i++) {
      if (moving[i]===-Infinity) continue;
      total++;
      if (moving[i]>still[i]) visible++;
    }
    return visible/Math.max(1,total);
  });
}

export function occlusion(parts,book) {
  const objects=new Map();
  let length=0;
  for (const [key,{node,rest}] of parts) {
    const box=localBounds({node}), prims=[];
    node.traverse(mesh=>{
      if (!mesh.isMesh) return;
      const g=mesh.geometry;
      const local=node.matrixWorld.clone().invert().multiply(mesh.matrixWorld);
      const points=new Float64Array(g.attributes.position.count*3), p=new V();
      for (let i=0;i<points.length;i+=3)
        p.fromBufferAttribute(g.attributes.position,i/3).applyMatrix4(local).toArray(points,i);
      prims.push({points,index:g.index.array,box:g.boundingBox.clone().applyMatrix4(local),
        transparent:mesh.material.name==='glass'});
      length=Math.max(length,points.length);
    });
    objects.set(key,{prims,rest,box});
  }
  const scratch=new Float64Array(length);
  const results=[];
  const extra=book.steps.flatMap(s=>s.actions.filter(a=>a.access).map(a=>({
    id:a.access.leg.runs[0].path,approach:true,actions:[a.access.leg]
  })));
  for (const step of [...book.steps,...book.packets,...activities(book.steps),...extra]) {
    for (const [index,shot] of step.actions.entries()) {
      const id=(step.packet?'prep-':'')+(step.activity||step.id)+'.'+(index+1);
      const name=step.activity && step.view!=='byShot' ? step.view : shot.view;
      const fractions=measure(shot,objects,book.views[name],scratch);
      const average=fractions.reduce((a,b)=>a+b)/samples.length;
      assert.ok(Math.min(...fractions)>.35 && average>.45,
        id+' moving group obscured from '+name+' '+fractions.join(', '));
      results.push({id,average,low:Math.min(...fractions),loop:!!step.activity,packet:!!step.packet,approach:!!step.approach});
    }
  }
  return results;
}
