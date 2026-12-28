// Decode the same GLB as the page. Verify its shared topology, displacement
// in design units and recovery of each joint after motion.
import assert from 'node:assert/strict';
import { gunzipSync } from 'node:zlib';
import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'meshoptimizer/meshopt_decoder.module.js';
import { solvePitch, applyPitch } from './pitch.js';
import { displacement, frame, travel, Flexures } from './kinematics.js';
import { activities, fullPath } from './activities.js';
import { jointSection, sectionFrame } from './cutaway.js';
import { occlusion } from './visibility-test.mjs';
import { teardown, bypass, packetPage } from './teardown.js';
import { conversionPages, handoffLink, routeCursor, routeModes, removing } from './changeover.js';
import { partActions } from './part-actions.js';
import { closest, positionAt, timeAt } from './guide-drag.js';

const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
function inspectMesh(key,geometries,expected) {
  // glTF splits vertices at normal and material seams. Match them by the exact
  // Float32 coordinates, then verify both sides of every edge with winding.
  const vertices=new Map(), edges=new Map();
  const a=new T.Vector3(), b=new T.Vector3(), c=new T.Vector3();
  const edge=(u,v)=>{
    const id=Math.min(u,v)*expected.vertices+Math.max(u,v);
    const direction=u<v?1:-1;
    const first=edges.get(id);
    if (first===undefined) edges.set(id,direction);
    else {
      assert.equal(first,-direction,key+' non-manifold or inverted edge');
      edges.set(id,0);
    }
  };
  let faces=0;
  for (const geometry of geometries) {
    const pos=geometry.getAttribute('position'), ids=[];
    for (let i=0;i<pos.count;i++) {
      const name=a.fromBufferAttribute(pos,i).toArray().join(',');
      if (!vertices.has(name)) vertices.set(name,vertices.size);
      ids.push(vertices.get(name));
    }
    const index=geometry.index;
    for (let i=0;i<index.count;i+=3) {
      const x=index.getX(i), y=index.getX(i+1), z=index.getX(i+2);
      a.fromBufferAttribute(pos,x);
      b.fromBufferAttribute(pos,y).sub(a);
      c.fromBufferAttribute(pos,z).sub(a);
      const area=b.cross(c).lengthSq();
      assert.ok(Number.isFinite(area) && area>0,key+' collapsed triangle '+faces);
      edge(ids[x],ids[y]); edge(ids[y],ids[z]); edge(ids[z],ids[x]);
      faces++;
    }
  }
  assert.equal(vertices.size,expected.vertices,key+' unique vertices');
  assert.equal(faces,expected.faces,key+' faces');
  assert.equal(edges.size*2,3*faces,key+' open boundary');
  assert.ok([...edges.values()].every(v=>v===0),key+' unmatched edges');
}

function addParts(parts,scene,masters,meshes) {
  scene.updateMatrixWorld(true);
  scene.traverse(node=>{
    const id=node.userData.part_id;
    if (!id) return;
    assert.ok(!parts.has(id));
    assert.ok(node.matrix.equals(node.matrixWorld),'Non-flat parent '+id);
    const key=node.userData.geometry_id, geometries=[];
    node.traverse(child=>{ if (child.isMesh) geometries.push(child.geometry); });
    if (masters.has(key)) {
      const original=masters.get(key);
      assert.ok(original.length===geometries.length && geometries.every((g,i)=>g===original[i]),
        'Unshared mesh in '+scene.name+' '+id);
    } else {
      inspectMesh(key,geometries,meshes[key]);
      masters.set(key,geometries);
    }
    parts.set(id,{node,rest:node.matrix.clone()});
  });
}

