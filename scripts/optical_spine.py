# SPDX-License-Identifier: GPL-3.0-or-later
"""Frame 13. The complete sensor, including its shoe, travels in the head.

Manual Frame p.6 and p.8 show two sheathed leads, an inclined side
cylinder, a separate slotted trunnion and a glazed rear optic. Keep the
optical centreline within the paired crown bearings at Combined p.24.
"""
from math import cos, sin, pi

from manifold3d import CrossSection
from appearance import rounded, stamped
from end_profiles import polygon, transverse
from solid_mesh import Manifold, union, np

DARK, GREY, STEEL, SILVER, BLACK, BLUE, GLASS, LENS, CYAN, RED, CUFF, PEWTER=range(1,13)


def pin(a,b,r,tag=GREY,n=36,r1=None):
    a=np.asarray(a)
    d=np.asarray(b)-a
    length=np.linalg.norm(d)
    z=d/length
    x=np.cross((0,0,1) if abs(z[2])<.9 else (0,1,0),z)
    x/=np.linalg.norm(x)
    frame=np.column_stack([x,np.cross(z,x),z,a])
    return stamped(Manifold.cylinder(length,r,r if r1 is None else r1,n).transform(frame),tag)


def pipe(points,r,tag):
    """Bent tubing with round junctions, terminated inside its two ferrules."""
    tubes=[pin(a,b,r,tag,16) for a,b in zip(points,points[1:])]
    corners=[stamped(Manifold.sphere(r,16).translate(v),tag) for v in points[1:-1]]
    return union(tubes+corners)


def plate(w,d,h,x,y,z,r=.008,tag=GREY):
    return stamped(rounded(w,d,r).extrude(h).translate((x,y,z)),tag)


def side(sketch,lo,hi,r=.01,tag=GREY):
    if sum(a*d-b*c for (a,b),(c,d) in zip(sketch,sketch[1:]+sketch[:1]))<0:
        sketch=sketch[::-1]
    return transverse(polygon(sketch,r),lo,hi,tag)


def plinth(gauge):
    # Keep the bottom of the two runners at 1.8575. The original flared
    # shoulder was above the overhang of the head. Now the foot runs below it.
    shoe=gauge.trim_by_plane((0.,0.,-1.),-2.024)
    shoe+=plate(.619,.860,.049,0,-.036,2.010,.048)
    shoe-=plate(.173,.173,.274,0,-.473,1.833,.009,DARK)
    shoe+=plate(.398,.634,.548,0,-.038,2.005,.032,DARK)
    for s in (1,-1):
        for y,d in ((-.306,.078),(-.138,.040),(.098,.053),(.225,.053)):
            shoe+=plate(.074,d,.536,s*.217,y,2.014,.009)
        shoe+=plate(.078,.589,.102,s*.197,-.053,2.306,.012)
    for i in range(-2,3):
        shoe+=plate(.044,.067,.573,i*.083,-.358,2.014,.012,STEEL)
    shoe+=plate(.414,.09,.051,0,-.329,2.223,.012)
    return shoe


