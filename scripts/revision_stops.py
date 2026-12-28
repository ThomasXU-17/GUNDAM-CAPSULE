"""Two-build, installed-armour first-contact comparisons for v0.3.9.

Use scan caches made by Blender verify.py in both roots. A pair test removes
other obstructions mathematically. It never grants permission to run later
stages of a blocked sequence or to remove material from either part.
"""
import argparse
import csv
from functools import lru_cache
import io
import json
from pathlib import Path
from assembly_review import assemble, routes
from installation import read_table
from motion_check import RESERVE, certify, checked_scan, digest, read, solid, np, ROOT

OUT=ROOT/'references/data/engineering/revision039/FirstHits.csv'


def cases(mode):
    yield 'crown hinge','Armor_02_B','Armor_04'
    for side,cheek,shell in (('L','Armor_20','Frame_08'),('R','Armor_19','Frame_07')):
        panel='Armor_01_'+side
        yield 'side swing '+side,panel,'Armor_13'
        yield 'cheek '+side,cheek,panel
        if mode=='Combined':
            yield 'cheek '+side,cheek,shell


def first(arm,xyz,moving,stop,other,op):
    """Bracket the safety-reserve crossing and certify the clear prefix."""
    def distance(a):
        return float(op(arm,a).min_gap(stop,.004))
    zero=distance(0.)
    if not RESERVE<zero<.004:
        raise ValueError((moving,other,'check the initial pose',zero))
    last=0.
    for t in np.arange(.01,1.001,.01):
        if distance(t)<=RESERVE:
            break
        last=t
    else:
        raise ValueError((moving,other,'no crossing within one degree'))
    for _ in range(13):
        mid=(last+t)*.5
        if distance(mid)>RESERVE:last=mid
        else:t=mid
    clear=max(0.,last-.001)
    ruled=certify(moving,arm,xyz,{other:stop},op,0.,clear)
    if not distance(last)>RESERVE>=distance(t):
        raise ValueError('Nonrepeatable reserve crossing')
    return dict(rest_BU=format(zero,'.10g'),clear_through_deg=format(clear,'.10g'),
                clear_intervals=ruled['intervals'],reserve_BU=RESERVE,
                bracket_low_deg=format(last,'.10g'),bracket_high_deg=format(t,'.10g'))


def rows(baseline):
    for mode in ('Armor','Combined'):
        data=checked_scan(mode)
        steps=[r for r in read_table('Steps') if r['mode']==mode]
        groups,issues=assemble(mode,steps,data)
        if issues:raise ValueError(issues)
        paths={r[1]:r for r in routes(mode,groups)}
        for version,folder in (('v0.3.8',baseline),('v0.3.9',ROOT)):
            home=folder/'cache/print_audit'
            scan=read(home/mode/'scan.json')
            check=read(home/'solids.json')[mode]
            if (check['scan_sha256']!=digest(home/mode/'scan.json') or
                    check['sha256']!=digest(folder/'checkpoints'/(mode+'.blend')) or
                    check['parts_sha256']!=digest(folder/'assets/Parts.blend') or
                    check['parts_sha256']!=scan['parts_sha256'] or
                    check['summary']['volume_overlaps'] or check['summary']['surface_crossings']):
                raise ValueError('Run verify.py on '+str(folder))

            @lru_cache(None)
            def mesh(k):
                p=home/mode/(k+'.npz')
                if digest(p)!=scan['arrays_sha256'][k]:
                    raise ValueError('Stale scan for '+k)
                with np.load(p) as f:
                    xyz=f['xyz']
                    return solid(xyz,f['triangles']),xyz

            for name,moving,other in cases(mode):
                sid,_,unit,movers,_,_,op=paths[name]
                if moving not in movers or other in movers or unit!='deg':
                    raise ValueError('Recheck hinge '+name)
                arm,xyz=mesh(moving)
                yield dict(version=version,mode=mode,axis_source=sid,path=name,
                           moving=moving,fixed=other,**first(arm,xyz,moving,mesh(other)[0],other,op))
            mesh.cache_clear()


