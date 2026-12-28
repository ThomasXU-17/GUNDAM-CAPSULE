# SPDX-License-Identifier: GPL-3.0-or-later
"""M36, K35/K36. Lift the door, draw the carriage, then open the helmet.

Travel, Neck, FlexTravel and Sweep cover the motions from rest. Add the
changed cross-pairs, verify carriage spring return and test the static
assembly. Both shoulder disks stay at rest. Neither white gun cover is
removed. Mass properties use equal density, with no estimate of friction.
"""
import argparse
from functools import lru_cache
from itertools import combinations
from math import radians
from collections import Counter

from assembly_review import assemble, routes, Compression, Hinge, Joint, Slide
from installation import read_table
from head_display import operations
from helmet_retest import save
from helmet_sweep import rectangles
from motion_check import checked_scan, gap_box, RESERVE, certify
from neck import LIMITS, mount
from neck_check import geometry, speed
from placements import turn, at, translate
from solid_mesh import solid, np
from support_check import balance, supports, STROKE, MIN_WITNESS

MODE='Combined'


def chest():
    steps=[s for s in read_table('Steps') if s['mode']==MODE]
    groups,issues=assemble(MODE,steps,checked_scan(MODE))
    if issues:
        raise ValueError(issues)
    seq=('installed door -RX','installed seat -Y door open')
    paths={p[1]:p for p in routes(MODE,groups) if p[1] in seq}
    for name in seq:
        step,_,_,keys,fixed,offsets,op=paths[name]
        if step!='M36' or keys|fixed!=groups['M36'] or keys&fixed:
            raise ValueError(name)
        yield name,keys,op,max(offsets)


def matrix(op,q):
    if isinstance(op,Joint):
        return op.matrix(q)
    if isinstance(op,Hinge):
        return at(op.center,op.center,turn(op.axis,radians(op.sign*q)))
    if not isinstance(op,Slide) or op.initial or op.setup:
        raise ValueError(op)
    return translate(*(np.asarray(op.direction)*q))


def transformed(geom,poses):
    out=dict(geom)
    for k,m in poses.items():
        v,f=geom[k]
        out[k]=(v@m[:3,:3].T+m[:3,3],f)
    return out


def report(geom,door,seat,scale):
    volumes,c,z,feet,hull,margin=balance(geom)
    def span(keys):
        vs=[geom[k][0] for k in keys]
        return np.min([v.min(axis=0) for v in vs],axis=0),np.max([v.max(axis=0) for v in vs],axis=0)
    a,b=span(geom)
    d,_=span(door)
    f,_=span(seat)
    r,s=span(['Armor_01_D'])
    return dict(size_mm=((b-a)*scale).tolist(),centroid_BU=c.tolist(),
                door_ymin_BU=d[1],seat_ymin_BU=f[1],rear_panel_ymax_BU=s[1],
                bottom_of_door_mm=(d[2]-z)*scale,bottom_of_rear_panel_mm=(r[2]-z)*scale,
                uniform_density_margin_mm=margin*scale,table_z_BU=z,
                feet=sorted(feet),support_polygon_mm2=hull.volume*scale**2,
                volume_BU3=sum(volumes.values()))


def parked(geom,mm,feet):
    """Static test on actual triangles. Probe -Z on each ordered pair."""
    boxes={k:tuple(v.min(axis=0))+tuple(v.max(axis=0)) for k,(v,_) in geom.items()}
    @lru_cache(18)
    def body(k):
        return solid(*geom[k])
    links={k:[] for k in geom}
    count=Counter()
    gaps=[]
    for a,b in combinations(sorted(geom),2):
        count['pairs']+=1
        if gap_box(boxes[a],boxes[b])>STROKE:
            continue
        first,second=body(a),body(b)
        if not (first^second).is_empty():
            raise ValueError(('overlap',a,b))
        gap=first.min_gap(second,STROKE+.001)
        if not gap>RESERVE:
            raise ValueError(('contact',a,b,gap))
        gaps.append((gap,a,b))
        if gap>STROKE:
            continue
        count['near']+=1
        for i,j in ((a,b),(b,a)):
            if (body(i).translate((0,0,-STROKE))^body(j)).volume()>MIN_WITNESS:
                links[i].append(j)
    paths=supports(links,feet)
    body.cache_clear()
    gap,a,b=min(gaps)
    return dict(**count,nearest=[a,b],gap_mm=gap*mm,down_probe_BU=STROKE,
                supported=len(paths),no_down_path=sorted(links.keys()-paths.keys()))