function checkPitch(mode,model,parts) {
  const rig=model.pitch;
  if (!rig) return;
  assert.ok(['Frame','Combined'].includes(mode));
  assert.equal(rig.links.length,4);
  assert.equal(new Set(rig.links.map(l=>l.sleeve)).size,4);
  assert.deepEqual(rig.links.map(l=>l.rod),['Frame_17_Front_L','Frame_17_Front_R','Frame_17_Rear_L','Frame_17_Rear_R']);
  assert.ok(rig.limits[0]<0 && rig.limits[1]>0);
  for (const link of rig.links) {
    assert.ok(parts.has(link.rod) && parts.has(link.sleeve));
    assert.equal(parts.get(link.rod).node.userData.geometry_id,'Frame_17_Front_L');
  }
  for (const [id,part] of parts) {
    part.home=part.node.position.clone();
    part.restRotation=part.node.quaternion.clone();
  }
  const fake={parts,group:{updateMatrixWorld(){}},renderer:{shadowMap:{}},redraw(){}};
  for (const [key,probe] of Object.entries(rig.probes)) {
    const {poses,strokes}=applyPitch(fake,rig,Number(key));
    assert.equal(poses.size,rig.head.length+9);
    assert.ok(Math.abs(strokes[0]-strokes[1])<1e-8 && Math.abs(strokes[2]-strokes[3])<1e-8);
    if (+key) assert.ok(+key*strokes[0]<0 && +key*strokes[2]>0,'Opposing strokes');
    for (const [id,part] of parts) {
      const ref=rig.head.includes(id)?probe.Frame_15:probe[id];
      const goal=frame(ref).multiply(part.rest);
      assert.ok(goal.elements.every((x,i)=>Math.abs(x-part.node.matrix.elements[i])<1e-7),
        'Neck pose '+mode+' '+id+' '+key);
      assert.ok(Math.abs(part.node.matrix.determinant()-1)<1e-5);
    }
  }
  for (const limit of rig.limits) assert.equal(solvePitch(rig,2*limit).angle,limit);
  applyPitch(fake,rig,0);
  for (const p of parts.values()) assert.ok(p.node.matrix.equals(p.rest),'Unchanged rest pose');
  console.log('PASS '+mode+' pitch, four working struts, head, limits and neutral return');
}

function checkSpring(parts,joint) {
  const flex=new Flexures(parts,[joint]);
  const v=new T.Vector3();
  let maximum=0;
  flex.set(1);
  for (const {mesh,positions,changes,original} of flex.edits) {
    const basis=new T.Matrix3().setFromMatrix4(mesh.matrixWorld);
    assert.notEqual(original,mesh.geometry);
    assert.notEqual(original.attributes.position,positions);
    for (const [i,x,y,z] of changes) {
      v.fromBufferAttribute(positions,i).sub(new T.Vector3(x,y,z)).applyMatrix3(basis);
      maximum=Math.max(maximum,v.length());
    }
  }
  assert.ok(maximum>joint.press*.96 && maximum<joint.press*1.01,
    joint.id+' '+joint.mate+' maximum displacement '+maximum+' vs '+joint.press);
  flex.set(0);
  for (const {positions,changes} of flex.edits) {
    for (const [i,x,y,z] of changes) {
      const d=v.fromBufferAttribute(positions,i).distanceTo(new T.Vector3(x,y,z));
      assert.ok(d<2.e-7,joint.id+' did not recover its rest shape');
    }
  }
  const edits=flex.edits;
  flex.dispose();
  assert.ok(edits.every(({mesh,original})=>mesh.geometry===original));
}

function pose(a,id,p) {
  const m=frame(a.pose[id]);
  const r=a.runs.find(r=>r.moving.includes(id));
  if (!r) return m;
  const {u,squeeze}=travel(p,a.cycle,r);
  assert.equal(squeeze,0);
  return m.premultiply(displacement(r,u));
}

function checkPackets(book) {
  for (const p of book.packets) {
    const first=book.steps.find(s=>s.id===p.id).actions[0];
    const undo=packetPage(p,true);
    assert.deepEqual(undo.pose,p.loose);
    assert.equal(undo.actions.length,p.actions.length);
    for (const [i,a] of p.actions.entries()) {
      const b=undo.actions.at(-1-i), tag='prep '+p.id+'.'+(i+1);
      assert.deepEqual(b.label,a.reverse);
      assert.deepEqual(b.shown,p.done);
      assert.deepEqual(b.mates,a.mates.map(m=>({...m,at:m.at==='start'?'stop':'start'})));
      for (const id of p.done) {
        const before=i?pose(p.actions[i-1],id,1):frame(p.loose[id]);
        compare(before,pose(a,id,0),tag+' jump '+id);
        if (i===p.actions.length-1) {
          compare(pose(a,id,1),frame(p.pose[id]),tag+' end '+id);
          compare(pose(a,id,1),pose(first,id,0),tag+' booklet '+id);
        }
      }
      for (const [j,r] of a.runs.entries()) {
        const reverse=b.runs[j];
        assert.deepEqual(reverse.moving,r.moving);
        for (let k=0;k<=40;k++) {
          const f=travel(k/40,a.cycle,r), g=travel(1-k/40,b.cycle,reverse);
          compare(displacement(r,f.u),displacement(reverse,g.u),tag+' return '+r.path);
          assert.ok(Math.abs(f.squeeze-g.squeeze)<1.e-9,tag+' return deflection');
        }
      }
    }
  }
}

