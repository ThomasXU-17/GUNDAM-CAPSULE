// Reading order for taking an assembled kit back to the initial subassemblies.
// Original step IDs, parts, manual crops, poses, travel and spring laws survive.
import copy from '../configs/guide_notes.json' with {type:'json'};
const {titles,tips}=copy;
// Closed inspection cycles (including both re-seating strokes on A06).
// Endpoint equivalence is checked in kinematic-test.mjs.
export const bypass=copy.bypass;

export const invertAction=a=>({...a,label:a.reverse,reverse:a.label,
  mates:a.mates?.map(m=>({...m,at:m.at==='start'?'stop':'start'})),
  runs:a.runs.map(r=>({...r,start:r.stop,stop:r.start}))});

// Preparations have no trial-only shots. Undo every operation, starting with
// the exact packet handed off to the printed booklet.
export function packetPage(page,unpack) {
  if (!unpack) return page;
  return {...page,taking:true,pose:page.loose,actions:[...page.actions].reverse().map(invertAction)};
}

export function teardown(steps) {
  return [...steps].reverse().map(s=>{
    const skip=bypass[s.id] || [];
    const actions=[];
    for (let i=s.actions.length;i>0;i--) {
      if (!skip.some(([lo,hi])=>lo<=i && i<=hi))
        actions.push({...invertAction(s.actions[i-1]),origin:i-1});
    }
    if (!titles[s.id] || !actions.length) throw new Error('Missing teardown '+s.id);
    const tip=tips[s.id] || copy.defaultTip.text;
    return {...s,actions,title:titles[s.id],tip,taking:true,done:actions.at(-1).shown};
  });
}
