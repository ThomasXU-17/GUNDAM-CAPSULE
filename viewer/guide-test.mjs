// Run on the packaged, self-contained file. No dev server or globals are used.
import assert from 'node:assert/strict';
import { join } from 'node:path';
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

const en = '[data-lang="en"]';
const zh = '[data-lang="zh-CN"]';
const chapters = ['Combined', 'Armor', 'Frame', 'Cockpit'];
const button = index => '#choices button:nth-child(' + (index + 1) + ')';
const pressed = (p, id) => p.getAttribute(id, 'aria-pressed');
async function scrub(p, n) {
  await p.locator('#gProgress').evaluate((e,x) => {
    e.value=x;
    e.dispatchEvent(new Event('input'));
  },n);
}

async function directory(p, term) {
  await p.click('#gIndex');
  await p.fill('#gFind',term);
  await p.locator('#gResults button').first().click();
  assert.equal(await p.textContent('#gCode'),term);
}

async function paper(p) {
  await p.click('#walk');
  await p.locator('#app.paperOnly').waitFor();
  assert.equal(await p.isVisible('#gPlay'),false);
  assert.ok(await p.isVisible('#paper img:first-child'));
  await p.locator('#paper img').first().evaluate(img => img.decode());
  await p.click('#gNext');
  assert.equal(await p.textContent('#gCode'),'F02');
  await p.click('#gOrder');
  assert.equal(await p.textContent('#gCode'),'F12');
  await p.click('#gOrder');
  assert.equal(await p.textContent('#gCode'),'F02');
  await p.click('#gCuts');
  await p.click('#cutBlock');
  assert.ok(await p.getAttribute('#cutHit','d'));
  await p.click('#cutGo');
  await p.click('#still');
  assert.equal(await pressed(p,'#still'),'true');
  console.log('PASS printed steps, images and joint sections without WebGL');
}

async function exercise(p, mode, sample) {
  return p.evaluate(async ({mode,sample}) => {
    const $ = id => document.getElementById(id);
    const press = id => $(id).click();
    const check = (pass,info) => {
      if (!pass) throw new Error(mode+' '+$('gCode').textContent+' '+info);
    };
    const {guide,sections,scale} = JSON.parse($('models').textContent)[mode];
    let motions=0, images=0;
    check($('gPrev').disabled,'first step');
    for (const [i,page] of guide.steps.entries()) {
      check($('gCode').textContent===page.id,'step navigation '+page.id);
      check($('gTitle').textContent===page.title[0] && $('gCheck').textContent===page.tip[0],'title and tip');
      check($('gRows').children.length===page.actions.length,'action count');
      check(Number($('gProgress').max)===page.actions.length*1000,'slider length');
      if (sample && i>0 && i<guide.steps.length-1) { press('gNext'); continue; }
      press('gScan');
      check($('gManual').open && $('gManualTitle').textContent.includes(page.id),'manual source');
      const sources = [...$('gPhotos').children];
      await Promise.all(sources.map(e=>e.decode()));
      check(sources.length && sources.every(e=>e.naturalHeight>80 && e.naturalWidth>280),'manual images');
      images+=sources.length;
      $('gManual').close();
      for (const [j,a] of page.actions.entries()) {
        const position = j*1000+475;
        $('gProgress').value=position;
        $('gProgress').dispatchEvent(new Event('input'));
        check($('gCue').textContent===a.label[0],a.label[0]);
        check($('gRows').children[j].firstChild.getAttribute('aria-current')==='step','highlight '+j);
        const row = $('gRows').children[j].getBoundingClientRect(), box=$('gRows').getBoundingClientRect();
        check(row.bottom<=box.bottom+2 && row.top>=box.top-2,'row outside list '+j);
        check($('gParts').firstChild.dataset.id===a.runs[0].moving[0],'numbered parts');
        check($('gTime').textContent && !/NaN|undefined/.test($('gTime').textContent),'live value');
        check($('gOperation').textContent && $('gActive').textContent,'motion label');
        check($('gPlay').getAttribute('aria-pressed')==='false','scrub should pause');
        check($('gMate').hidden===!a.mates.length,'alignment button');
        check($('gPath').hidden===!a.access,'path available');
        motions++;
      }
      press('gComplete');
      check($('gComplete').getAttribute('aria-pressed')==='true','result');
      check($('gActive').textContent.startsWith(page.done.length+' '),'assembled parts count');
      if (page.done.length>5) $('gParts').lastChild.click();
      check([...$('gParts').querySelectorAll('[data-id]')].map(b=>b.dataset.id).join()===page.done.join(),'assembled members');
      press('gNext');
    }
    check($('gCode').textContent===guide.steps[0].id,'return to first step');
    press('gCuts');
    const list=$('cutList');
    check(list.options.length===sections.length,'sections');
    let sensors=0,seatTabs=0;
    for (const opt of list.options) {
      list.value=opt.value;
      list.dispatchEvent(new Event('change'));
      const id=opt.textContent.slice(0,3);
      check(guide.steps.some(s=>s.id===id),'linked step');
      check(!$('cutToLive').hidden,'unlinked cutaway '+id);
      check($('cutFirst').getAttribute('d') && $('cutSecond').getAttribute('d'),'contour paths');
      check(!$('cutHit').getAttribute('d'),'rest');
      press('cutReady');
      const sensor=opt.textContent.includes('监视器升程限位');
      const mm=x=>'≈ '+(x*scale).toFixed(3)+' mm';
      const rise=.60;
      check($('cutProgress').value===(sensor?'20':'16') && !$('cutHit').getAttribute('d'),'release '+opt.textContent);
      if (sensor) {
        sensors++;
        check($('cutReading').textContent===mm(rise/2),'half sensor travel');
      }
      if (opt.textContent.includes('靠背方舌')) {
        seatTabs++;
        check($('cutReading').textContent==='29.0°','pilot tilt');
      }
      press('cutEnd');
      check($('cutProgress').value==='40' && !$('cutHit').getAttribute('d'),'withdrawal');
      press('cutBlock');
      const blocked=$('cutProgress').value;
      if (sensor) check(blocked==='40' && $('cutReading').textContent===mm(rise+.016),'sensor overtravel');
      check($('cutHit').getAttribute('d') && $('cutStatus').classList.contains('warn'),'blocked withdrawal');
      press('cutBlock');
      check($('cutProgress').value===blocked && !$('cutHit').getAttribute('d'),'same offset, released');
    }
    check(sensors===Number(mode==='Frame'||mode==='Combined'),'sensor cut count');
    check(seatTabs===Number(mode==='Cockpit'||mode==='Combined'),'seat tab cut count');
    $('gSection').close();
    press('gOrder');
    check($('gPrev').disabled && $('gOrder').getAttribute('aria-pressed')==='true','start teardown');
    let removed=0;
    for (const [i,page] of [...guide.steps].reverse().entries()) {
      check($('gCode').textContent===page.id,'teardown navigation '+page.id);
      const actions=[...$('gRows').children];
      check(actions.length && $('gTitle').textContent!==page.title[0], 'removal title');
      if (sample && i>0 && i<guide.steps.length-1) { press('gNext'); continue; }
      let prev=page.actions.length;
      for (const [j,li] of actions.entries()) {
        $('gProgress').value=j*1000+312;
        $('gProgress').dispatchEvent(new Event('input'));
        const label=$('gCue').textContent;
        const k=page.actions.slice(0,prev).findLastIndex(a=>a.reverse[0]===label);
        check(k>=0 && li.querySelector('span').textContent===label,'reverse caption '+label);
        check(!$('gRows').querySelector('small:not(.bench)'),'trial action in teardown');
        check($('gParts').firstChild.dataset.id===page.actions[k].runs[0].moving[0],'reverse part');
        prev=k;
        removed++;
      }
      press('gComplete');
      check($('gComplete').getAttribute('aria-pressed')==='true','end pose');
      check($('gActive').textContent.startsWith(page.actions[prev].shown.length+' '),'separated parts count');
      press('gNext');
    }
    press('gCuts');
    check($('cutList').options.length===sections.length,'teardown sections missing');
    sensors=seatTabs=0;
    for (const opt of list.options) {
      list.value=opt.value;
      list.dispatchEvent(new Event('change'));
      check(!$('cutToLive').hidden,'missing teardown cut '+opt.textContent);
      if (opt.textContent.includes('监视器升程限位')) sensors++;
      if (opt.textContent.includes('靠背方舌')) seatTabs++;
    }
    check(sensors===Number(mode==='Frame'||mode==='Combined'),'sensor cut count');
    check(seatTabs===Number(mode==='Cockpit'||mode==='Combined'),'seat tab cut count');
    $('gSection').close();
    press('gOrder');
    check($('gCode').textContent===guide.steps[0].id,'back to assembly');
    for (const panel of guide.packets) {
      press('gIndex');
      check($('gPackets').children.length===guide.packets.length,'packet directory');
      $('gPackets').querySelector('[data-prep="'+panel.id+'"]').click();
      check($('gCode').textContent===panel.id && $('gTitle').textContent===panel.title[0],'loose entry');
      for (const taking of [false,true]) {
        if (taking) press('gOrder');
        check($('gOrder').getAttribute('aria-pressed')===String(taking),'packet direction');
        check($('gRows').children.length===panel.actions.length,'packet action count');
        for (let i=0;i<panel.actions.length;i++) {
          const ref=taking?panel.actions.at(-i-1):panel.actions[i];
          const bar=$('gProgress');
          bar.value=i*1000+357;
          bar.dispatchEvent(new Event('input'));
          check($('gRows').children[i].textContent.includes((taking?ref.reverse:ref.label)[0]),'packet caption');
          check($('gMate').hidden===!ref.mates.length,'packet matching faces');
          check($('gParts').firstChild.dataset.id===ref.runs[0].moving[0],'packet moving part');
        }
        press('gPrep');
        const ids=[...$('kitItems').querySelectorAll('label')].map(e=>e.title).sort();
        check(ids.join()===panel.done.join(),'packet inventory');
        $('gManual').close();
        press('gComplete');
        check($('gActive').textContent.startsWith(panel.done.length+' '),'packet final pieces');
      }
      press('gNext');
      const original=guide.steps.find(s=>s.id===panel.id);
      check($('gCode').textContent===panel.id && $('gTitle').textContent===original.title[0],'packet exit');
    }
    press('gIndex');
    $('gResults').querySelector('button').click();
    check($('gCode').textContent===guide.steps[0].id,'start after packet test');
    return { steps:guide.steps.length, motions, images, cuts:sections.length, removed };
  }, {mode,sample});
}

