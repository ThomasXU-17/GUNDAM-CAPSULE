"""Read matched slices from the v0.3.9 and v0.3.10 helmet meshes.

Use --baseline cache/review_v0310/old after helmet_retest.py, or --sight
after revision_checks.py --sight. The red regions are 2-D intersections.
Volumes come from 3-D solid booleans at the same angle on the same pair.
"""
import argparse
import csv
from html import escape

from manifold3d import CrossSection
from pathlib import Path

from head_display import operations
from helmet_retest import ROOT, snapshot
from revision_checks import body, head, np, scan

HOME=ROOT/'references/data/engineering/revision0310'
PAGE=HOME/'Stops.svg'
NAVY='#112e40'
MOBILE='#158d83'
FIXED='#425971'
COLLISION='#e64522'
DETAIL='#506b7c'
WHITE='#ffffff'
# section centre and height in BU. Each strip uses a single scale.
VIEWS=[
    ('顶盖与炮罩','crown hinge','Armor_02_B','Armor_04','X',.358,(1.405,2.357,.908),15.,
     '炮罩尾端内收，轴耳可过。'),
    ('顶盖与后箍','crown hinge','Armor_02_B','Armor_01_C','X',.329,(1.49,2.108,.430),31.,
     '后箍中梁两侧各留一条圆底槽。'),
    ('前额窗','forehead tilt','Armor_02_C','Armor_14','X',.105,(-1.802,2.769,.268),3.,
     '先留在横销上前倾，勿拔出。'),
    ('传感器','sensor rise','Frame_13','Armor_02_A','X',.254,(-.011,2.938,1.441),.41,
     '顶盖已打开，镜座从两架之间上提。'),
    ('左侧甲','side swing L','Armor_01_L','Armor_13','Z',1.956,(1.081,-1.256,.083),.30,
     '前唇脱离额架。原版即使终点分离，中途仍会相交。'),
    ('左颊板','cheek L','Armor_20','Frame_08','Z',.320,(1.028,-.797,.520),12.,
     '同侧外甲先展开。下缘沿内构折边外侧通过。')]


def sections(baseline):
    mode='Combined'
    old,checked=snapshot(baseline,mode)
    new,info=snapshot(ROOT,mode)
    if abs(checked['mm_per_bu']-info['mm_per_bu'])>1.e-8:
        raise ValueError('Mismatched scales')
    paths={s:(ks,op,end) for s,ks,op,end in operations(mode)}
    with (HOME/'PairTests.csv').open(encoding='utf-8-sig',newline='') as stream:
        stops={(r['moving'],r['fixed_at_rest'],r['version']):r for r in csv.DictReader(stream)
               if r['mode']==mode}
    local=np.linalg.inv(head(mode))[:3]
    for title,label,k,j,plane,offset,window,value,note in VIEWS:
        hit=stops[k,j,'v0.3.9']
        clear=stops[k,j,'v0.3.10']
        moving,op,end=paths[label]
        if k not in moving or j in moving or clear['result']!='pass' or float(clear['certified_to'])<end:
            raise ValueError((label,k,j,'review the motion evidence'))
        lo,hi=[float(hit['bracket_'+name]) for name in ('low','high')]
        if not (op(old(k)[0],lo).min_gap(old(j)[0],.01)>float(hit['reserve_BU'])
                >=op(old(k)[0],hi).min_gap(old(j)[0],.01)):
            raise ValueError('Recalculate first contact for '+label)
        datum=local[[1,2,0]] if plane=='X' else local
        frames=[]
        for mesh,t in ((old,0.),(old,value),(new,value)):
            fixed=mesh(j)[0]
            test=op(mesh(k)[0],t)
            volume=(test^fixed).volume()*info['mm_per_bu']**3
            still=fixed.transform(datum).slice(offset)
            current=test.transform(datum).slice(offset)
            shared=still^current
            expected=mesh is old and t>0.
            if (volume>1.e-9)!=expected or (shared.area()>1.e-12)!=expected:
                raise ValueError((label,t,volume,shared.area()))
            frames.append((t,volume,still,current,shared))
        unit='°' if hit['unit']=='deg' else ' BU'
        yield title,k,j,plane,offset,window,note,hi,frames,unit,end


