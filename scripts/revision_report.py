"""Compile v0.3.9's handover index from immutable dated research entries.

The local companion page points at the two-library Compare.html, the formal
viewer and available local photo plates. Only the path-based CSV is tracked.
Run from the project with python -B scripts/revision_report.py --write.
"""
import argparse
from collections import Counter
import csv
from hashlib import sha256
from html import escape
import io
import json
import os
from pathlib import Path
import re
import struct

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'references/data'
OUT=DATA/'engineering/revision039'
VIEW=ROOT/'cache/review_v039'
STATUS={'verified':'已验收','partial':'部分完成','blocked':'受阻','declined':'未采纳'}
MODE={'A':'Armor','F':'Frame','C':'Cockpit'}

# ID, affected family/instances, common-camera sheet, priority.
ITEMS=[
    ('C06','C06','posts','P0'),
    ('C11','C11 C12','rails','P0'),
    ('C11-02','C11 C12','rails','P0'),
    ('C01-02','C01','rails','P0'),
    ('C15','C15','C15','P0'),
    ('A01','A01_L A01_R','A01-A02','P0'),
    ('A02','A02_A A02_A_R','A01-A02','P0'),
    ('A11','A11_Ram','A11-A21','P0'),
    ('A21','A21','A11-A21','P0'),
    ('A26','A26 A18','A26-probe','P1'),
    ('A26-02','A26','A19-A26','P1'),
    ('A19','A19 A20','A19-A26','P1'),
    ('A24','A24 A25 A05 A23','A24','P1'),
    ('C27','C27 C28','C27-C29','P1'),
    ('C29','C29 C30','C27-C29','P1'),
    ('C14','C14','C14-seat','P1'),
    ('C02','C02_A C02_H','C02','P1'),
    ('F07','F07 F08 F07_Rim F08_Rim','temples','P1'),
    ('F07-02','F07_Rim F08_Rim','temples','P1'),
    ('F02','F02 F07 F08','occipital','P1'),
    ('F15','F15 F07 F08','saddle','P1'),
    ('F04','F04 F05 A01_Frame','rear-windows','P2'),
    ('F09','F09','hinge','P2'),
    ('F10','F10 F11','aerial','P2'),
    ('F11','F11 F10','aerial','P2'),
    ('F13','F13','optical','P2'),
    ('F19','F19 F20','lugs','P2'),
    ('F21','F21_L F21_R F21_Foot_L F21_Foot_R','boot','P2'),
    ('A07','A07_L A07_R','shoulder','P3'),
    ('A09','A09 A10','barrel','P3'),
    ('C07','C07 C08','posts','核实'),
]
# First relevant row on the common plates (one-based). Figures contain
# square views with a 34px strip below each matched pair.
FIRST={'C11-02':3,'C01-02':6,'A02':4,'A21':3,'A19':3,'C29':3,
       'F07-02':3,'F11':2,'C07':3,'A26':2}

SUPERSEDED={'C25':'declined','C02-02':'declined','C02-03':'declined','C01':'partial'}


def full(key):
    return MODE[key[0]]+'_'+key[1:]


def rec(short):
    k,_,n=short.partition('-')
    return 'REC-'+full(k)+'-20261227-'+(n or '01')


def local_link(path):
    return Path(os.path.relpath(path,VIEW)).as_posix()


def text_record(row):
    path=DATA/row['path']
    raw=path.read_bytes()
    if sha256(raw).hexdigest()!=row['sha256']:
        raise ValueError('Source digest mismatch '+row['id'])
    return raw.decode('utf-8-sig')


