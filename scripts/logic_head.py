"""Compare alternate readings of M24, M26, M29 and M30 on reopened solids."""
import json
from pathlib import Path
from functools import lru_cache
from motion_check import CACHE, checked_scan, certify, gap_box
from solid_mesh import solid, np
from placements import head
from guide_check import fixtures, law
from installation import OUT

@lru_cache(None)
def body(k):
    with np.load(CACHE/'Combined'/(k+'.npz')) as f:
        return solid(f['xyz'], f['triangles'])


def check(name, action, fixed, remove=(), add=()):
    run, = action['runs']
    op = law(run)
    if action.get('locks'):
        raise ValueError("requires a separate flex check")
    distance=max(run['start'],run['stop'])
    moving=set(run['moving'])
    keep = (set(fixed)-moving-set(remove))|set(add)
    offset=fixtures(action)
    rest={k:body(k).transform(offset[k][:3]) if k in offset else body(k) for k in keep}
    clear=True
    for k in sorted(moving):
        candidate=body(k)
        if k in offset:
            candidate=candidate.transform(offset[k][:3])
        v=candidate.to_mesh64().vert_properties[:,:3]
        try:
            for other,b in rest.items():
                if gap_box(candidate.bounding_box(),b.bounding_box()) <= 0 and not (b^candidate).is_empty():
                    raise ValueError('overlap at rest '+other)
            results=certify(k,candidate,v,rest,op,0.,distance)
            print(name,k,len(keep),'fixed',results['intervals'],'intervals clear',flush=True)
        except ValueError as e:
            clear=False
            print(name,k,'BLOCKED',str(e)[:210],flush=True)
    return clear


def compare():
    checked_scan('Combined')
    steps={s['id']:s for s in json.loads((OUT/'Guide.json').read_bytes())['modes']['Combined']['steps']}
    def shot(s,n):
        return steps['M'+str(s)]['actions'][n-1]
    sensor = body("Frame_13")
    roof=body('Armor_02_B')
    # Positive pitch about the sensor front raises the tail without shifting the post.
    base=head('Combined')
    from scipy.spatial.transform import Rotation
    for a in (0,1,3,6,9,12):
        m=np.eye(4)
        m[:3,:3]=Rotation.from_euler('x',a,degrees=True).as_matrix()
        p=np.array([0.,-.8,2.835])
        m[:3,3]=p-m[:3,:3]@p
        posed=sensor.transform((base@m@np.linalg.inv(base))[:3])
        print('M24 tail up',a,'roof gap BU (cap 0.01)',round(roof.min_gap(posed,.01),7),
              'volume BU3',round((roof^posed).volume(),8),
              'seat intersection',round(sum((body(k)^posed).volume() for k in
              ('Armor_02_A','Armor_02_A_R')),8),flush=True)
    a=shot(26,6)
    trial=dict(a,pose={k:v for k,v in a['pose'].items() if k not in ('Armor_19','Armor_20')})
    if check("M26 closed cheeks",trial,trial['shown']):
        raise ValueError("Revisit the cheek clearance hypothesis")
    if not check("M26 open cheeks",a,a['shown']):
        raise ValueError("Standard inner-face loading failed")
    # Keep the full subassemblies together, including the two small surrounds.
    for n,expected in enumerate(({"Frame_08","Frame_08_Rim"},
                                 {"Frame_09","Frame_10","Frame_11"},
                                 {"Frame_07","Frame_07_Rim"}),1):
        a=shot(29,n)
        if set(a['runs'][0]['moving'])!=expected or not check("M29 booklet",a,a['shown']):
            raise ValueError(f"Check M29.{n} loading sequence")
    for n,side in ((1,'Frame_08'),(4,'Frame_07')):
        rim=side+'_Rim'
        for index in (n,n+1,n+2):
            a=shot(30,index)
            barrel=index==n+1
            if (side not in a['shown'] or (rim in a['shown'])==barrel or
                    (not barrel and a['runs'][0]['moving']!=[rim])):
                raise ValueError(f"Check M30.{index} frame and surround")
            if not check("M30 frame fixed",a,a['shown']):
                raise ValueError(f"Blocked M30.{index}")


if __name__=='__main__':
    compare()