// The 3D markers, the live cutting plane and the 2D sections use the same
// part order and colors as the published interface index.
async function fittingLinks(page) {
  const doc=readFileSync(new URL('../references/data/engineering/print/Fits.md',import.meta.url),'utf8');
  const rows=doc.split('\n').filter(row=>row.includes('#align/'));
  assert.equal(rows.length,100);
  const seen=new Set();
  for (const row of rows) {
    const cells=row.split('|').map(s=>s.trim());
    const [hash,step,action,pair]=cells[1].match(/#align\/([AFCM]\d+)\/(\d+)\/(\d+)/);
    const slice=hash.replace('#align/','#slice/');
    assert.ok(cells[1].includes('index.html'+slice+')'),hash);
    assert.ok(!seen.has(hash),hash);
    seen.add(hash);
    await page.evaluate(h=>new Promise(resolve=>{
      window.addEventListener('hashchange',()=>resolve(true),{once:true});
      location.hash=h;
    }),hash);
    await page.waitForFunction(()=>!document.getElementById('save').disabled);
    const [current,progress,index,markers,section]=await page.evaluate(()=>{
      const get=id=>document.getElementById(id);
      const result=[get('gCode').textContent,get('gProgress').value,get('gMates').value,
        [get('mateOne').title,get('mateTwo').title]];
      if (!get('gJoint').getClientRects().length) return result;
      get('gJoint').click();
      const dialog=get('gSection');
      if (dialog.open) result.push([get('cutA').textContent,get('cutB').textContent]);
      dialog.close();
      return result;
    });
    assert.equal(current,step,hash);
    assert.equal(progress,String((action-1)*1000),hash);
    assert.equal(index,String(pair-1),hash);
    assert.deepEqual(markers,cells.slice(3,5),hash);
    assert.deepEqual(section,cells.slice(3,5),hash);
    const detail=await page.evaluate(h=>new Promise(resolve=>{
      window.addEventListener('hashchange',()=>{
        const get=id=>document.getElementById(id);
        resolve([get('gSlice').getAttribute('aria-pressed'),get('gProgress').max,
          get('mateOne').title,get('mateTwo').title]);
      },{once:true});
      location.hash=h;
    }),slice);
    assert.deepEqual(detail,['true','1000',...cells.slice(3,5)],slice);
  }
  console.log('PASS',seen.size,'interfaces with matching align, section and live cutaway links');
}

async function partNavigation(open) {
  const p=await open();
  await p.click('#browse');
  await p.fill('#filter','Armor_01_L');
  await p.click('#rows button:first-child');
  if (await p.isVisible('#back')) await p.click('#back');
  assert.equal(await p.textContent('#partCode'),'Armor_01_L');
  const visit=p.locator('#partList li').filter({hasText:'M32.1'}).first();
  await p.click('#partGuide');
  await visit.locator('button').nth(1).click();
  assert.equal(await p.textContent('#gCode'),'M32');
  assert.equal(await pressed(p,'#gOrder'),'true');
  assert.match(await p.textContent('#gSelection'),/Armor_01_L/);
  await p.click('#live');
  assert.equal(await p.textContent('#partCode'),'Armor_01_L');
  await p.click('#partGuide');
  await visit.locator('button').last().click();
  assert.equal(await pressed(p,'#gOrder'),'false');
  assert.equal(await pressed(p,'#gMate'),'true');
  assert.equal(await p.textContent('#gCode'),'M32');
  assert.ok(await p.isVisible('#gSlice'));
  await p.click('#live');
  await p.click(en);
  await p.setViewportSize({width:360,height:780});
  await p.click('#partGuide');
  assert.match(await p.textContent('#partDialogTitle'),/Armor/);
  await p.locator('#partList li button').first().click();
  assert.equal(await p.textContent('#gCode'),'M25');
  assert.match(await p.textContent('#gSelection'),/Armor_01_L/);
  await p.click('#gSelection');
  await p.click('#partModes [data-kit="Armor"]');
  assert.equal(await pressed(p,'#partModes [data-kit="Armor"]'),'true');
  await p.locator('#partList li').filter({hasText:'A02.1'}).first().locator('button').first().click();
  await p.waitForFunction(()=>document.getElementById('gCode').textContent==='A02');
  assert.match(await p.textContent('#gSelection'),/Armor_01_L/);
  await p.click('#live');
  assert.equal(await p.textContent('#partCode'),'Armor_01_L');
  await p.close();
  console.log('PASS live part to inverse action, seated pair, loose-piece preparation and back');
}

export async function guideTest({open,ready,download,work,start,hosted,draft}) {
  if (!hosted) await partNavigation(open);
  const p=await open();
  await p.fill('#amount','31');
  await p.click('#walk');
  assert.equal(await pressed(p,'#walk'),'true');
  assert.equal(await p.textContent('#gCode'),'M01');
  assert.ok(await p.isVisible('#player'));
  assert.ok(!await p.isVisible('#heading'));
  await p.click('#gParts button:first-child');
  assert.ok(await p.isVisible('#gSelection'));
  await p.click('#gParts button:first-child');
  assert.ok(!await p.isVisible('#gSelection'));
  await p.click('#gFit');
  assert.equal(await pressed(p,'#gFit'),'true');
  await p.click('#gMarks');
  assert.equal(await pressed(p,'#gMarks'),'false');
  await p.click('#gMarks');
  await p.click('#gFit');
  await p.click('#gHome');
  await p.click('#gInventory');
  assert.equal(await p.locator('#kitItems .kitPiece').count(),126);
  assert.equal(await p.locator('#kitItems .kitPiece small').count(),11);
  await p.fill('#kitFilter','Armor_01_L');
  const visits=p.locator('#kitItems .kitPiece:visible button');
  assert.deepEqual(await visits.allTextContents(),['M25 ›','M32 ›']);
  await p.fill('#kitFilter','Armor_01_D');
  assert.deepEqual(await visits.allTextContents(),['M25 ›','M32 ›']);
  for (const [term,id] of [['左炮座薄框','Frame_08_Rim'],['right cannon surround','Frame_07_Rim']]) {
    await p.fill('#kitFilter',term);
    assert.equal(await p.locator('#kitItems .kitPiece:visible label').getAttribute('title'),id);
    assert.deepEqual(await visits.allTextContents(),['M29 ›','M30 ›']);
  }
  await visits.last().click();
  assert.equal(await p.textContent('#gCode'),'M30');
  assert.equal(await p.inputValue('#gProgress'),'3000');
  assert.match(await p.textContent('#gSelection'),/Frame_07_Rim/);
  await p.click('#gInventory');
  await p.fill('#kitFilter','A01_Arm_L');
  const link=p.locator('#kitItems .kitPiece:visible');
  assert.equal(await link.count(),1);
  await link.locator('input').check();
  assert.ok((await p.textContent('#kitCount')).includes('1 / 126'));
  await p.check('#kitMissing');
  assert.equal(await link.count(),0);
  await p.uncheck('#kitMissing');
  await p.click('#gSourceKit');
  assert.equal(await p.locator('#gPhotos img').count(),4);
  await p.locator('#gPhotos img').evaluateAll(images=>Promise.all(images.map(i=>i.decode())));
  await p.click('#gSourceStep');
  assert.equal(await p.locator('#gPhotos img').count(),1);
  await p.click('#gSourceList');
  await link.locator('button').click();
  assert.equal(await p.textContent('#gCode'),'M25');
  assert.ok((await p.textContent('#gSelection')).includes('Armor_01_Arm_L'));
  await directory(p,'M36');
  await scrub(p,2000);
  await p.click('#gHands');
  await p.click('#gGhost');
  assert.equal(await pressed(p,'#gGhost'),'true');
  await p.waitForSelector('#gHandle');
  const path=await p.evaluate(()=>{
    const e=document.querySelector('#guideVector path[data-trace]');
    const stage=document.getElementById('stage').getBoundingClientRect();
    return Array.from({length:9},(_,i)=>{
      const pt=e.getPointAtLength(e.getTotalLength()*i/8);
      return [pt.x+stage.left,pt.y+stage.top];
    });
  });
  await p.mouse.move(...path[0]);
  await p.mouse.down();
  for (const xy of path.slice(1)) await p.mouse.move(...xy);
  await p.mouse.up();
  assert.equal(await p.inputValue('#gProgress'),'3000');
  assert.equal(await p.getAttribute('#gHandle','aria-valuenow'),'100');
  await p.locator('#gHandle').press('Home');
  assert.equal(await p.inputValue('#gProgress'),'2000');
  await p.locator('#gHandle').press('ArrowRight');
  assert.equal(await p.inputValue('#gProgress'),'2040');
  await p.click('#gHands');
  await p.click('#gGhost');
  assert.ok(!await p.isVisible('#gHandle'));
  await scrub(p,2380);
  await p.click('#gJoint');
  assert.equal(await p.textContent('#cutA'),'Cockpit_02_A');
  await p.click('#cutPlay');
  await p.waitForFunction(()=>Number(document.getElementById('cutProgress').value)>1);
  await p.click('#cutGo');
  assert.equal(await p.textContent('#gCode'),'M36');
  await p.click('#gScan');
  await p.click('#gLarger');
  assert.equal(await p.locator('#gPhotos').evaluate(e=>e.style.getPropertyValue('--photoScale')),'125%');
  await p.keyboard.press('Escape');
  await p.click('#gSpeed');
  await p.click('#gSpeed');
  assert.equal(await p.textContent('#gSpeed'),'2×');
  await p.click('#gComplete');
  // M36 grew from six actions to 24. Check reverse playback at the actual
  // endpoint without waiting for a software renderer to replay 18 actions.
  const end = await p.evaluate(() => {
    const steps = JSON.parse(document.getElementById('models').textContent).Combined.guide.steps;
    return steps.find(s => s.id === 'M36').actions.length * 1000;
  });
  assert.equal(await p.getAttribute('#gProgress', 'max'), String(end));
  assert.equal(await p.inputValue('#gProgress'), String(end));
  await p.click('#gReverse');
  await p.waitForFunction(limit => Number(document.getElementById('gProgress').value) < limit, end - 20);
  await scrub(p,2380);
  assert.equal(await pressed(p,'#gReverse'),'true');
  const expected = await p.evaluate(()=>JSON.parse(document.getElementById('models').textContent).Combined.guide.steps.at(-1).actions[2].reverse);
  assert.equal(await p.textContent('#gCue'),expected[0]);
  await p.click(en);
  assert.equal(await p.textContent('#gCue'),expected[1]);
  await p.click('#still');
  assert.equal(await p.isVisible('#player'),false);
  await p.click('#walk');
  assert.equal(await p.inputValue('#gProgress'),'2380');
  assert.equal(await p.textContent('#gCue'),expected[1]);
  if (!hosted) {
    const saved=await download(p,'#save','Guide.html');
    const copy=await open(pathToFileURL(saved).href);
    assert.equal(await pressed(copy,'#walk'),'true');
    assert.equal(await pressed(copy,'#gPlay'),'false');
    assert.equal(await pressed(copy,'#gReverse'),'true');
    assert.equal(await copy.textContent('#gCode'),'M36');
    assert.equal(await copy.textContent('#gCue'),expected[1]);
    assert.equal(await copy.inputValue('#gProgress'),'2380');
    await copy.click('#gInventory');
    assert.equal(await copy.locator('#kitItems input:checked').count(),1);
    await copy.keyboard.press('Escape');
    await copy.click('#live');
    assert.equal(await copy.inputValue('#amount'),'31');
    await copy.close();
  }
  await p.click(zh);
  await p.click('#gDemos');
  const combinedLoops=['hatch','helmet','display','rail','rotor','brace','cheek','saddle','post','collar','optics'];
  assert.deepEqual((await p.locator('#gActivities button').evaluateAll(items=>items.map(b=>b.dataset.activity))).sort(),combinedLoops.sort());
  for (const name of combinedLoops) assert.ok(await p.locator('[data-activity="'+name+'"]').isVisible(),name);
  await p.click('[data-activity="hatch"]');
  assert.equal(await pressed(p,'#gPlay'),'true');
  assert.equal(await p.locator('#gRows li').count(),4);
  await scrub(p,1580);
  assert.equal(await p.textContent('#gCue'),'沿导轨前拉座舱，越过卡点到止挡');
  await p.click('#gReverse');
  await p.waitForFunction(()=>Number(document.getElementById('gProgress').value)<1570);
  await scrub(p,1400);
  await p.click('#gJoint');
  assert.equal(await p.textContent('#cutA'),'Cockpit_02_A');
  await p.keyboard.press('Escape');
  await p.click('#gComplete');
  assert.equal(await p.inputValue('#gProgress'),'2400');
  await p.click('#gHands');
  await p.click('#gDemos');
  await p.click('[data-activity="brace"]');
  assert.equal(await pressed(p,'#gPlay'),'false');
  await p.waitForSelector('#gHandle');
  assert.equal(await p.locator('#guideVector g path[data-trace]').count(),6);
  await scrub(p,250);
  await p.click('#still');
  await p.click('#walk');
  assert.equal(await p.inputValue('#gProgress'),'250');
  assert.equal(await p.locator('#gRows li').count(),2);
  await p.click('#gComplete');
  assert.equal(await p.textContent('#gCode'),'M16');
  assert.equal(await p.inputValue('#gProgress'),'11750');
  await p.click('#gHands');
  await p.click('#gDemos');
  await p.click('[data-activity="rotor"]');
  await p.waitForFunction(()=>document.getElementById('gPlay').getAttribute('aria-pressed')==='false');
  assert.equal(await p.inputValue('#gProgress'),'1000');
  assert.equal(await p.locator('#guideVector g path[data-trace]').count(),4);
  await p.click('#gPlay');
  assert.equal(await pressed(p,'#gPlay'),'true');
  await p.click('#gNext');
  await p.click('#gDemos');
  await p.fill('#gFind','Cockpit_02_A');
  await p.locator('#gResults button').last().click();
  await p.waitForFunction(()=>document.getElementById('gPlay').getAttribute('aria-pressed')==='true');
  await p.click('#gPlay');
  await p.click('#gAfter');
  await p.click('#gBefore');
  await directory(p,'M01');
  const totals={steps:0,motions:0,images:0,cuts:0,removed:0};
  for (const [index,mode] of chapters.entries()) {
    if (index) {
      await p.click(button(index));
      await ready(p);
      assert.equal(await pressed(p,'#walk'),'true');
    }
    const counts=await exercise(p,mode,hosted);
    for (const [k,n] of Object.entries(counts)) totals[k]+=n;
    console.log('PASS guide', mode, counts);
  }
  assert.equal(totals.steps,78);
  assert.equal(totals.cuts,102); // 100 cuts and two reused canopy bearings at M07–M08
  if (!hosted) {
    assert.equal(totals.motions,410);
    assert.equal(totals.removed,330);
  }
  await p.click('#live');
  assert.ok(await p.isVisible('#heading'));
  assert.equal(await p.getAttribute('#stage','class').then(c=>c?.includes('detailShot')||false),false);
  await p.close();
  if (hosted) return;
  const phone=await open(start,{viewport:{width:390,height:844},isMobile:true,hasTouch:true});
  await phone.tap('#walk');
  await phone.tap(button(3));
  await ready(phone);
  await phone.tap('#gNext');
  await phone.tap('#gNext');
  assert.equal(await phone.textContent('#gCode'),'C03');
  await phone.tap(en);
  await scrub(phone,5170);
  await phone.tap('#gCompare');
  await phone.waitForFunction(()=>document.getElementById('dockScroll').scrollTop>300);
  assert.equal(await phone.textContent('#dockCode'),'C03');
  const manualY=()=>phone.locator('#dockScroll').evaluate(el=>el.scrollTop);
  const secondHook=await manualY();
  await scrub(phone,4440);
  assert.ok((await manualY())<secondHook-20);
  await phone.tap('#dockFollow');
  const fixedY=await manualY();
  await scrub(phone,5170);
  assert.equal(await manualY(),fixedY);
  await phone.tap('#dockFollow');
  assert.equal(await manualY(),secondHook);
  await phone.tap('#dockPlus');
  assert.ok(await phone.locator('#dockScroll').evaluate(el=>el.scrollWidth>el.clientWidth));
  await phone.tap('#dockPrev');
  assert.equal(await phone.textContent('#gCode'),'C02');
  await phone.tap('#dockNext');
  assert.equal(await phone.textContent('#dockCode'),'C03');
  for (const width of [320,390,600,768,900,1024,1240,1241,1440,1920]) {
    await phone.setViewportSize({width,height:844});
    await phone.waitForFunction(()=>document.querySelector('aside').contains(document.getElementById('gPaperDock'))===(innerWidth>900 && innerWidth<=1240));
    assert.ok(await phone.evaluate(()=>{
      const box=id=>document.getElementById(id).getBoundingClientRect();
      const s=box('stage'), p=box('gPaperDock'), h=box('gCompare'), buttons=box('corners');
      return document.documentElement.scrollWidth<=innerWidth && p.width>245 && p.height>140
        && h.right<=buttons.left+1 && box('dockClose').right<=p.right+1
        && (p.left>=s.right-1 || p.top>=s.bottom-1);
    }),'manual dock at '+width+'px');
  }
  await phone.setViewportSize({width:390,height:844});
  await phone.tap('#dockClose');
  assert.equal(await pressed(phone,'#gCompare'),'false');
  await scrub(phone,5170);
  await phone.screenshot({path:join(work,'GuidePhone.png'),fullPage:true});
  await phone.tap('#gHands');
  await phone.tap('#gGhost');
  await phone.locator('#gHandle').press('End');
  assert.equal(await phone.inputValue('#gProgress'),'6000');
  await phone.tap('#gJoint');
  for (const width of [320,390,600,768,900,1024,1440]) {
    await phone.setViewportSize({width,height:800});
    assert.ok(await phone.evaluate(()=>{
      const cut=document.getElementById('gSection');
      const rect=id=>document.getElementById(id).getBoundingClientRect();
      return document.documentElement.scrollWidth<=innerWidth && cut.scrollWidth<=cut.clientWidth+1 &&
        rect('cutBlock').right<=innerWidth && rect('gReverse').right<=rect('gSpeed').left+1;
    }),'touch guide layout at '+width+'px');
  }
  await phone.setViewportSize({width:390,height:844});
  await phone.tap('#cutBlock');
  await phone.screenshot({path:join(work,'BlockedPinPhone.png')});
  await phone.tap('#cutGo');
  await phone.tap('#gDemos');
  await phone.tap('[data-activity="hooks"]');
  assert.equal(await phone.locator('#gRows li').count(),10);
  await scrub(phone,7540);
  await phone.tap('#gComplete');
  assert.equal(await phone.inputValue('#gProgress'),'5540');
  await phone.tap('#gDemos');
  await phone.tap('[data-activity="service"]');
  assert.equal(await phone.textContent('#gTime'),'90°');
  await scrub(phone,500);
  assert.equal(await phone.textContent('#gTime'),'100°');
  await phone.tap('#gJoint');
  assert.equal(await phone.textContent('#cutA'),'Cockpit_17_Door_L');
  await phone.tap('#cutToLive');
  assert.equal(await pressed(phone,'#gSlice'),'true');
  assert.equal(await phone.getAttribute('#mateOne','title'),'Cockpit_17_Door_L');
  await phone.tap('#gFlip');
  assert.equal(await pressed(phone,'#gFlip'),'true');
  assert.equal(await phone.isVisible('#gPeak'),false);
  await scrub(phone,400);
  assert.equal(await phone.inputValue('#gProgress'),'400');
  await phone.tap('#gUncut');
  assert.equal(await pressed(phone,'#gSlice'),'false');
  await phone.tap('#live');
  await phone.close();
  console.log('PASS touch guide layout, reverse captions, playback, step selection and offline resume');

  const linked=await open(start+'#install/M36/3');
  assert.equal(await linked.textContent('#gCode'),'M36');
  assert.equal(await linked.inputValue('#gProgress'),'2000');
  await linked.click('#gMate');
  assert.equal(await pressed(linked,'#gMate'),'true');
  assert.equal(await linked.locator('#gMates option').count(),2);
  assert.equal(await linked.getAttribute('#mateOne','title'),'Cockpit_02_A');
  assert.equal(await linked.getAttribute('#mateTwo','title'),'Cockpit_02_D');
  await linked.selectOption('#gMates','1');
  assert.equal(await linked.getAttribute('#mateTwo','title'),'Cockpit_02_C');
  await linked.click('#gJoint');
  assert.equal(await linked.textContent('#cutB'),'Cockpit_02_C');
  await linked.click('#cutGo');
  assert.equal(await linked.inputValue('#gMates'),'1');
  const alignedOnScreen=shouldTouch=>{
    const centre=id=>{
      const b=document.getElementById(id).getBoundingClientRect();
      return [b.x+b.width/2,b.y+b.height/2];
    };
    const [x,y]=centre('mateTip'),[u,v]=centre('mateSeat');
    return (Math.hypot(x-u,y-v)<2)===shouldTouch;
  };
  await linked.locator('#mateMarks').waitFor();
  await linked.waitForFunction(alignedOnScreen,true);
  await scrub(linked,2650);
  await linked.waitForFunction(alignedOnScreen,false);
  await linked.click('#gGhost');
  await linked.click('#gFit');
  assert.equal(await pressed(linked,'#gGhost'),'true');
  assert.equal(await pressed(linked,'#gFit'),'true');
  await linked.click('#gCompare');
  const aligned=await download(linked,'#save','Aligned.html');
  const replay=await open(pathToFileURL(aligned).href);
  assert.equal(await replay.inputValue('#gProgress'),'2650');
  assert.equal(await replay.inputValue('#gMates'),'1');
  assert.equal(await replay.textContent('#dockCode'),'M36');
  assert.equal(await pressed(replay,'#gCompare'),'true');
  assert.equal(await replay.getAttribute('#mateTwo','title'),'Cockpit_02_C');
  assert.equal(await pressed(replay,'#gGhost'),'true');
  await replay.close();
  const address=async hash=>linked.evaluate(h=>{ location.hash=h; },hash);
  await address('#align/M36/1/2');
  await linked.locator('#mateOne[title="Frame_15"]').waitFor();
  assert.equal(await linked.getAttribute('#mateTwo','title'),'Frame_08');
  await linked.click('#gJoint');
  assert.equal(await linked.textContent('#cutB'),'Frame_08');
  await linked.keyboard.press('Escape');
  assert.equal(await linked.inputValue('#gMates'),'1');
  assert.equal(await linked.inputValue('#gProgress'),'0');
  await address('#remove/M36');
  await linked.locator('#gOrder[aria-pressed="true"]').waitFor();
  assert.equal(await linked.isVisible('#gPair'),false);
  assert.equal(await linked.locator('#gRows li').count(),1);
  await address('#play/hooks');
  await linked.locator('#gCode').filter({hasText:'C03'}).waitFor();
  assert.equal(await linked.locator('#gRows li').count(),10);
  for (const [name,id,count] of [['pilot','C13',6],['sensor','F11',2],['optics','M24',2],['helmet','M36',18],['display','M36',20],['shells','A17',16]]) {
    await address('#play/'+name);
    await linked.locator('#gCode').filter({hasText:id}).waitFor();
    await linked.locator('#gProgress[max="'+count*1000+'"]').waitFor();
    assert.equal(await linked.locator('#gRows li').count(),count,name);
    assert.equal(await linked.getAttribute('#gProgress','max'),String(count*1000));
  }
  for (const [name,action] of [['helmet',10],['display',11],['shells',9]]) {
    await address('#play/'+name+'/'+action);
    await linked.waitForFunction(n=>Number(document.querySelector('#gProgress').value)===(n-1)*1000,action);
    assert.equal(await linked.textContent('#gTime'),'90°');
  }
  for (const [activity,step,part,english] of [
    ['helmet',3,'传感器','sensor'],['helmet',7,'左颊板','left cheek'],
    ['display',9,'右颊板','right cheek'],['shells',6,'左颊板','left cheek']
  ]) {
    await address('#play/'+activity+'/'+step);
    await linked.waitForFunction(n=>Number(document.querySelector('#gProgress').value)===(n-1)*1000,step);
    const cue=linked.locator('#gCue');
    await cue.filter({hasText:part}).waitFor();
    assert.match(await cue.textContent(),/16°/);
    await linked.click(en);
    await cue.filter({hasText:english}).waitFor();
    assert.match(await cue.textContent(),/at least 16°/);
    await linked.click(zh);
  }
  await address('#play/post');
  await linked.locator('#gCode').filter({hasText:'M03'}).waitFor();
  assert.equal(await linked.locator('#gRows li').count(),18);
  await address('#remove/M25');
  await linked.locator('#gCode').filter({hasText:'M25'}).waitFor();
  assert.equal(await linked.locator('#gRows li').count(),7);
  assert.equal(await linked.locator('#gRows small:not(.bench)').count(),0);
  for (const [id,shot,angle] of [['A11',2,8],['M26',7,70],['M27',3,35],['M32',5,90]]) {
    await address('#install/'+id+'/'+shot);
    await linked.locator('#gCode').filter({hasText:id}).waitFor();
    assert.equal(await linked.inputValue('#gProgress'),String((shot-1)*1000));
    assert.equal(await linked.textContent('#gTime'),angle+'°');
  }
  for (const [link,mobile,fixed] of [
    ['M11/2/2','Cockpit_29','Cockpit_07'],['M15/1/2','Cockpit_06','Frame_03_Neck'],
    ['M30/1/1','Frame_08_Rim','Frame_08'],['M30/4/1','Frame_07_Rim','Frame_07']
  ]) {
    await address('#align/'+link);
    await linked.locator('#mateOne[title="'+mobile+'"]').waitFor();
    assert.equal(await linked.getAttribute('#mateTwo','title'),fixed);
  }
  await address('#align/M08/1/2');
  await linked.locator('#mateOne[title="Cockpit_02_E"]').waitFor();
  await linked.click('#gJoint');
  assert.equal(await linked.textContent('#cutA'),'Cockpit_02_E');
  assert.equal(await linked.textContent('#cutB'),'Cockpit_02_D');
  await linked.keyboard.press('Escape');
  await address('#compare/C01/2');
  await linked.locator('#dockCode').filter({hasText:'C01'}).waitFor();
  assert.equal(await linked.inputValue('#gProgress'),'1000');
  assert.equal(await linked.locator('#dockScroll img').count(),2);
  await address('#manual/C06');
  await linked.locator('#gManual[open]').waitFor();
  assert.equal(await linked.textContent('#gCode'),'C06');
  await linked.click('#gPinPaper');
  assert.equal(await pressed(linked,'#gCompare'),'true');
  assert.equal(await linked.textContent('#dockCode'),'C06');
  await address('#cut/C06/1');
  await linked.locator('#gSection[open]').waitFor();
  assert.equal(await linked.textContent('#cutA'),'Cockpit_17_Door_L');
  await linked.click('#cutToLive');
  assert.equal(await pressed(linked,'#gSlice'),'true');
  await address('#slice/C09/1/2');
  await linked.locator('#mateTwo[title="Cockpit_17"]').waitFor();
  await linked.click('#gPeak');
  assert.equal(await linked.textContent('#gOperation'),'底板横销');
  assert.equal(await linked.textContent('#gPeak'),'上销让位');
  assert.match(await linked.textContent('#mateNote'),/盲孔/);
  const atCatch=await linked.inputValue('#gProgress');
  await linked.selectOption('#gMates','0');
  assert.equal(await linked.getAttribute('#mateTwo','title'),'Cockpit_08');
  assert.equal(await linked.inputValue('#gProgress'),atCatch);
  assert.equal(await linked.textContent('#gPeak'),'最大让位');
  assert.match(await linked.textContent('#gTravel'),/0\.215 mm/);
  await address('#slice/C09/3/2');
  await linked.locator('#mateTwo[title="Cockpit_02_C"]').waitFor();
  assert.equal(await linked.textContent('#gPeak'),'前扣让位');
  await address('#slice/M36/1/2');
  await linked.locator('#mateTwo[title="Frame_08"]').waitFor();
  assert.equal(await pressed(linked,'#gSlice'),'true');
  assert.equal(await linked.inputValue('#gProgress'),'1000');
  await linked.click('#gPeak');
  const mid=await linked.inputValue('#gProgress');
  assert.ok(+mid>0 && +mid<1000);
  // M36 peaks at 87% of the 0.0087 BU saddle pin displacement.
  assert.match(await linked.textContent('#gTravel'),/0\.156 mm/);
  await linked.click('#gFlip');
  await linked.click('#gHands');
  assert.equal(await pressed(linked,'#gFlip'),'true');
  await linked.locator('#gHandle').waitFor();
  await linked.locator('#gHandle').press('End');
  assert.equal(await linked.inputValue('#gProgress'),'1000');
  await linked.click('#gHands');
  await linked.click('#gPeak');
  await linked.click(en);
  assert.equal(await linked.textContent('#gOperation'),'Holding flex');
  const sectionFile=await download(linked,'#save','LiveSection.html');
  const cut=await open(pathToFileURL(sectionFile).href);
  assert.equal(await cut.inputValue('#gProgress'),mid);
  assert.equal(await pressed(cut,'#gFlip'),'true');
  assert.equal(await pressed(cut,'#gSlice'),'true');
  assert.equal(await cut.getAttribute('#mateTwo','title'),'Frame_08');
  await cut.click('#gTouch');
  assert.equal(await cut.inputValue('#gProgress'),'1000');
  assert.match(await cut.textContent('#gTravel'),/0\.000 mm/);
  await cut.click('#gPlay');
  await cut.waitForFunction(()=>document.getElementById('gPlay').getAttribute('aria-pressed')==='false');
  assert.equal(await cut.inputValue('#gProgress'),'1000');
  assert.equal(await pressed(cut,'#gSlice'),'true');
  await cut.click('#gUncut');
  assert.equal(await cut.textContent('#gCode'),'M36');
  assert.equal(await cut.getAttribute('#gProgress','max'),'24000');
  assert.equal(await cut.locator('#gRows li').count(),24);
  await cut.click('#live');
  assert.equal(await cut.isVisible('#mateMarks'),false);
  await cut.close();
  await linked.click(zh);
  await address('#prep/M25/4');
  await linked.locator('#gPrep.counting').waitFor();
  assert.equal(await linked.inputValue('#gProgress'),'3000');
  assert.equal(await linked.locator('#gRows li').count(),8);
  await linked.click('#gPrep');
  assert.equal(await linked.locator('#kitItems .kitPiece').count(),7);
  const right='#kitItems label[title="Armor_01_R"]';
  await linked.check(right+' input');
  await linked.click(right+' + button');
  assert.equal(await linked.inputValue('#gProgress'),'3000');
  await linked.click('#gMate');
  assert.equal(await linked.getAttribute('#mateOne','title'),'Armor_01_Arm_R');
  await linked.click('#gJoint');
  await linked.click('#cutToLive');
  assert.equal(await pressed(linked,'#gSlice'),'true');
  assert.equal(await linked.getAttribute('#mateTwo','title'),'Armor_01_R');
  await linked.click('#gPeak');
  const prepAt=await linked.inputValue('#gProgress');
  assert.equal(await linked.getAttribute('#gProgress','max'),'1000');
  assert.ok(+prepAt>0 && +prepAt<1000);
  const assemblyFile=await download(linked,'#save','Preparation.html');
  const packet=await open(pathToFileURL(assemblyFile).href);
  assert.equal(await packet.inputValue('#gProgress'),prepAt);
  assert.equal(await pressed(packet,'#gSlice'),'true');
  assert.equal(await packet.getAttribute('#mateOne','title'),'Armor_01_Arm_R');
  await packet.click('#gUncut');
  assert.equal(await packet.inputValue('#gProgress'),String(3000+Number(prepAt)));
  await packet.click('#gPrep');
  assert.equal(await packet.locator('#kitItems input:checked').count(),1);
  assert.ok(await packet.isChecked(right+' input'));
  await packet.keyboard.press('Escape');
  await packet.click('#gNext');
  assert.equal(await packet.textContent('#gCode'),'M25');
  await packet.click('#gInventory');
  assert.equal(await packet.locator('#kitItems .kitPiece').count(),126);
  assert.ok(await packet.isChecked(right+' input'));
  await packet.close();
  await address('#unpack/A02/2');
  await linked.locator('#gCode').filter({hasText:'A02'}).waitFor();
  assert.equal(await linked.inputValue('#gProgress'),'1000');
  assert.equal(await pressed(linked,'#gOrder'),'true');
  await linked.click('#gOrder');
  assert.equal(await pressed(linked,'#gOrder'),'false');
  assert.equal(await linked.inputValue('#gProgress'),'0');
  await linked.click('#gNext');
  assert.equal(await linked.textContent('#gCode'),'A02');
  assert.equal(await linked.locator('#gPrep.counting').count(),0);
  console.log('PASS loose kit, reversible packets and offline preparation with live cut and checklist');
  await address('#path/M26/3');
  await linked.locator('#gCode').filter({hasText:'M26'}).waitFor();
  assert.equal(await linked.getAttribute('#gProgress','max'),'2000');
  assert.match(await linked.textContent('#gCue'),/从下方托起/);
  assert.equal(await linked.isVisible('#gPath'),false);
  await scrub(linked,1310);
  assert.match(await linked.textContent('#gCue'),/对准面柱后槽/);
  await linked.click('#gComplete');
  assert.equal(await linked.inputValue('#gProgress'),'2310');
  await linked.click('#gPath');
  await scrub(linked,420);
  const pathSave=await download(linked,'#save','FullPath.html');
  const pathCopy=await open(pathToFileURL(pathSave).href);
  assert.equal(await pathCopy.inputValue('#gProgress'),'420');
  assert.equal(await pathCopy.getAttribute('#gProgress','max'),'2000');
  assert.match(await pathCopy.textContent('#gCue'),/从下方托起/);
  await pathCopy.close();
  await address('#prep/C01/8');
  await linked.locator('#gPrep.counting').waitFor();
  assert.equal(await linked.locator('#gRows li').count(),10);
  assert.equal(await linked.inputValue('#gProgress'),'7000');
  assert.match(await linked.textContent('#gCue'),/从正面送到/);
  await scrub(linked,8320);
  assert.match(await linked.textContent('#gCue'),/向下装回/);
  await address('#path/C01/2');
  await linked.locator('#gCode').filter({hasText:'C01'}).waitFor();
  assert.match(await linked.textContent('#gCue'),/向上提起/);
  await scrub(linked,1550);
  assert.match(await linked.textContent('#gCue'),/向前取出/);
  await linked.click('#gComplete');
  assert.equal(await linked.inputValue('#gProgress'),'2000');
  await address('#remove/C01/1');
  await linked.locator('#gOrder[aria-pressed="true"]').waitFor();
  await linked.click('#gPath');
  assert.match(await linked.textContent('#gCue'),/从正面送到/);
  await scrub(linked,1380);
  assert.match(await linked.textContent('#gCue'),/向下装回/);
  await linked.click('#gComplete');
  assert.equal(await linked.inputValue('#gProgress'),'380');
  await address('#path/F06/3');
  await linked.locator('#gCode').filter({hasText:'F06'}).waitFor();
  await scrub(linked,1230);
  await linked.click('#gMate');
  await linked.click('#gJoint');
  await linked.click('#cutToLive');
  assert.equal(await pressed(linked,'#gSlice'),'true');
  await linked.click('#gUncut');
  assert.equal(await linked.getAttribute('#gProgress','max'),'2000');
  assert.equal(await linked.inputValue('#gProgress'),'2000');
  console.log('PASS approach, withdrawal, offline mid-stroke resume and cutaway return');
  const conversion=async (hash,id)=>{
    await address(hash);
    await linked.locator('#gCode').filter({hasText:id}).waitFor();
    assert.ok(await linked.isVisible('#changeFlag'));
    assert.ok(!await linked.isVisible('#gDemos'));
  };
  await conversion('#merge/A01','A01');
  await linked.click('#gNext');
  await linked.locator('#gCode').filter({hasText:'F12'}).waitFor();
  assert.equal(await linked.textContent('#gCount'),'17 / 72');
  await linked.click('#gPrev');
  await linked.locator('#gCode').filter({hasText:'A01'}).waitFor();
  assert.equal(await linked.textContent('#gCount'),'16 / 72');
  await conversion('#merge/C06/4','C06');
  assert.equal(await linked.inputValue('#gProgress'),'3000');
  assert.match(await linked.textContent('#gCue'),/在手中合上/);
  await linked.click('#gChange');
  await linked.click('#changeGroups summary');
  const groups=linked.locator('#changeRows li');
  assert.equal(await groups.count(),18);
  assert.equal(await groups.filter({hasText:'炮座薄框'}).count(),2);
  for (const [id,term] of [['A01','左半架'],['A02','后架与侧甲']])
    assert.match(await groups.filter({hasText:id+'.'}).first().textContent(),new RegExp(term));
  await groups.filter({hasText:'反光箔'}).locator('button').last().click();
  await linked.locator('#gCode').filter({hasText:'M27'}).waitFor();
  assert.equal(await linked.inputValue('#gProgress'),'0');
  await conversion('#merge/A16/1','A16');
  await linked.click('#gMate');
  await linked.click('#gSlice');
  await linked.click('#gPeak');
  await linked.click('#gFlip');
  const peakAt=await linked.inputValue('#gProgress');
  assert.ok(+peakAt>0 && +peakAt<1000);
  const swap=await download(linked,'#save','Convert.html');
  const savedRoute=await open(pathToFileURL(swap).href);
  assert.equal(await savedRoute.inputValue('#gProgress'),peakAt);
  assert.equal(await savedRoute.textContent('#gCode'),'A16');
  assert.equal(await savedRoute.textContent('#gCount'),'02 / 72');
  assert.equal(await savedRoute.getAttribute('#mateOne','title'),'Armor_31');
  for (const id of ['#gChange','#gFlip','#gSlice']) assert.equal(await pressed(savedRoute,id),'true');
  await savedRoute.click('#gUncut');
  await savedRoute.click('#gOrder');
  assert.equal(await pressed(savedRoute,'#gOrder'),'true');
  assert.ok(!await savedRoute.isVisible('#changeFlag'));
  assert.equal(await savedRoute.inputValue('#gProgress'),peakAt);
  await savedRoute.close();
  await conversion('#split','M36');
  await linked.click(en);
  assert.match(await linked.textContent('#changeFlag'),/Dismantle bust/);
  await linked.click('#changeFlag');
  assert.equal(await pressed(linked,'#splitWay'),'true');
  await linked.click('#changeStages button[data-mode="Armor"]');
  await linked.locator('#gCode').filter({hasText:'A01'}).waitFor();
  assert.equal(await linked.textContent('#gCount'),'57 / 72');
  await linked.click(zh);
  await linked.click('#gOrder');
  assert.equal(await pressed(linked,'#gOrder'),'false');
  console.log('PASS conversion in both directions, booklet boundaries and offline flipped snap inspection');
  if (!draft) await fittingLinks(linked);
  await linked.close();
  console.log('PASS guide, surface pairs with offline resume, teardown, manual, activity and section fragments');
}

export { paper };