// Validate the join between every pair of actions, including the loop seam.
// It must be possible to keep the same parts in front of the user throughout.
export function checkActivities(steps) {
  const loops=activities(steps);
  for (const {actions,activity,sequence} of loops) {
    if (activity==='display') {
      assert.equal(actions[9].runs[0].path,'installed chin hinge');
      assert.equal(actions[9].shown.length,114);
      const s=steps.find(s=>s.id==='M36').actions;
      for (const a of actions.slice(2,-2)) {
        for (const i of [1,2]) for (const k of s[i].runs[0].moving)
          compare(pose(a,k,0),pose(s[i],k,1),'M36 parked chest '+k);
        for (const k of s[8].runs[0].moving)
          compare(pose(a,k,0),pose(s[8],k,0),'M36 lowered sensor '+k);
      }
    }
    for (const [i,a] of actions.entries()) {
      const b=actions[(i+1)%actions.length];
      const msg=activity+' joint after shot '+sequence[i];
      assert.deepEqual(a.shown,b.shown,msg);
      for (const id of a.shown) {
        const m=pose(a,id,1), next=pose(b,id,0);
        const error=Math.max(...m.elements.map((x,j)=>Math.abs(x-next.elements[j])));
        assert.ok(error<2.e-8,msg+' jumps '+id+' by '+error);
      }
    }
  }
  return loops.length;
}

function compare(x,y,msg) {
  const err=Math.max(...x.elements.map((v,i)=>Math.abs(v-y.elements[i])));
  assert.ok(err<2.e-8,msg+' by '+err);
}

function checkPaths(steps,scale) {
  let n=0;
  for (const page of steps) {
    for (const [i,shot] of page.actions.entries()) {
      const p=fullPath(page,i+1,scale);
      if (!shot.access) {
        assert.equal(p,undefined);
        continue;
      }
      const [a,b]=p.actions;
      const local=p.actions[p.fit];
      assert.equal(local.runs,shot.runs);
      assert.equal(local.mates,shot.mates);
      assert.deepEqual(a.shown,b.shown);
      assert.equal(p.fit,Number(shot.access.before!==!!page.taking));
      assert.ok(!p.tip.join('').includes('NaN'));
      for (const id of a.shown)
        compare(pose(a,id,1),pose(b,id,0),page.id+' approach moved '+id);
      const other=p.actions[1-p.fit];
      const leg=other.runs[0];
      const d=new T.Vector3(...leg.axis);
      assert.ok(Math.abs(d.length()-1)<1.e-9 && Math.max(leg.start,leg.stop)>.05);
      assert.equal(p.fit?leg.stop:leg.start,0);
      n++;
    }
  }
  return n;
}

function checkPartActions(model) {
  const book=model.guide;
  const back=teardown(book.steps);
  let count=0, contacts=0;
  for (const id of model.ids) {
    const list=partActions(book,id);
    assert.ok(list.length,id+' has no assembly entry');
    for (const entry of list) {
      const {forward,reverse,step}=entry;
      count++;
      const page=forward.packet?book.packets.find(p=>p.id===step):book.steps[forward.step];
      const undone=reverse.unpack?packetPage(page,true):back[reverse.step];
      assert.equal(page.id,step);
      assert.equal(undone.id,step);
      const a=page.actions[forward.action],b=undone.actions[reverse.action];
      assert.ok(a.shown.includes(id) && b.shown.includes(id),id);
      assert.deepEqual(a.label,b.reverse);
      assert.deepEqual(a.reverse,b.label);
      assert.deepEqual(a.runs.map(r=>[r.path,r.start,r.stop]),b.runs.map(r=>[r.path,r.stop,r.start]));
      for (const contact of entry.contacts) {
        const match=a.mates[contact.pair];
        assert.deepEqual([id,contact.id].sort(),[match.a,match.b].sort());
        assert.equal(match.at,contact.at);
        contacts++;
      }
    }
  }
  console.log('PASS',model.ids.length,'part lookups,',count,'reversible actions,',contacts,'contact links');
}

