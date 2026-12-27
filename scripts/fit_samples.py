"""A small, reusable set of unchanged masters to try before a full print.

Only witness parts are included. Adjacent parts in the animations are
context, not a second copy of the kit. No slicer profiles or offsets.
"""
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
import math

from fit_sheet import BOOK, OUT, ROOT, rows, qualified, csv_bytes


# Guide shots are one-based. A repeated instance is printed only once.
TESTS = (
    ('直插缸套','Rod and sleeve','F03',(1,),
     '用 F16 和 F18 试直插和原路抽出。观察孔口和杆身有无蹭痕，先把这两件分开。'),
    ('分叉轮轴','Split axle','C11',(1,2),
     '用 C23 和两个 C24。对准轴线分别装轮，检查销端回弹。手持轮架，轻转双轮，再沿原轴向逐个退出。'),
    ('分瓣球窝','Split ball socket','F04',(2,),
     '把一根 F17 装入 F15 左后孔。记录杯口能否复位，球头能否保持。暂时保留该组合。'),
    ('底脚铰链和卡销','Keyed heel and catch','F05',(1,2,3),
     'F21_Foot 对正 F21 的扁轴，滑入后回转约 29.81° 至内构姿态，再把底脚扣入 F01。检查销是否回弹。'),
    ('后杆缸','Rear cylinder','F05',(4,),
     '用上两组的 F17 和 F21 试套合。手持支撑，检查是否能轴向伸缩。按 F05、F04 反向依次退出，收回圆盘和缸套。'),
    ('侧缸换装','Brace conversion','M16',(1,2,3),
     '把同一根 F16 改接 F21。按合体位置接回同一底脚，回转约 47.04°。核对两模式都能沿扁面退出。'),
    ('肩盘换装','Shoulder conversion','M22',(1,),
     '取回 F01，改接 A07 短端。手持长端检查圆盘是否能转动、轴向保持和原路退出。')
)
HEADER = (
    '这组小样只检查部分接口。没有整机的定位件和底座，需要手持相邻件。'
    '先在切片器里用毫米检查孔槽和薄壁。全部 STL 来自默认 200 mm 合体比例的同一套母件，未施加工艺补偿。'
    '名义间隙很小，直接试打可能卡住或损伤卡扣。先标定材料与尺寸，有明显阻力就停止并复测。',
    'Inventory.csv 里的 quantity 是小样所需数量。C24 左右轮共用一份文件，需要两只。'
    'F17 四根球头杆共用一份，文件名是 Frame_17_Front_L.trial.stl，小样只取一根当作左后杆。'
    '同一件会先后换装，用过的零件请留好。',
    'Actions.csv 列出使用的动作、反向提示和对位入口。网页中的其他零件提供方位参考。'
    '请在 Log.csv 逐轮记录工艺、实测值、装入、保持、活动、退出和损伤，未测的项目留作未测。'
    '小样通过也需要复核其他相邻件和整机顺序。'
)


def exercises():
    """Resolve instructions and quantities from the same data used by the web guide."""
    actions={(r['step'],int(r['shot'])):r for r in rows(BOOK/'Actions.csv')}
    mates=qualified('Mates.json')['modes']
    result=[]
    for number,(name,en,step,shots,note) in enumerate(TESTS,1):
        for i in shots:
            r=actions[step,i]
            pairs=mates[r['mode']][step][i-1]
            if len(pairs)!=1:
                raise ValueError(f'Check the sample selection at {step}.{i}')
            pair=pairs[0]
            result.append(dict(test=number,name=name,name_en=en,mode=r['mode'],step=step,action=i,
                               part_a=pair['a'],part_b=pair['b'],forward=r['forward'],reverse=r['reverse'],
                               forward_en=r['forward_en'],reverse_en=r['reverse_en'],
                               fragment=f'#align/{step}/{i}/1'))
    return result