def content(row):
    # Show the registered text without accepting embedded HTML or remote code.
    home=(DATA/row['path']).parent
    def link(m):
        target=(home/m[2]).resolve()
        if not target.is_relative_to(ROOT) or not target.is_file():
            return m[1]
        return f'<a href="{escape(local_link(target))}" target="_blank" rel="noopener">{m[1]}</a>'
    blocks=[]
    for line in text_record(row).splitlines()[1:]:
        if not line.strip():continue
        t=escape(line)
        t=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',link,t)
        t=re.sub(r'`([^`]+)`',r'<code>\1</code>',t)
        t=re.sub(r'\*\*([^*]+)\*\*',r'<b>\1</b>',t)
        if t.startswith('#'):
            blocks.append('<h4>'+t.lstrip('# ')+'</h4>')
        else:
            blocks.append('<p>'+('• '+t[2:] if t.startswith('- ') else t)+'</p>')
    return ''.join(blocks)


def compile_rows():
    lines=(DATA/'research/records.jsonl').read_text(encoding='utf-8-sig').splitlines()
    records={r['id']:r for r in map(json.loads,lines)}
    if len(records)!=len(lines):
        raise ValueError('Repeated research ID')
    all_recs={k for k in records if re.fullmatch(r'REC-\w+-20261227-\d\d',k)}
    expected={rec(s) for s,_,_,_ in ITEMS}|{rec(k) for k in SUPERSEDED}
    if all_recs!=expected or len(expected)!=35 or len(ITEMS)!=31:
        raise ValueError(('Recheck dated queue',all_recs^expected))
    def receipts(number):
        items=[v for k,v in records.items() if re.fullmatch(re.escape(number)+r'-R[0-9]{3}',k)]
        items.sort(key=lambda i:int(i['id'][-3:]))
        if not items or any(i['role']!='implementation' or i['status'] not in STATUS or
                int(i['id'][-3:])!=n for n,i in enumerate(items,1)):
            raise ValueError('Receipt coverage '+number)
        return items
    for short,status in SUPERSEDED.items():
        corrections=receipts(rec(short))
        if len(corrections)!=1 or corrections[0]['status']!=status:
            raise ValueError('Review correction '+short)
        text_record(corrections[0])
    kit={p['id'] for mode in MODE.values() for p in
         json.loads((ROOT/'manifests'/(mode+'.json')).read_bytes())}
    for index,(short,keys,sheet,priority) in enumerate(ITEMS,1):
        original=records[rec(short)]
        appraisal=records['EVAL-'+original['number']+'-20261227']
        if original['role']!='recommendation' or original['status']!='proposed' or appraisal['role']!='auxiliary':
            raise ValueError(original['id'])
        replies=receipts(original['id'])
        latest=replies[-1]
        ids=[full(k) for k in keys.split()]
        if set(ids)-kit or not (OUT/(sheet+'.png')).is_file():
            raise ValueError(('Part sheet or instance missing',sheet,set(ids)-kit))
        photo=VIEW/'compare'/(('A26' if sheet=='A26-probe' else sheet)+'.jpg')
        with (OUT/(sheet+'.png')).open('rb') as fp:
            fp.seek(16)
            width,height=struct.unpack('>II',fp.read(8))
        lines,extra=divmod(height,width//2+34)
        start=FIRST.get(short,1)
        if extra or not 1<=start<=lines:
            raise ValueError('Check the figure rows on '+sheet)
        entry=dict(sequence=index,priority=priority,number=original['number'],parts=' '.join(ids),
                   recommendation=original['id'],receipt=latest['id'],status=latest['status'],
                   summary=latest['summary'],path=latest['path'],comparison=sheet+'.png')
        details=dict(**entry,lines=lines,start=start,width=width,withSource=sheet!='A26-probe',
                     request=original['summary'],proposal=content(original),
                     appraisal=content(appraisal),title=text_record(original).splitlines()[0].split('·')[-1].strip(),
                     reports=[dict(id=r['id'],body=content(r)) for r in reversed(replies)],
                     image=local_link(OUT/(sheet+'.png')),photo=local_link(photo) if photo.is_file() else '')
        yield entry,details


def action_links(cases,book,prep,change,notes):
    """Map a part's motions to the action numbers actually displayed by the viewer."""
    labels={}
    uses={(r['mode'],r['part_id']):r for r in cases}
    for row in cases:
        row['links']={}
    def add(mode,step,kind,indices):
        for num,index in enumerate(indices,1):
            source=step['actions'][abs(index)-1]
            moving=set(p for run in source['runs'] for p in run['moving'])
            address=f"{kind}/{step['id']}/{num}"
            for part in sorted(moving):
                if (mode,part) not in uses:
                    continue
                row=uses[mode,part]
                row['links'].setdefault(kind,[]).append(address)
                labels[address]=source['reverse' if index<0 else 'label']
    for mode,chapter in book['modes'].items():
        pages=chapter['steps']
        for step in pages:
            add(mode,step,'install',range(1,len(step['actions'])+1))
        for step in reversed(pages):
            bypass=notes['bypass'].get(step['id'],[])
            add(mode,step,'remove',[-n for n in range(len(step['actions']),0,-1)
                if not any(lo<=n<=hi for lo,hi in bypass)])
        for step in prep['modes'][mode]:
            add(mode,step,'prep',range(1,len(step['actions'])+1))
            add(mode,step,'unpack',range(-len(step['actions']),0))
        for kind in ('merge','split'):
            taking=(kind=='split')==(mode=='Combined')
            for step in (reversed(pages) if taking else pages):
                visits=change['modes'][mode].get(step['id'],[])
                add(mode,step,kind,[-i for i in reversed(visits)] if taking else visits)
    for row in cases:
        links=row['links']
        for kind,key in (('install','forward'),('prep','preparation')):
            actual=[addr.split('/',1)[1].replace('/','.') for addr in links.get(kind,[])]
            if actual!=row[key].split():
                raise ValueError(('Action index changed',row['part_id'],kind))
        if len(links.get('merge',[]))!=len(links.get('split',[])):
            raise ValueError('Incomplete conversion for '+row['part_id'])
    return labels


def run(write):
    rows,details=zip(*compile_rows())
    text=io.StringIO()
    writer=csv.DictWriter(text,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    page=Path(__file__).with_suffix('.html').read_text(encoding='utf-8')
    use=OUT/'Usage.csv'
    placements=[]
    labels={}
    if use.exists():
        with use.open(encoding='utf-8-sig',newline='') as f:
            for row in csv.DictReader(f):
                placements.append({k:row[k] for k in ('part_id','mode','step','pages','closest_at_rest',
                                 'nominal_gap_mm','moving_ranges','fixed_ranges','forward','preparation')})
        if len(placements)!=100:
            raise ValueError('Rebuild Usage.csv for all affected instances')
        def read(name):
            return json.loads((OUT.parent/'assembly'/name).read_bytes())
        labels=action_links(placements,read('Guide.json'),read('Preparation.json'),
                            read('Changeover.json'),json.loads((ROOT/'configs/guide_notes.json').read_bytes()))
    directory=[]
    if (VIEW/'Instances.html').is_file():
        with (OUT.parent/'logic/Order.csv').open(encoding='utf-8-sig',newline='') as f:
            directory=[r['part_id'] for r in csv.DictReader(f)]
    packet=json.dumps(dict(status=STATUS,items=details,placements=placements,labels=labels,directory=directory),
                      ensure_ascii=False,separators=(',',':'))
    page=page.replace('<!--RECORDS-->',packet.replace('<',r'\u003c'))
    VIEW.mkdir(parents=True,exist_ok=True)
    for path,body in ((OUT/'Receipts.csv',text.getvalue()),(VIEW/'Review.html',page)):
        if write:
            path.write_text(body,encoding='utf-8',newline='\n')
        elif path.read_text(encoding='utf-8-sig')!=body:
            raise ValueError('Stale review '+str(path))
    print(len(rows),'effective recommendations',dict(Counter(r['status'] for r in rows)))
    print(len(SUPERSEDED),'corrections excluded,',len(set(d['photo'] for d in details if d['photo'])),'local plates')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    run(parser.parse_args().write)
