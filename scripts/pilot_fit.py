# SPDX-License-Identifier: GPL-3.0-or-later
"""C02_A bucket and C02_H occupant, separated in their common seat datum.

The old occupied envelope is a gauge for surrounding parts only. The tray
and the removable figure are made from two independent positive drawings.
See V2_05106 / V2_05214 for the split and V1_04664 / V1_04671 for withdrawal.
"""
from placements import MECHANISMS
from solid_mesh import Manifold, OpType, solid, arrays, np

SEAT='Cockpit_02_A'
PILOT='Cockpit_02_H'
SPEC=MECHANISMS['removable_pilot']
ORIGIN=SPEC['seat_origin']


def footwells(body):
    """Recess the top skin for the soles, retaining the bottom and side rails."""
    from appearance import rounded, stamped
    for sign in (-1,1):
        well=rounded(.269,.619,.023).extrude(.234).translate(
            (sign*.192,ORIGIN[1]-.868,ORIGIN[2]+.148))
        body-=stamped(well,2)
    return body


def fit_occupant(blank,seat,cutters,folder,records,others):
    """Fit the boot bevel, then form the keyed, ramped back recess.

    The socket opens rearward. Its lower wall runs out on the reclined
    bolster so the tab leaves the back as the pilot tips over the knees.
    The console, lens, scope and guides keep their previous clearances.
    """
    from solid_build import clean, cutter, finish, save
    from end_profiles import transverse, polygon
    from solid_mesh import self_hits
    toe=polygon([(-1.17,.08),(-.958,.08),(-.958,.222),(-1.085,.267),(-1.17,.267)],.003)
    body=blank-transverse(toe,-.32,.32,12).translate(ORIGIN)
    body=Manifold.batch_boolean([body,*cutters],OpType.Subtract)
    body=clean(body-cutter(seat,(0.,0.,0.)))
    y=SPEC['key_center_in_seat'][1]-SPEC['key_size'][1]/2-.003
    top=SPEC['key_center_in_seat'][2]+SPEC['key_size'][2]/2+.002
    # Stop the runout at the bolster. A longer cut needlessly opens a
    # vertical channel into the lower back (compare VID-V2-005214).
    ramp=polygon([(y,.983),(.290,.857),(.46,.857),(.46,top),(y,top)],.005)
    half=SPEC['socket_width']/2
    body-=transverse(ramp,-half,half,1).translate(ORIGIN)
    v,f,t,pivot,chip,void,filled=finish(PILOT,body)
    pilot=solid(v,f)
    removed=100.*(1.-pilot.volume()/blank.volume())
    gap=pilot.min_gap(seat,.01)
    if (not 5.<removed<16. or not .0001<gap<.002 or max(chip,void,filled)>1.e-6
            or len(body.decompose())!=1 or len(self_hits(v-pivot,f))):
        raise ValueError((PILOT,'inspect occupant',removed,gap,chip,void,filled))
    save(folder/(PILOT+'.npz'),v=v,f=f,t=t,pivot=pivot)
    records[PILOT]=dict(removed_pct=removed,offcut_pct=chip,void_pct=void,
                         filled_pocket_pct=filled,mating_tools=[*others,'C02_A'])
    print('C02_H',len(f),'seat gap',gap,'BU',flush=True)
