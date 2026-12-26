// One physical kit. Carry already fitted groups as units between booklets.
// The selected indices and the actual rigid registrations are checked in
// scripts/changeover.py. Never substitute the original whole-page sequence.
import { invertAction,teardown } from './teardown.js';
import { language,t } from './i18n.js';

const $=id=>document.getElementById(id);
const pick=a=>a[language==='en'?1:0];
const code=k=>k[0]+k.slice(k.indexOf('_')+1);
const order=['Armor','Frame','Cockpit','Combined'];
export const routeModes=way=>way==='split'?[...order].reverse():order;
export const removing=(way,mode)=>(way==='split')===(mode==='Combined');
const deck=new Set(['Cockpit_17','Cockpit_17_Door_L','Cockpit_17_Door_R']);

// A shorter page needs its own instructions when the original explicitly
// asks the builder to separate a group or to apply a sticker.
import copy from '../configs/guide_notes.json' with {type:'json'};
const {changeTitles:names,changeTips:notes,doors,groups:units}=copy;

function looseDoors(a) {
  const text=doors[a.runs[0].moving[0].endsWith('_L')?'L':'R'];
  return {...a,label:text.slice(0,2),reverse:text.slice(2),
    shown:a.shown.filter(id=>deck.has(id)),
    pose:Object.fromEntries(Object.entries(a.pose).filter(([id])=>deck.has(id))),
    mates:a.mates.filter(m=>deck.has(m.a)&&deck.has(m.b)),access:undefined};
}

export function conversionPages(book,taking) {
  const list=taking?teardown(book.steps):book.steps;
  const byId=new Map(book.steps.map(s=>[s.id,s]));
  return list.filter(s=>book.change[s.id]).map(s=>{
    const sheet=byId.get(s.id);
    const indices=[...book.change[s.id]];
    if (taking) indices.reverse();
    const actions=indices.map(n=>{
      const origin=Math.abs(n)-1, inverse=taking!==(n<0);
      let a=sheet.actions[origin];
      if (n<0) a=looseDoors(a);
      return {...(inverse?invertAction(a):a),origin,inverse};
    });
    const title=names[s.id]?.slice(taking?2:0,taking?4:2) || s.title;
    return {...s,change:true,title,actions,tip:notes[s.id]||s.tip,done:taking?actions.at(-1).shown:s.done};
  });
}

export function routeCursor(way,models,page,number=1) {
  if (!['merge','split'].includes(way) || models.Local) return;
  for (const mode of routeModes(way)) {
    const guide=models[mode]?.guide;
    if (!guide?.change) return;
    const taking=removing(way,mode);
    const ids=Object.keys(guide.change);
    if (taking) ids.reverse();
    const step=page?ids.indexOf(page):0;
    if (step<0) continue;
    if (!guide.change[ids[step]]?.[number-1]) return;
    return {mode,walk:true,cursor:{change:way,step,taking,action:number-1}};
  }
}

export function handoffLink(way,models,mark) {
  const [page,head,last]=mark.split('.');
  const n=last?-Number(last):Number(head);
  const addr=routeCursor(way,models,page);
  if (!addr) return;
  const {mode,cursor}=addr;
  const ids=models[mode].guide.change[page];
  const index=ids.indexOf(n);
  if (index<0) return;
  cursor.action=cursor.taking?ids.length-index-1:index;
  return addr;
}

export class Changeover {
  constructor(guide,models,navigate) {
    this.g=guide;
    this.models=models;
    this.navigate=navigate;
    this.dialog=$('changeDialog');
    $('gChange').onclick=$('changeFlag').onclick=()=>this.open();
    for (const way of ['merge','split'])
      $(way+'Way').onclick=()=>this.fill(way);
    this.dialog.onclick=e=>{
      if (e.target!==this.dialog) return;
      const r=this.dialog.getBoundingClientRect();
      if (e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom) this.dialog.close();
    };
  }

  stage(way,mode) {
    if (mode==='Combined') return t(removing(way,mode)?'releaseBust':'buildBust');
    return t(removing(way,mode)?'changeTake':'changeBuild',{mode:t(mode)});
  }

  move(offset) {
    const g=this.g;
    const step=g.index+offset;
    if (step>=0 && step<g.steps.length) return g.select(step);
    const modes=routeModes(g.change);
    const mode=modes[modes.indexOf(g.mode)+offset];
    if (!mode) {
      if (offset>0) {
        g.done();
        this.open(true);
      }
      return;
    }
    const taking=removing(g.change,mode);
    const target=offset<0?Object.keys(this.models[mode].guide.change).length-1:0;
    this.navigate({mode,walk:true,cursor:{change:g.change,taking,step:target}});
  }

  leave() {
    const g=this.g;
    const current=g.step;
    const base=g.steps[g.index];
    const a=base.actions[current.path?current.path-1:g.number];
    const original=a.origin;
    let progress=current.path && g.number!==current.fit ? (current.fit?0:1) : g.p;
    if (g.complete) progress=1;
    g.useOrder(a.inverse);
    const step=g.steps.findIndex(s=>s.id===base.id);
    const action=a.inverse?g.steps[step].actions.findIndex(v=>v.origin===original):original;
    g.select(step,{action:Math.max(0,action),progress});
  }