def pen(svg):
    add=svg.append
    def rect(x,y,w,h,color,r=0):
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" rx="{r}"/>')
    def text(x,y,s,size=20,color=NAVY,weight=400,end=False,code=False):
        style=' class="id"' if code else ''
        anchor='end' if end else 'start'
        add(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}"{style}>{escape(s)}</text>')
    return rect,text


def overlay(svg,x,y,w,h,center,span,layers):
    scale=h/span
    view=CrossSection.square((w/scale,span),center=True).translate(center)
    for shape,color in layers:
        clipped=shape^view
        if color in (FIXED,MOBILE) and clipped.is_empty():
            raise ValueError(('Both bodies must be visible',center,span))
        if color==COLLISION and shape.area()>0 and not clipped.area()>.98*shape.area():
            raise ValueError(('Check field of view',center,span))
        parts=[]
        for p in clipped.to_polygons():
            points=((p-center)*[scale,-scale])+[x+w/2,y+h/2]
            parts.append('M'+' '.join(f'{px:.2f},{py:.2f}' for px,py in points)+'Z')
        if parts:
            svg.append(f'<path fill="{color}" fill-rule="evenodd" d="{" ".join(parts)}"/>')


def drawing(baseline):
    svg=['<svg xmlns="http://www.w3.org/2000/svg" lang="zh-CN" viewBox="0 0 1560 2390" width="100%" role="img" aria-labelledby="title desc">',
         '<title id="title">合体头甲六处开合截面</title>',
         '<desc id="desc">每行左列是旧版闭合位。中列和右列按相同角度或行程对比旧版干涉和新版间隙。</desc>',
         '<style>text{font-family:"Microsoft YaHei","Noto Sans CJK SC",sans-serif;font-variant-numeric:tabular-nums}.id{font-family:Consolas,monospace}</style>']
    rect,text=pen(svg)
    rect(0,0,1560,2390,'#eff4f7')
    rect(0,0,1560,140,NAVY)
    text(42,41,'GUNDAM-CAPSULE    /    M36    /    v0.3.9  →  v0.3.10',19,'#97dfd9',500,code=True)
    text(40,103,'合体头甲怎样让开？',41,WHITE,700)
    for x,label,color in ((898,'活动件','#51c8b8'),(1082,'固定件','#90a8bd'),(1264,'截面重叠','#ff7653')):
        rect(x,70,26,26,color,4)
        text(x+39,92,label,23,WHITE,500)
    text(43,185,'v0.3.9    闭合位',24,NAVY,700)
    text(546,185,'v0.3.9    干涉试位',24,NAVY,700)
    text(1049,185,'v0.3.10    同一位置',24,MOBILE,700)
    for row,case in enumerate(sections(baseline)):
        title,k,j,plane,offset,window,note,stop,frames,unit,end=case
        y=208+row*340
        rect(28,y,1504,321,WHITE,15)
        text(49,y+39,title,25,NAVY,700)
        text(207,y+39,k+'  /  '+j,21,DETAIL,600,code=True)
        text(548,y+39,f'原首碰约 {stop:.6f}{unit}',20,NAVY,600)
        text(839,y+39,f'{plane} = {offset:.3f} BU',18,DETAIL,code=True)
        text(1507,y+39,note,18,DETAIL,end=True)
        w,h=466,201
        cx,cy,span=window
        for col,(a,volume,still,current,shared) in enumerate(frames):
            x=46+501*col
            rect(x,y+57,w,h,'#f0f5f6')
            overlay(svg,x,y+57,w,h,(cx,cy),span,
                    [(still,FIXED),(current,MOBILE),(shared,COLLISION)])
            text(x+1,y+297,format(a,'g')+unit,24,NAVY,700)
            if col==2:
                amount=f'两件可通过至 {end:g}{unit}'
            else:
                amount=f'相交 {volume:.4f} mm³' if volume else '此姿态无相交'
            text(x+w,y+296,amount,20,COLLISION if volume else DETAIL,600,end=True)
    text(43,2285,'每行取相同截面和比例。红色标出截面相交处，体积来自完整的两件网格。右列的终点另经连续行程检查。',21,NAVY,600)
    text(43,2322,'每次隔离一对零件。原首碰取净距降至 0.000001 BU 的区间上界。旧版过冲只用于诊断，成品开合顺序见 M36。',19,DETAIL)
    text(43,2356,'坐标取未俯仰的头架。前四排为 Y–Z 面，后两排为 X–Y 面。合体名义高度 200 mm，1 BU 约为 20.62924 mm。',19,DETAIL)
    svg.append('</svg>')
    return '\n'.join(svg)+'\n'


