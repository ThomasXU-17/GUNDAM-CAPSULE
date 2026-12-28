"""Local datums shared by positive stock, keyed sockets and motion checks."""

JAW=(0.,-1.397,.149)
CHEEK=(.852,-.635,.911)
NAPE=(0.,1.33,.223)
CROWN=(0.,1.41,2.07)
FOREHEAD=(0.,-1.312,2.80)
RAM=(0.,.396,1.806)
RAM_FOLD=152.
FLAP=(1.119,-1.637,4.703)
FLAP_ANGLE=90.
HINGE_ANGLES={'jaw':90.,'cheek':70.,'nape':90.}


def face_routes(mode,g,arc,samples):
    """Angles refer to the head's local axes, before the display pitch."""
    import placements
    from assembly_review import Joint, Slide
    t=placements.head(mode)
    def hinge(p,axis,sign=1,stationary=()):
        return Joint(tuple(placements.point(t,p)),tuple(sign*t[:3,axis]),stationary)
    solo=mode=='Armor'
    step='A04' if solo else 'M27'
    rear='A02' if solo else 'M32'
    jaw={'Armor_18'}
    jaw_hinge=hinge(JAW,0)
    yield step,'chin hinge','deg',jaw,g[step]-jaw,arc,jaw_hinge
    pin=g['A03' if solo else 'M25']-jaw
    yield ('A03' if solo else 'M25','jaw clip','BU',jaw,pin,samples(.5),
           Slide(tuple(-t[:3,2]),(jaw_hinge,HINGE_ANGLES['jaw'])))
    for sign,side in placements.SIDES:
        p=(sign*CHEEK[0],*CHEEK[1:])
        sidepart={'Armor_20' if sign>0 else 'Armor_19'}
        angles=[deg for deg in arc if deg<=HINGE_ANGLES['cheek']]
        op=hinge(p,2,sign,(('Armor_18',),jaw_hinge,HINGE_ANGLES['jaw']))
        yield step,'cheek '+side,'deg',sidepart,g[step]-sidepart,angles,op
        yield ('A03' if solo else 'M26','fit cheek '+side,'BU',sidepart,{'Armor_21'},
               samples(.5),Slide(tuple(t[:3,2])))
    from helmet_links import mount,ANGLE
    from retainers import latch
    attach='A02' if solo else 'M25'
    close='A06' if solo else 'M32'
    prior=g['A05' if solo else 'M31']
    for sign,side in placements.SIDES:
        panel={'Armor_01_'+side}
        link='Armor_01_Arm_'+side
        pivot=hinge(mount(sign),2,sign)
        open_arm=(pivot,ANGLE)
        out=(sign,0.,0.)
        # The double flats align with the radial mouth only when open.
        yield attach,'link pivot '+side,'BU',{link},{'Armor_01_Frame'},samples(.38),Slide(out,open_arm)
        yield (close,'side panel '+side+' release','BU',panel,prior-panel,samples(.71),
               Slide(out,open_arm,fixtures=(((link,),pivot,ANGLE),),release=latch(close,side)))
        yield (close,'side swing '+side,'deg',panel|{link},prior-panel-{link},
               sorted({a for a in arc if a<=ANGLE}|{ANGLE}),pivot)
    hatch={'Armor_01_D'}
    from nape_register import NAPE_FINAL
    swing=hinge(NAPE_FINAL,0,-1)
    yield rear,'rear panel','deg',hatch,g[rear]-hatch,arc,swing
    yield (rear,'rear pivot','BU',hatch,g[rear]-hatch,samples(.55),
           Slide(tuple(t[:3,1]),(swing,HINGE_ANGLES['nape'])))