export function checkTeardown(steps) {
  const book=teardown(steps);
  let count=0;
  for (const [i,s] of book.entries()) {
    const page=steps[steps.length-1-i];
    assert.equal(s.id,page.id);
    assert.ok(s.title[0] && s.title[1] && s.tip[0] && s.tip[1]);
    const used=new Set();
    for (const [a,b] of bypass[s.id] || []) {
      const first=page.actions[a-1], last=page.actions[b-1];
      assert.deepEqual(first.shown,last.shown);
      for (const key of first.shown)
        compare(pose(first,key,0),pose(last,key,1),s.id+' bypass '+a+'..'+b+' moved '+key);
      for (let k=a;k<=b;k++) {
        assert.ok(!used.has(k-1));
        used.add(k-1);
        assert.ok(page.actions[k-1].runs.every(r=>r.moving.every(key=>first.shown.includes(key))));
      }
    }
    let prev=page.actions.length;
    for (const action of s.actions) {
      const j=action.origin, forward=page.actions[j];
      assert.ok(!used.has(j) && j<prev);
      used.add(j);
      prev=j;
      assert.deepEqual(action.shown,forward.shown);
      assert.deepEqual(action.pose,forward.pose);
      assert.deepEqual(action.label,forward.reverse);
      assert.deepEqual(action.reverse,forward.label);
      assert.deepEqual(action.locks,forward.locks);
      assert.equal(action.runs.length,forward.runs.length);
      for (const [r,m] of action.runs.entries()) {
        const f=forward.runs[r];
        assert.deepEqual(m.moving,f.moving);
        for (let n=0;n<=40;n++) {
          const x=travel(n/40,action.cycle,m), y=travel(1-n/40,forward.cycle,f);
          compare(displacement(m,x.u),displacement(f,y.u),s.id+' return '+m.path);
          assert.ok(Math.abs(x.squeeze-y.squeeze)<1.e-9);
        }
      }
      count++;
    }
    assert.equal(used.size,page.actions.length);
  }
  return count;
}

