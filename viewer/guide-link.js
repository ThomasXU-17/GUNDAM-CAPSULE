// A local fragment points into the guide bundled in this file. Never fetch
// scripts, models or images named by an external link.
import { routeCursor } from './changeover.js';
import { activities } from './activities.js';
import { jointSection } from './cutaway.js';
import { teardown } from './teardown.js';

export function destination(fragment,models) {
  if (!fragment || models.Local) return;
  const change=/^#(merge|split)(?:\/([MAFC]\d{2})(?:\/([1-9]\d?))?)?$/.exec(fragment);
  if (change) return routeCursor(change[1],models,change[2],Number(change[3] || 1));
  const prep=/^#(prep|unpack)\/([MAFC]\d{2})(?:\/([1-9]\d?))?$/.exec(fragment);
  if (prep) {
    for (const [mode,{guide}] of Object.entries(models)) {
      const sheet=guide.packets?.find(p=>p.id===prep[2]);
      if (!sheet) continue;
      const action=Number(prep[3]||1)-1;
      if (!sheet.actions[action]) return;
      const step=guide.steps.findIndex(s=>s.id===sheet.id);
      return {mode,walk:true,cursor:{step,action,packet:true,unpack:prep[1]==='unpack'}};
    }
    return;
  }
  const route=/^#path\/([MAFC]\d{2})\/([1-9]\d?)$/.exec(fragment);
  if (route) {
    for (const [mode,{guide}] of Object.entries(models)) {
      const step=guide.steps.findIndex(s=>s.id===route[1]);
      if (step<0) continue;
      const path=Number(route[2]);
      if (guide.steps[step].actions[path-1]?.access)
        return {mode,walk:true,cursor:{step,path}};
    }
    return;
  }
  const trial=/^#play\/([a-z]+)(?:\/([1-9]\d?))?$/.exec(fragment);
  const page=/^#(install|remove|manual|cut|align|slice|compare)\/([MAFC]\d{2})(?:\/([1-9]\d?)(?:\/([1-9]\d?))?)?$/.exec(fragment);
  if (!page && !trial) return;
  for (const [mode,model] of Object.entries(models)) {
    const pages=model.guide.steps;
    if (trial) {
      const entry=activities(pages).find(s=>s.activity===trial[1]);
      // A numbered link pauses at the start of the selected move.
      // Use the activity's own numbering, as its shots may skip or reverse.
      if (entry) {
        const action=Number(trial[2]||1)-1;
        if (!entry.actions[action]) return;
        return {mode,walk:true,cursor:{step:entry.index,activity:entry.activity,action}};
      }
      continue;
    }
    if (!pages.some(p=>p.id===page[2])) continue;
    const taking=page[1]==='remove', steps=taking?teardown(pages):pages;
    const step=steps.findIndex(s=>s.id===page[2]);
    const action=Number(page[3]||1)-1;
    const item=steps[step].actions[action];
    const slice=page[1]==='slice';
    if (!item || (page[4] && page[1]!=='align' && !slice)) return;
    if (page[1]==='align' || slice) {
      const pair=Number(page[4]||1)-1;
      const m=item.mates?.[pair];
      if (!m || (slice && !jointSection(model.sections,item,m))) return;
      if (slice) return {mode,walk:true,cursor:{step,action,pair,slice,progress:m.at==='start'?0:1}};
      return {mode,walk:true,cursor:{step,action,pair}};
    }
    if (page[1]==='cut' && !model.sections.some(c=>item.runs.some(r=>c.paths.includes(r.path)))) return;
    return {mode,walk:true,cursor:{step,action,taking,compare:page[1]==='compare'},panel:page[1]};
  }
}
