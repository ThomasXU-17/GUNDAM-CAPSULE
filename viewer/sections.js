import { t } from './i18n.js';

const $ = id => document.getElementById(id);
const code = id => id[0]+id.slice(id.indexOf('_')+1);
const pathMatches = (cut, shot) => shot.runs.some(r=>cut.paths.includes(r.path));
const samePair = (cut, p) => cut.keys.includes(p.a) && cut.keys.includes(p.b);

export class Sections {
  constructor(guide) {
    this.guide=guide;
    this.dialog=$('gSection');
    $('gCuts').onclick=$('gJoint').onclick=()=>this.open();
    this.dialog.onclose=()=>this.pause();
    this.dialog.onclick=e=>{
      if (e.target!==this.dialog) return;
      const r=this.dialog.getBoundingClientRect();
      if(e.clientX<r.left || e.clientX>r.right || e.clientY<r.top || e.clientY>r.bottom) this.dialog.close();
    };
    $('cutList').onchange=()=>this.choose(Number($('cutList').value));
    $('cutProgress').oninput=()=>this.seek(Number($('cutProgress').value));
    $('cutStart').onclick=()=>this.seek(0);
    $('cutReady').onclick=()=>this.seek(this.cut.family==='sensorStop'?20:16);
    $('cutEnd').onclick=()=>this.seek(40);
    $('cutPlay').onclick=()=>this.play();
    $('cutBlock').onclick=()=>{
      this.pause();
      this.paint(this.cut.blocked.index, this.compare===1?2:1);
    };
    $('cutToLive').onclick=()=>{
      const g=this.guide;
      const {install,index,action,pair,progress,packet,unpack,path}=this.live;
      this.dialog.close();
      if (install) g.useOrder(false);
      g.select(index,{action,pair,progress,slice:true,packet,unpack,path});
    };
    $('cutGo').onclick=()=>{
      const keepPair=!!this.guide.stage?.pair;
      this.dialog.close();
      if (this.install) this.guide.useOrder(false);
      this.guide.select(this.step,{packet:this.packet,unpack:this.unpack,path:this.path});
      this.guide.jump(this.action);
      if (keepPair) {
        const mates=this.guide.step.actions[this.action].mates;
        const pair=mates.findIndex(m=>samePair(this.cut,m));
        if (pair>=0) this.guide.setPair(pair);
      }
    };
  }

  link() {
    const guide=this.guide, s=guide.step;
    const shot=s.actions[guide.number];
    const match=c=>s.actions.some(a=>pathMatches(c,a));
    const pair=guide.stage?.pair;
    const candidates=pair ? guide.model.sections.filter(c=>samePair(c,pair)) : guide.model.sections;
    const direct=candidates.find(c=>!guide.complete && pathMatches(c,shot));
    this.preferred=direct || candidates.find(match);
    $('gJoint').hidden=!this.preferred;
    $('gJoint').querySelector('span').textContent=t(direct?'seeJoint':'stepJoint');
  }

  open() {
    this.guide.pause();
    const options=this.guide.model.sections.map(cut=>{
      const g=this.guide;
      const has=s=>s.actions.some(a=>pathMatches(cut,a));
      // A service demo may have been skipped in the shorter teardown.
      const install=(g.taking || g.change) && !g.steps.some(has);
      const pages=install ? g.guide.steps : g.steps;
      const packet=!!(g.step.packet && has(g.step));
      const path=g.step.path && has(g.step)?g.step.path:undefined;
      const onPage=packet || !!path || has(g.step) && pages.some(s=>s.id===g.step.id && has(s));
      const step=onPage ? pages.findIndex(s=>s.id===g.step.id) : pages.findIndex(has);
      if (step<0) throw new Error('No guide shot for '+cut.paths[0]);
      const s=(packet || path)?g.step:pages[step];
      const original=!path && g.step.sequence?.[g.number];
      const current=!original ? g.number : s.change ? s.actions.findIndex(a=>a.origin===Math.abs(original)-1) : s.taking ?
        s.actions.findIndex(a=>a.origin===Math.abs(original)-1) : Math.abs(original)-1;
      const action=onPage && s.actions[current] && pathMatches(cut,s.actions[current]) ?
        current : s.actions.findIndex(a=>pathMatches(cut,a));
      const label=(packet?t(s.taking?'toLoose':'fromLoose')+' · ':install?t('buildOrder')+' · ':'')+s.id;
      return { cut, step, action, install, path, packet, unpack:packet && !!s.taking, key:label+'  ·  '+t(cut.family)+'  ·  '+cut.keys.map(code).join(' ↔ ') };
    }).sort((a,b)=>a.step-b.step||a.action-b.action);
    this.options=options;
    $('cutList').replaceChildren(...options.map((r,i)=>new Option(r.key,i)));
    this.choose(Math.max(0,options.findIndex(r=>r.cut===this.preferred)));
    this.dialog.showModal();
  }

