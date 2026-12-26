import { language, t } from './i18n.js';
import { label } from './labels.js';
import { activities, fullPath } from './activities.js';
import { focusRow } from './manual-focus.js';
import { teardown, packetPage } from './teardown.js';
import { Kit } from './kit.js';
import { Sections } from './sections.js';
import { GuideStage } from './guide-stage.js';
import { travel } from './kinematics.js';
import { timeAt } from './guide-drag.js';
import { conversionPages } from './changeover.js';
import { jointSection } from './cutaway.js';

const $ = id => document.getElementById(id);
const text = a => a[language==='en'?1:0];
const press = (el,on) => el.setAttribute('aria-pressed',String(!!on));
const clamp = (n,max) => Math.max(0,Math.min(max,Number(n)||0));
const pad = n => String(n).padStart(2,'0');
const code = id => id[0] + id.slice(id.indexOf('_')+1);
const pageText = value => t(value.includes('–')?'guidePages':'guidePage',{n:value});
const motionType = (s,a) => a.runs.some(r=>r.span) ? 'linked' :
  a.locks?.length ? ({pin:'snap',cup:'cup',detent:'detent'})[s.springs[a.locks[0]].type] :
  a.runs[0].center?'swivel':'slide';
const showText = (node,key) => {
  node.title=t(key);
  node.setAttribute('aria-label',node.title);
};

function partIds(a, guide) {
  const parts=a.runs.flatMap(r=>r.moving);
  for (const link of a.locks || []) {
    const { id,mate }=guide.springs[link];
    if (!parts.includes(id) && a.shown.includes(id)) parts.push(id);
    if (!parts.includes(mate) && a.shown.includes(mate)) parts.push(mate);
  }
  return parts;
}

function pictures(parent, sources, alt) {
  parent.replaceChildren(...sources.map((src,i)=>{
    const img=document.createElement('img');
    img.alt=alt+' · '+(i+1);
    img.src='data:image/webp;base64,'+src;
    return img;
  }));
}

