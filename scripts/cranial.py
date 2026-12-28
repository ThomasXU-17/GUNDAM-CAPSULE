# SPDX-License-Identifier: GPL-3.0-or-later
"""Posterior windows, removable central hatch and paired cranial shells.

Dimensions are local to the unpitched head. The rear rails 04/05 from F10
and M31 are distinct from the detachable muzzle surrounds at M30.
"""
from manifold3d import CrossSection
from solid_mesh import Manifold, OpType, arrays, np, solid, union
from appearance import rounded, stamped
from end_profiles import polygon, transverse


def back(profile, base, depth, tag, curve, spacing=.050):
    """XZ profile extruded in -Y, sampled before bending onto the back arc."""
    flat=profile.extrude(depth).refine_to_length(spacing)
    def shape(v):
        x,z,t=v.T
        return np.column_stack([x,base+curve(x,z)-t,z])
    return stamped(flat.warp_batch(shape).simplify(.000025),tag)


def rail_arc(x,z):
    return 1.318-.309*x*x


def window(sign):
    # From the back, the continuous stile is inboard. The top land directly
    # over the vertical stile passes just under the A01 carrier. The stepped
    # outer stile carries both circular ears (upper one is smaller).
    rim=polygon([
        (.058,.120),(.087,.0735),(.726,.0735),(.855,.250),
        (.855,.440),(.822,.488),(.822,.703),(.859,.774),
        (.859,1.097),(.732,1.245),(.588,1.245),(.514,1.174),
        (.417,1.174),(.356,1.042),(.254,1.042),(.254,1.018),
        (.194,1.018),(.194,1.042),(.058,1.042),(.058,.757),(.092,.716),(.092,.535),(.058,.490)],.013)
    opening=polygon([(.169,.234),(.213,.177),(.678,.177),
                     (.748,.285),(.748,1.038),(.685,1.119),
                     (.621,1.119),(.548,1.075),(.480,1.075),(.408,.960),
                     (.201,.960),(.169,.921)],.023)
    blank=back(rim-opening,0.,.106,1,rail_arc)
    for x,z,r in ((.837,1.028,.039),(.819,.556,.056)):
        boss=CrossSection.circle(r,32).translate((x,z))
        bead=CrossSection.circle(r*.72,32).translate((x,z))
        blank+=back(boss,.012,.117,1,rail_arc)
        blank+=back(bead,.018,.019,2,rail_arc)
    bevel=polygon([(.761,.172),(.802,.228),(.870,.312),
                   (.870,.405),(.827,.406),(.763,.292)],.008)
    blank+=back(bevel,.018,.106,1,rail_arc)
    return blank if sign>0 else blank.mirror((1.,0.,0.))


def seat_window(sign,case,carrier):
    """The frame enters from the rear after both half heads are on the carrier."""
    from solid_build import cutter
    b=window(sign)
    for j in (case,carrier):
        # The forward edge of the rail lies behind Y=0.96. Only the
        # rear surface can bear on it in the withdrawal direction.
        mating=j.trim_by_plane((0.,1.,0.),.883)
        b-=cutter(mating,(0.,-.86,0.))
    return b



# F11. The centre module is absent at M31. The outer four columns then
# move laterally with the cranial halves, below the A01 swing-arm bearings.
PITCH=.222
Z0=1.204
STEP=.206
WIDTH=1.5*PITCH
REVEAL=.0014


def deck_arc(x,z):
    h=z-Z0
    return (1.264+.024*np.maximum(1.-(x/.333)**2,0.)-.102*x*x
            -.296*h-.433*h*h+.005*np.maximum(1.-h/.066,0.))


def tile(x,z,width,depth,row,tag):
    # Each shingle has real return faces. The two upper courses overlap
    # at a jog in the lower edge. Curved corners terminate the last row.
    w=width/2-.005
    if row==0:
        outline=rounded(2*w,depth-.008,.035).translate((x,z+depth/2))
    else:
        pts=[(-w,.043),(-w+.044,.005),(w-.020,.005),(w,.031),
             (w,depth-.005),(.047,depth-.005),(.047,depth-.043),
             (.013,depth-.043),(-.009,depth-.005),(-w,depth-.005)]
        outline=polygon(pts,.007).translate((x,z))
    return back(outline,.0,.048,tag,deck_arc,.032)


