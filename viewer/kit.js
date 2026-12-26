// The packing list follows physical instances, including temporary pieces.
// Three views of a left-hand part count once. A mirrored mate counts separately.
import { t } from './i18n.js';
import { label } from './labels.js';

const $ = id => document.getElementById(id);
const code = id => id[0] + id.slice(id.indexOf('_')+1);

export class Kit {
  constructor(guide) {
    this.guide=guide;
    this.ready=new Set();
    $('kitFilter').oninput=()=>this.filter();
    $('kitMissing').onchange=()=>this.filter();
  }

  bind(model) {
    const steps=model.guide.steps;
    const order=this.guide.steps;
    this.rows=model.stock.map(([id,item])=>{
      const part={id,name:item.replaceAll('_',' '),node:{userData:{item}}};
      const page=steps.find(s=>s.add.includes(id));
      const temp=!page && id===model.extra?.id;
      // Some assemblies arrive fitted. Point to the first time a part is
      // handled as well as the page where it joins the final assembly.
      const first=steps.find(s=>s.actions.some(a=>a.shown.includes(id)));
      // The surrounds arrive on their frame halves at M29 and come off at
      // M30. The hatch arrives on the carrier at M25 and closes at M32.
      const later={ Cannon_Surround:'M30', Rear_Hatch:'M32' }[item];
      const places=order.filter(s=>s.id===page?.id || s.id===first?.id ||
        (s.id===later && s.actions.some(a=>a.runs.some(r=>r.moving.includes(id)))));
      if (this.guide.change && !places.length) {
        const anchor=order.find(s=>s.actions.some(a=>a.shown.includes(id)));
        if (anchor) places.push(anchor);
      }
      const tags=[code(id),id,item,label(part,'zh-CN'),label(part,'en'),...places.map(s=>s.id)];
      return {id,part,temp,places,tags:tags.join(' ').toLowerCase()};
    });
  }

  filter() {
    const missing=$('kitMissing').checked;
    const query=$('kitFilter').value.trim().toLowerCase();
    let visible=0;
    for (const row of this.visible) {
      row.el.hidden=(missing && this.ready.has(row.id)) || !row.tags.includes(query);
      if (!row.el.hidden) visible++;
    }
    const ready=this.visible.filter(r=>this.ready.has(r.id)).length;
    $('kitCount').textContent=t('kitCount',{ready,all:this.visible.length});
    this.empty.textContent=t(missing && !query ? 'kitDone' : 'gNoStep');
    this.empty.hidden=visible!==0;
  }

  show() {
    const panel=$('kitItems');
    const g=this.guide;
    const unit=g.step.packet && g.step;
    this.visible=unit?this.rows.filter(r=>unit.done.includes(r.id)):this.rows;
    document.querySelector('#kitReview>p').textContent=t(unit?'packetIntro':'kitIntro');
    const blocks=this.visible.map(row=>{
      const box=row.el=document.createElement('div');
      box.className='kitPiece';
      const check=document.createElement('label');
      check.innerHTML='<input type="checkbox"><b></b><span></span>';
      const field=check.firstChild;
      field.checked=this.ready.has(row.id);
      field.onchange=()=>{
        if (field.checked) this.ready.add(row.id);
        else this.ready.delete(row.id);
        this.filter();
      };
      check.querySelector('b').textContent=code(row.id);
      check.lastChild.textContent=label(row.part);
      check.title=row.id;
      box.append(check);
      if (unit) {
        let i=unit.actions.findIndex(a=>a.runs.some(r=>r.moving.includes(row.id)));
        if (i<0) i=Math.max(0,unit.actions.findIndex(a=>a.mates.some(m=>m.b===row.id)));
        const visit=document.createElement('button');
        visit.textContent=unit.id+' · '+(i+1)+' ›';
        visit.title=t('kitOpen',{id:code(row.id),step:unit.id+'.'+(i+1)});
        visit.setAttribute('aria-label',visit.title);
        visit.onclick=()=>{
          $('gManual').close();
          if (g.stage?.pair) g.setPair(-1);
          g.jump(i);
          if (g.stage?.selected!==row.id) g.pick(row.id);
        };
        box.append(visit);
      } else if (!row.places.length) {
        const tag=document.createElement('small');
        tag.textContent=t('kitUnused');
        box.append(tag);
      } else for (const place of row.places) {
        const visit=document.createElement('button');
        const step=place.id;
        visit.textContent=(row.temp?t('kitTemp')+' · ':'')+step+' ›';
        visit.title=t('kitOpen',{id:code(row.id),step});
        visit.setAttribute('aria-label',visit.title);
        visit.onclick=()=>{
          $('gManual').close();
          const g=this.guide;
          g.select(g.steps.indexOf(place));
          let i=place.actions.findIndex(a=>a.runs.some(r=>r.moving.includes(row.id)));
          if (i<0) i=place.actions.findIndex(a=>a.shown.includes(row.id));
          if (i>=0) {
            g.jump(i);
            g.pick(row.id);
          } else if (g.stage) {
            g.done();
            g.pick(row.id);
          }
        };
        box.append(visit);
      }
      return box;
    });
    this.empty=document.createElement('p');
    panel.replaceChildren(...blocks,this.empty);
    this.filter();
    panel.scrollTop=0;
  }
}
