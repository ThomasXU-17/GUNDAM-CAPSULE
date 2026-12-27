"""Build references/data/observations/video/index.html for file:// use. Python standard library only.

Run python scripts/video_index.py after updating the CSV files. Frames remain
in their relative paths so the page can be moved with the references folder.
"""
import csv
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

if __package__:
    from .video_query import card_notes
else:
    from video_query import card_notes


ROOT = Path(__file__).resolve().parents[3]
VIDEO = ROOT / "references/data/observations/video"
MANUALS = {
    "A": "01_外甲.pdf", "F": "02_内构.pdf",
    "C": "03_核心战机驾驶舱.pdf", "M": "04_合体方法.pdf",
}


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            yield {k: (v or "").strip() for k, v in row.items() if k}


def by_file(path):
    records = {}
    for row in rows(path):
        key = row["file"]
        if not key or key in records:
            raise ValueError(f"{path.name}: missing or duplicate file {key!r}")
        records[key] = row
    return records


def card_numbers(text):
    """Retest.csv uses both individual cards and short inclusive ranges."""
    for group in re.finditer(r"K(\d+)(?:\s*[-–—~～至]\s*K?(\d+))?", text, re.I):
        start = int(group[1])
        yield from range(start, int(group[2] or start) + 1)


def data(folder=VIDEO):
    frames = by_file(folder / "Frames.csv")
    if not frames:
        raise ValueError("No images in Frames.csv")
    details = folder / "Details.csv"
    annotations = by_file(details) if details.exists() else {}
    steps = folder.parents[1] / "engineering/assembly/Steps.csv"
    manual = {}
    if steps.exists():
        for row in rows(steps):
            step = row["step"]
            pages = row["pages"]
            page = re.search(r"\d+", pages)
            if step[:1] in MANUALS and page:
                manual[step] = [MANUALS[step[0]], pages, page[0], row["label"]]

    images = []
    originals = (folder.parents[1] / "originals/videos").resolve()
    for name, row in frames.items():
        path = (originals / name).resolve()
        if not path.is_relative_to(originals) or not path.is_file():
            raise ValueError(f"Missing or invalid local frame {name!r}")
        link = row.get("source_url", "")
        if link and urlsplit(link).scheme not in ("http", "https"):
            raise ValueError(f"Invalid source link for {name!r}")
        note = annotations.get(name, {})
        images.append(dict(
            file="../../originals/videos/" + name, card=row["card"], topic=row["topic"], source=row["source"],
            author=row["author"], url=link, time=row["time_mm_ss_mmm"],
            frame=row["frame_0based"], caption=row["caption"], group=row["state"],
            state=note.get("state") or row["state"], steps=row["related_steps"].split(),
            related=row["related_part_ids"].split(), focus=note.get("focus_ids", "").split(),
            reference=note.get("reference_ids", "").split(),
            **{key: note[key] for key in ("view", "action", "evidence", "issue") if note.get(key)},
        ))

    images.sort(key=lambda r: (int(r["card"][1:]), r["source"], int(r["frame"])))
    tests = []
    for row in rows(folder / "Retest.csv"):
        tests.append(dict({key: value for key, value in row.items() if value},
                          groups=list(card_numbers(row["cards"]))))
    return dict(images=images, tests=tests, manual=manual, details=details.exists(),
                guide=card_notes(folder.parents[1] / "archive/docs/VideoMechanisms.md"))


