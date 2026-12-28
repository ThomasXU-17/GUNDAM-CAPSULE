# SPDX-License-Identifier: GPL-3.0-or-later
"""K30/K32 negative controls. Keep the barrels and all installed hardware.

A hypothetical axis or a hand-supported withdrawal is not a joint. Test
the M35 direction with the key still under the F12 bridge, followed by
the two directions about the remnant of the old pin. No registration of
these trials in the animation or assembly sequence.
"""
import argparse

from assembly_review import Joint, Slide
from head_display import operations
from helmet_retest import save, probe
from motion_check import RESERVE, certify
from neck_check import chords
from placements import head, point
from revision_checks import scan, shape
from solid_mesh import np

MODE='Combined'
FRONT=('Armor_12','Armor_13','Armor_14','Armor_15','Armor_16')


def tests():
    doc=scan(MODE)
    mat=head(MODE)
    inv=np.linalg.inv(mat)
    n=[p['id'] for p in doc['parts'] if p['installed']]
    if len(n)!=114:
        raise ValueError('Check the complete Combined assembly')
    # Load nearby objects only. Discard distant obstacles using a bound
    # on every point of the trial motions, with lid etc. included below.
    from motion_check import CACHE
    objects={}
    for k in sorted(n):
        with np.load(CACHE/MODE/(k+'.npz')) as z:
            if z['xyz'][:,2].max()<4.:
                continue
        objects[k]=shape(MODE,k)[0]
    def ray(key,p,i):
        return [[round(a,7),round(b,7)] for a,b in
                chords(objects[key].transform(inv[:3]),np.array(p),np.eye(3)[i])]
    p=(0.,-.18,3.28)
    cross={k:ray(k,p,0) for k in ('Armor_03','Armor_04','Armor_02_B',
                                    'Armor_02_A','Armor_02_A_R','Frame_13')}
    result=dict(library=doc['parts_sha256'],length='BU',angle='deg',reserve_BU=RESERVE,
                local_pin_yz=p[1:],closed_X=cross)
    key=(.189,0.,2.191)
    result['fork_Y']=dict(origin=key,material=ray('Armor_12',key,1))
    result['F12_Y']={str(z):ray('Frame_12',(.189,0.,z),1) for z in (2.129,2.245)}
    # Test K32 after K31. The alternate pull is a separate configuration.
    ops=[]
    for name,group,op,end in operations(MODE):
        if name.startswith('cheek'):
            break
        for k in sorted(group):
            objects[k]=op(objects[k],end)
            ops.append((k,op,end))
    result['parked']={k:end for k,_,end in ops}
    result['cases']=[]
    for draw in (0.,.06):
        held=dict(objects)
        if draw:
            shift=Slide(tuple(-mat[:3,1]))
            checks={}
            for k in FRONT:
                a=objects[k]
                if a.bounding_box()[2]-draw<4.01:
                    raise ValueError('Review front group prefilter')
                checks[k]=dict(certify(k,a,shape(MODE,k)[1],
                    {j:b for j,b in objects.items() if j not in FRONT},shift,0.,draw))
                held[k]=shift(a,draw)
            result['front_draw_after_opening']=checks
            result['fork_to_F12_BU']=held['Armor_12'].min_gap(held['Frame_12'],.25)
        for name,s in [('Armor_04',1),('Armor_03',-1)]:
            a=held[name]
            adjacent={k:b for k,b in held.items() if k!=name}
            slide=Slide(tuple(s*mat[:3,0]))
            r=probe(name,a,slide,adjacent,[.001,.002,.005,.01,.015,.02,.04,.06,.10,.16],doc['mm_per_bu'])
            row=dict(part=name,crest_draw_BU=draw,lateral_BU=r,attempts=[])
            result['cases'].append(row)
            print(name,draw,'slide',r,flush=True)
            for dx in (0.,.02,.06,.10,.16):
                if dx>r['certified_to']:
                    continue
                start=slide(a,dx)
                if start.bounding_box()[2]<5.:
                    raise ValueError('Review the spatial prefilter')
                # The two rotations are both about the remnant section.
                # X raises the nose. +/- Y raises the outboard edge.
                center=(s*(.35565+dx),*p[1:])
                for i,sign in ((0,-1),(1,-s)):
                    trial=Joint(tuple(point(mat,center)),tuple(sign*mat[:3,i]))
                    extent=trial.speed(start.to_mesh64().vert_properties[:,:3])
                    if extent>.9:
                        raise ValueError('Increase the prefilter margin')
                    q=probe(name,start,trial,adjacent,[.01,.025,.05,.1,.25,.5,1.],doc['mm_per_bu'])
                    row['attempts'].append(dict(dx_BU=dx,axis='XY'[i],sign=sign,
                                                local_center=center,rotation_deg=q))
                    print(name,dx,i,q,flush=True)
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    save('Cowls.json',tests(),args.write)
