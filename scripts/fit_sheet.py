"""Join section drawings to the precise 3D action, master files and lock tests.

This index never edits the solids. In particular, a closest distance across
a pair of meshes is NOT a recommended printer clearance or diameter offset.
"""
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path

from dimensions import resolve

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT/'references/data/engineering/assembly'
OUT = ROOT/'references/data/engineering/print'
FAMILIES = {'split_pin':'pin', 'flat_key':'key', 'seat_tab':'seatTab', 'lift_stop':'sensorStop', 'ball_socket':'cup',
            'rail_detent':'detent', 'stop':'detent', 'cross_pin':'gate', 'transverse_pin':'belly', 'L_hook':'hook'}
NAMES = {'pin':'分叉卡销', 'key':'扁轴铰链', 'seatTab':'靠背方舌', 'sensorStop':'顶置监视器限位', 'cup':'分瓣球窝', 'detent':'滑轨锁舌与端挡',
         'gate':'中座横销', 'belly':'底板横销', 'hook':'机首挂钩'}


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def csv_bytes(records):
    stream=io.StringIO(newline='')
    writer=csv.DictWriter(stream, fieldnames=list(records[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(records)
    return stream.getvalue().encode('utf-8-sig')


def qualified(filename):
    data=read(BOOK/filename)
    if data.get('draft',True):
        raise ValueError('A draft cannot be used for the fit index')
    for key,digest in data['inputs'].items():
        body=(ROOT/key).read_bytes().replace(b'\r\n',b'\n')
        if hashlib.sha256(body).hexdigest()!=digest:
            raise ValueError('Stale '+filename+' for '+key)
    return data


def sheet():
    """Match the actual part pair even when one motion works several locks."""
    guide=read(BOOK/'Guide.json')['modes']
    mates=qualified('Mates.json')['modes']
    sections=qualified('Sections.json')
    if sections['mm_per_bu']!=resolve().mm_per_bu:
        raise ValueError('Stale scale in sections')
    factor=sections['mm_per_bu']
    controls=rows(BOOK/'Retention.csv')
    contacts={(r['mode'],frozenset((r['a'],r['b']))):r for r in rows(OUT/'Contacts.csv')}
    used=Counter()
    result=[]
    for mode,chapter in guide.items():
        ids={r['id']:r['geometry_id'] for r in read(ROOT/'manifests'/(mode+'.json')) if r['installed']}
        for cut in sections['modes'][mode]:
            family=cut['family']
            a,b=cut['keys']
            pair={a,b}
            # Favour the path used for the negative test, then the associated
            # rotation. Some lift-off actions are only performed during transfer.
            candidates=[]
            for step in chapter['steps']:
                key=step['id']
                for i,shot in enumerate(step['actions'],1):
                    for run in shot['runs']:
                        if run['path'] not in cut['paths']:
                            continue
                        for j,m in enumerate(mates[mode][key][i-1],1):
                            if {m['a'],m['b']}==pair:
                                candidates.append((cut['paths'].index(run['path']),key,i,j,run['path']))
            if not candidates:
                raise ValueError((mode,cut['keys'],'no direct surface link'))
            _,step,i,j,path=min(candidates)
            linked=[n for n,r in enumerate(controls,1) if r['mode']==mode
                    and FAMILIES[r['kind']]==family and {r['moving'],r['fixed']}==pair
                    and r['travel'] in cut['paths']]
            if not linked:
                raise ValueError((mode,cut['keys'],'no omitted-release test'))
            used.update(linked)
            if cut['frames'][cut['blocked']['index']]==cut['blocked']['pose'][:2]:
                raise ValueError('Blocked drawing has no distinct motion')
            gap=contacts[mode,frozenset(pair)]['nominal_gap_mm']
            angle=flex=slide=''
            if family in ('pin','cup','detent'):
                flex=f"{factor*cut['sweep']*max(q for q,d in cut['values']):.4f}"
            if family in ('hook','key','seatTab'):
                angle=f"{cut['sweep']:.3f}"
            if family in ('hook','gate','belly','detent','sensorStop'):
                slide=f"{factor*cut[{'hook':'initial','gate':'sweep','belly':'sweep','detent':'travel','sensorStop':'travel'}[family]]:.4f}"
            result.append(dict(mode=mode,step=step,action=i,pair=j,family=family,
                               part_a=a,part_b=b,file_a=ids[a]+'.trial.stl',file_b=ids[b]+'.trial.stl',
                               static_min_gap_mm=gap,flex_reference_mm=flex,
                               rotate_by_deg=angle,slide_mm=slide,
                               retention_records=' '.join(map(str,linked)),path=path,
                               fragment=f'#align/{step}/{i}/{j}',live_fragment=f'#slice/{step}/{i}/{j}',
                               physical_verification='untested'))
    if used!=Counter(range(1,len(controls)+1)):
        raise ValueError('Every retention test should correspond to exactly one section')
    return sorted(result,key=lambda r:(r['step'],r['action'],r['pair'],r['family']))


def index(records):
    lines=[
        '# 接口对照与试装',
        '',
        '点动作号打开三维对位，点「剖切」直接看该接口的动态截面。拖动单段进度或反向播放即可观察退出过程。'
        '「看剖面」另有解锁和未解锁时的同位置对照。左列如 M36.1 代表合体第 36 步的第 1 个动作。'
        '同一动作可以同时带动两个锁点。表中的两列零件按剖面的蓝、金两色排列。'
        '合体 M07、M08 准备时的舱盖复用 C01 的两处轴座。',
        '',
        '[小样试装](Samples.md) · [带 STL 文件名的表格](Fits.csv) · '
        '[锁止对照](../assembly/Retention.csv) · [机构说明](../../archive/docs/Mechanisms.md) · [实测记录](Trial.md)',
        '',
        '下列数据来自默认尺寸下的设计几何。静止净距取装好后这两件全表面的最小值，可能发生在别处。'
        '不能将它直接当成孔轴间隙或打印补偿。数值仅用于定位和比较，实物验证均待完成。',
        '',
        '- 卡销、球窝和锁舌列出剖面演示使用的单侧名义让位量。它不预测受力、实际变形或回弹能力。',
        '- 扁轴的转角从本模式的静止位算起。机腹小门在独立驾驶舱已开 90°，再转 20° 才到 110°。'
        '合体的小门从闭合位算起。',
        '- 机首先抬起双销，再依次滚转。中座两臂向外拉开，给横销让路。先退出进气模块的横销，再取下底板。座舱滑轨列出完整行程。',
        '- 表格 retention_records 从 1 开始数，跳过 Retention.csv 的表头。监视器列出正常升程，红区对照试探超过上限的强拉。其余红区为略过解锁的对照。'
    ]
    for mode in ('Armor','Frame','Cockpit','Combined'):
        lines+=['','## '+mode,'',
                '| 动作 | 机构 | 蓝色件 | 金色件 | 剖面动作 | 静止净距 mm |',
                '| --- | --- | --- | --- | --- | ---: |']
        for r in records:
            if r['mode']!=mode:
                continue
            link=(f"[{r['step']}.{r['action']}](../../../../release/index.html{r['fragment']}) · "
                  f"[剖切](../../../../release/index.html{r['live_fragment']})")
            motion=[]
            if r['flex_reference_mm']:
                motion.append(f"让位 {float(r['flex_reference_mm']):.3f} mm")
            if r['slide_mm']:
                tag={'gate':'单臂外移','belly':'横销外移','hook':'提销','detent':'行程','sensorStop':'提升'}[r['family']]
                motion.append(f"{tag} {float(r['slide_mm']):.2f} mm")
            if r['rotate_by_deg']:
                tag='分两次各转' if r['family']=='hook' else '转动'
                motion.append(f"{tag} {float(r['rotate_by_deg']):.2f}°")
            cells=[link,NAMES[r['family']],r['part_a'],r['part_b'],'，'.join(motion),
                   f"{float(r['static_min_gap_mm']):.4f}"]
            lines.append('| '+' | '.join(cells)+' |')
    return ('\n'.join(lines)+'\n').encode('utf8')


def files():
    records=sheet()
    return {'Fits.csv':csv_bytes(records),'Fits.md':index(records)}


if __name__=='__main__':
    for name,body in files().items():
        (OUT/name).write_bytes(body)
        print(name,len(body),'bytes')