def build(folder=VIDEO):
    records = data(folder)
    # Keep user-supplied captions as data even if they contain HTML end tags.
    payload = json.dumps(records, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    page = PAGE.replace("__RECORDS__", payload)
    target = folder / "index.html"
    target.write_text(page, encoding="utf-8", newline="\n")
    print(f"{target.name}: {len(records['images'])} frames, "
          f"{len(records['tests'])} retest rows, Details.csv={records['details']}")


PAGE = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer">
<title>RX-78-2 · 实拍查图</title>
<style>
:root{--ink:#172b36;--sub:#536974;--paper:#f4f6f6;--line:#d7dfe2;--sea:#007365;--mint:#e3f3ee;--gold:#ffc657;--mono:Consolas,monospace}
*{box-sizing:border-box}
body{margin:0;color:var(--ink);background:var(--paper);font:14px/1.56 system-ui,"Microsoft YaHei",sans-serif}
button,select,input{font:inherit;color:inherit;border:1px solid var(--line);border-radius:7px;background:white;padding:7px 10px;min-width:0}
button,select,summary{cursor:pointer}
button:hover,a:hover{color:var(--sea);border-color:var(--sea)}
button:disabled{opacity:.35;cursor:default}
:focus-visible{outline:3px solid #d78c06;outline-offset:2px}
a{color:var(--sea);text-underline-offset:3px}
a,button{touch-action:manipulation}
h1,h2,h3,p,figure,dl{margin:0}
header{background:#122b38;color:white}
.wrap{max-width:1740px;margin:auto;padding-inline:clamp(14px,2.2vw,38px)}
.bar,.row,nav,.brand,.tools{display:flex;align-items:center;gap:12px}
.bar,.row{justify-content:space-between}
.bar{padding-block:16px}
.brand svg{width:38px;flex:none}
.brand b{display:block;font:600 11px var(--mono);letter-spacing:2px;color:var(--gold)}
h1{font-size:20px;line-height:1.45}
nav{gap:20px;font-size:13px;white-space:nowrap}
nav a{color:#e8f3f5;text-decoration:none}
nav a:hover,nav button:hover{color:var(--gold)}
nav button{background:none;border-color:#57717d;padding:5px 10px}
.filterbox{background:white;border-bottom:1px solid var(--line)}
form{display:grid;grid-template-columns:1.4fr 1.28fr .95fr .82fr .8fr 1.1fr 1fr auto;align-items:end;gap:10px;padding-block:14px}
label{display:grid;gap:4px;min-width:0;font-size:12px;color:var(--sub);font-weight:600}
select,input{width:100%;font-weight:400;font-size:14px;color:var(--ink);height:39px;padding-inline:8px}
input[type=search]{font-family:inherit}
#part{font-family:var(--mono)}
#reset{height:39px;color:var(--sea);font-weight:600}
.helper{display:flex;gap:16px;flex-wrap:wrap;justify-content:space-between;color:var(--sub);font-size:12px;padding-bottom:12px}
.layout{display:grid;grid-template-columns:clamp(248px,21vw,335px) minmax(0,1fr);align-items:start;gap:22px;padding-block:22px}
.mobile{display:none}
#index,.inspector,.review{border:1px solid var(--line);border-radius:12px;background:white;overflow:hidden;min-width:0}
#index{position:sticky;top:12px}
#list{max-height:calc(100dvh - 110px);overflow:auto;scrollbar-width:thin;overscroll-behavior:contain}
.count{font-weight:650;padding:13px 15px;border-bottom:1px solid var(--line)}
.group{padding:12px 12px 6px;display:flex;gap:7px;align-items:baseline;font-size:12px;background:#fafbfb;font-weight:650;line-height:1.5}
.group b,.badge,#position,.num,.key{font-family:var(--mono)}
.group b{color:var(--sea)}
.hit{display:grid;grid-template-columns:80px minmax(0,1fr);align-items:center;text-align:left;gap:10px;width:100%;border:0;border-left:4px solid transparent;padding:9px 10px;border-radius:0}
.hit:hover{background:#f1f8f6}
.hit[aria-current]{border-left-color:var(--sea);background:var(--mint)}
.hit span{font-weight:600;line-height:1.35;font-size:13px}
.hit small{display:block;margin-top:5px;font:12px var(--mono);color:var(--sub)}
.hit img{display:block;width:80px;height:54px;border-radius:5px;object-fit:cover;background:var(--paper)}
article{min-width:0}
.titlebar{margin:2px 0 15px}
.badge{background:var(--sea);color:white;border-radius:5px;padding:4px 8px;font-size:14px;white-space:nowrap}
h2{font-size:clamp(18px,1.55vw,24px);line-height:1.35}
.tools{gap:6px;flex-shrink:0}
#position{font-size:13px;white-space:nowrap;color:var(--sub);margin-right:6px}
.tools button{width:38px;height:36px;padding:0;font-size:20px;line-height:1}
.content{display:grid;grid-template-columns:minmax(0,1fr) clamp(282px,23vw,400px);gap:20px;align-items:start}
.preview{min-width:0}
.scene{display:grid;place-items:center;background:#111f28;border-radius:11px;overflow:hidden}
.scene img{display:block;width:100%;height:clamp(290px,30vw,575px);object-fit:contain;cursor:zoom-in}
figcaption{padding:13px 1px 10px}
h3{font-size:17px;line-height:1.45}
.caption{align-items:baseline;flex-wrap:wrap;gap:6px}
.src{font-size:12px;color:var(--sub);display:flex;gap:6px 15px;flex-wrap:wrap;margin-top:6px}
.src strong{color:var(--ink);font-size:14px}
.src a{text-decoration:none}
.striphead{font-size:12px;color:var(--sub);margin:7px 0}
#strip{display:flex;gap:7px;overflow-x:auto;padding:2px 0 9px;scrollbar-width:thin}
.neighbor{width:clamp(92px,7.6vw,123px);flex:none;padding:3px;line-height:1.2;font-size:11px;color:var(--sub)}
.neighbor img{width:100%;height:60px;display:block;object-fit:cover;border-radius:4px;margin-bottom:4px}
.neighbor.context:not([aria-current]){border:1px dashed var(--sub);color:var(--sub)}
.neighbor[aria-current]{background:var(--sea);color:white;border-color:var(--sea)}
#return{color:var(--sea);padding:5px 8px;font-size:12px}
.links,.chips{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.links a,.key{display:inline-block;max-width:100%;font-size:13px;background:white;padding:4px 7px;border:1px solid var(--line);text-decoration:none;border-radius:5px;line-height:1.35;overflow-wrap:anywhere}
.links a:hover,.key:hover,.key[aria-pressed=true]{border-color:var(--sea);background:var(--mint)}
.inspector>section,.inspector>details{padding:14px 16px;overflow-wrap:anywhere}
.inspector>*+*{border-top:1px solid #e6ebed}
.tag{border-radius:5px;background:var(--mint);color:#005a50;font-size:12px;padding:3px 8px;display:inline-block;font-weight:600}
.muted,.hint{font-size:12px;color:var(--sub)}
.hint{padding-top:7px}
.issue{background:#fff7e6}
.issue strong{color:#8e5404}
.legend{display:block;font-size:12px;letter-spacing:.04em;color:var(--sub);font-weight:650;margin-bottom:6px}
.inspector p+p,.inspector .chips+.legend{margin-top:10px}
.inspector .file{font-size:12px;overflow-wrap:anywhere}
.detail{margin:9px 0 0}
summary{font-weight:650}
details[open] summary{margin-bottom:9px}
.review{margin-top:18px;padding:13px 16px}
.review summary{color:var(--ink)}
#instructions p{margin:12px 0 4px;line-height:1.72;font-size:14px}
#instructions strong{color:var(--ink);display:block}
.test{padding-top:12px;margin-top:12px;border-top:1px solid var(--line)}
.test .row{align-items:start;gap:8px}
.test .tag{flex:none}
.test dl{display:grid;grid-template-columns:minmax(80px,auto) minmax(0,1fr);gap:4px 12px;font-size:13px;margin-top:8px}
dt{color:var(--sub)}
dd{margin:0;overflow-wrap:anywhere}
.empty{text-align:center;margin-block:50px;color:var(--sub)}
.empty button{margin-top:15px}
footer{padding-block:15px 28px;font-size:12px;color:var(--sub);display:flex;gap:12px;flex-wrap:wrap;border-top:1px solid var(--line)}
[hidden]{display:none!important}
@media(max-width:1170px){
 form{grid-template-columns:1.4fr 1.35fr 1fr 1fr 1fr 1fr 1fr auto;gap:6px}
 .layout,.content{gap:14px}
 .content{grid-template-columns:minmax(0,1fr) 265px}
 .wrap{padding-inline:14px}
 .hit{grid-template-columns:64px minmax(0,1fr);gap:7px}
 .hit img{width:64px;height:48px}
 .key{font-size:12px}
}
@media(max-width:1040px){
 form{grid-template-columns:1.25fr 1.2fr 1fr 1fr;gap:8px}
 .content{display:block}
 .inspector{margin-top:10px}
 .scene img{height:clamp(255px,39vw,440px)}
 .helper{gap:5px}
}
@media(max-width:740px){
 .mobile{display:block}
 .wide{display:none}
 .layout{display:block;padding-block:14px}
 .bar{padding-block:12px}
 .brand,.bar,nav{gap:8px}
 .brand svg{width:29px}
 .brand b{font-size:9px}
 h1{font-size:17px}
 nav{font-size:12px}
 nav button{padding:4px 7px}
 .mobilebar{display:flex;padding-block:10px;gap:8px;align-items:center;justify-content:space-between}
 .mobilebar button{font-size:13px;padding:7px 10px}
 .mobilebar #showList{background:var(--sea);color:white}
 form{display:none;grid-template-columns:1fr 1fr;padding-top:2px}
 #filters.expanded form{display:grid}
 #filters:not(.expanded) .helper{display:none}
 #index{display:none;position:static;margin-bottom:16px}
 #index.expanded{display:block}
 #list{max-height:48vh}
 .titlebar{gap:7px;flex-wrap:wrap;margin-bottom:10px}
 .titlebar>.row{gap:8px}
 .tools{margin-left:auto}
 .badge{font-size:13px}
 .scene img{height:clamp(215px,62vw,395px)}
 .src{gap:6px 11px}
 input,select{font-size:16px}
 .test dl{grid-template-columns:75px minmax(0,1fr)}
}
</style>
</head>
<body>
<header><div class="wrap bar">
 <div class="brand">
  <svg viewBox="0 0 40 40" fill="none" stroke="#ffc657" stroke-width="2.7" aria-hidden="true">
   <path d="M4 15V5h11m10 0h11v10m0 10v10H25M15 35H4V25"/>
   <path d="M10 20h20M20 10v20" opacity=".5"/><circle cx="20" cy="20" r="6"/>
  </svg>
  <div><b>RX-78-2</b><h1 id="title"></h1></div>
 </div>
 <nav><a href="../../archive/docs/VideoMechanisms.pdf" target="_blank" rel="noopener" id="atlas"></a>
 <a class="wide" href="../../originals/manuals/README.md" target="_blank" rel="noopener" id="manual"></a>
 <button id="lang" type="button">English</button></nav>
</div></header>
<div class="filterbox" id="filters"><div class="wrap">
 <div class="mobile mobilebar"><button id="showFilters" aria-expanded="false"></button><button id="showList" aria-expanded="false"></button></div>
 <form id="form" autocomplete="off">
  <label><span id="qLabel"></span><input id="q" type="search"></label>
  <label><span id="partLabel"></span><input id="part" type="search" list="choices" spellcheck="false" placeholder="A02_B"></label>
  <label><span id="roleLabel"></span><select id="role"></select></label>
  <label><span id="stepLabel"></span><select id="step"></select></label>
  <label><span id="sourceLabel"></span><select id="source"></select></label>
  <label><span id="cardLabel"></span><select id="card"></select></label>
  <label><span id="stateLabel"></span><select id="state"></select></label>
  <button type="button" id="reset"></button>
  <datalist id="choices"></datalist>
 </form>
 <div class="helper"><span id="tip"></span><span id="coverage"></span></div>
</div></div>
<main class="layout wrap">
 <aside id="index"><div class="count" id="count" aria-live="polite"></div><div id="list"></div></aside>
 <article id="detail">
  <div class="row titlebar">
   <div class="row"><span class="badge" id="tag"></span><h2 id="topic"></h2></div>
   <div class="tools"><button id="return" hidden style="width:auto"></button><span id="position"></span><button id="prev">←</button><button id="next">→</button></div>
  </div>
  <div class="content">
   <div class="preview">
    <figure>
     <a class="scene" id="full" target="_blank" rel="noopener"><img id="frame" alt=""></a>
     <figcaption>
      <div class="row caption"><h3 id="caption"></h3><a id="original" target="_blank" rel="noopener"></a></div>
      <div class="src" id="credit"></div>
     </figcaption>
    </figure>
    <div class="row striphead"><strong id="neighbors"></strong><span class="wide" id="keys"></span></div>
    <div id="strip"></div>
    <div class="links" id="links"></div>
   </div>
   <aside class="inspector" id="facts"></aside>
  </div>
  <details class="review" id="guide" open><summary id="guideTitle"></summary><div id="instructions"></div></details>
  <details class="review" id="review"><summary id="reviewTitle"></summary><div id="tests"></div></details>
 </article>
 <section class="empty" id="empty" hidden><h2 id="noMatch"></h2><p id="suggestion"></p><button id="clear"></button></section>
</main>
<footer class="wrap" id="footer"></footer>
<script id="data" type="application/json">__RECORDS__</script>
<script>
'use strict';
const db=JSON.parse(document.getElementById('data').textContent);
const $=id=>document.getElementById(id);
const all=db.images, names=['q','part','role','step','source','card','state'];
const roles=['focus','reference','related'];
const unique=a=>[...new Set(a.filter(Boolean))];
const natural=(a,b)=>a.localeCompare(b,'en',{numeric:true});
const short=id=>id.replace(/^Armor_/i,'A').replace(/^Cockpit_/i,'C').replace(/^Frame_/i,'F');
const upper=s=>s.trim().toUpperCase();
const entry=(tag,text,cls)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e};
function link(name,url){
 const a=entry('a',name);a.href=url;a.target='_blank';a.rel='noopener noreferrer';return a;
}
function button(text,cls,fn){
 const b=entry('button',text,cls);b.type='button';b.onclick=fn;return b;
}
const keys=unique(all.flatMap(r=>roles.flatMap(k=>r[k]))).sort(natural);
const steps=unique(all.flatMap(r=>r.steps)).sort(natural);
const sources=unique(all.map(r=>r.source)).sort(natural);
const cards=unique(all.map(r=>r.card)).sort(natural);
const states=unique(all.flatMap(r=>[r.group,r.state]));
const indexText=all.map(r=>[r.card,r.topic,r.group,r.state,r.source,r.time,r.frame,r.author,r.caption,
 r.action,r.view,r.evidence,r.issue,r.file,...r.steps,...roles.flatMap(k=>r[k].flatMap(id=>[id,short(id)]))].join(' ').toLowerCase());
const initial=new URLSearchParams(location.hash.slice(1));
let en=false,selected=null,neighbor=null,result=[],at=0;
const tr=(zh,english)=>en?english:zh;
function options(id,values){
 const select=$(id),old=select.value;
 select.replaceChildren(new Option(tr('全部','All'),''));
 for(const x of values){
  const [value,label]=Array.isArray(x)?x:[x,x];
  select.add(new Option(label,value));
 }
 select.value=old;
}
function labels(){
 document.documentElement.lang=en?'en':'zh-CN';
 const text={
  title:['实拍查图','Frame finder'],atlas:['图册 PDF','Atlas PDF'],manual:['说明书目录','Manuals'],
  lang:['English','中文'],qLabel:['关键词','Keywords'],partLabel:['零件编号','Part ID'],roleLabel:['关联范围','Part role'],
  stepLabel:['装配步骤','Step'],sourceLabel:['视频来源','Source'],cardLabel:['图组','Group'],stateLabel:['装配状态','State'],
  reset:['清空筛选','Reset'],clear:['清空筛选','Reset filters'],noMatch:['没有符合条件的图片','No matching frames'],
  suggestion:['请检查编号后缀，或减少筛选条件。','Check the suffix or remove a filter.'],
  tip:['A11 包括同号子件。Armor_11 和 A11_Ram 精确匹配。装配步骤请单独选择。','A11 includes all suffixes. Armor_11 and A11_Ram are exact. Select steps separately.'],
  original:['查看原图 ↗','Original ↗'],keys:['← → 切换检索结果','← → Browse results'],
  return:['返回匹配帧','Back to match'],
 };
 for(const [id,pair] of Object.entries(text))$(id).textContent=tr(...pair);
 document.title='RX-78-2 · '+$('title').textContent;
 $('q').placeholder=tr('侧甲、开盖、缝隙…','Search Chinese notes…');
 $('part').title=$('tip').textContent;
 $('prev').title=tr('上一张','Previous frame');$('next').title=tr('下一张','Next frame');
 for(const id of ['prev','next'])$(id).setAttribute('aria-label',$(id).title);
 options('role', [['focus',tr('关注','Focus')],['reference',tr('参照','Reference')],['related',tr('整组','Group')]] );
 options('source',sources.map(s=>[s,s+' · '+all.find(r=>r.source===s).author]));
 options('step',steps);
 options('card',cards.map(c=>[c,c+' · '+all.find(r=>r.card===c).topic]));
 options('state',states);
 const groupIds=unique(keys.map(x=>short(x).split('_')[0]));
 $('choices').replaceChildren(...groupIds.map(x=>new Option(tr('同号全部','All instances'),x)),
  ...keys.map(x=>new Option(short(x),x)));
 $('coverage').textContent=db.details?
  tr('整组关联仅供追溯，画面可能只显示部分零件。','Group IDs may include parts outside the frame. Notes remain in Chinese.'):
  tr('尚无逐帧标注，当前仅可查询整组关联。','Frame annotations unavailable. Only group IDs can match.');
 $('footer').replaceChildren(entry('span',tr('原始记录','Source data')),link('Frames.csv','Frames.csv'));
 if(db.details)$('footer').append(link('Details.csv','Details.csv'));
 $('footer').append(link('Retest.csv','Retest.csv'),link(tr('实拍对照','Video notes'),'../../archive/docs/VideoMechanisms.md'),
  link(tr('零件编号图','Parts index'),'../../archive/docs/Parts_Index.png'));
}
function matchPart(id,p){
 p=p.replace(/^([ACF])(\d)(?=_|$)/,(_,family,n)=>family+'0'+n);
 const key=upper(id),alias=upper(short(id));
 if(/^[ACF]\d{2}$/.test(p))return alias===p||alias.startsWith(p+'_');
 return key===p||alias===p;
}
function update(context=null){
 const [q,part,role,step,source,card,state]=names.map(k=>$(k).value.trim());
 const terms=q.toLowerCase().split(/\s+/).filter(Boolean);
 const p=upper(part),scope=role?[role]:roles;
 result=all.filter((r,i)=>
  (!step||r.steps.includes(step))&&(!source||r.source===source)&&(!card||r.card===card)&&
  (!state||state===r.group||state===r.state)&&terms.every(t=>indexText[i].includes(t))&&
  (!(p||role)||scope.some(k=>r[k].some(id=>!p||matchPart(id,p)))));
 $('detail').hidden=!result.length;
 $('empty').hidden=!!result.length;
 $('count').textContent=tr('匹配 '+result.length+' / '+all.length+' 张',result.length+' / '+all.length+' frames');
 $('showList').textContent=tr('结果列表','Matches')+' · '+result.length;
 const filters=names.filter(k=>$(k).value).length;
 $('showFilters').textContent=tr('筛选','Filters')+(filters?' · '+filters:'');
 const list=$('list');
 list.replaceChildren();
 let group='';
 for(const [i,r] of result.entries()){
  if(group!==r.card){
   group=r.card;
   const h=entry('div',undefined,'group');
   h.append(entry('b',group),entry('span',r.topic));list.append(h);
  }
  const b=button('','hit',()=>{show(i);toggle('showList','index',false)});
  const s=entry('span',r.caption);s.append(entry('small',r.source+' · '+r.time));
  b.append(thumbnail(r),s);list.append(b);
 }
 show(Math.max(0,result.findIndex(r=>r.file===selected)),context);
}
function thumbnail(r){
 const img=entry('img');img.alt='';img.loading='lazy';img.src=r.file;return img;
}
function saveHash(){
 const p=new URLSearchParams();
 for(const key of names)if($(key).value)p.set(key,$(key).value);
 if(selected)p.set('file',selected);
 if(neighbor)p.set('neighbor',neighbor);
 if(en)p.set('lang','en');
 try{history.replaceState(null,'',p.size?'#'+p:'#')}catch{}
}
function mark(container,i,horizontal=false){
 const old=container.querySelector('[aria-current]');
 if(old)old.removeAttribute('aria-current');
 const b=container.querySelectorAll('button')[i];if(!b)return;
 b.setAttribute('aria-current','true');
 const bb=b.getBoundingClientRect(),cb=container.getBoundingClientRect();
 if(horizontal){
  if(bb.left<cb.left||bb.right>cb.right)container.scrollLeft+=(bb.left+bb.right-cb.left-cb.right)/2;
 }else if(bb.top<cb.top||bb.bottom>cb.bottom)container.scrollTop+=(bb.top+bb.bottom-cb.top-cb.bottom)/2;
}
function show(i,context=null){
 if(!result.length){selected=neighbor=null;saveHash();return}
 if(i<0||i>=result.length)return;
 const match=result[i];at=i;selected=match.file;
 const neighbors=all.filter(x=>x.card===match.card&&x.source===match.source);
 const r=neighbors.find(x=>x.file===context&&!result.includes(x))||match;
 neighbor=r===match?null:r.file;
 $('return').hidden=!neighbor;
 mark($('list'),i);
 $('prev').disabled=!i;$('next').disabled=i===result.length-1;
 $('tag').textContent=r.card;$('topic').textContent=r.topic;
 $('position').textContent=neighbor?tr('邻帧','Context'):(i+1)+' / '+result.length;
 $('full').href=$('original').href=$('frame').src=r.file;
 $('frame').alt=r.caption;$('caption').textContent=r.caption;
 $('credit').replaceChildren(entry('strong',r.source+' · '+r.time,'num'),
  entry('span','#'+r.frame+tr('（从 0 起）',' (0-based)'),'num'),entry('span',r.author));
 if(r.url)$('credit').append(link(tr('原视频 ↗ 需联网','Video ↗ online'),r.url));
 $('neighbors').textContent=tr('同组同源','Same group and video')+
  (neighbors.some(x=>!result.includes(x))?tr(' · 虚线为筛选外邻帧',' · Dashed frames are outside the filter'):'');
 const strip=$('strip');strip.replaceChildren();
 for(const x of neighbors){
  const hit=result.indexOf(x);
  const b=button('',hit<0?'neighbor num context':'neighbor num',()=>hit<0?show(i,x.file):show(hit));
  b.title=x.caption;b.append(thumbnail(x),x.time);strip.append(b);
 }
 mark(strip,neighbors.indexOf(r),true);
 const page=Number(r.card.slice(1))+1;
 $('links').replaceChildren(link(tr('图册 · 第 '+page+' 页','Atlas · p. '+page),'../../archive/docs/VideoMechanisms.pdf#page='+page));
 for(const s of r.steps){
  const m=db.manual[s];if(!m)continue;
  const a=link(s+tr(' · 页 ',' · p. ')+m[1],'../../originals/manuals/'+m[0]+'#page='+m[2]);
  a.title=m[3];$('links').append(a);
 }
 inspect(r);review(r);saveHash();
}
function inspect(r){
 const facts=$('facts'),groupOpen=$('related')?.open;
 facts.replaceChildren();
 const section=()=>{const e=entry('section');facts.append(e);return e};
 const desc=section();
 desc.append(entry('span',unique([r.group,r.state]).join(' · '),'tag'));
 for(const [k,zh,eng] of [['action','动作','Action'],['view','视角','View'],['evidence','可见依据','Evidence'],['issue','复核点','Check']]){
  if(!r[k])continue;
  const p=entry('p',undefined,'detail');p.append(entry('strong',tr(zh,eng)+'  ','legend'),r[k]);
  if(k==='issue'){const note=section();note.className='issue';note.append(p)}
  else desc.append(p);
 }
 const chipList=ids=>{
  const area=entry('div',undefined,'chips');
  for(const id of ids){
   const b=button(id,'key',()=>{$('part').value=$('part').value===id?'':id;$('role').value='';update()});
   b.title=short(id)+' · '+tr('筛选此实例','Filter this instance');
   b.setAttribute('aria-pressed',String(matchPart(id,upper($('part').value))));
   area.append(b);
  }
  return area;
 };
 if(r.focus.length||r.reference.length){
  const parts=section();
  for(const [role,zh,en] of [['focus','关注零件','Focus'],['reference','参照零件','Reference']]){
   if(!r[role].length)continue;
   parts.append(entry('strong',tr(zh,en),'legend'),chipList(r[role]));
  }
 }
 const group=entry('details');group.id='related';
 group.open=groupOpen??(!r.focus.length&&!r.reference.length);
 group.append(entry('summary',tr('整组关联','Group IDs')+' · '+r.related.length),
  entry('p',tr('仅表示动作相关，未必都在本帧可见。','Some parts may be outside this frame.'),'muted'),chipList(r.related));
 facts.append(group);
 const files=section();
 files.append(entry('strong',tr('说明书步骤','Manual steps'),'legend'));
 const actions=entry('div',undefined,'chips');
 for(const s of r.steps){
  const b=button(s,'key',()=>{$('step').value=$('step').value===s?'':s;update()});
  b.title=tr('筛选步骤','Filter step')+' '+s;
  b.setAttribute('aria-pressed',String($('step').value===s));actions.append(b);
 }
 files.append(actions,entry('div',r.file,'hint num file'));
}
function review(r){
 const guide=db.guide[r.card],instructions=$('instructions');
 $('guide').hidden=!guide;
 $('guideTitle').textContent=r.card+' · '+tr('装配与建模说明','Assembly and modeling notes');
 instructions.replaceChildren();
 for(const [key,zh,en] of [['observation','实拍','Observation'],['model','现有工程','Current model'],['verification','建模与复测','Modeling and checks']]){
  if(!guide?.[key])continue;
  const text=entry('p');text.append(entry('strong',tr(zh,en)),guide[key]);instructions.append(text);
 }
 const tests=db.tests.filter(t=>t.groups.includes(Number(r.card.slice(1))));
 $('reviewTitle').textContent=tr('本图组关联复测','Related retests')+' · '+tests.length;
 const box=$('tests');box.replaceChildren();
 box.append(entry('p',tr('记录按图组关联。请区分实拍现象、数字模型和待测项。','Grouped by card. Videos, model checks and pending tests are separate evidence.'),'muted'));
 const fields=[
  ['start','起始条件','Setup'],['record','记录项','Measure'],['model_revision','模型版本','Revision'],
  ['sample','样本','Sample'],['pose','姿态','Pose'],['first_contact','首次接触','First contact'],
  ['min_gap_mm','净距 mm','Gap mm'],['result','结果','Result'],['evidence','依据','Source']
 ];
 for(const t of tests){
  const div=entry('section',undefined,'test'),header=entry('div',undefined,'row'),dl=entry('dl');
  header.append(entry('strong',[t.test,t.cards,t.actions].filter(Boolean).join(' · ')),entry('span',t.status||'—','tag'));
  for(const [k,zh,en] of fields)if(t[k])dl.append(entry('dt',tr(zh,en)),entry('dd',t[k]));
  div.append(header,dl);box.append(div);
 }
}
function toggle(id,target,open){
 const panel=$(target);
 panel.classList.toggle('expanded',open??!panel.classList.contains('expanded'));
 $(id).setAttribute('aria-expanded',String(panel.classList.contains('expanded')));
 if(target==='index')mark($('list'),at);
}
function clearAll(){for(const id of names)$(id).value='';selected=null;update()}
function load(params){
 en=params.get('lang')==='en';selected=params.get('file');labels();
 for(const key of names)$(key).value=params.get(key)||'';
 update(params.get('neighbor'));
}
$('lang').onclick=()=>{en=!en;labels();update(neighbor)};
$('return').onclick=()=>show(at);
$('form').onsubmit=e=>{e.preventDefault();toggle('showFilters','filters',false)};
$('form').oninput=()=>update();
$('showFilters').onclick=()=>toggle('showFilters','filters');
$('showList').onclick=()=>toggle('showList','index');
$('reset').onclick=$('clear').onclick=clearAll;
$('next').onclick=()=>show(at+1);$('prev').onclick=()=>show(at-1);
document.addEventListener('keydown',e=>{
 if(e.altKey||e.ctrlKey||e.metaKey||e.target.matches('input,select,textarea'))return;
 if(e.key==='ArrowLeft')show(at-1);
 if(e.key==='ArrowRight')show(at+1);
});
window.addEventListener('hashchange',()=>load(new URLSearchParams(location.hash.slice(1))));
load(initial);
</script>
</body>
</html>
"""


if __name__ == "__main__":
    build()