  paint() {
    const g=this.g;
    const way=g.change;
    $('gChange').hidden=!g.guide.change;
    $('gChange').setAttribute('aria-pressed',String(!!way));
    $('changeFlag').hidden=!way;
    $('gDemos').hidden=!g.canPlay || !!way;
    if (!way) return;
    const modes=routeModes(way), pos=modes.indexOf(g.mode);
    const lengths=modes.map(k=>Object.keys(this.models[k].guide.change).length);
    const total=lengths.reduce((a,b)=>a+b,0);
    const num=lengths.slice(0,pos).reduce((a,b)=>a+b,0)+g.index+1;
    $('gLength').style.width=(100*num/total)+'%';
    $('gPrev').disabled=num===1;
    $('gCount').textContent=String(num).padStart(2,'0')+' / '+total;
    $('changeFlag').querySelector('span').textContent=t(way+'Way')+'   ·   '+(pos+1)+'/4  '+this.stage(way,g.mode);
    $('gOrder').querySelector('span').textContent=t('leaveChange');
    $('gOrder').title=t('leaveHint');
    $('gOrder').setAttribute('aria-label',t('leaveHint'));
    if (g.index===g.steps.length-1) {
      const next=modes[pos+1];
      const text=next?this.stage(way,next):t('finishChange');
      $('gNext').querySelector('span').textContent=text;
      $('dockNext').title=text;
      $('dockNext').setAttribute('aria-label',text);
    }
  }

  open(finished=false) {
    this.g.pause();
    this.fill(this.g.change||'merge',finished);
    this.dialog.showModal();
    $('changeScroll').scrollTop=0;
  }

  fill(way,finished=false) {
    const data=this.models.Combined.guide.transfer;
    const select=addr=>{ this.dialog.close(); this.navigate(addr); };
    for (const id of ['merge','split'])
      $(id+'Way').setAttribute('aria-pressed',String(id===way));
    const modes=routeModes(way);
    let shots=0,pages=0;
    $('changeStages').replaceChildren(...modes.map((mode,i)=>{
      const model=this.models[mode];
      const list=model.guide.change;
      const ids=Object.keys(list);
      if (removing(way,mode)) ids.reverse();
      const b=document.createElement('button');
      b.dataset.mode=mode;
      b.innerHTML='<b></b><img alt=""><span><strong></strong><small></small></span><svg><use href="#arrow"/></svg>';
      b.firstChild.textContent=i+1;
      b.querySelector('img').src='data:image/webp;base64,'+model.thumb;
      b.querySelector('strong').textContent=this.stage(way,mode);
      const n=Object.values(list).reduce((sum,row)=>sum+row.length,0);
      shots+=n; pages+=ids.length;
      b.querySelector('small').textContent=ids[0]+' → '+ids.at(-1)+'  ·  '+t('changeActions',{n});
      b.setAttribute('aria-current',String(this.g.change===way && mode===this.g.mode));
      b.onclick=()=>select(routeCursor(way,this.models,ids[0]));
      return b;
    }));
    $('changeIntro').textContent=t(finished?'changeFinished':way+'Info',{n:shots,p:pages});
    $('changeStart').textContent=t(way==='merge'?'beginMerge':'beginSplit');
    $('changeStart').onclick=()=>select(routeCursor(way,this.models));
    $('changeContinue').hidden=way!==this.g.change;
    $('changeContinue').textContent=finished?t('changeEnd'):t('continueChange',{id:this.g.step.id});
    $('changeContinue').onclick=()=>{
      this.dialog.close();
      if (finished) this.leave();
    };
    $('changeGroups').open=false;
    $('changePool').textContent=t('changeParts',{n:data.groups.length});
    $('changeAside').textContent=t('changePark',{n:data.parked.length,ids:data.parked.map(code).join(' · ')});
    const list=data.groups.map(group=>{
      const marks=[group.standalone,group.combined];
      if (way==='split') marks.reverse();
      const links=marks.map(m=>handoffLink(way,this.models,m));
      return {group,marks,links};
    });
    const key=a=>modes.indexOf(a.mode)*10000+a.cursor.step*100+a.cursor.action;
    list.sort((a,b)=>key(a.links[0])-key(b.links[0]));
    $('changeRows').replaceChildren(...list.map(({group,marks,links})=>{
      const el=document.createElement('li');
      el.innerHTML='<div><strong></strong><small></small></div><button></button><i>→</i><button></button>';
      el.querySelector('strong').textContent=pick(units[group.keys[0]]);
      el.querySelector('small').textContent=group.keys.map(code).join(' · ');
      el.querySelectorAll('button').forEach((b,i)=>{
        const id=marks[i].slice(0,3);
        b.textContent=id+'.'+(links[i].cursor.action+1);
        b.title=t(i?'changeReceive':'changeGive')+' '+b.textContent;
        b.onclick=()=>select(links[i]);
      });
      return el;
    }));
  }
}
