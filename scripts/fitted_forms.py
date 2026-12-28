# SPDX-License-Identifier: GPL-3.0-or-later
"""Construct replacement parts from seated profiles after tool removal.

Never feed a replacement back into the shared gauges. The actual final
volumes are checked against the drawing, separately from milling loss.
"""
from solid_mesh import np, solid
from solid_check import check_mesh


def machine(directory, records):
    from solid_build import finish, save
    import cranial, aerial, optical_spine, front_lugs, helmet_clearance

    def read(key):
        with np.load(directory/(key+'.npz')) as z:
            return solid(z['v'],z['f'],z['t'])

    completed=set()
    for stage in (cranial.profiles,aerial.profiles,optical_spine.profiles,front_lugs.profiles,
                  helmet_clearance.profiles):
        for key,body,limits,genus in stage(read):
            if key in completed or len(body.decompose())!=1:
                raise ValueError((key,'duplicate, disconnected or hollow form'))
            v,f,t,pivot,chip,void,filled=finish(key,body)
            accepted=check_mesh(key,v-pivot,f,round_world=False)
            amount=accepted.volume()
            if (max(chip,void,filled)>1.e-6 or not limits[0]<amount<limits[1]
                    or (genus is not None and accepted.genus()!=genus)):
                raise ValueError((key,amount,accepted.genus(),chip,void,filled))
            record=records[key]
            record['gauge_volume_BU3']=read(key).volume()
            record['replacement_volume_BU3']=amount
            save(directory/(key+'.npz'),v=v,f=f,t=t,pivot=pivot)
            completed.add(key)
            print(key,'formed',len(f),round(amount,7),'BU3',flush=True)

