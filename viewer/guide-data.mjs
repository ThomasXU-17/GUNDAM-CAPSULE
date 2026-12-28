// Source checks also run in the release workflow without npm dependencies.
import assert from 'node:assert/strict';
import { panels } from './manual-focus.js';

const prefix = { Armor: 'A', Frame: 'F', Cockpit: 'C', Combined: 'M' };
const chapter = { A: '01', F: '02', C: '03', M: '00' };
const extra = { Cockpit: 'Cockpit_02_F', Combined: 'Cockpit_02_E' };

export const spare = mode => extra[mode] || '';
export const inventory = mode => prefix[mode] + '00';

// Mirror the axial withdrawal contract in neck_retention.py. An empty
// cannon surround comes off its own side of the standalone frame. Check
// the structure again without either surround as a possible blocker.
function checkPitchLocks(mode,end) {
  function inspect({axes,probes},count,exits) {
    assert.deepEqual(axes.map(a=>a.axis).sort(),['+X','+Y','+Z','-X','-Y','-Z']);
    for (const a of axes) {
      assert.equal(a.mode,mode);
      assert.equal(a.installed,count);
      assert.equal(a.group_exits,0);
      assert.equal(a.single_exits,Number(exits.has(a.axis)));
      assert.equal(a.rigidly_held,!exits.has(a.axis));
    }
    const free=probes.filter(p=>p.status==='clear').map(p=>[p.axis,p.members,p.size]);
    assert.deepEqual(free.sort(),[...exits].map(([axis,id])=>[axis,id,1]).sort());
  }
  if (mode==='Frame') {
    const rims=new Map([['+X','Frame_08_Rim'],['-X','Frame_07_Rim']]);
    inspect(end,37,rims);
    inspect(end.without_surrounds,35,new Map());
    for (const p of end.without_surrounds.probes)
      for (const id of rims.values())
        assert.ok(p.blocker!==id && !p.members.split(' ').includes(id));
  } else {
    assert.equal(mode,'Combined');
    inspect(end,114,new Map());
  }
}