  // Some sections contain multiple paths. The first path in the table
  // need not be the one that brings these two particular parts together.
  liveTarget() {
    const g=this.guide, cut=this.cut;
    if (!g.stage?.v.stencil) return;
    const find=(pages,install)=>{
      const order=pages.map((s,i)=>i);
      order.sort((a,b)=>Number(b===this.step)-Number(a===this.step));
      for (const index of order) {
        const actions=pages[index].actions;
        const shots=actions.map((a,i)=>i);
        if (index===this.step)
          shots.sort((a,b)=>Number(b===this.action)-Number(a===this.action));
        for (const action of shots) {
          const shot=actions[action];
          if (!pathMatches(cut,shot)) continue;
          const pair=shot.mates.findIndex(m=>samePair(cut,m));
          if (pair<0) continue;
          const progress=shot.mates[pair].at==='start'?0:1;
          return {index,action,pair,install,progress};
        }
      }
    };
    if (this.packet || this.path) {
      const local=find([g.step],false);
      if (local) {
        const shot=g.step.actions[g.number];
        const pair=pathMatches(cut,shot)?shot.mates.findIndex(m=>samePair(cut,m)):-1;
        if (pair>=0) Object.assign(local,{action:g.number,pair,progress:shot.mates[pair].at==='start'?0:1});
        return {...local,index:g.index,path:this.path,packet:this.packet,unpack:this.unpack};
      }
    }
    return find(g.steps,false) || (g.taking || g.change) && find(g.guide.steps,true);
  }

  choose(index) {
    const {cut,step,action,key}=this.options[index];
    this.path=this.options[index].path;
    this.packet=this.options[index].packet;
    this.unpack=this.options[index].unpack;
    this.install=this.options[index].install;
    this.step=step;
    this.action=action;
    this.cut=cut;
    this.live=this.liveTarget();
    $('cutToLive').hidden=!this.live;
    this.factor=this.guide.model.scale;
    $('cutList').value=String(index);
    $('cutLabel').textContent=key;
    $('cutMeasure').textContent=t('cutSpan',{n:(cut.width*this.factor).toFixed(1)});
    $('cutA').textContent=cut.keys[0];
    $('cutB').textContent=cut.keys[1];
    $('cutReady').textContent=t(({key:'alignFlats',sensorStop:'sensorHalf',seatTab:'seatReady',hook:'hookReady',gate:'gateReady',belly:'bellyReady'})[cut.family] || 'cutReady');
    this.seek(0);
  }

  seek(i) {
    this.pause();
    this.paint(i);
  }

  paint(i, compare=0) {
    const c=this.cut, travelStop=c.family==='sensorStop';
    this.position=i;
    this.compare=compare;
    $('cutProgress').value=String(i);
    const [a,b,overlap]=compare===1?c.blocked.pose:c.frames[i];
    $('cutFirst').setAttribute('d',c.contours[a]);
    $('cutSecond').setAttribute('d',c.contours[b]);
    $('cutHit').setAttribute('d',c.contours[overlap]||'');
    $('cutBlock').setAttribute('aria-pressed',String(compare===1));
    $('cutBlock').firstElementChild.textContent=t(travelStop?(compare===1?'sensorRaised':'sensorBeyond'):compare===1?'cutFree':'cutBlock');
    $('cutStatus').classList.toggle('warn',compare===1);
    const [fraction,distance]=c.values[i];
    const seat=c.family==='seatTab', keyed=seat || c.family==='key', rotating=keyed && i<=16;
    const arc=c.family==='pin' && c.paths.includes('close canopy');
    const mm=v=>'≈ '+(v*this.factor).toFixed(3)+' mm';
    const hook=c.family==='hook', gate=c.family==='gate', belly=c.family==='belly';
    let status='cutOffset', reading=arc?distance.toFixed(1)+'°':mm(distance);
    if (rotating) {
      status='cutAngle';
      reading=(fraction*c.sweep).toFixed(1)+'°';
    } else if ((gate || belly) && i<=16) {
      status=belly?'bellySlide':'gateSlide';
      reading=mm(c.sweep*fraction);
    } else if (hook && i<=16) {
      status=i<=8?'hookLift':i<=12?'hookLeft':'hookRight';
      reading=i<=8?mm(c.initial*fraction*2):((i-(i<=12?8:12))*c.sweep/4).toFixed(2)+'°';
    }
    $('cutStatus').textContent=t(travelStop?(compare===1?'sensorBeyond':'sensorOffset'):compare===1?'cutBlocked':i===0?'cutStart':status);
    $('cutNote').textContent=t(travelStop?(compare===1?'sensorWrong':'sensorTip'):compare===1?'cutWrong':compare===2?'cutSafe':seat?'seatTip':gate?'gateTip':belly?'bellyTip':hook?'hookTip':'cutTip');
    $('cutReading').textContent=travelStop && compare===1?mm(c.travel+c.sweep):reading;
    $('cutFlex').hidden=travelStop || keyed || gate || hook || belly;
    if (!$('cutFlex').hidden) {
      $('cutPart').textContent=t(({cup:'cutCup',pin:'cutPin',detent:'cutLatch'})[c.family]);
      $('cutBend').textContent=mm(compare===1?0:fraction*c.sweep);
    }
    this.playLabel();
  }

  playLabel() {
    const b=$('cutPlay');
    b.querySelector('use').setAttribute('href',this.running?'#pause':'#play');
    const stop=this.cut.family==='sensorStop';
    b.lastElementChild.textContent=t(this.running?'pauseStep':stop?(this.position===40?'sensorLower':'sensorLift'):this.position===40?'cutFit':'cutLift');
  }

  play() {
    if (this.running) return this.pause();
    const reverse=this.position===40;
    this.running=true;
    this.playLabel();
    const tick=()=>{
      this.paint(this.position+(reverse?-1:1));
      if (this.position===0 || this.position===40) this.pause();
      else this.timer=setTimeout(tick,this.position===16 && this.cut.family!=='sensorStop'?620:76);
    };
    tick();
  }

  pause() {
    this.running=false;
    clearTimeout(this.timer);
    this.playLabel();
  }
}