// The viewer holds a single model and a reversible set of per-shot transforms.
// No separate decorative animation or display-mode exploded poses are used.
export class Guide {
  constructor() {
    this.cursors={};
    this.pageBefore={};
    this.sections=new Sections(this);
    this.kit=new Kit(this);
    this.rate=1;
    this.marks=true;
    this.hands=false;
    this.ghost=false;
    this.reversed=false;
    this.boundTick=now=>this.tick(now);
    $('gPlay').onclick=()=>this.toggle();
    $('gBefore').onclick=()=>this.skip(-1);
    $('gAfter').onclick=()=>this.skip(1);
    $('gProgress').oninput=()=>{
      this.pause();
      const p=Number($('gProgress').value)/1000;
      if (this.stage?.cutaway) this.seek(this.number,p);
      else this.seek(Math.min(this.n-1,Math.floor(p)),p>=this.n ? 1 : p%1);
    };
    $('gSpeed').onclick=()=>{
      this.rate=this.rate===1?1.5:this.rate===1.5?2:this.rate===2 ? .5 : 1;
      $('gSpeed').textContent=this.rate+'×';
    };
    $('gReverse').onclick=()=>{
      if (!this.stage) return;
      this.setDirection(!this.reversed);
      if (!this.playing) this.toggle();
    };
    $('gPrev').onclick=()=>this.change?this.routes.move(-1):this.select(this.index-1);
    $('gNext').onclick=()=>this.change?this.routes.move(1):this.select(this.step.packet?this.index:(this.index+1)%this.steps.length);
    $('gPath').onclick=()=>this.select(this.index,{path:this.number+1});
    $('gPrep').onclick=()=>this.step.packet ? this.manual('List') : this.select(this.index,{packet:true});
    $('gOrder').onclick=()=>{
      if (this.change) return this.routes.leave();
      if (this.step.packet) return this.select(this.index,{packet:true,unpack:!this.step.taking});
      const mode=this.mode;
      const taking=!this.taking;
      if (taking) this.pageBefore[mode]=this.snapshot();
      const saved=taking ? {} : this.pageBefore[mode] || {};
      this.useOrder(taking);
      this.select(saved.step || 0,saved);
      if (saved.reverse && this.stage) this.setDirection(true);
    };
    $('gComplete').onclick=()=>{
      if (!this.step.activity) return this.done();
      // Leave a demo in place, including a partly open / partly flexed latch.
      const from=this.step.sequence[this.number];
      const at=this.step.path && this.number!==this.step.fit ? (this.step.fit?0:1) : this.p;
      if (this.change && this.step.path) return this.select(this.index,{action:this.step.path-1,progress:at});
      const source=Math.abs(from)-1, p=from<0 ? 1-at : at;
      const j=this.taking ? this.steps[this.index].actions.findIndex(a=>a.origin===source) : source;
      if (j<0) return this.select(this.index);
      this.select(this.index,{action:j,progress:this.taking ? 1-p : p});
    };
    $('gIndex').onclick=()=>this.directory(false);
    $('gDemos').onclick=()=>this.directory(true);
    $('gFind').oninput=()=>this.results();
    $('gScan').onclick=$('dockSource').onclick=()=>this.manual();
    this.follow=true;
    $('dockFollow').onclick=()=>{
      this.follow=!this.follow;
      press($('dockFollow'),this.follow);
      if (this.follow) this.placeIllustration(true);
    };
    new ResizeObserver(()=>this.placeIllustration(true)).observe($('dockScroll'));
    this.inRail=matchMedia('(min-width:901px) and (max-width:1240px)');
    this.inRail.addEventListener('change',()=>{ if (this.comparing) this.placePaper(); });
    $('gCompare').onclick=()=>this.compare(!this.comparing);
    $('gPinPaper').onclick=()=>{
      $('gManual').close();
      this.compare(true);
      $('gCompare').focus({preventScroll:true});
      if (matchMedia('(max-width:900px)').matches) $('stage').scrollIntoView({block:'nearest'});
    };
    $('dockClose').onclick=()=>{
      this.compare(false);
      $('gCompare').focus({preventScroll:true});
    };
    $('dockPrev').onclick=()=>$('gPrev').click();
    $('dockNext').onclick=()=>$('gNext').click();
    $('dockPlus').onclick=()=>this.scale(.25,true);
    $('dockMinus').onclick=()=>this.scale(-.25,true);
    $('gInventory').onclick=()=>this.manual('List');
    for (const tab of ['Step','Kit','List'])
      $('gSource'+tab).onclick=()=>this.source(tab);
    $('gSmaller').onclick=()=>this.scale(-.25);
    $('gLarger').onclick=()=>this.scale(.25);
    $('gSlice').onclick=()=>this.setCut(!this.stage.cutaway);
    $('gUncut').onclick=()=>this.setCut(false);
    $('gFlip').onclick=()=>this.setCut(true,!this.stage.cutaway.flip);
    $('gTouch').onclick=()=>{
      this.pause();
      this.seek(this.number,this.stage.pair.at==='start'?0:1);
      this.revealCut();
    };
    $('gPeak').onclick=()=>{
      this.pause();
      const shot=this.stage.shot, run=shot.runs[0];
      const peak=Math.max(...shot.cycle.map(([x,q])=>q));
      const plateau=shot.cycle.filter(([x,q])=>q===peak);
      const x=(plateau[0][0]+plateau.at(-1)[0])*.5;
      this.seek(this.number,timeAt(shot,(x-run.start)/(run.stop-run.start)));
      this.revealCut();
    };
    $('gMate').onclick=()=>this.setPair(this.stage.pair ? -1 : 0);
    $('gMates').onchange=e=>this.setPair(Number(e.target.value));
    $('gMarks').onclick=()=>{
      this.marks=!this.marks;
      press($('gMarks'),this.marks);
      this.stage.motionMarks=this.marks;
      this.stage.tint(this.stage.selected);
    };
    $('gHands').onclick=()=>{
      this.pause();
      this.hands=!this.hands;
      this.stage.drag.cancel();
      press($('gHands'),this.hands);
      if (this.complete && this.hands) this.jump(this.n-1);
      this.stage.tint(this.stage.selected);
      this.caption();
      this.cursor();
    };
    $('gGhost').onclick=()=>{
      this.stage.ghost=this.ghost=!this.ghost;
      press($('gGhost'),this.ghost);
      this.stage.tint(this.stage.selected);
      this.stage.v.renderer.shadowMap.needsUpdate=true;
    };
    $('gFit').onclick=()=>{
      if (this.stage.cutaway) this.setCut(false);
      this.stage.overview=!this.stage.overview;
      press($('gFit'),this.stage.overview);
      if (this.stage.pair) this.stage.tint(this.stage.selected);
      this.stage.fit();
    };
    $('gHome').onclick=()=>this.stage.fit();
    for (const id of ['gManual','gDirectory']) $(id).onclick=e=>{
      if (e.target!==$(id)) return;
      const r=e.target.getBoundingClientRect();
      if (e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom) e.target.close();
    };
    document.addEventListener('visibilitychange',()=>{ if (document.hidden) this.pause(); });
    document.addEventListener('keydown',e=>{
      if (!this.open || document.querySelector('dialog[open]') ||
          /^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName) || e.metaKey || e.altKey || e.ctrlKey) return;
      if (e.key===' ' && !e.target.closest('button,a') && this.stage) {
        e.preventDefault();
        this.toggle();
      }
      if (e.key==='PageDown' || e.key==='PageUp') {
        e.preventDefault();
        if (e.key==='PageDown') $('gNext').click();
        else $('gPrev').click();
      }
    });
  }

  useOrder(taking,change) {
    this.taking=!!taking;
    this.change=change==='merge'||change==='split'?change:undefined;
    this.steps=this.change?conversionPages(this.guide,this.taking):
      this.taking?teardown(this.guide.steps):this.guide.steps;
    this.loops=this.canPlay && !this.change ? activities(this.guide.steps).map(s=>({
      ...s,index:this.steps.findIndex(page=>page.id===s.id)
    })) : [];
    this.kit.bind(this.model);
    $('instructions').classList.toggle('taking',this.taking);
    press($('gOrder'),this.taking);
  }

  start(viewer,mode,model,cursor) {
    this.open=true;
    this.mode=mode;
    this.model=model;
    this.guide=model.guide;
    const c=cursor||this.cursors[mode]||{};
    this.canPlay=!!viewer;
    this.comparing=this.keepPaper;
    this.follow=c.follow ?? this.follow;
    press($('dockFollow'),this.follow);
    this.useOrder(c.taking,c.change);
    if (Array.isArray(cursor?.checked))
      for (const k of cursor.checked) if (typeof k==='string') this.kit.ready.add(k);
    $('app').classList.add('walking');
    $('app').classList.toggle('paperOnly',!viewer);
    $('instructions').hidden=$('guideStage').hidden=false;
    $('paper').hidden=!!viewer;
    if (viewer) {
      this.hands=cursor?.hands ?? this.hands;
      this.ghost=cursor?.ghost ?? this.ghost;
      this.stage=new GuideStage(viewer,$('guideVector'),this.guide,this);
      press($('gHands'),this.hands);
      press($('gGhost'),this.ghost);
      this.stage.motionMarks=this.marks;
      press($('gMarks'),this.marks);
      press($('gFit'),false);
    }
    this.select(Math.floor(clamp(c.step,this.steps.length-1)),c);
    if (c.reverse && this.stage) this.setDirection(true);
  }

  snapshot() {
    return { step:this.index, taking:this.taking, change:this.change, packet:!!this.step.packet, unpack:!!(this.step.packet && this.step.taking),
      activity:this.step.activity, path:this.step.path, action:this.number, progress:this.p, done:this.complete, reverse:this.reversed,
      compare:this.comparing, follow:this.follow, pair:this.stage?.mateIndex,
      slice:!!this.stage?.cutaway, flip:this.stage?.cutaway?.flip, hands:this.hands, ghost:this.ghost, checked:[...this.kit.ready] };
  }

  end(replacing=false) {
    if (!this.open) return;
    this.cursors[this.mode]=this.snapshot();
    this.pause();
    this.keepPaper=this.comparing;
    this.compare(false);
    this.open=false;
    $('instructions').hidden=$('guideStage').hidden=true;
    $('app').classList.remove('walking','paperOnly');
    $('paper').replaceChildren();
    this.stage?.dispose(replacing);
    this.stage=null;
  }

  select(index,cursor={}) {
    if (index<0 || index>=this.steps.length) return;
    this.pause();
    this.index=index;
    this.packet=!this.change && !this.taking && this.guide.packets.find(p=>p.id===this.steps[index].id);
    this.step=cursor.packet && this.packet ? packetPage(this.packet,cursor.unpack) :
      (cursor.path && fullPath(this.steps[index],cursor.path,this.model.scale)) ||
      this.loops.find(s=>s.index===index && s.activity===cursor.activity) || this.steps[index];
    $('instructions').classList.toggle('taking',!!this.step.taking);
    press($('gOrder'),this.step.packet ? this.step.taking : this.taking);
    this.n=this.step.actions.length;
    this.images=this.model.photos[this.step.id];
    this.number=-1;
    this.p=0;
    this.complete=false;
    this.expanded=false;
    this.setDirection(false);
    $('gThumb').src='data:image/webp;base64,'+this.images[0];
    $('gProgress').max=this.n*1000;
    $('gTicks').style.setProperty('--segments',this.n);
    $('gLength').style.width=100*(index+1)/this.steps.length+'%';
    $('gPrev').disabled=!index;
    $('gCount').textContent=pad(index+1)+' / '+pad(this.steps.length);
    $('gCode').textContent=this.step.id;
    $('gRows').scrollTop=0;
    document.querySelector('aside').scrollTop=0;
    if (!this.stage) {
      pictures($('paper'),this.images,text(this.step.title));
      $('paper').scrollTop=0;
    }
    this.compare(cursor.compare ?? this.comparing);
    this.translate();
    if (cursor.done && this.stage) this.done();
    else this.seek(Math.floor(clamp(cursor.action,this.n-1)),clamp(cursor.progress,1));
    if (this.stage && Number.isInteger(cursor.pair) && cursor.pair>=0 && !this.complete)
      this.setPair(cursor.pair);
    if (cursor.slice && this.liveCut) this.setCut(true,!!cursor.flip);
  }

  translate() {
    if (!this.open) return;
    const s=this.step;
    $('gTitle').textContent=text(s.title);
    $('gPrep').hidden=!this.packet || !!s.activity;
    $('gPrep').querySelector('use').setAttribute('href',s.packet?'#list':'#cube');
    $('gPrep').classList.toggle('counting',!!s.packet);
    $('gPrep').querySelector('span').textContent=s.packet?t('countPacket',{n:s.done.length}):t('fromLoose');
    showText($('gPrep'),s.packet?'kitCheck':'packetHint');
    $('gComplete').querySelector('span').textContent=s.path?t('pathBack',{id:s.id}):s.activity?t('loopBack',{id:s.id}):t(s.taking?'separated':'stepDone');
    document.querySelector('.gRowTitle h3').textContent=t(s.path?'path':s.activity?'loopTitle':s.taking?'takeActions':'actions');
    $('gOrder').querySelector('span').textContent=s.packet?t(s.taking?'fromLoose':'toLoose'):t(this.taking?'buildStart':'takeStart');
    showText($('gOrder'),s.packet?(s.taking?'fromLoose':'toLoose'):this.taking?'buildTip':'takeTip');
    $('gCheck').textContent=text(s.tip);
    this.paperLabels();
    $('gPages').textContent=t(this.mode)+'  ·  '+pageText(s.pages);
    $('gNext').querySelector('span').textContent=s.packet?t('beginBook',{id:s.id}):
      t(this.index===this.steps.length-1?'firstStep':'nextStep');
    document.querySelector('.gFine').textContent=s.packet?t('prepNote'):s.taking?t(this.stage?'takeHint':'takePaper'):t(this.stage?'guideFine':'paperFine');
    $('gRows').replaceChildren(...s.actions.map((a,i)=>{
      const li=document.createElement('li');
      const b=document.createElement('button');
      b.innerHTML='<b></b><span></span>';
      b.firstChild.textContent=pad(i+1);
      b.lastChild.textContent=text(this.reversed?a.reverse:a.label);
      if (!s.activity && (a.demo || a.bench)) {
        const tag=document.createElement('small');
        tag.textContent=t(a.demo?'trial':'onBench');
        if (!a.demo) {
          tag.className='bench';
          tag.title=t('benchHint');
        }
        b.append(tag);
      }
      b.onclick=()=>this.jump(i,true);
      li.append(b);
      return li;
    }));
    this.routes.paint();
    if (this.number>=0) { this.caption(); this.cursor(); }
    if ($('gDirectory').open) this.results();
  }

  caption() {
    this.placeIllustration();
    const a=this.step.actions[this.number];
    const n=this.number;
    const result=this.complete;
    const kicker=result ? t('finished') : (this.reversed ? t('mirror')+'  ·  ' : '') + t('shotIndex',{n:n+1,all:this.n});
    $('gKicker').textContent=t(this.step.path?'path':this.step.packet?(this.step.taking?'toLoose':'fromLoose'):this.step.activity?'loopTag':this.change?'changeTag':this.step.taking?'takeOrder':this.mode)+'  /  '+kicker;
    $('gCue').textContent=text(result?this.step.title:this.reversed?a.reverse:a.label);
    $('gCue').title=$('gCue').textContent;
    $('gComplete').setAttribute('aria-pressed',String(result));
    const rows=$('gRows');
    for (let i=0;i<this.n;i++) {
      const row=rows.children[i];
      const current=i===n && !result;
      row.firstChild.setAttribute('aria-current',current?'step':'false');
      row.classList.toggle('past',i<n || result);
      if (current) {
        const y=row.offsetTop;
        if (y<rows.scrollTop || y+row.offsetHeight>rows.scrollTop+rows.clientHeight)
          rows.scrollTop=y-Math.max(0,(rows.clientHeight-row.offsetHeight)/2);
      }
    }
    const ids=result ? this.step.done : a.runs.flatMap(r=>r.moving);
    let first=code(ids[0]);
    if (this.stage) first+='  '+label(this.stage.parts.get(ids[0]).nodePart);
    $('gActive').textContent=result?t('count',{n:ids.length}):
      ids.length>6 ? t('movingGroup',{n:ids.length}) : first+(ids.length>1?' '+t('movingCount',{n:ids.length}):'');
    $('gOperation').textContent=result?t('finished'):t(motionType(this.guide,a));
    $('gOperation').classList.toggle('latched',!!a.locks&&!result);
    $('gPath').hidden=result || !a.access || !!this.step.activity;
    $('gSelection').hidden=true;
    if (this.stage?.selected) this.showSelection(this.stage.selected);
    this.partButtons();
    this.pairList();
    this.sections.link();
    this.updateControls();
  }

  partButtons() {
    const ids=this.complete ? this.step.done : partIds(this.step.actions[this.number],this.guide);
    const box=$('gParts');
    const entries=(this.expanded?ids:ids.slice(0,5)).map(id=>{
      const b=document.createElement('button');
      b.textContent=code(id);
      b.dataset.id=id;
      const part=this.stage?.parts.get(id)?.nodePart;
      b.title=part ? id+' · '+label(part) : id;
      press(b,id===this.stage?.selected);
      if (part) b.onclick=()=>this.pick(id);
      else b.disabled=true;
      return b;
    });
    if (ids.length>5) {
      const b=document.createElement('button');
      b.textContent=this.expanded?t('gFewer'):'+'+(ids.length-5);
      b.title=this.expanded?t('gFewer'):t('gMoreParts',{n:ids.length-5});
      b.onclick=()=>{this.expanded=!this.expanded; this.partButtons();};
      entries.push(b);
    }
    box.replaceChildren(...entries);
  }

  setPair(index) {
    if (!this.stage || this.complete) return;
    this.pause();
    const previous=this.stage.cutaway;
    this.stage.setMate(index);
    press($('gFit'),false);
    this.showSelection(null);
    this.partButtons();
    this.pairList();
    this.sections.link();
    if (previous && this.liveCut) this.setCut(true,previous.flip);
    else this.cursor();
  }

  revealCut() {
    if (matchMedia('(max-width:900px)').matches)
      $('stage').scrollIntoView({block:'nearest'});
  }

  setCut(on,flip=false) {
    if (!this.stage || (on && !this.liveCut)) return;
    this.pause();
    this.stage.setCut(on?this.liveCut:null,flip);
    press($('gFit'),false);
    this.showSelection(null);
    this.caption();
    this.cursor();
    if (on) this.revealCut();
  }

  pairList() {
    const a=this.step.actions[this.number];
    const pairs=a.mates || [];
    const on=!!this.stage?.pair;
    $('gMate').hidden=!this.stage || this.complete || !pairs.length;
    press($('gMate'),on);
    $('gPair').hidden=!on;
    this.liveCut=on && this.stage.v.stencil && jointSection(this.model.sections,a,this.stage.pair);
    const cut=!!this.stage?.cutaway;
    $('gUncut').hidden=!cut;
    $('gGhost').hidden=cut;
    $('gProgress').max=(cut?1:this.n)*1000;
    $('gTicks').style.setProperty('--segments',cut?1:this.n);
    if (!on) return;
    $('cutTools').hidden=!this.liveCut;
    $('gFlip').hidden=$('gTouch').hidden=$('gTravel').hidden=!cut;
    $('gPeak').hidden=!cut || !a.cycle;
    // These actions move the catch and the rigid secondary joint together.
    // At the second joint the peak refers to the catch in another section.
    this.syncCut=cut && a.cycle && ({belly:'pinSync',key:'latchSync'})[this.liveCut.family];
    $('gPeak').textContent=t(this.syncCut || 'livePeak');
    press($('gSlice'),cut);
    press($('gFlip'),this.stage.cutaway?.flip);
    const select=$('gMates');
    const order=p=>jointSection(this.model.sections,a,p)?.keys || [p.a,p.b];
    select.replaceChildren(...pairs.map((p,i)=>new Option(
      (i+1)+' / '+pairs.length+' · '+order(p).map(code).join(' ↔ '),i)));
    select.hidden=pairs.length===1;
    select.value=String(this.stage.mateIndex);
    const pair=this.stage.pair;
    const [blue,gold]=order(pair);
    for (const [id,key] of [['mateOne',blue],['mateTwo',gold]]) {
      $(id).textContent=code(key)+' · '+label(this.stage.parts.get(key).nodePart);
      $(id).title=key;
    }
    $('mateNote').textContent=t(this.syncCut?this.syncCut+'Hint':cut?'liveHint':pair.interface?'mateNote':'mateClear');
  }

  showSelection(id) {
    $('gSelection').hidden=!id;
    if (id) $('gSelection').textContent=id+'   ·   '+label(this.stage.parts.get(id).nodePart);
  }

  pick(id) {
    if (!this.stage) return;
    this.pause();
    const pair=this.stage.pair;
    if (pair && id!==pair.a && id!==pair.b) this.setPair(-1);
    const key=this.stage.selected===id?null:id;
    this.stage.tint(key);
    this.showSelection(key);
    this.partButtons();
  }

  jump(i,play=false) {
    this.pause();
    const at=this.reversed?1:0;
    this.seek(i,at);
    if (play && this.stage && !this.hands) this.toggle(true);
  }

  skip(direction) {
    this.pause();
    const i=this.number+direction;
    if (this.complete && direction<0) return this.jump(this.n-1);
    if (i>=this.n) return this.done();
    if (i<0) return this.jump(0);
    this.jump(i);
  }

  seek(i,p) {
    const change=this.number!==i || this.complete;
    this.number=i;
    this.p=p;
    this.complete=false;
    if (change) {
      this.expanded=false;
      this.stage?.show(this.step.actions[i],p,this.step.activity?this.step:null);
      this.caption();
    } else this.stage?.seek(p);
    this.cursor();
  }

  done() {
    this.pause();
    if (this.step.activity) return this.seek(this.n-1,1);
    this.number=this.n-1;
    this.p=1;
    this.complete=true;
    this.expanded=false;
    const end=this.step.taking && this.step.actions.at(-1);
    this.stage?.show({shown:this.step.done,pose:end?end.pose:this.step.pose,
      view:end?end.view:'front',runs:[],atEnd:end?end.runs:[]});
    this.caption();
    this.cursor();
  }

  cursor() {
    const cut=this.stage?.cutaway;
    const fraction=cut?this.p:(this.number+this.p)/this.n;
    const pos=$('gProgress');
    pos.value=Math.round(fraction*pos.max);
    pos.style.setProperty('--value',100*fraction+'%');
    const s=this.complete ? '100%' : Math.round(this.p*100)+'%';
    const action=this.step.actions[this.number], run=action.runs[0];
    const {u,squeeze,slope}=travel(this.p,action.cycle,run);
    const amount=run.start+(run.stop-run.start)*u;
    const angle=run.reading ? run.reading[0]+amount*run.reading[1] : amount;
    $('gTime').textContent=!this.complete&&run.unit==='deg' ? Math.round(angle)+'°' : s;
    if (!this.complete && action.locks) {
      const compress=this.reversed?slope<0:slope>0;
      const detail=cut && this.syncCut ? t(this.liveCut.family) :
        cut && squeeze>0 && Math.abs(slope)<1.e-9 ? t('holding') : squeeze>0 && slope!==0 ?
        t(compress?(motionType(this.guide,action)==='cup'?'gExpand':'gPress'):'gReturn') :
        t(motionType(this.guide,action));
      if ($('gOperation').textContent!==detail) $('gOperation').textContent=detail;
    }
    if (this.hands && !this.complete)
      $('gActive').textContent=t(this.p===(this.reversed?0:1)?'dragDone':'dragHint');
    if (cut) {
      const pair=this.stage.pair;
      const r=action.runs.find(r=>r.moving.includes(pair.a));
      const dist=Math.abs(r.start-r.stop)*(pair.at==='start'?u:1-u);
      const mm=(d,n)=>(d*this.model.scale).toFixed(n)+' mm';
      const d=r.unit==='deg'?dist.toFixed(1)+'°':mm(dist,2);
      const lock=this.stage.locks.find(j=>[pair.a,pair.b].includes(j.id) && [pair.a,pair.b].includes(j.mate))
        || (this.liveCut?.family==='detent' && this.stage.locks.find(j=>j.type==='detent'));
      const read=t('liveProgress',{d})+(lock?'  ·  '+t('liveBend',{d:mm(lock.press*squeeze,3)}):'');
      $('gTravel').textContent=read;
      if (!this.hands) {
        const compact=this.stage.v.width<610;
        $('gActive').textContent=compact?(lock?mm(lock.press*squeeze,3):d):read;
      }
    }
    pos.setAttribute('aria-valuetext',$('gKicker').textContent+' · '+s);
    $('gBefore').disabled=this.number===0&&this.p===0&&!this.complete;
    $('gAfter').disabled=this.complete || !!this.step.activity && this.number===this.n-1 && this.p===1;
  }

  setDirection(on) {
    const change=this.reversed!==!!on;
    this.reversed=!!on;
    if (change && this.number>=0) { this.translate(); this.cursor(); }
    press($('gReverse'),on);
    $('gKicker').classList.toggle('backwards',!!on);
    $('gPlay').classList.toggle('reversing',!!on);
    if (this.stage) {
      this.stage.reversed=this.reversed;
      this.stage.v.redraw();
    }
    this.updateControls();
  }

  updateControls() {
    const b=$('gPlay');
    b.querySelector('use').setAttribute('href',this.playing?'#pause':'#play');
    b.setAttribute('aria-pressed',String(!!this.playing));
    showText(b,this.playing?'pauseStep':this.complete?'replayStep':this.p?'resumeStep':'playStep');
    showText($('gReverse'),this.reversed?'gDirection':'reverse');
  }

  toggle(single=false) {
    if (this.playing) return this.pause();
    if (!this.stage) return;
    if (this.stage.cutaway) {
      if (this.p===(this.reversed?0:1)) this.seek(this.number,this.reversed?1:0);
      single=true;
    } else {
      if (this.reversed && ((this.number===0&&!this.p) || this.complete)) this.seek(this.n-1,1);
      if (!this.reversed && (this.complete || (this.number===this.n-1 && this.p===1))) this.seek(0,0);
    }
    this.playing=true;
    this.single=single;
    this.last=0;
    this.updateControls();
    this.frame=requestAnimationFrame(this.boundTick);
  }

  tick(now) {
    if (!this.playing) return;
    const dt=this.last?Math.min(180,now-this.last):0;
    this.last=now;
    const shot=this.step.actions[this.number];
    const time=shot.runs[0].unit==='deg'?2300:shot.locks?2250:1900;
    const p=this.p+(this.reversed?-1:1)*dt*this.rate/time;
    if (p>1 || p<0) {
      const next=this.number+(this.reversed?-1:1);
      this.seek(this.number,this.reversed?0:1);
      if (this.single || next<0) return this.pause();
      if (next===this.n) return this.done();
      this.seek(next,this.reversed?1:0);
      this.last=0;
    } else this.seek(this.number,p);
    this.frame=requestAnimationFrame(this.boundTick);
  }

  pause() {
    if (!this.playing) return;
    this.playing=false;
    cancelAnimationFrame(this.frame);
    this.updateControls();
  }

  directory(demos) {
    this.pause();
    this.demos=demos;
    $('gFind').value='';
    this.results();
    $('gDirectory').showModal();
    if (!matchMedia('(pointer:coarse)').matches) $('gFind').focus();
    if (!demos && !this.step.packet && this.index>1)
      $('gResults').querySelector('[aria-current=step]')?.scrollIntoView({block:'nearest'});
    else document.querySelector('.gBrowse').scrollTop=0;
  }

  results() {
    const query=$('gFind').value.trim().toLowerCase();
    $('gDirectoryTitle').textContent=t(this.mode)+'  ·  '+t(this.change?'changeOrder':this.demos?'demoIndex':this.taking?'takeActions':'stepIndex');
    const matches=fields=>fields.join(' ').toLowerCase().includes(query);
    const prep=[];
    if (!this.change && !this.taking && !this.demos) for (const s of this.guide.packets) {
      const terms=[t('fromLoose'),t('printFirst'),s.id,...s.title,...s.tip,...s.done,...s.done.map(code)];
      if (!matches([...terms,...s.actions.flatMap(a=>[...a.label,...a.reverse])])) continue;
      const b=document.createElement('button');
      b.dataset.prep=s.id;
      b.innerHTML='<small></small><span></span>';
      b.firstChild.textContent=t('packetCount',{id:s.id,n:s.done.length});
      b.lastChild.textContent=text(s.title);
      b.setAttribute('aria-current',String(s.packet===this.step.packet));
      b.onclick=()=>{
        $('gDirectory').close();
        this.select(this.steps.findIndex(o=>o.id===s.id),{packet:true});
      };
      prep.push(b);
    }
    $('gPreparations').hidden=!prep.length;
    $('gPackets').replaceChildren(...prep);
    const demos=[];
    if (this.demos) for (const s of this.loops) {
      const ids=s.actions.flatMap(a=>partIds(a,this.guide));
      if (!matches([s.id,...s.title,...s.tip,...ids,...ids.map(code)])) continue;
      const b=document.createElement('button');
      b.innerHTML='<svg><use href="#play"/></svg><span><small></small></span>';
      b.dataset.activity=s.activity;
      b.querySelector('small').textContent=s.id;
      b.lastChild.append(text(s.title));
      b.setAttribute('aria-current',String(s.activity===this.step.activity));
      b.onclick=()=>{
        $('gDirectory').close();
        this.select(s.index,{activity:s.activity});
        if (!this.hands) this.toggle();
      };
      demos.push(b);
    }
    $('gSequences').hidden=!demos.length;
    $('gActivities').replaceChildren(...demos);
    const list=[];
    this.steps.forEach((s,i)=>{
      const names=[s.id,...s.title,...s.tip,...s.add,...s.add.map(code)];
      for (const [j,a] of s.actions.entries()) {
        if (this.demos && !a.demo && !a.locks && !a.runs[0].center) continue;
        const ids=partIds(a,this.guide);
        const fields=[...names,...a.label,...a.reverse,...ids,...ids.map(code),t(motionType(this.guide,a))];
        if (!matches(fields)) continue;
        const b=document.createElement('button');
        b.innerHTML='<b></b><span></span><small></small>';
        b.firstChild.textContent=s.id;
        b.children[1].textContent=text(this.demos?a.label:s.title);
        b.lastChild.textContent=this.demos?t(motionType(this.guide,a)):pageText(s.pages);
        b.setAttribute('aria-current',i===this.index&&!this.step.packet&&(!this.demos||!this.step.activity && j===this.number)?'step':'false');
        b.onclick=()=>{
          $('gDirectory').close();
          this.select(i);
          if (this.demos) this.jump(j,true);
        };
        list.push(b);
        if (!this.demos) break;
      }
    });
    $('gResults').replaceChildren(...list);
    $('gPreparations').lastElementChild.hidden=!list.length;
    if (!list.length && !prep.length && !demos.length) $('gResults').textContent=t('gNoStep');
  }

  placePaper() {
    const aside=document.querySelector('aside');
    const panel=$('gPaperDock');
    // Wide screens have three columns. At laptop widths the scans share
    // the right column. On phones they sit directly below the 3D controls.
    if (this.inRail.matches) aside.prepend(panel);
    else aside.before(panel);
  }

  compare(on) {
    this.comparing=!!(on && this.stage);
    const panel=$('gPaperDock');
    press($('gCompare'),this.comparing);
    panel.hidden=!this.comparing;
    $('app').classList.toggle('comparing',this.comparing);
    const scroll=$('dockScroll');
    if (!this.comparing) {
      scroll.replaceChildren();
      return;
    }
    this.placePaper();
    pictures(scroll,this.images,text(this.step.title));
    this.paperRow=null;
    for (const img of scroll.children) img.onload=()=>this.placeIllustration(true);
    this.paperZoom=1;
    this.scale(0,true);
    this.paperLabels();
    scroll.scrollLeft=scroll.scrollTop=0;
    document.querySelector('aside').scrollTop=0;
  }

  placeIllustration(force=false) {
    if (!this.comparing || !this.follow || this.number<0) return;
    const box=$('dockScroll');
    const row=focusRow(this.step,this.number,this.complete);
    if (!force && row===this.paperRow) return;
    const images=[...box.children];
    if (!images.length || !images.every(img=>img.naturalWidth)) return;
    this.paperRow=row;
    const height=images.reduce((h,img)=>h+img.offsetHeight,0)+5*(images.length-1);
    box.scrollTop=Math.round(row*height-box.clientHeight/2);
  }

  paperLabels() {
    if (!this.comparing) return;
    $('dockCode').textContent=this.step.id;
    $('dockPages').textContent=pageText(this.step.pages);
    $('dockPrev').disabled=!this.index;
    showText($('dockNext'),this.step.packet?'inBook':this.index===this.steps.length-1?'firstStep':'nextStep');
    for (const [i,img] of [...$('dockScroll').children].entries())
      img.alt=text(this.step.title)+' · '+(i+1);
  }

  manual(tab='Step') {
    this.pause();
    $('kitFilter').value='';
    $('kitMissing').checked=false;
    this.source(tab);
    $('gManual').showModal();
  }

  source(tab) {
    const list=tab==='List', kit=tab==='Kit';
    for (const key of ['Step','Kit','List']) press($('gSource'+key),tab===key);
    $('gManualTitle').textContent=list && this.step.packet ? t('kitCheck')+' · '+text(this.step.title) : list||kit ?
      t(this.mode)+' · '+t(list?'kitCheck':'kitRead') : this.step.id+' · '+pageText(this.step.pages);
    $('gSourceFoot').hidden=$('gPhotos').hidden=$('gSmaller').hidden=$('gLarger').hidden=list;
    $('kitReview').hidden=!list;
    $('gPinPaper').hidden=tab!=='Step' || !this.stage;
    if (list) return this.kit.show();
    const sources=kit?this.model.photos[this.step.id[0]+'00']:this.images;
    pictures($('gPhotos'),sources,kit?t('kitRead'):text(this.step.title));
    this.zoom=1;
    this.scale(0);
    $('gPhotos').scrollTop=$('gPhotos').scrollLeft=0;
  }

  scale(by,paper=false) {
    const box=$(paper?'dockScroll':'gPhotos'), field=paper?'paperZoom':'zoom';
    const old=this[field], min=paper?1:.75;
    const current=this[field]=Math.max(min,Math.min(3,old+by));
    box.style.setProperty('--photoScale',100*current+'%');
    const ratio=current/old;
    box.scrollLeft=(box.scrollLeft+box.clientWidth/2)*ratio-box.clientWidth/2;
    box.scrollTop=(box.scrollTop+box.clientHeight/2)*ratio-box.clientHeight/2;
    $(paper?'dockMinus':'gSmaller').disabled=current<=min;
    $(paper?'dockPlus':'gLarger').disabled=current>=3;
  }
}