def turret():
    # The cheek slopes down to the rear mirror. The upper channel runs
    # between the lateral crown webs. Its shoulders approach the two bearings
    # at x = ±0.120 without narrowing their through bore.
    core=[(-.715,2.726),(-.433,2.542),(-.328,2.474),(.253,2.474),
          (.543,2.378),(.761,2.385),(.794,2.687),(.541,2.794),
          (.212,2.860),(.111,2.961),(-.521,2.964),(-.732,2.874)]
    body=side(core,-.214,.214,.031,DARK)
    for s in (-1,1):
        shell=[(.087,2.405),(.140,2.556),(.316,2.693),(.603,2.592),
               (.791,2.445),(.705,2.382),(.485,2.306),(.320,2.286)]
        body+=side(shell,*sorted((s*.183,s*.259)),.019)
        lip=[(.125,2.493),(.274,2.618),(.530,2.552),
             (.723,2.428),(.693,2.403),(.516,2.508),(.314,2.569),(.148,2.444)]
        body+=side(lip,*sorted((s*.245,s*.279)),.010,STEEL)
    # A sloping upper shield on a lower apron, followed by the bright lip.
    apron=[(-.485,2.887),(.218,2.823),(.328,2.914),(.088,3.090),
           (-.202,3.108),(-.450,3.032)]
    body+=side(apron,-.1186,.1186,.015)
    guard=[(-.312,2.981),(-.292,3.139),(.057,3.192),(.332,3.025),
           (.261,2.982),(.033,3.005),(-.086,3.032)]
    body+=side(guard,-.1186,.1186,.014)
    body+=side([(-.298,3.106),(-.14,3.155),(.048,3.179),(.277,3.041),
                (.314,3.064),(.065,3.196),(-.120,3.187),(-.293,3.158)],-.119,.119,.005,STEEL)
    for x in (-.100,0.,.100):
        body+=plate(.061,.086,.051,x,.284,2.991,.009,STEEL)
    shoulder=[(-.537,2.933),(-.521,3.124),(-.476,3.173),
              (-.305,3.162),(-.230,2.949)]
    body+=side(shoulder,-.1186,.1186,.014)
    return body


def optics():
    # Revolved profiles (radius, depth). The mirror and the objective
    # sit on opposite ends of the same module, distinct from the side ear.
    def turned(profile,y,z,tag):
        section=polygon(profile)
        if section.is_empty():
            section=polygon(profile[::-1])
        b=section.revolve(64)
        return stamped(b.rotate((90,0,0)).translate((0,y,z)),tag)
    shell=[(0.,.599),(.171,.599),(.205,.682),(.205,.708),(.212,.727),
           (.212,.773),(.193,.797),(.193,.968),(.179,.991),(.134,1.018),(0.,1.018)]
    nose=turned(shell,0.,2.835,GREY)
    nose+=turned([(.178,.902),(.206,.902),(.212,.916),(.212,.948),
                  (.207,.953),(.178,.953)],0.,2.835,STEEL)
    nose+=turned([(.0,.997),(.155,.997),(.153,1.022),(.116,1.052),(.0,1.052)],0.,2.835,BLACK)
    nose+=turned([(.066,1.045),(.112,1.042),(.112,1.065),(.094,1.080),
                  (.080,1.080),(.066,1.072)],0.,2.835,BLUE)
    nose+=pin((0,-1.043,2.835),(0,-1.071,2.835),.074,GLASS,64,.068)
    nose+=pin((0,-1.068,2.835),(0,-1.076,2.835),.046,LENS,64,.038)
    for i in range(10):
        t=i*pi/5
        x,z=.154*cos(t),2.835+.154*sin(t)
        nose+=pin((x,-.978,z),(x,-1.011,z),.012,SILVER,12)
    tail=turned([(0.,-.984),(.128,-.984),(.158,-.941),(.158,-.713),
                 (.135,-.681),(0.,-.681)],0.,2.583,GREY)
    tail+=turned([(.125,-.947),(.162,-.952),(.162,-.989),(.148,-1.015),
                  (.121,-1.015),(.108,-.963)],0.,2.583,STEEL)
    tail+=turned([(.095,-.976),(.132,-.989),(.134,-1.035),
                  (.109,-1.058),(.095,-1.051)],0.,2.583,SILVER)
    tail+=pin((0,.976,2.583),(0,1.044,2.583),.104,CYAN,56)
    return nose+tail



