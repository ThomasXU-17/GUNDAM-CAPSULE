// An instance may be handled before its numbered installation step, or
// handed to a subassembly. Use the actual contact and motion records.
// In particular, disassembly omits paired demonstrations, so the shot
// number cannot be obtained by subtracting it from the length of the page.
import { teardown } from './teardown.js';
import { t, language } from './i18n.js';

const $ = id => document.getElementById(id);
const short = id => id[0]+id.slice(id.indexOf('_')+1);

export function partActions(book,id) {
  const inverse=teardown(book.steps);
  const result=[];
  for (let step=0;step<book.steps.length;step++) {
    const page=book.steps[step], back=book.steps.length-step-1;
    const packet=book.packets.find(p=>p.id===page.id);
    for (const section of packet?[packet,page]:[page]) {
      const loose=section===packet;
      const candidates=[];
      for (let index=0;index<section.actions.length;index++) {
        const shot=section.actions[index];
        if (!shot.shown.includes(id)) continue;
        const rev=loose?section.actions.length-index-1:
          inverse[back].actions.findIndex(a=>a.origin===index);
        if (rev<0) continue;
        const contacts=[];
        for (const [pair,p] of shot.mates.entries()) {
          if (p.a===id || p.b===id) contacts.push({id:p.a===id?p.b:p.a,pair,at:p.at});
        }
        const own=shot.runs.some(r=>r.moving.includes(id) && r.moving.length<=2);
        const forward={step,action:index,packet:loose};
        const reverse=loose?{step,action:rev,packet:true,unpack:true}:
                            {step:back,action:rev,taking:true};
        candidates.push({step:page.id,label:shot.label,undo:shot.reverse,
          forward,reverse,contacts,own});
      }
      // Avoid listing every later movement of an entire connected assembly.
      const direct=candidates.filter(c=>c.contacts.length || c.own);
      if (direct.length) result.push(...direct);
      else if (!loose && page.add.includes(id) && candidates.length) result.push(candidates[0]);
    }
  }
  return result;
}

export function showPartActions(models,active,id,title,go) {
  const dialog=$('partDialog'), list=$('partList'), tabs=$('partModes');
  const modes=Object.keys(models).filter(key=>models[key].ids.includes(id) || models[key].extra?.id===id);
  let target=active;
  const text=pair=>pair[language==='en'?1:0];
  $('partDialogTitle').textContent=title;
  $('partDialogCode').textContent=id;
  function route(label,tip,cursor) {
    const b=document.createElement('button');
    b.textContent=label;
    b.title=tip;
    b.setAttribute('aria-label',label+' · '+tip);
    b.onclick=()=>{
      dialog.close();
      go(target,cursor);
    };
    return b;
  }
  function draw(mode) {
    target=mode;
    const entries=partActions(models[mode].guide,id);
    $('partIntro').textContent=t(!entries.length?'partReserved':
      models[mode].extra?.id===id?'partTemporary':'partIntro');
    for (const button of tabs.children) button.setAttribute('aria-pressed',button.dataset.kit===mode);
    list.replaceChildren(...entries.map(rowFor));
    list.scrollTop=0;
  }
  function rowFor(item) {
    const row=document.createElement('li');
    const info=document.createElement('div');
    const code=document.createElement('b');
    const a=item.forward,b=item.reverse;
    const mark=item.step+'.'+(a.action+1);
    code.textContent=(a.packet?t('fromLoose')+'  ·  ':'')+mark;
    info.append(code,document.createTextNode(text(item.label)));
    row.append(info);
    const actions=document.createElement('div');
    actions.append(route(t('partFit'),text(item.label),a),
      route(t('partUndo'),text(item.undo),b));
    row.append(actions);
    if (item.contacts.length) {
      const mates=document.createElement('div');
      for (const p of item.contacts) {
        const c=route(t('partAgainst',{id:short(p.id)}),mark+'  ·  '+id+' ↔ '+p.id,{...a,pair:p.pair,progress:p.at==='start'?0:1});
        mates.append(c);
      }
      row.append(mates);
    }
    return row;
  }
  tabs.replaceChildren(...modes.map(mode=>{
    const button=document.createElement('button');
    button.dataset.kit=mode;
    button.textContent=t(mode);
    button.onclick=()=>draw(mode);
    return button;
  }));
  draw(active);
  dialog.showModal();
}