def pilot_drawing():
    """Sections of the formal loose-part transfer and its rejected alternative."""
    import json
    from handoffs import snapshot
    from installation import OUT
    from revision_checks import sight, consistent
    result=json.loads((HOME/'Pilot.json').read_bytes())
    observed=sight()
    if (not consistent(observed,{k:result[k] for k in observed})
            or result['library']!=scan('Cockpit')['parts_sha256']):
        raise ValueError('Recalculate Pilot.json')
    page,=json.loads((OUT/'Preparation.json').read_bytes())['modes']['Cockpit']
    actions=page['actions']
    crew,optic,chair='Cockpit_02_H','Cockpit_02_F','Cockpit_02_A'
    def shape(key,action,end):
        matrix=snapshot(actions[action-1],end)[key]
        return body(key,'Cockpit').transform(matrix[:3])
    high=shape(crew,1,'start')
    parked=shape(optic,1,'start')
    raised=shape(optic,8,'stop')
    seat=shape(chair,1,'start')
    offset=.025
    def cut(part):
        return part.transform(np.eye(4)[[1,2,0]]).slice(offset)
    def silhouette(part):
        return part.transform(np.eye(4)[[1,2,0]]).project()
    svg=['<svg xmlns="http://www.w3.org/2000/svg" lang="zh-CN" viewBox="0 0 1560 1370" width="100%" role="img" aria-labelledby="title desc">',
         '<defs><marker id="end" markerUnits="userSpaceOnUse" markerWidth="16" markerHeight="16" refX="12" refY="8" orient="auto"><path fill="#276489" d="M0 1 L14 8 L0 15 L4 8Z"/></marker></defs>',
         '<title id="title">驾驶员与瞄准镜的预装顺序</title>',
         '<desc id="desc">上排是正式预装中的三个姿态。下排保持瞄准镜在头顶，检查下降时的三处干涉。坐标为驾驶舱的纵向竖直截面。</desc>',
         '<style>text{font-family:"Microsoft YaHei","Noto Sans CJK SC",sans-serif;font-variant-numeric:tabular-nums}.id{font-family:Consolas,monospace}</style>']
    rect,text=pen(svg)
    rect(0,0,1560,1370,'#eff4f7')
    rect(0,0,1560,140,NAVY)
    text(42,41,'GUNDAM-CAPSULE    /    v0.3.10    /    Cockpit    /    C01',19,'#97dfd9',500,code=True)
    text(40,103,'瞄准镜何时装回？',41,WHITE,700)
    seat_color='#9aafbe'
    for x,label,color in ((746,'驾驶员','#51c8b8'),(924,'座椅','#a9c1cc'),(1082,'瞄准镜','#6685ab'),(1270,'截面重叠','#ff7653')):
        rect(x,70,26,26,color,4)
        text(x+39,92,label,23,WHITE,500)
    rect(26,163,1508,636,WHITE,16)
    text(49,210,'散件预装',27,NAVY,700)
    text(216,209,'先把瞄准镜留在前方，等驾驶员坐正、侧壁和控制台装好后，再从前方送回。',21,DETAIL)
    text(1505,208,'X = 0.025 BU',19,DETAIL,500,True,True)
    dims=(468,430)
    span=4.54
    chart=((-1.775,4.24),span)
    panels=[
        ('01   保持前倾，直降','驾驶员前倾 29°，从上方下放 1.98 BU。',high,parked),
        ('02   靠向座背','直降结束，随后回正并扣入定位舌。',shape(crew,1,'stop'),parked),
        ('08   送回瞄准镜','已向后移 2.1555 BU，下一步下放 0.72 BU。',shape(crew,8,'stop'),raised)]
    for i,(name,note,person,lens) in enumerate(panels):
        x=47+i*500
        if (not (person^lens).is_empty() or not (person^seat).is_empty()
                or not (seat^lens).is_empty()):
            raise ValueError('Check the displayed preparation poses')
        text(x,258,name,22,NAVY,700)
        rect(x,275,*dims,'#f0f5f6')
        overlay(svg,x,275,*dims,*chart,
                [(silhouette(seat),'#dce6ed'),(silhouette(lens),'#afbed0'),
                 (silhouette(person),'#a7dcd5'),(cut(seat),seat_color),(cut(lens),FIXED),(cut(person),MOBILE)])
        # Travel arrows are offset from the exact sections for readability.
        path,tx,ty,amount=(
            ('M 349 328 V 515.53',365,414,'1.98 BU'),
            ('M 275 449 C 309 463 343 479 357 509',357,464,'29°'),
            ('M 70 389 H 274.16',127,368,'2.1555 BU'))[i]
        svg.append(f'<path d="{path}" transform="translate({x} 0)" fill="none" stroke="#276489" stroke-width="3" marker-end="url(#end)"/>')
        text(x+tx,ty,amount,18,'#225778',600,code=True)
        text(x,747,note,19,DETAIL)
    rect(26,820,1508,395,WHITE,16)
    text(48,865,'提前送回的反例',26,'#ab3c20',700)
    hit=result['early_return']
    high_drop=hit['drop_bracket_BU'][1]
    text(287,864,f'瞄准镜停在头顶，驾驶员下降约 {high_drop:.5f} BU 就触及净距限值。下图放大同一截面。',21,DETAIL)
    for i,(label,drop,volume) in enumerate([
        ('操纵杆下端',hit['test_drop_BU'],hit['overlap_BU3']),
        ('下降途中',1.98-result['samples'][11]['lift_BU'],result['samples'][11]['raised_overlap_BU3']),
        ('头盔靠近瞄准镜',1.98,result['samples'][-1]['raised_overlap_BU3'])]):
        x=47+i*500
        person=high.translate((0.,0.,-drop))
        shared=cut(person)^cut(raised)
        if abs((person^raised).volume()-volume)>1.e-10 or not shared.area()>1.e-7:
            raise ValueError('Check the contact slice at '+label)
        dims=(468,198)
        chart=((-1.512,4.384),.056) if i==0 else ((-1.469,4.336),.18)
        text(x,914,label,22,NAVY,700)
        text(x+468,914,f'下降 {drop:.5f} BU',19,DETAIL,500,True)
        rect(x,930,*dims,'#f0f5f6')
        overlay(svg,x,930,*dims,*chart,[(cut(raised),FIXED),(cut(person),MOBILE),(shared,COLLISION)])
        text(x,1171,f"相交 {volume*result['mm_per_BU']**3:.4f} mm³",21,'#a43a1f',600)
        text(x+468,1171,f'视野高 {chart[1]:g} BU',18,DETAIL,400,True)
    text(42,1260,'上排同尺度，机头在左。浅色为完整侧投影，深色为截面。图中只画 02_A、02_H 和 02_F，其他件及手扶位置请查预装回放。',21,NAVY,600)
    text(42,1302,'下排仅测驾驶员与瞄准镜，体积取自完整三维交集。首碰按 0.000001 BU 净距判定，左图再下压 0.002 BU 以显示干涉。',19,DETAIL)
    text(42,1338,'预装前七步瞄准镜均在前方。第 1 步直降时，两件沿前后方向至少隔开 0.47399 BU。合体名义高度 200 mm，1 BU 约 20.62924 mm。',19,DETAIL)
    svg.append('</svg>')
    return '\n'.join(svg)+'\n'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    parser.add_argument('--sight',action='store_true',help='Check pilot and sight sections')
    parser.add_argument('--baseline',type=Path)
    args=parser.parse_args()
    if not args.sight and not args.baseline:
        parser.error('Provide the checked v0.3.9 archive with --baseline')
    svg=pilot_drawing() if args.sight else drawing(args.baseline)
    target=HOME/'Pilot.svg' if args.sight else PAGE
    if args.write:
        target.write_text(svg,encoding='utf8',newline='\n')
    elif target.read_text(encoding='utf8')!=svg:
        raise ValueError('Review the saved sections in '+target.name)
    print('Checked the preparation and its counterexample.' if args.sight else
          'Checked six paired head sections at eighteen positions.',target.name)


if __name__=='__main__':
    main()