def housings():
    # Cranked outer ducts on the right. A transverse, slotted trunnion sits
    # over the raised lip on the left, immediately ahead of the rear mirror.
    pieces=[]
    for s in (1,-1):
        def cylinder(x0,x1,y,z,r,tag,n=40):
            return pin((s*x0,y,z),(s*x1,y,z),r,tag,n)
        gear=cylinder(.189,.246,-.584,2.822,.148,GREY)
        gear+=cylinder(.238,.259,-.584,2.822,.110,DARK)
        gear+=cylinder(.254,.276,-.584,2.822,.095,STEEL)
        for i in range(12):
            t=i*pi/6
            y,z=-.584+.142*cos(t),2.822+.142*sin(t)
            gear+=cylinder(.195,.247,y,z,.021,GREY,12)
        link=[(-.615,2.818),(-.571,2.791),(-.356,2.936),
              (-.400,2.960),(-.440,2.938)]
        gear+=side(link,*sorted((s*.221,s*.281)),.007)
        pieces.append(gear)
        # Two independent front leads, visible as a pair in the top view.
        ctrl=np.array([[.070*s,-.866,2.977],[.070*s,-.826,3.082],
                       [.070*s,-.663,3.163],[.070*s,-.451,3.114]])
        def bezier(t):
            u=1.-t
            return np.array((u**3,3*t*u*u,3*t*t*u,t**3))@ctrl
        core=pipe([bezier(t) for t in np.linspace(.0,1.,12)],.032,RED)
        for t in np.linspace(.154,.865,13):
            core+=pin(bezier(t-.018),bezier(t+.018),.036,CUFF,20)
        core+=pin(bezier(0.),bezier(.15),.043,STEEL,24)
        core+=pin(bezier(.866),bezier(1.),.043,STEEL,24)
        pieces.append(core)
        pieces.append(pipe([(s*.204,-.266,2.375),(s*.247,-.266,2.545),
                            (s*.255,-.304,2.600),(s*.260,-.518,2.633),
                            (s*.246,-.631,2.710),(s*.179,-.754,2.740)],.025,STEEL))
        boom=[(s*.198,.180,2.458),(s*.222,.180,2.705),
              (s*.217,.259,2.804),(s*.208,.461,2.831),
              (s*.204,.607,2.793),(s*.204,.686,2.706),
              (s*.201,.789,2.566),(s*.138,.941,2.540)]
        pieces.append(pipe(boom,.027,SILVER))
        pieces.append(pipe([(s*.091,.194,2.891),(s*.120,.308,2.841),
                            (s*.138,.386,2.843),(s*.140,.525,2.837),
                            (s*.142,.644,2.761),(s*.132,.719,2.631),
                            (s*.129,.838,2.600),(s*.128,.914,2.600)],.022,STEEL))
        if s>0:
            ear=cylinder(.162,.286,.516,2.672,.108,DARK)
            ear+=cylinder(.275,.316,.516,2.672,.095,STEEL)
            ear+=cylinder(.306,.354,.516,2.672,.083,GREY)
            ear-=side([(.485,2.578),(.510,2.573),(.544,2.761),(.519,2.766)],
                      .337,.373,.001,DARK)
            pieces.append(ear)
            # The cylinder is seen broadside under the angled guard.
            a=np.array((.252,-.367,2.872))
            d=np.array((.0,.494,-.115))
            ram=pin(a,a+d,.073,RED)
            for u in (.018,.291,.579,.895):
                ram+=pin(a+d*u,a+d*(u+.086),.084,CUFF)
            for u in (.0,.967):
                aa=a+d*u
                ram+=pin(aa-.058*d,aa+.052*d,.092,DARK)
            pieces.append(ram)
            bridge=[(-.452,2.930),(-.357,2.950),(.106,2.858),(.203,2.809),
                    (.278,2.932),(.075,2.994),(-.248,2.979),(-.440,2.967)]
            pieces.append(side(bridge,.129,.284,.006))
        else:
            shield=[(-.332,2.653),(-.203,2.924),(.119,2.912),
                    (.321,2.759),(.112,2.598),(-.142,2.563)]
            pieces.append(side(shield,-.257,-.188,.016))
            for q in (0.,.058):
                pieces.append(pipe([(-.164,.662,2.653+q),(-.232,.512,2.676+q),
                                    (-.269,.323,2.759+q),(-.279,.194,2.806+q),
                                    (-.278,.105,2.818+q),(-.277,-.183,2.824+q),
                                    (-.196,-.345,2.740+q)],.022,STEEL))
            pieces.append(cylinder(.239,.289,-.085,2.716,.071,STEEL))
    return union(pieces)


def sensor(gauge):
    return union([plinth(gauge),turret(),optics(),housings()])


def profiles(read):
    yield 'Frame_13',sensor(read('Frame_13')),(.652,.661),None