export function guideInputs({ json, read, digest, manifestDigest }, draft = false) {
  const path = draft ? 'cache/Guide.json' : 'references/data/engineering/assembly/Guide.json';
  const guide = json(path);
  const file = draft ? 'cache/Sections.json' : 'references/data/engineering/assembly/Sections.json';
  const sections = json(file);
  assert.equal(sections.draft,draft);
  for (const [input, hash] of Object.entries(sections.inputs)) {
    assert.equal(manifestDigest(read(input)), hash, 'Rebuild interface sections for ' + input);
  }
  // M07/M08 temporarily carry the original canopy and its two keyed
  // bearings across from the flight deck. Reuse the verified cuts for
  // the shared paths without creating new masters or new control tests.
  const carried=guide.modes.Combined.steps.flatMap(s=>s.actions.flatMap(a=>
    a.runs.filter(r=>r.source.startsWith('C') && r.moving.includes(extra.Combined))));
  const original=sections.modes.Cockpit.filter(c=>c.keys.includes(extra.Combined) &&
    carried.some(r=>c.paths.includes(r.path)));
  assert.equal(original.length,2);
  for (const cut of original) {
    const paths=cut.paths.filter(name=>carried.some(r=>r.path===name));
    sections.modes.Combined.push({...cut,paths,shared:'Cockpit'});
  }
  const cuts = json('viewer/manual.json');
  const inventoryFile = 'references/data/originals/manuals/原图清单.csv';
  const files = new Map();
  for (const row of read(inventoryFile).toString().trim().split(/\r?\n/).slice(1)) {
    const [path, , , width, height, , hash] = row.split(',');
    const [, book, number] = path.match(/(\d\d)_img_(\d+)\./);
    files.set(book + '-' + Number(number), { path: 'references/data/originals/manuals/' + path,
      width: Number(width), height: Number(height), hash });
  }
  if (!draft) {
    for (const name of ['Travel','FlexTravel','Supports','Balance','Restraints','Withdrawals','Airframe'])
      assert.ok(guide.inputs['references/data/engineering/assembly/'+name+'.csv'], 'Recompile scripts/installation.py');
    for (const [input, hash] of Object.entries(guide.inputs)) {
      assert.equal(manifestDigest(read(input)), hash, 'Recheck installation guide against ' + input);
    }
  }
  const source = {
    instructions: manifestDigest(read(path)), sections: manifestDigest(read(file)), cuts: manifestDigest(read('viewer/manual.json')),
    originals: manifestDigest(read(inventoryFile)), focus: manifestDigest(read('viewer/manual-focus.js')), draft
  };
  // Surface pairs are derived after the unannotated guide has passed replay.
  // Preserve the guide digest as the reference used by every replay row.
  const marks=draft?'cache/Mates.json':'references/data/engineering/assembly/Mates.json';
  const mates=json(marks);
  assert.equal(mates.draft,draft);
  assert.equal(mates.inputs[path],source.instructions,'Rebuild scripts/mates.py');
  for (const [input,h] of Object.entries(mates.inputs))
    assert.equal(manifestDigest(read(input)),h,'Rebuild surface markers for '+input);
  source.mates=manifestDigest(read(marks));
  for (const [mode,book] of Object.entries(guide.modes)) {
    const table=mates.modes[mode];
    assert.deepEqual(Object.keys(table),book.steps.map(s=>s.id));
    for (const s of book.steps) {
      assert.equal(table[s.id].length,s.actions.length);
      assert.equal(panels[s.id]?.length,s.actions.length,'Add illustration positions for '+s.id);
      assert.ok(panels[s.id].every(y=>Number.isInteger(y) && y>0 && y<100),s.id);
      for (const [i,a] of s.actions.entries()) {
        const pairs=table[s.id][i];
        const owner=k=>a.runs.findIndex(r=>r.moving.includes(k));
        for (const m of pairs) {
          assert.ok(a.shown.includes(m.a) && a.shown.includes(m.b));
          assert.ok(owner(m.a)>=0 && owner(m.a)!==owner(m.b));
          assert.ok(m.gap>0 && m.gap<=.002001 && ['start','stop'].includes(m.at));
          for (const v of [m.first,m.second])
            assert.ok((v.length===3 || v.length===6) && v.every(Number.isFinite));
        }
        for (const lock of a.locks || []) {
          const j=book.springs[lock];
          assert.ok(pairs.some(m=>m.a===j.id && m.b===j.mate || m.b===j.id && m.a===j.mate));
        }
        a.mates=pairs;
      }
    }
  }
  // Printed pieces arrive loose. The optional packets assemble them into
  // the exact state shown in the first frame of the corresponding booklet.
  const prepPath=draft?'cache/Preparation.json':'references/data/engineering/assembly/Preparation.json';
  const prep=json(prepPath);
  assert.equal(prep.draft,draft);
  assert.equal(prep.inputs[path],source.instructions);
  for (const [file,hash] of Object.entries(prep.inputs))
    assert.equal(manifestDigest(read(file)),hash,'Re-run scripts/prepare_kit.py for '+file);
  if (!draft) {
    for (const file of ['Access','Preparation'])
      assert.ok(prep.inputs['references/data/engineering/assembly/'+file+'.csv']);
  }
  const starts={Armor:['A01','A02'],Frame:['F01'],Cockpit:['C01'],Combined:['M01','M07','M24','M25']};
  for (const [mode,book] of Object.entries(guide.modes)) {
    const packets=prep.modes[mode];
    assert.deepEqual(packets.map(s=>s.id),starts[mode]);
    for (const p of packets) {
      const manual=book.steps.find(s=>s.id===p.id);
      assert.deepEqual(manual.actions[0].shown,p.done,p.id+' missing packed pieces');
      assert.equal(p.actions.length>1,true);
      for (const a of p.actions) {
        assert.deepEqual(a.shown,p.done,p.id+' hidden part in preparation');
        assert.ok(a.runs.length && book.views[a.view] && a.reverse.length===2 && a.label.length===2);
        assert.ok(a.runs.every(r=>r.moving.every(k=>p.done.includes(k))));
        const free = ['centre pivot','pilot lift','clearance C01.2'].includes(a.runs[0].path);
        assert.equal(a.mates.length===0,free,p.id+' unexpected preparation contact');
        if (a.runs[0].path==='clearance C01.2') {
          const [r]=prep.access.Cockpit['C01.2'].leg.runs;
          assert.equal(p.id,'C01');
          assert.deepEqual(a.runs,[{...r,start:r.stop,stop:r.start}]);
        }
        for (const {a:x,b:y,gap} of a.mates) {
          assert.ok(p.done.includes(x) && p.done.includes(y) && gap>0 && gap<=.002001);
        }
      }
    }
    book.packets=packets;
    const paths=prep.access[mode];
    assert.equal(Object.keys(paths).length,{Armor:19,Frame:12,Cockpit:11,Combined:58}[mode]);
    for (const [code,entry] of Object.entries(paths)) {
      const [id,n]=code.split('.');
      const a=book.steps.find(s=>s.id===id).actions[+n-1];
      const extra=entry.leg;
      assert.deepEqual(extra.shown,a.shown);
      assert.deepEqual(extra.runs[0].moving,a.runs[0].moving);
      assert.equal(extra.runs[0].unit,'BU');
      assert.equal(extra.runs[0][entry.before?'stop':'start'],0);
      assert.equal(extra.mates.length,0);
      assert.ok(book.views[extra.view]);
      a.access=entry;
    }
  }
  source.preparation=manifestDigest(read(prepPath));
  const changePath=draft?'cache/Changeover.json':'references/data/engineering/assembly/Changeover.json';
  const swap=json(changePath);
  assert.equal(swap.draft,draft);
  assert.equal(swap.inputs[path],source.instructions);
  assert.ok(swap.inputs['configs/guide_notes.json']);
  for (const [file,hash] of Object.entries(swap.inputs))
    assert.equal(manifestDigest(read(file)),hash,'Re-run scripts/changeover.py for '+file);
  assert.equal(swap.groups.length,18);
  for (const id of ['Frame_07','Frame_08'])
    assert.deepEqual(swap.groups.find(g=>g.keys[0]===id)?.keys,[id,id+'_Rim']);
  assert.equal(swap.parked.length,11);
  if (!draft) assert.ok(swap.inputs['references/data/engineering/assembly/Changeover.csv']);
  for (const [mode,book] of Object.entries(guide.modes)) {
    book.change=swap.modes[mode];
    assert.deepEqual(Object.keys(book.change),book.steps.filter(s=>book.change[s.id]).map(s=>s.id));
    for (const [id,ids] of Object.entries(book.change)) {
      const step=book.steps.find(s=>s.id===id);
      assert.ok(ids.length>0 && ids.every(n=>Number.isInteger(n) && step.actions[Math.abs(n)-1]));
      assert.ok(id==='C06' || ids.every(n=>n>0));
    }
  }
  guide.modes.Combined.transfer={groups:swap.groups,parked:swap.parked};
  source.changeover=manifestDigest(read(changePath));
  const probes = new Map();
  if (!draft) {
    const transfers=read('references/data/engineering/assembly/Transfers.csv');
    source.transfers=manifestDigest(transfers);
    const [cols,...shifts]=transfers.toString().trim().split(/\r?\n/);
    const names=cols.split(',');
    const updates=new Set();
    const observed=new Set();
    for (const row of shifts) {
      const values=row.split(',');
      assert.equal(values.length,names.length);
      const r=Object.fromEntries(names.map((k,i)=>[k,values[i]]));
      const page=guide.modes[r.mode].steps.find(s=>s.id===r.step);
      assert.ok(page && +r.shot>=0 && +r.shot<=page.actions.length);
      assert.equal(r.guide_sha256,source.instructions,'Re-run scripts/handoffs.py');
      assert.ok(+r.moved>0 && +r.crossing===0 && +r.rigid_error>=0 && +r.rigid_error<=2e-8);
      const key=r.step+'.'+r.shot;
      assert.ok(!updates.has(key));
      updates.add(key);
      observed.add(r.mode);
    }
    assert.deepEqual([...observed].sort(),Object.keys(guide.modes).sort());
    const replay = read('references/data/engineering/assembly/GuideCheck.csv');
    source.replay = manifestDigest(replay);
    const [header, ...rows] = replay.toString().trim().split(/\r?\n/);
    const fields = header.split(',');
    const shots = Object.entries(guide.modes).flatMap(([mode,c]) => c.steps.flatMap(s =>
      s.actions.map((a,i)=>({ mode, step:s.id, shot:i+1, a }))));
    assert.equal(rows.length,shots.length,'Incomplete guide replay');
    for (const [i,{mode,step,shot,a}] of shots.entries()) {
      const values=rows[i].split(',');
      assert.equal(values.length,fields.length);
      const r=Object.fromEntries(fields.map((k,j)=>[k,values[j]]));
      assert.equal(r.guide_sha256,source.instructions,'Re-run scripts/guide_check.py');
      assert.equal(r.mode,mode);
      assert.equal(r.step,step);
      assert.equal(Number(r.shot),shot);
      assert.equal(Number(r.visible),a.shown.length);
      assert.equal(Number(r.unresolved),0);
      assert.ok(Number(r.poses)>=17);
      assert.equal(r.paths,a.runs.map(run=>run.path).join(' | '));
      let varied=0, remaining=a.shown.length;
      for (const run of a.runs) {
        remaining-=run.moving.length;
        varied+=run.moving.length*remaining;
      }
      assert.equal(Number(r.travel_pairs)+Number(r.extra_pairs),varied);
      if (a.locks) {
        assert.ok(Number(r.release_pairs)>0 && Number(r.cycle_pairs)>0 && Number(r.cycle_intervals)>0);
        assert.ok(a.cycle.length && a.cycle[0][1]===0 && a.cycle.at(-1)[1]===0);
      }
      if (+r.extra_pairs || +r.release_pairs) assert.ok(+r.intervals>0);
      const probe=r.probe_37.split(' ').map(Number);
      assert.ok(probe.every(Number.isFinite) && probe.length===12*a.runs.length);
      probes.set(step+'-'+shot,probe);
    }
  }
  const originals = new Map();
  const checked = new Set();
  for (const [step, regions] of Object.entries(cuts)) {
    assert.ok(regions.length);
    originals.set(step, regions.map(([index, start, stop]) => {
      const file = files.get(chapter[step[0]] + '-' + index);
      assert.ok(file, 'Missing guide image ' + step);
      if (!checked.has(file.path)) {
        assert.equal(digest(read(file.path)), file.hash, file.path);
        checked.add(file.path);
      }
      const end = stop || file.height;
      assert.ok(start >= 0 && start < end && end <= file.height, 'Invalid crop ' + step);
      return { path: file.path, top: start, width: file.width, height: end - start };
    }));
  }
  const steps = Object.values(guide.modes).flatMap(m => m.steps.map(s => s.id));
  const modes = Object.keys(prefix);
  assert.deepEqual(Object.keys(cuts).sort(), [...steps,...modes.map(inventory)].sort(),
    'Each guide step and the four packing lists need their original pictures');
  const masters = json('manifests/Parts.json').meshes;
  const byKit = modes.slice(0,3).map(mode => json('manifests/'+mode+'.json').map(
    ({ id, geometry_id }) => [id,masters[geometry_id].item]));
  const stock = Object.fromEntries(modes.map((m,i)=>[m,i===3?byKit.flat():byKit[i]]));
  source.kit = digest(Buffer.from(JSON.stringify(stock)));
  // Only complete heads can pitch. Use the F11/M35 packing groups as the
  // independent source of membership and the same mm scale as the joints.
  const filename = 'references/data/engineering/assembly/Pitch.json';
  const pitch = {};
  if (!draft) {
    const packet = json(filename);
    source.pitch = manifestDigest(read(filename));
    const locks = 'references/data/engineering/assembly/PitchLocks.json';
    const held = json(locks);
    source.pitchLocks = manifestDigest(read(locks));
    assert.equal(held.inputs[filename],source.pitch);
    for (const [input,hash] of Object.entries(held.inputs)) {
      assert.equal(manifestDigest(read(input)),hash,'Re-run scripts/neck_retention.py for '+input);
    }
    for (const [input,hash] of Object.entries(packet.inputs)) {
      assert.equal(manifestDigest(read(input)),hash,'Re-run scripts/neck_check.py for '+input);
    }
    for (const [mode,step] of [['Frame','F11'],['Combined','M35']]) {
      const rig = packet.modes[mode];
      const steps = guide.modes[mode].steps;
      assert.deepEqual(rig.head,[...steps.find(s=>s.id===step).done].sort());
      assert.equal(rig.step,steps.at(-1).id);
      assert.equal(rig.links.length,4);
      const ends=held.modes[mode].endpoints;
      assert.deepEqual(ends.map(r=>r.angle_deg),rig.limits);
      for (const end of ends) checkPitchLocks(mode,end);
      assert.equal(rig.mm_per_bu,sections.mm_per_bu);
      assert.equal(Object.keys(rig.probes).length,13);
      assert.deepEqual(rig.limits,json('configs/mechanisms.json').neck_pitch.work_deg);
      // The Python source can encode -0.0 in a pin axis. Use the exact JSON
      // value that survives packing into the page. Keep the source hash above.
      pitch[mode]=JSON.parse(JSON.stringify(rig));
    }
  }
  return { guide, sections, source, originals, probes, stock, pitch };
}

