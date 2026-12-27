"""Test the seven closed catches in the moving saddle frame and rigid pull-off at both ends.

The forced offsets are *negative* controls. Actual removal follows the neutral
instructions, with flexures released, in mechanism_check and motion_check.
"""
import json
import math
import numpy as np

from installation import OUT
from mechanism_check import MIN_BLOCK
from neck import mount
from neck_check import geometry, place, text_hash, stamp
from restraint_check import extend
from retainers import CATCHES
from saddle import bearings
from solid_mesh import solid
from support_check import intersections, STROKE

OFFSET=.043


def locked(rig,head,geom,angles):
    # Use the actual manual release direction, rotated with the socket.
    pins=[(j.female,j.world[:3,2]) for j in CATCHES if j.mode==rig.mode and j.pin.startswith('saddle_')]
    balls=[(j.female,np.array((0.,0.,-1.))) for j in bearings(rig.mode)]
    if len(pins)!=2 or len(balls)!=5 or not {k for k,_ in pins}<=head:
        raise ValueError('Incomplete lock set')
    pairs=pins+balls
    solids={k:solid(*geom[k]) for k in ['Frame_15',*(p[0] for p in pairs)]}
    for angle in angles:
        moves=rig.poses(angle,head)
        body=moves['Frame_15']
        saddle=solids['Frame_15'].transform(body[:3])
        evidence={}
        for key,axis in pairs:
            direction=body[:3,:3]@axis
            mate=solids[key]
            if key in moves:
                mate=mate.transform(moves[key][:3])
            displaced=mate.translate(OFFSET*direction)
            block=(displaced^saddle).volume()
            if not math.isfinite(block) or block<=MIN_BLOCK:
                raise ValueError(('Unlocked mating face',rig.mode,key,angle,block))
            evidence[key]=float(format(block,'.10g'))
        yield dict(angle_deg=angle,forced_overlap_BU3=evidence)


def rigid(rig,head,geom,scale,angle):
    # The all-subsets test uses the same world directions as the neutral report.
    world=place(geom,rig.poses(angle,head))
    items={k:solid(*vf) for k,vf in world.items()}
    rows=[]
    for key,directions in intersections(items).items():
        edges={('plus_' if a[0]=='+' else 'minus_')+a[1].lower():' '.join(sorted(h))
               for a,h in directions.items()}
        rows.append(dict(part=key,stroke_BU=STROKE,**edges))
    record,summary=extend(rig.mode,rows,items,scale)
    # Still test the complete pose. A loose empty-gun surround must come
    # out alone along its own barrel axis. It must never become a witness
    # for retaining the underlying frame or a hydraulic assembly.
    expected={('+X','Frame_08_Rim'),('-X','Frame_07_Rim')} if rig.mode=='Frame' else set()
    exits={(r['axis'],r['members']) for r in record if r['status']=='clear'}
    if (exits!=expected or len(summary)!=6 or
            sum(r['group_exits']+r['single_exits'] for r in summary)!=len(expected)):
        raise ValueError((rig.mode,angle,'Unexpected rigid withdrawal',summary))
    result=dict(angle_deg=angle,axes=summary,probes=record)
    if expected:
        loose={member for _,member in expected}
        # Remove both surrounds and all edges to them. Re-run the original
        # no-free-subset test on all 35 structural members, on all six axes.
        core={key:value for key,value in items.items() if key not in loose}
        reduced=[]
        for r in rows:
            if r['part'] not in core:
                continue
            reduced.append({k:(' '.join(sorted(set(v.split())-loose))
                           if k.startswith(('plus_','minus_')) else v) for k,v in r.items()})
        tests,axes=extend(rig.mode,reduced,core,scale)
        if len(axes)!=6 or not all(r['rigidly_held'] for r in axes):
            raise ValueError((rig.mode,angle,'Unretained core after removing surrounds',axes))
        result['without_surrounds']=dict(axes=axes,probes=tests)
    return result


def run():
    path='references/data/engineering/assembly/Pitch.json'
    packet=json.loads((OUT/'Pitch.json').read_text(encoding='utf8'))
    if not stamp().items()<=packet['inputs'].items() or any(text_hash(k)!=v for k,v in packet['inputs'].items()):
        raise ValueError('Run neck_check.py first')
    inputs={key:text_hash(key) for key in (path,'scripts/neck_retention.py','scripts/restraint_check.py',
                                           'scripts/access_check.py','scripts/mechanism_check.py','scripts/retainers.py')}
    data={}
    for mode,book in packet['modes'].items():
        _,head,geom,scale=geometry(mode)
        rig=mount(mode)
        tests=list(locked(rig,head,geom,sorted(map(float,book['probes']))))
        print(mode,len(tests)*7,'locked pin and ball witnesses',flush=True)
        endpoints=[rigid(rig,head,geom,scale,a) for a in book['limits']]
        data[mode]=dict(catches=tests,endpoints=endpoints)
    if any(text_hash(k)!=v for k,v in inputs.items()):
        raise ValueError('Evidence changed during pull-off tests')
    result=dict(inputs=inputs,offset_BU=OFFSET,modes=data)
    (OUT/'PitchLocks.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',
                                       encoding='utf8',newline='\n')
    print('Neck and actuators retained at both limits. Frame surrounds can slide out along X.')


if __name__=='__main__':
    run()