// Counts alone would not catch replacing a cannon surround with a whole
// frame half, or taking the rear hatch off its axle during the head build.
export function checkSequence(books) {
  const pages=Object.fromEntries(Object.values(books).flatMap(b=>b.steps.map(s=>[s.id,s.actions])));
  const moving=a=>a.runs.flatMap(r=>r.moving).sort();
  const {A16,F08,M03,M25,M26,M27,M29,M30,M32}=pages;
  assert.deepEqual(pages.A11.map(a=>a.runs[0].path),['feed deck tab','level deck','cradle']);
  assert.deepEqual(moving(A16[1]),['Armor_27','Armor_29','Armor_30','Armor_32','Armor_33']);
  for (const r of A16[0].runs) assert.equal(r.stop,.257);
  assert.deepEqual(M03.slice(3).map(a=>a.runs[0].path),[
    'open arm L','open arm R','open arm L','swing link L','spread L','open arm R','swing link R','spread R']);
  const hatch='Armor_01_D', down=pose(M25[1],hatch,1);
  assert.deepEqual(M25.flatMap((a,i)=>a.demo?[i+1]:[]),[6,7,8,9,10,11]);
  assert.deepEqual(M25.slice(5,7).map(moving),[[hatch],[hatch]]);
  for (const id of ['M25','M26','M27','M29','M30','M31','M32']) {
    for (const [i,a] of pages[id].entries()) {
      if (id==='M25' && (i<2 || a.demo) || !a.shown.includes('Armor_01_Frame')) continue;
      assert.ok(a.shown.includes(hatch),id+' missing rear hatch');
      compare(pose(a,hatch,0),down,id+' rear hatch start');
      if (a!==M32.at(-1)) compare(pose(a,hatch,1),down,id+' rear hatch end');
    }
  }
  assert.deepEqual(moving(M32.at(-1)),[hatch]);
  compare(pose(M32.at(-1),hatch,1),new T.Matrix4(),'Rear hatch failed to close');
  assert.deepEqual(moving(M26.at(-1)),['Armor_19','Armor_20']);
  for (const [i,a] of M27.slice(2,4).entries()) {
    const cheek='Armor_'+(20-i);
    assert.equal(a.runs[0].start,35);
    compare(pose(M26.at(-1),cheek,1),pose(a,cheek,0),'Cheek clearance '+cheek);
  }
  const left=['Frame_08','Frame_08_Rim'],right=['Frame_07','Frame_07_Rim'];
  assert.ok(right.every(k=>F08[0].shown.includes(k)));
  assert.deepEqual(moving(F08.at(-1)),left);
  assert.deepEqual(M29.map(moving),[left,['Frame_09','Frame_10','Frame_11'],right,['Frame_12']]);
  assert.deepEqual(M30.map(moving),[[left[1]],['Armor_10'],[left[1]],[right[1]],['Armor_09'],[right[1]]]);
  for (const a of M30) for (const id of [left[0],right[0]]) {
    assert.ok(a.shown.includes(id));
    compare(pose(a,id,0),pose(M29.at(-1),id,1),'M30 displaced '+id);
  }
  // Keep the independently selectable alignment points on both sides.
  for (const [i,side] of ['L','R'].entries()) {
    const frame='Frame_0'+(8-i), rail='Cockpit_0'+(8-i), pin='Armor_07_'+side;
    const pair=(a,x,y)=>assert.ok(a.mates.some(m=>m.a===x && m.b===y),'Missing '+x+' to '+y);
    pair(pages.M11[i],'Cockpit_'+(30-i),rail);
    pair(pages.M15[i],'Cockpit_0'+(6-i),'Frame_03_Neck');
    pair(pages.M22[i],'Frame_01_'+side,pin);
    pair(pages.M23[i],pin,rail);
    for (const j of [0,2]) {
      const shot=M30[3*i+j];
      pair(shot,frame+'_Rim',frame);
      assert.deepEqual(shot.runs[0].axis,[i?-1:1,0,0]);
    }
  }
}

function checkConversion(models) {
  const {groups,parked}=models.Combined.guide.transfer;
  const picked=new Set(groups.flatMap(r=>r.keys));
  assert.equal(groups.length,18);
  assert.equal(picked.size,groups.flatMap(r=>r.keys).length);
  assert.equal(parked.length,11);
  assert.ok(!parked.some(k=>picked.has(k)));
  const read=way=>{
    const list=[];
    let count=0,approaches=0;
    const resolve=({mode,cursor})=>{
      assert.equal(cursor.change,way);
      assert.equal(cursor.taking,removing(way,mode));
      const s=conversionPages(models[mode].guide,cursor.taking)[cursor.step];
      return [s.id,s.actions[cursor.action]];
    };
    for (const mode of routeModes(way)) {
      const taking=removing(way,mode);
      const book=models[mode].guide;
      const steps=conversionPages(book,taking);
      approaches+=checkPaths(steps,models[mode].scale);
      for (const [step,s] of steps.entries()) {
        count++;
        assert.equal(s.change,true);
        assert.ok(s.tip?.every(Boolean) && s.title.every(Boolean),s.id);
        for (const [action,a] of s.actions.entries()) {
          const cursor=routeCursor(way,models,s.id,action+1);
          assert.deepEqual(cursor,{mode,walk:true,cursor:{change:way,step,taking,action}});
          assert.ok(a.shown.length>0 && a.shown.every(id=>models[mode].ids.includes(id) || mode==='Combined' && id==='Cockpit_02_E'));
          assert.ok(a.runs.every(r=>r.moving.every(k=>a.shown.includes(k))));
          assert.ok(a.mates.every(m=>a.shown.includes(m.a)&&a.shown.includes(m.b)));
          list.push([s.id,a]);
        }
        assert.ok(!routeCursor(way,models,s.id,s.actions.length+1));
      }
    }
    assert.equal(list.length,263);
    assert.equal(count,72);
    assert.equal(resolve(routeCursor(way,models))[0],list[0][0]);
    for (const group of groups) for (const mark of [group.standalone,group.combined]) {
      const [id,a]=resolve(handoffLink(way,models,mark));
      assert.equal(id,mark.slice(0,3));
      assert.equal(a.origin+1,Number(mark.split('.').at(-1)));
      assert.ok(group.keys.every(k=>a.shown.includes(k)),mark);
      if (mark.includes('.door.')) assert.equal(a.shown.length,3);
    }
    console.log('PASS',way,list.length,'actions,',approaches,'access paths and',groups.length,'rigid handoffs');
    return list;
  };
  const merge=read('merge'), split=read('split').reverse();
  for (const [i,[id,a]] of merge.entries()) {
    const [other,b]=split[i];
    assert.equal(id,other);
    assert.equal(a.origin,b.origin);
    assert.equal(a.inverse,!b.inverse);
    assert.deepEqual(a.label,b.reverse);
    assert.deepEqual(a.shown,b.shown);
    assert.deepEqual(a.mates,b.mates.map(m=>({...m,at:m.at==='start'?'stop':'start'})));
    for (const k of a.shown) for (const q of [0,1])
      compare(pose(a,k,q),pose(b,k,1-q),id+' reverse '+k);
    for (const [j,r] of a.runs.entries()) {
      const rev=b.runs[j];
      for (let n=0;n<=50;n++) {
        const x=travel(n/50,a.cycle,r), y=travel(1-n/50,b.cycle,rev);
        compare(displacement(r,x.u),displacement(rev,y.u),id+' reverse '+r.path);
        assert.ok(Math.abs(x.squeeze-y.squeeze)<1.e-9);
      }
    }
  }
}