def links(records):
    lines=['# 第一次试装','',
           '在仓库根目录用 `python scripts/bundle.py --trials` 打包。'
           '解压 `exports/FitSamples.zip` 可取得 10 份 STL，合计 11 件。'
           '试一种配合时，按清单只取所需件。若尚无完整试件，请先运行[整套几何检查与导出](Build.md#按母件导出整套试件)。','']
    for p in HEADER:
        lines.extend([p,''])
    lines+=['## 依次试装','','点动作号对照模型上的蓝点与金环。'
            '有锁止结构时可点「看剖面」。转动和拉出时沿用说明书的动作方向。','',
            '| 顺序 | 试装 | 对位 | 看哪里 |','| ---: | --- | --- | --- |']
    for n,(name,en,step,shots,note) in enumerate(TESTS,1):
        refs=' · '.join(f"[{step}.{r['action']}](../../../../release/index.html{r['fragment']})"
                       for r in records if r['test']==n)
        lines.append(f'| {n} | {name} | {refs} | {note} |')
    lines+=['','## 加上周围件复测','',
            '- [C12 双轮](../../../../release/index.html#install/C12/3)和[C13 起落架](../../../../release/index.html#install/C13/3)需要补底座和支座。',
            '- [M16 底脚](../../../../release/index.html#install/M16/6)要装上躯干，检验大缸伸缩时底脚能否保持水平并落锁。',
            '- [M23 肩盘](../../../../release/index.html#install/M23/1)装好长轴后，按[M36](../../../../release/index.html#play/rotor)复核旋转净空。',
            '- [M08 座舱](../../../../release/index.html#play/rail)与[C03 机首](../../../../release/index.html#play/hooks)另取完整试件包中的相关零件，先照步骤核对方向。小样包未包含这两组。','',
            '[接口表](Fits.md) · [试验记录](Trial.md) · [机构与拆装](../../archive/docs/Mechanisms.md)']
    return ('\n'.join(lines)+'\n').encode('utf8')


def subset(inventory, records):
    wanted={r[k] for r in records for k in ('part_a','part_b')}
    tests=defaultdict(set)
    for r in records:
        for k in ('part_a','part_b'):
            tests[r[k]].add(r['test'])
    selected=[]
    found=set()
    for row in inventory:
        members=wanted.intersection(row['instances'].split())
        if not members:
            continue
        if found & members or int(row['quantity'])<len(members):
            raise ValueError('Inconsistent instance count for '+row['geometry_id'])
        found.update(members)
        data={k:row[k] for k in ('geometry_id','file','x_mm','y_mm','z_mm','volume_mm3','sha256')}
        trials=sorted(set.union(*(tests[m] for m in members)))
        selected.append(dict(quantity=len(members),instances=' '.join(sorted(members)),
                             tests=' '.join(map(str,trials)),**data))
    if found!=wanted or len(found)!=11 or len(selected)!=10:
        raise ValueError('Sample inventory changed')
    return selected


def archive(pack,inventory,folder):
    records=exercises()
    if links(records)!=(OUT/'Samples.md').read_bytes().replace(b'\r\n',b'\n'):
        raise ValueError('Run scripts/fit_samples.py to update the sample guide')
    samples=subset(inventory,records)
    total=math.fsum(float(r['volume_mm3'])*r['quantity'] for r in samples)
    checks=[]
    for n,(name,en,step,shots,note) in enumerate(TESTS,1):
        checks.append(dict(test=n,name=name,step=step,batch='',process='',material='',orientation='',
                           size_mm='',setting='',measurement_mm='',cycle='',
                           seat='untested',retain='untested',move='untested',release='untested',
                           damage='untested',notes=''))
    intro=['RX-78-2  |  Fit samples  |  mm  |  Trial slicing only','',
           f'10 STL / 11 件。实心模型合计 {total/1000:.2f} cm³，不含支撑。','',*HEADER,'']
    for n,(name,en,step,shots,note) in enumerate(TESTS,1):
        refs=', '.join(f'{step}.{i}' for i in shots)
        intro.extend([f'{n}. {name} / {en}   ({refs})',note,''])
    intro+=['C24 uses the same mesh twice. Print one of every other file in Inventory.csv.',
            'Read Actions.csv for both fitting and removal. The fragment column identifies',
            'the matching view in the separate local release/index.html. Record fit in Log.csv.',
            'Only the sample members are included. Support the parts by hand during each test.',
            'Check small slots and walls before printing. These designs have no process',
            'compensation and have not been physically tested. Stop if a joint binds.']
    files={r['file']:folder/r['file'] for r in samples}
    files['LICENSE']=ROOT/'LICENSE'
    with TemporaryDirectory(dir=ROOT/'exports') as temp:
        for file,data in [('Inventory.csv',samples),('Actions.csv',records),('Log.csv',checks)]:
            files[file]=Path(temp)/file
            files[file].write_bytes(csv_bytes(data))
        pack(ROOT/'exports/FitSamples.zip','FitSamples',files,'\n'.join(intro)+'\n')


if __name__=='__main__':
    (OUT/'Samples.md').write_bytes(links(exercises()))
    print('Wrote',OUT/'Samples.md')