export function checkGuide(mode, model, data) {
  assert.deepEqual(model.pitch,data.pitch[mode],'Incorrect pitch linkage in '+mode);
  if (model.pitch) assert.deepEqual(model.pitch.shown,[...model.ids].sort());
  const pages = model.guide.steps;
  const intro = inventory(mode);
  assert.deepEqual(model.stock, data.stock[mode]);
  const pieces = new Set(model.stock.map(([id]) => id));
  assert.equal(model.stock.length,pieces.size);
  assert.ok(model.ids.every(k => pieces.has(k)));
  assert.equal(model.photos[intro].length,data.originals.get(intro).length);
  assert.ok(model.photos[intro].every(photo=>photo.startsWith('UklGR')));
  // JSON serialisation normalises -0 from the rotation matrices to 0.
  assert.deepEqual(model.guide, JSON.parse(JSON.stringify(data.guide.modes[mode])), 'Guide changed for ' + mode);
  assert.equal(model.scale, data.sections.mm_per_bu);
  // Section transforms, like poses, can include negative zero from Blender.
  assert.deepEqual(model.sections, JSON.parse(JSON.stringify(data.sections.modes[mode])));
  assert.ok(model.sections.length);
  for (const cut of model.sections) {
    for (const id of cut.keys) {
      const pose=cut.local[id];
      assert.ok(pose.length===12 && pose.every(Number.isFinite),id+' section frame');
    }
    assert.equal(cut.frames.length,41);
    assert.equal(cut.values.length,41);
    assert.ok(cut.values.every(([q,d])=>q>=0 && q<=1 && d>=0 && d<=cut.travel+1.e-10));
    assert.ok(cut.frames.every(pair => pair.every(i => i>=0 && i<cut.contours.length)));
    assert.ok(cut.contours[cut.blocked.pose[2]]);
    assert.ok(cut.keys.every(k => model.ids.includes(k) || (cut.shared && k===spare(mode))));
    assert.ok(pages.some(s=>s.actions.some(a=>cut.paths.some(name=>a.runs.some(r=>r.path===name))
      && cut.keys.every(k=>a.shown.includes(k)))));
  }
  assert.equal(model.extra?.id || '', spare(mode));
  if (spare(mode)) assert.ok(!model.ids.includes(spare(mode)));
  const ids = new Set([...model.ids, spare(mode)]);
  const installed = pages.flatMap(p => p.add).sort();
  assert.deepEqual(installed, model.ids);
  assert.deepEqual(pages.at(-1).done, model.ids);
  assert.deepEqual(pages.at(-1).pose, {});
  for (const [i, step] of pages.entries()) {
    assert.equal(step.id, prefix[mode] + String(i + 1).padStart(2, '0'));
    assert.equal(model.photos[step.id].length, data.originals.get(step.id).length);
    assert.ok(model.photos[step.id].every(photo => photo.startsWith('UklGR')));
    assert.ok(step.actions.length);
    for (const a of step.actions) {
      const eye = model.guide.views[a.view];
      assert.ok(eye?.length===3 && eye.every(Number.isFinite) && Math.hypot(...eye)>0,step.id+' camera');
      assert.ok(a.label.length===2 && a.reverse.length===2 && a.reverse.every(Boolean) &&
        a.label.every(Boolean) && a.shown.every(id => ids.has(id)), step.id);
      assert.ok(a.runs.every(run => run.moving.length && run.moving.every(k => a.shown.includes(k))));
      assert.ok((a.locks || []).every(k => a.shown.includes(model.guide.springs[k].id)));
    }
  }
}