def centre_hatch():
    # Local thickness 0.084 in Y over the curved portion. Leave the ends
    # of the two feet just above the registered shoulders on 04 and 05.
    panel=rounded(2*WIDTH,3*STEP,.012).translate((0,Z0+1.5*STEP))
    b=back(panel,-.030,.054,2,deck_arc,.042)
    for x in (-PITCH,0.,PITCH):
        for row in range(3):
            b+=tile(x,Z0+STEP*row,PITCH,STEP,row,2)
    foot=polygon([(1.232,1.0434),(1.303,1.0434),(1.302,1.184),
                  (1.256,1.256),(1.202,1.252),(1.21,1.166)],.008)
    for x in (-.288,.288):
        b+=transverse(foot,x-.027,x+.027,2)
    # Fold the bottom edge inward across the two legs, without bridging
    # to the stationary stiles. Retain the thin reveal above each frame.
    hem=polygon([(1.239,1.0434),(1.293,1.0434),(1.292,1.122),(1.269,1.152),
                 (1.249,1.220),(1.205,1.229),(1.219,1.157)],.008)
    b+=transverse(hem,-.277,.277,2)
    # Short leading tongue at the top, without the former full-height web.
    nose=polygon([(.814,1.774),(.858,1.774),(.880,1.739),
                  (1.010,1.739),(.96,1.81),(.816,1.841)],.008)
    for s in (-1,1):
        # Slide both rectangular tenons along -Y into side ledges.
        key=rounded(.068,.076,.011).translate((s*.277,1.561))
        b+=back(key,1.062,.253,2,lambda x,z:0.)
    return b+transverse(nose,.105,.209,2)


def cheeks(sign):
    x0=WIDTH+REVEAL
    x1=x0+.410
    sheet=rounded(x1-x0,3*STEP-.057,.018).translate(((x1+x0)*.5,Z0+1.5*STEP+.0285))
    a=back(sheet,-.030,.244,1,deck_arc,.041)
    for i in range(2):
        x=x0+.205*(i+.5)
        for row in range(3):
            raise_by=.057 if row==0 else 0.
            a+=tile(x,Z0+STEP*row+raise_by,.205,STEP-raise_by,row,1)
    # A return at the forward side blends into the existing cranial arch.
    arch=polygon([(.47,2.207),(.651,2.131),(.814,1.985),(.934,1.817),
                  (.925,1.727),(.686,1.712),(.493,1.972)],.026)
    root=transverse(arch,.345,.570,1)
    a+=root
    # Shoulders rising beside the central aperture accept the short keys.
    socket=rounded(.170,.174,.016).translate((.309,1.561))
    shoulder=back(socket,.939,.155,1,lambda x,z:0.)
    a+=shoulder
    return a if sign>0 else a.mirror((1.,0.,0.))


def fixed_band(case,sign):
    # The returning edge of the upper arch seats under the two outer
    # shingles. Stop its visible ridge on the outside of the last column.
    trim=rounded(.413,.573,.018).translate((sign*.539,.5*(1.258+1.831)))
    margin=back(trim,.374,.413,1,deck_arc)
    # At -6 degrees the tilted head axis is only one degree from world Y.
    # Use the full socket depth, so that a straight world pull still bears
    # on the wall, but normal removal along the head axis stays clear.
    pocket=rounded(.071,.079,.011).translate((sign*.277,1.561))
    return (case-margin)+cheeks(sign)-back(pocket,1.02,.2124,1,lambda x,z:0.)


def profiles(read):
    from temple import temple, surround, handed, barrel
    # A04/03 and F13 have their own passages. No new envelope may be
    # propagated to a neighbouring part after this point.
    carrier=read('Armor_01_Frame')
    visor=read('Frame_12')
    from saddle import flat_cap, guide
    from optical_spine import guide_rails
    from helmet_clearance import cheek_return
    cap,base=flat_cap(read('Frame_15'))
    yield 'Frame_15',cap,(.360,.399),2
    yield 'Frame_02',centre_hatch(),(.039,.043),0
    for s,frame,rim,gun in ((1,'Frame_08','Frame_04','Armor_10'),
                            (-1,'Frame_07','Frame_05','Armor_09')):
        shell=read(frame)
        yield gun,barrel(read(gun),s),(.021,.024),0
        yield rim,seat_window(s,shell,carrier),(.030,.040),1
        yield frame+'_Rim',handed(surround(),s),(.029,.034),2
        shroud=fixed_band(temple(shell,s,visor),s)
        # The intake is recessed below the shell. Two returns support the
        # inside corners and leave the bearing clear for a full quarter turn.
        equipped=guide_rails(guide(shroud,s,base),s)+cheek_return(s)
        yield frame,equipped,(2.61,2.63),None