export async function kinematicTest(models,probes,packed,meshes) {
  checkSequence(Object.values(models).map(m=>m.guide));
  checkConversion(models);
  const bytes=gunzipSync(Buffer.from(packed,'base64'));
  const data=await loader.parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.length),'');
  const masters=new Map(), cameras=[];
  const circle=Array.from({length:81},(_,i)=>new T.Vector2(Math.sin(i*Math.PI/40)*50,Math.cos(i*Math.PI/40)*50));
  for (let i=0;i<=100;i++) {
    const u=i/100,point=positionAt(circle,u);
    assert.ok(Math.abs(closest(circle,point,Math.max(0,u-.01))-u)<1.e-5);
    assert.ok(Math.abs(closest(circle,point,Math.min(1,u+.01))-u)<1.e-5);
  }
  const planes=new Set(), prepPlanes=new Set();
  let prepPairs=0, prepActions=0, prepCuts=0, approach=0, exitRoutes=0;
  let laws=0, springs=0, loops=0, removed=0, matches=0, paired=0, slices=0;
  for (const [mode,model] of Object.entries(models)) {
    checkPartActions(model);
    loops+=checkActivities(model.guide.steps);
    removed+=checkTeardown(model.guide.steps);
    const parts=new Map();
    addParts(parts,data.scenes.find(scene=>scene.name===mode),masters,meshes);
    assert.equal(parts.size,model.ids.length+Number(!!model.extra));
    checkPitch(mode,model,parts);
    cameras.push(...occlusion(parts,model.guide));
    for (const j of Object.values(model.guide.springs)) {
      checkSpring(parts,j);
      springs++;
    }
    checkPackets(model.guide);
    approach+=checkPaths(model.guide.steps,model.scale);
    exitRoutes+=checkPaths(teardown(model.guide.steps),model.scale);
    for (const s of [...model.guide.steps,...model.guide.packets]) {
      for (const [i,a] of s.actions.entries()) {
        const probe=!s.packet && probes.get(s.id+'-'+(i+1));
        const locked=!!a.locks?.length;
        if (a.mates.length) {
          if (s.packet) prepActions++;
          else paired++;
        }
        for (const pair of a.mates) {
          const at=(id,[x,y,z])=>{
            const pose=frame(a.pose[id]);
            const run=a.runs.find(r=>r.moving.includes(id));
            if (run) pose.premultiply(displacement(run,pair.at==='start'?0:1));
            return new T.Vector3(x,z,-y).applyMatrix4(pose);
          };
          const gap=at(pair.a,pair.first).distanceTo(at(pair.b,pair.second));
          assert.ok(Math.abs(gap-pair.gap)<2.e-8,s.id+' '+pair.a+' '+pair.b+' wrong surface points');
          if (s.packet) prepPairs++;
          else matches++;
          // The cut follows the bearing. If a guide swaps the two IDs, the
          // plane would track the inserted pin and leave the socket behind.
          const cut=jointSection(model.sections,a,pair);
          if (cut) {
            const moves=key=>a.runs.some(r=>r.moving.includes(key));
            assert.ok(moves(pair.a) && !moves(pair.b),s.id+' incorrect stationary joint');
            const fixed=frame(a.pose[pair.b]).multiply(parts.get(pair.b).rest);
            const {origin,u,v,normal}=sectionFrame(cut,pair.b,fixed);
            assert.ok(origin.toArray().every(Number.isFinite) && u.cross(v).dot(normal)>.999999,
              s.id+' invalid cutting plane for '+pair.b);
            if (s.packet) {
              prepPlanes.add(cut);
              prepCuts++;
            } else {
              planes.add(cut);
              slices++;
            }
          }
        }
        for (const u of [0,.01,.1,.4,.87,.99,1]) {
          const p=timeAt(a,u);
          assert.ok(Math.abs(travel(p,a.cycle,a.runs[0]).u-u)<.00001);
        }
        for (const [j,run] of a.runs.entries()) {
          const {u:from,squeeze:a0}=travel(0,a.cycle,run);
          const {u:to,squeeze:b0}=travel(1,a.cycle,run);
          assert.equal(from,0);
          assert.equal(to,1);
          if (locked) {
            assert.equal(a0,0);
            assert.equal(b0,0);
            const steps=Array.from({length:501},(_,k)=>travel(k/500,a.cycle,run));
            const peak=Math.max(...a.cycle.map(([x,q])=>q));
            assert.ok(Math.abs(Math.max(...steps.map(s=>s.squeeze))-peak)<1.e-6);
            assert.ok(steps.every(({u,squeeze},i)=>u>=0 && u<=1 && squeeze>=0 && squeeze<=1 &&
              (!i || u>=steps[i-1].u)));
          }
          const op=displacement(run,.37);
          assert.ok(Math.abs(op.determinant()-1)<2.e-8);
          if (probe) {
            const expected=frame(probe.slice(j*12,j*12+12));
            assert.ok(op.elements.every((x,k)=>Math.abs(x-expected.elements[k])<2.e-8),s.id+' '+run.path);
          }
          laws++;
        }
      }
    }
  }
  const main=cameras.filter(c=>!c.loop && !c.packet && !c.approach);
  const extra=cameras.filter(c=>c.packet);
  assert.equal(extra.length,52);
  assert.equal(approach,100);
  assert.equal(exitRoutes,100);
  assert.equal(cameras.filter(c=>c.approach).length,approach);
  assert.equal(cameras.length,736);
  console.log('PASS',approach,'approaches and',exitRoutes,'withdrawals joined to their exact pose');
  assert.equal(prepActions,47);
  assert.equal(prepPairs,65);
  assert.equal(prepCuts,34);
  assert.equal(prepPlanes.size,20);
  assert.ok([...prepPlanes].every(c=>planes.has(c)));
  console.log('PASS',extra.length,'reversible preparation actions,',prepPairs,'surface pairs and',prepCuts,'live cuts');
  const weakest=main.reduce((a,b)=>a.average<b.average?a:b);
  assert.equal(main.length,410);
  console.log('PASS',cameras.length,'camera checks including activity loops, minimum guide shot mean',
    weakest.id,(100*weakest.average).toFixed(1)+'% of moving group visible');
  assert.equal(masters.size,Object.keys(meshes).length);
  console.log('PASS',masters.size,'shared meshes, exact counts, closed edges, no degenerate triangles');
  assert.equal(planes.size,Object.values(models).reduce((n,m)=>n+m.sections.length,0));
  assert.equal(slices,215);
  console.log('PASS',slices,'live cuts using all',planes.size,'bearing planes');
  assert.equal(matches,559);
  assert.equal(paired,401);
  console.log('PASS',matches,'matching surface points across',paired,'actions');
  assert.equal(removed,330);
  console.log('PASS',removed,'teardown operations with matching spring position and reversible travel');
  assert.equal(loops,38);
  console.log('PASS',loops,'cycles with continuous motion at every transition');
  console.log('PASS motion laws',laws,probes.size?'cross-checked with Blender coordinates':'(draft)',
    'and',springs,'GLB flexures including recovery');
}