def verify():
    _,head,geom,mm=geometry(MODE)
    door,seat=chest()
    if len(geom)!=114 or len(door[1])!=3 or len(seat[1])!=6:
        raise ValueError('Recheck the installed groups')
    chassis=door[1]|seat[1]
    seq=[door,seat]+list(operations(MODE))
    result=dict(library=checked_scan(MODE)['parts_sha256'],mm_per_BU=mm,installed=len(geom),
                reserve_BU=RESERVE,changed_chest=sorted(chassis))
    poses={}
    rig=mount(MODE)
    bounds=LIMITS
    rates=speed(rig,head,geom,radians(max(map(abs,bounds))))
    @lru_cache(48)
    def tilt(v):
        return rig.poses(bounds[0]+(bounds[1]-bounds[0])*v,head)
    current=geom
    table={}
    table['rest']=report(geom,door[1],seat[1],mm)
    moves={}
    for name,keys,op,q in seq:
        m=matrix(op,q)
        if keys&poses.keys():
            raise ValueError(name)
        for k in sorted(keys):
            poses[k]=m
            moves[k]=(op,q)
        current=transformed(geom,poses)
        table[name]=report(current,door[1],seat[1],mm)
        print(name,table[name]['uniform_density_margin_mm'],flush=True)
        if name==seat[0]:
            # M36 travel uses the compressed tongue. Test its complete
            # return at the extended end, against all nearby fixed parts.
            catch=op.release
            key=catch.male
            b=solid(*current[key])
            def near(j):
                v=current[j][0]
                return gap_box(b.bounding_box(),tuple(v.min(0))+tuple(v.max(0)))<=catch.press+.001
            targets={j:solid(*current[j]) for j in geom if j!=key and near(j)}
            # The deflection law is local to the seated datum. Map the
            # extended neighbours back with the inverse translation.
            back=-q*np.array(op.direction)
            fixtures={j:v.translate(back) for j,v in targets.items()}
            result['extended_detent']=dict(certify(key,solid(*geom[key]),geom[key][0],
                                              fixtures,Compression(catch),0.,1.))
            del targets,fixtures
    result['poses']=table
    result['pitch_limits_deg']=bounds
    for a in bounds:
        rolled=transformed(current,rig.poses(a,head))
        table['open at '+str(a)]=report(rolled,door[1],seat[1],mm)
    del rolled
    # Other than the open-helmet law, only the neck and the four pairs
    # of actuator parts move with pitch. Existing tests cover unchanged
    # chest neighbours. Here both chest groups are parked at full travel.
    fixed={j:solid(*current[j]) for j in sorted(chassis)}
    cross=[]
    for k in sorted(rates):
        if rates[k]==0:
            continue
        a=solid(*geom[k])
        moving=k in moves
        if moving:
            op,q=moves[k]
            v=op.speed(geom[k][0])*q*1.0000001
        else:
            v=0.
        @lru_cache(10)
        def at_pose(t,u):
            x=op(a,t*q) if moving else a
            return x.transform(tilt(u)[k][:3])
        for j,b in fixed.items():
            # An unchanged part has zero opening speed. A positive upper
            # bound lets the same rectangle routine check pitch alone.
            row=rectangles(k,j,lambda t,u:(at_pose(t,u),b),
                  (max(v,1.e-10),radians(bounds[1]-bounds[0])*(rates[k]+v)))
            cross.append((row['certified_lower_BU'],k,j,row['boxes'],row['probes']))
        at_pose.cache_clear()
    lower,a,b,_,_=min(cross)
    result['chest_pitch']=dict(pairs=len(cross),lower_bound_BU=lower,pair=[a,b],
                               rectangles=sum(r[3] for r in cross),queries=sum(r[4] for r in cross))
    print(result['chest_pitch'],flush=True)
    err=0.
    for k,(op,q) in reversed(list(moves.items())):
        v,_=transformed({k:current[k]},{k:matrix(op,-q)})[k]
        err=max(err,np.linalg.norm(v-geom[k][0],axis=1).max())
    if err>1.e-8 or max(abs(v['volume_BU3']-table['rest']['volume_BU3']) for v in table.values())>1.e-7:
        raise ValueError('Rigid motion drift')
    result['reverse_max_BU']=err
    result['open']=parked(current,mm,table['rest']['feet'])
    print(result['open'],flush=True)
    # The high position need not latch. Also test an alternative display
    # with only the sensor lowered, including the direct route back down.
    sensor='Frame_13'
    low=dict(current)
    low[sensor]=geom[sensor]
    a=solid(*geom[sensor])
    op,q=moves[sensor]
    near={}
    for k,(v,f) in low.items():
        if k!=sensor and gap_box(a.bounding_box(),tuple(v.min(0))+tuple(v.max(0)))<=q+.001:
            near[k]=solid(v,f)
    result['sensor_with_open_helmet']=dict(certify(sensor,a,geom[sensor][0],near,op,0.,q))
    del near
    table['open with sensor down']=report(low,door[1],seat[1],mm)
    result['sensor_down']=parked(low,mm,table['rest']['feet'])
    print(result['sensor_down'],flush=True)
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    save('Installed.json',verify(),args.write)
