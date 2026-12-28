# SPDX-License-Identifier: GPL-3.0-or-later
"""A11, A24 and A25. Distinguish bench assembly from in-place rotation.

The official motions remain fold ram, lift folded ram and lateral insertion
of the bars followed by the A08 clevises. The tests here deliberately try
a small rotation while the lower pin is seated. Do not convert numerical
contact brackets or positions of free holes into working angles.
"""
import argparse
import numpy as np

from assembly_review import Joint, assemble, routes
from helmet_retest import save, probe
from installation import read_table
from motion_check import CACHE, gap_box
from neck_check import chords
from placements import TRUSS, point
from retainers import pose
from revision_checks import body, scan, shape


def controls(mode):
    scan_data=scan(mode)
    mm=scan_data['mm_per_bu']
    steps=[s for s in read_table('Steps') if s['mode']==mode]
    groups,errors=assemble(mode,steps,scan_data)
    if errors:
        raise ValueError(errors)
    paths={t[1]:t for t in routes(mode,groups)}
    final=groups[steps[-1]['step']]
    def part(k):
        return body(k,mode)
    step,_,_,moving,_,angles,fold=paths['fold ram']
    name='Armor_11_Ram'
    if moving!={name} or paths['lift folded ram'][-1].initial!=(fold,max(angles)):
        raise ValueError('Check the ram release sequence')
    # Limit loading for the negative control on the fully assembled kit.
    # Reach bounds the displacement of any point up to 0.5 degrees.
    ram=part(name)
    bounds=ram.bounding_box()
    reach=fold.speed(shape(mode,name)[1])*.5+.005
    fixed={}
    for k in sorted(final-{name}):
        with np.load(CACHE/mode/(k+'.npz')) as data:
            v=data['xyz']
            if gap_box(bounds,tuple(v.min(0))+tuple(v.max(0)))<=reach:
                fixed[k]=part(k)
    samples=[.002,.005,.01,.02,.04,.06,.10,.15,.20,.30,.4,.5]
    hit=probe(name,ram,fold,fixed,samples,mm)
    if hit.get('clear'):
        raise ValueError('Check the occupied crosshead')
    print(mode,step,'locked ram',hit,flush=True)
    result=dict(ram_angle_to_release_deg=max(angles),pivot=fold.center,
                installed_attempt=hit,stations={})
    def sample(k,c,i):
        return [[round(x,7),round(y,7)] for x,y in chords(part(k),c,np.eye(3)[i])
                if y>-.13 and x<.13]
    for sign,side,link in ((1,'L','Armor_25'),(-1,'R','Armor_24')):
        pin='Armor_08_'+side
        foot='Armor_05' if mode=='Armor' else 'Cockpit_22_'+side
        tr=pose(mode,link)
        def ctr(label,x=0.):
            return point(tr,(sign*x,*TRUSS[label+'_yz']))
        def section(keys,c,i):
            return {k:sample(k,c,i) for k in keys}
        a=ctr('ear',.41)
        b=ctr('shoulder',.475)
        d=ctr('foot',.340)
        r=np.array(fold.center)+[sign*.266,0.,0.]
        row=dict(ear_Y=section([link,'Armor_11'],a,1),clevis_Z=section([link,pin],b,2),
                 lower_Y=section([link,foot,'Armor_23'],d,1),
                 ram_Z=section([name,'Armor_11'],r,2),trials=[])
        result['stations'][link]=row
        arm=part(link)
        for label in ('ear','shoulder','foot'):
            c=ctr(label)
            for sense in (1,-1):
                op=Joint(tuple(c),(sense,0.,0.))
                step,_,_,_,installed,_,_=paths['bar A'+link[-2:]]
                if foot not in installed or pin in installed:
                    raise ValueError('Incorrect seating order')
                # Pre-pin and post-pin tests are at the same bench. The
                # production installation checks use all static obstacles.
                other={k:part(k) for k in sorted(installed)}
                before=probe(link,arm,op,other,samples,mm)
                after=probe(link,arm,op,{**other,pin:part(pin)},samples,mm)
                if after.get('clear'):
                    raise ValueError(('review locked pivot',mode,link,label,sense))
                row['trials'].append(dict(step=step,axis=label,center=c.tolist(),
                                  sign=sense,before_pin=before,after_pin=after))
                print(mode,link,label,sense,before.get('obstacle'),after['obstacle'],
                      after['high'],flush=True)
    shape.cache_clear()
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    record=dict(library=scan('Armor')['parts_sha256'],mm_per_BU=scan('Armor')['mm_per_bu'],
                rays='Chord offsets in BU. X = +/-0.410 ear, 0.475 clevis, 0.340 lower pin, 0.266 ram.',
                trial_limit_deg=.5,units='deg, BU, mm3',reserve_BU=1.e-6)
    for mode in ('Armor','Combined'):
        record[mode]=controls(mode)
    save('Braces.json',record,args.write)


if __name__=='__main__':
    main()
