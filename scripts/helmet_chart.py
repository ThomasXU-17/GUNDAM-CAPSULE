# SPDX-License-Identifier: GPL-3.0-or-later
"""Draw the partial opening reference from the checked intervals."""
import argparse
import csv
from html import escape
from pathlib import Path

FOLDER=Path(__file__).resolve().parents[1]/'references/data/engineering/revision0310'
INK='#112e40'
TEAL='#087970'
AMBER='#9a4418'
SLATE='#486375'


def bands(rows):
    sets={}
    for r in rows:
        if r['mode']!='Combined' or float(r['lower_bound_BU'])<=float(r['reserve_BU']):
            raise ValueError('Unverified opening interval')
        sets.setdefault(r['second'],[]).append(r)
    if set(sets)!={'Armor_19','Armor_20','Frame_13'}:
        raise ValueError('Missing joint to compare')
    for keys,unit,stop,travel in [(('Armor_19','Armor_20'),'deg',68,90),(('Frame_13',),'BU',90,.60)]:
        start=0
        result=[]
        for parts in zip(*(sets[k] for k in keys),strict=True):
            end=float(parts[0]['to_deg'])
            if not start<end or any((r['unit'],float(r['from_deg']),float(r['to_deg']))!=
                                     (unit,start,end) for r in parts):
                raise ValueError('Mismatched angle ranges')
            usable=min(float(r['usable_to']) for r in parts)
            threshold=None
            if end<stop:
                if any(float(r['overlap_mm3'])<=0 for r in parts):
                    raise ValueError('Check the blocked position')
                threshold=min(float(r['stop_at_from']) for r in parts)
                if not 0<usable<threshold<travel:
                    raise ValueError('Check the overtravel')
            elif end!=stop or any(float(r['usable_to'])!=travel or r['stop_at_from'] for r in parts):
                raise ValueError('Check full travel')
            result.append((start,end,usable,threshold))
            start=end
        if start!=stop or len(result)!=11:
            raise ValueError('Revisit chart layout')
        yield result


def draw(rows):
    elements=[
        '<svg xmlns="http://www.w3.org/2000/svg" width="1560" height="1100" viewBox="0 0 1560 1100" role="img" aria-labelledby="title desc">',
        '<title id="title">合体头甲的分段行程 · Partial openings in Combined</title>',
        '<desc id="desc">每行标明先开件的角度范围、第二件已验证的行程、先开件停在区间起点时的受阻测值。'
        'Green shows the tested travel over the whole band. Orange shows the numerical stop at its lower angle only.</desc>',
        '<style>text{font-family:"Microsoft YaHei","Noto Sans CJK SC",sans-serif;font-variant-numeric:tabular-nums}</style>']
    add=elements.append
    def text(x,y,label,size=21,color=INK,weight=400,anchor='start'):
        add(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}">{escape(label)}</text>')
    def box(x,y,w,h,fill,r=0):
        add(f'<rect x="{x}" y="{y}" width="{w:.3f}" height="{h}" rx="{r}" fill="{fill}"/>')
    box(0,0,1560,1100,'#f3f7f8')
    box(0,0,1560,134,INK)
    text(48,62,'合体头甲半开时，还能动多少？',38,'white',700)
    text(50,104,'先查侧甲或顶盖所在的区间，再读绿色行程。先合颊板再收侧甲，先降传感器再合盖。',22,'#d4e6ec')
    text(1510,55,'M36     /     COMBINED     /     v0.3.10',20,'#a3d9d6',600,'end')
    text(1510,99,'Partial opening limits',25,'white',600,'end')
    for col,data in enumerate(bands(rows)):
        x=40+754*col
        box(x,160,726,786,'white',12)
        text(x+25,206,'先摆侧甲，再展同侧颊板' if not col else '先抬顶盖，再提传感器',26,INK,700)
        text(x+699,204,'SHELL  /  CHEEK' if not col else 'ROOF  /  SENSOR',17,SLATE,600,'end')
        box(x+18,230,690,52,'#e8eff2',4)
        text(x+34,264,'侧甲角度' if not col else '顶盖角度',20,SLATE,600)
        text(x+193,264,'颊板可开角度' if not col else '传感器可升行程  (BU)',20,TEAL,600)
        text(x+685,264,'起点受阻值',20,AMBER,600,'end')
        for idx,(left,right,limit,hit) in enumerate(data):
            y=287+idx*59
            full=hit is None
            if full or idx%2:
                box(x+18,y,690,57,'#def3ef' if full else '#f4f8f9',4)
            text(x+34,y+37,f'{left:g}° – {right:g}°',22,INK,700 if full else 500)
            width=235
            length=width*limit/(.6 if col else 90)
            box(x+193,y+23,width,12,'#dce8eb',6)
            box(x+193,y+23,length,12,TEAL,min(length/2,6))
            text(x+518,y+38,f'{limit:.2f}' if col else f'{limit:g}°',23,TEAL,700,'end')
            val='全程通过' if full else (f'{hit:.4f}' if col else f'{hit:.3f}°')
            text(x+685,y+37,val,20,TEAL if full else AMBER,600,'end')
    text(49,993,'绿色为整个角度区间都能从零走到的数值。橙色仅在区间起始角测得。左右颊板取较小值，高位传感器需手扶。',22,INK,600)
    text(49,1033,'Green covers the entire band. Orange marks the stop at its lower angle only. Support the raised sensor by hand.',19,SLATE)
    text(49,1072,'数模试位，未测实物公差。按合体高度 200 mm 换算，1 BU ≈ 20.63 mm。',19,SLATE)
    text(1506,1072,'Openings.csv   /   33 tests',18,SLATE,600,'end')
    return '\n'.join(elements+['</svg>',''])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    with (FOLDER/'Openings.csv').open(encoding='utf-8-sig',newline='') as f:
        svg=draw(csv.DictReader(f))
    path=FOLDER/'Openings.svg'
    if args.write:
        path.write_text(svg,encoding='utf8',newline='\n')
    elif path.read_text(encoding='utf8')!=svg:
        raise ValueError('Regenerate '+str(path))
    print('Checked opening bands',path)