def rear_bearing(baseline):
    """Check exactly which rear surfaces changed after the two posts were retired.

    Sample the carrier in the original drawing axes, independently of its
    shifted centroid. The masks only label observations. Neither mesh is cut.
    Check both shaft ends and the unmodified parts by direct measurements too.
    """
    import logic_delta
    from igl import point_mesh_squared_distance
    from nape_register import CARRIER, HATCH, NAPE_FINAL
    from neck_check import chords
    from solid_check import MIN_GAP
    a,_,old,scale=logic_delta.read_library(baseline,None)
    b,_,new,now=logic_delta.read_library(ROOT,None)
    keep=[HATCH,'Armor_01_C','Armor_01_Arm_L','Armor_01_Arm_R']
    if now!=scale or any(a[k]['sha256']!=b[k]['sha256'] for k in keep):
        raise ValueError('Check rear lid, mounts and unit scale')
    key='Armor_01_Frame'
    if CARRIER!=key or NAPE_FINAL!=(0.,1.307,-.013):
        raise ValueError('Rear bearing datum has moved')
    out=dict(mm_per_BU=scale,carrier=key,axis_origin_BU=NAPE_FINAL,
             retained={k:a[k]['sha256'] for k in keep},samples={})
    for version,book,source,target in [('v0.3.8',a,old[key],new[key]),
                                      ('v0.3.9',b,new[key],old[key])]:
        v,f=source
        p=np.vstack((v,v[f].mean(axis=1)))
        x,y,z=np.abs(p[:,0]),p[:,1],p[:,2]
        # The original drawing put the posts at |X|=.306. The former pin
        # was already trimmed at .4231. Pad only for float32 roundoff.
        eps=1.e-5
        posts=(abs(x-.306)<=.046+eps)&(abs(y-1.44)<=.075+eps)&(abs(z-.676)<=.5135+eps)
        seats=(x>=.258-eps)&(x<=.4231+eps)&(np.hypot(y-1.33,z-.223)<=.131+eps)
        pads=(abs(x-.315)<=.070+eps)&(abs(y-1.39)<=.064+eps)&(abs(z-.268)<=.1025+eps)
        outside=~(posts|seats|pads)
        lower=z<.09
        gap=np.sqrt(point_mesh_squared_distance(p,*target)[0])
        if not (gap[outside].max()<MIN_GAP and gap[lower].max()<1.e-6):
            raise ValueError('Check retained rear carrier surfaces')
        obj=solid(v,f)
        section={}
        for sign in (-1,1):
            for pos,expected in ((.21,[-.087,.061]),(.53,[-.0405,.0145])):
                cut=chords(obj,np.array([pos*sign,1.307,0.]),np.eye(3)[2])
                if len(cut)!=1 or not np.allclose(cut[0],expected,rtol=0,atol=1.e-6):
                    raise ValueError((version,sign,pos,'shaft section',cut))
                section[str(pos*sign)]=[round(float(q),8) for q in cut[0]]
        rays=[]
        for sign in (-1,1):
            for pos,height in ((.297,.22),(.306,.40),(.306,.62),(.306,.82),(.306,1.)):
                cut=chords(obj,np.array([pos*sign,0.,height]),np.eye(3)[1])
                if len(cut)!=(1 if version=='v0.3.8' else 0):
                    raise ValueError((version,sign,pos,height,'post or journal',cut))
                rays.append(dict(x=pos*sign,z=height,y=[[round(s,8),round(t,8)] for s,t in cut]))
        out['samples'][version]=dict(sha256=book[key]['sha256'],
            outside_count=int(outside.sum()),lower_count=int(lower.sum()),
            outside_max_BU=round(float(gap[outside].max()),11),
            lower_max_BU=round(float(gap[lower].max()),11),
            shaft_x_to_z_BU=section,side_rays_BU=rays)
    return out


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline',type=Path,required=True)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    record=OUT.with_name('Rear.json')
    rear=json.dumps(rear_bearing(args.baseline),allow_nan=False,indent=2)+'\n'
    results=list(rows(args.baseline))
    buf=io.StringIO()
    writer=csv.DictWriter(buf,fieldnames=list(results[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(results)
    if args.write:OUT.write_text(buf.getvalue(),encoding='utf-8',newline='\n')
    elif OUT.read_text(encoding='utf-8-sig')!=buf.getvalue():raise ValueError('Stale first hits')
    if args.write:record.write_text(rear,encoding='utf-8',newline='\n')
    elif record.read_text(encoding='utf-8-sig')!=rear:raise ValueError('Stale rear carrier check')
    print('Checked rear carrier and',len(results),'hinge and stationary part comparisons')


if __name__=='__main__':
    main()
