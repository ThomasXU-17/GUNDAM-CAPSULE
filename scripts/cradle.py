"""Unpack F03 on its two main journals before choosing either layout.

The folded datum is common to both kits. Keep the small links on their
lower axles. In F01 the blue member stays attached to the centre. In M01
it is removed while the black centre is still between the two arms.
"""
import math
import numpy as np
import placements

SPREAD=.196
OFF=.52
FOLD=90.


def folded_link():
    """Additional rotation required to match the common preassembled link."""
    arm=placements.frame('Combined')
    relative=np.linalg.inv(arm['Frame_03_C']) @ arm['Frame_03_Link_L']
    return math.degrees(math.atan2(relative[2,1],relative[1,1]))


def paths(mode,line,swivel):
    from assembly_review import Slide, Hinge, Joint
    poses=placements.frame(mode)
    combined=mode=='Combined'
    step='M01' if combined else 'F01'
    centre='Frame_03_A'
    blue='Frame_03_Neck'
    axis=(1.,0.,0.)
    pivot=tuple(placements.point(poses[centre],(0.,.298,.515)))
    main=Joint(pivot,axis)
    def angle(T):
        return math.degrees(math.atan2(T[2,1],T[1,1]))
    # Use the orientation of the actual master in each layout.
    sweep=FOLD-angle(poses[centre])+angle(poses['Frame_03_C'])
    folded=((centre,),main,sweep)
    arms=set()
    holds=[]
    parked=[]
    for s,side in placements.SIDES:
        arm='Frame_03_C' if s==1 else 'Frame_03_B'
        link='Frame_03_Link_'+side
        pair=(arm,link)
        arms.update(pair)
        out=Slide((s,0.,0.))
        if combined:
            from actuators import LINK_ANGLE
            foot=tuple(placements.point(poses[arm],(s*.56,-1.019,.549)))
            tilt=Hinge(foot,sign=-1)
            holds.append(((link,),tilt,folded_link()))
            parked.extend([((link,),tilt,LINK_ANGLE),(pair,out,SPREAD)])
            yield swivel(step,'park link '+side,{link},{arm,centre},
                         Joint(foot,(-1,0,0),setup=(((link,),out,SPREAD),),
                               fixtures=(((arm,),out,SPREAD),)),LINK_ANGLE)
        holds.append((pair,out,SPREAD))
    if combined:
        # The neck master is stored against C22. At unpacking it is still
        # on F03_A, so return it to the original drawing datum before
        # rotating both parts about the large journal.
        rel=poses[centre] @ np.linalg.inv(poses[blue])
        shift=rel[:3,3]
        stem=((blue,),Hinge((0.,0.,0.)),angle(rel))
        offset=((blue,),Slide(tuple(shift/np.linalg.norm(shift))),float(np.linalg.norm(shift)))
        seated=(stem,offset,((blue,),main,sweep))
        pull=main.matrix(sweep)[:3,:3]@poses[centre][:3,2]
        yield line(step,'unpack neck',{blue},arms|{centre},
                   Slide(tuple(pull),setup=seated,fixtures=(*holds,folded)),.77)
        yield swivel(step,'centre pivot',{centre},arms,
                     Joint(pivot,axis,fixtures=tuple(holds)),sweep)
        yield line(step,'nose and neck',{blue,'Cockpit_22_L','Cockpit_22_R'},
                   arms|{centre},Slide((0,0,1),fixtures=tuple(parked)),1.1)
    else:
        cradle={blue,centre}
        for s,side in placements.SIDES:
            arm='Frame_03_C' if s==1 else 'Frame_03_B'
            link='Frame_03_Link_'+side
            pair={arm,link}
            # Start at the folded, engaged journal, not the final width.
            prestage=((tuple(sorted(pair)),Slide((s,0.,0.)),SPREAD),)
            yield line(step,'remove folded arm '+side,pair,cradle,
                       Slide((s,0.,0.),setup=prestage,fixtures=(folded,((blue,),main,sweep))),OFF-SPREAD)
        apart=tuple((pair,motion,OFF) for pair,motion,_ in holds)
        yield swivel(step,'centre pivot',cradle,arms,Joint(pivot,axis,fixtures=apart),sweep)
