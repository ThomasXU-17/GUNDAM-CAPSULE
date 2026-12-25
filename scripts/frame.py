"""Capsule 02 — exposed head mechanism, linked cradle and hydraulic components.

Coordinates use X port/starboard, Y aft, Z up.  The head always uses a local
neck datum at z = 0.  Assembly translation is assigned by the scene builder.
"""
from geometry import *

G, D, B, T, S, K, R, N = 'gunmetal','dark','black','steel','silver','brass','red','navy'
C = 'crimson'


def yz(x, yz_path, depth, color, b=.016):
    poly([(x,y,z) for y,z in yz_path], (depth,0,0), color, b)


def xz(y, xz_path, depth, color, b=.016):
    poly([(x,y,z) for x,z in xz_path], (0,depth,0), color, b)


def sidebolt(x,y,z,r,sgn,m=T,slot=True):
    """Low profile captive screw with a recessed drive mark."""
    cyl((x-sgn*r*.26,y,z),(x+sgn*r*.18,y,z),r,B,24,.002)
    cyl((x+sgn*r*.14,y,z),(x+sgn*r*.31,y,z),r*.83,m,20,.002)
    if slot:
        box((x+sgn*r*.316,y,z),(.003,r*1.33,r*.152),D,.001,(.77,0,0))


def sleeve(a,b,t0,t1,r,m,n=24,bvl=.006,r2=None):
    a,b=Vector(a),Vector(b)
    cyl(a.lerp(b,t0),a.lerp(b,t1),r,m,n,bvl,r2)


def tube(path,r,m):
    line(path,r,m)


def frame_strip(path,width,depth,color):
    for a,b in zip(path,path[1:]):
        rod(a,b,width,color,min(.014,width*.14),depth=depth)


def side_case(sign,refined):
    # The #07 half is on the far side of the shell in the exploded diagram.
    s=sign
    part(7 if s<0 else 8,'Cranial_Chassis')
    # Inboard pivot bush on the cranial chassis. The through-pin is part of 15.
    cyl((s*.639,0,.357),(s*.944,0,.357),.202,G,32,.014)
    cyl((s*.611,0,.357),(s*.662,0,.357),.164,T,32,.009)
    torus((s*.616,0,.357),(1,0,0),.125,.026,B)
    # Recessed casing below the inspection rails
    yz(.83*s,[(-.63,.04),(.68,.04),(1.16,.30),(1.22,1.19),(.82,1.60),
              (-.35,1.7),(-.69,1.49),(-.73,.80)],.318*s,D,.058)
    yz(.29*s,[(-.69,1.50),(-.24,1.22),(.86,1.12),(1.03,1.58),(.73,2.03),
              (.20,2.30),(-.48,2.39),(-1.08,2.19),(-1.31,1.89),(-1.27,1.7)],.58*s,G,.039)
    # Crown gantry over the front sensor bay. A series of separate ribs and
    # interleaved slots rather than a sphere makes the internal mechanism visible.
    yz(.68*s,[(-.96,1.59),(.51,1.31),(.90,1.48),(.73,1.90),(.13,2.28),
              (-.61,2.24),(-1.10,1.94)],.35*s,B,.04)
    crown=[(-1.22,1.80),(-1.17,1.99),(-.94,2.20),(-.56,2.38),(-.20,2.41),
           (.21,2.33),(.54,2.16),(.75,1.93),(.87,1.60),(.74,1.59),
           (.61,1.87),(.43,2.07),(.12,2.21),(-.21,2.27),(-.53,2.24),
           (-.88,2.06),(-1.07,1.88),(-1.09,1.76)]
    yz(.64*s,crown,.174*s,T,.025)
    yz(.18*s,[(-1.28,1.78),(-1.19,2.0),(-.79,2.29),(-.55,2.36),(-.46,2.16),
              (-.98,1.76)],.52*s,G,.027)
    # Triangular cannon mount, hollow at its forward end
    yz(.83*s,[(-1.27,1.72),(-1.22,1.97),(-.80,2.19),(-.70,2.1),
               (-.75,1.74),(-1.10,1.62)],.27*s,T,.021)
    a,b=(.79*s,-.57,2.13),(.79*s,-1.29,1.91)
    sleeve(a,b,.1,.92,.154,D)
    sleeve(a,b,.83,.95,.154,G)
    sleeve(a,b,.95,.96,.129,B)
    sleeve(a,b,.96,.98,.093,N)
    sleeve(a,b,.98,1,.072,B)
    # Temporal bridge around perimeter
    rail=[(-1.18,1.76),(-.43,1.60),(-.18,1.51),(.83,1.58),(.83,1.42),
          (-.24,1.34),(-.48,1.45),(-1.01,1.57)]
    yz(1.035*s,rail,.165*s,G,.024)
    for j in range(5):
        y=-.70+j*.125
        tube([(.72*s,y,2.20),(.95*s,y,2.10),(1.053*s,y,1.92),
              (1.09*s,y,1.60)],.039,S if j in (1,3) else G)
    a,b=(1.02*s,-.66,1.985),(1.02*s,.37,1.96)
    sleeve(a,b,0,1,.066,T)
    for t in (.02,.13,.39,.52,.81,.94):
        sleeve(a,b,t,t+.055,.095,G)
    for j in range(6):
        y=.08+j*.046
        box((1.084*s,y,1.75),(.112,.031,.30),K,.006,(.22,0,0))
    if refined:
        # Slotted inner fairing on each side of the main sensor.
        yz(.199*s,[(-1.25,1.871),(-.788,2.219),(-.567,2.32),
                   (-.558,2.153),(-1.087,1.815)],.342*s,D,.026)
        for j in range(4):
            y=-1.081+j*.101
            z=2.083+j*.071
            box((s*.474,y,z),(.202,.059,.042),T,.005,(.58,0,0))
        for i in range(3):
            y=.352+i*.071
            tube([(.525*s,y,2.172),(.666*s,y,2.121),(.943*s,y,1.864),
                  (1.06*s,y,1.71)],.026,'gold' if i==1 else K)
        sidebolt(.986*s,.519,1.879,.089,s,K)
    # Lateral gold heatsinks and stepped carrier casting
    lip=[(-.78,.04),(-.80,.66),(-.69,1.10),(-.69,1.53),(-.37,1.52),
         (-.38,1.07),(-.51,.66),(-.51,.05)]
    yz(.75*s,lip,.47*s,G,.027)
    box((s*.83,-.58,.088),(.42,.44,.16),G,.036)
    for j in range(5):
        z=.20+.261*j
        y=-.776+max(0,min(z-.63,.44))*.25
        box((1.21*s,y+.136,z),(.084,.282,.213),B,.011)
        for i in range(5):
            box((1.248*s,y+.111,z-.078+i*.039),(.086,.231,.029),K,.004)
            box((1.13*s,y-.009,z-.078+i*.039),(.192,.05,.024),K,.004)
    for j in (-1,1):
        y=.005 if j<0 else .71
        z=.42 if j<0 else .89
        cyl((1.1*s,y,z),(1.219*s,y,z),.21,B,24)
        torus((1.208*s,y,z),(1,0,0),.17,.025,T,24)
        sidebolt(1.214*s,y,z,.104,s,K)
    if refined:
        for i in range(7):
            box((s*1.16,.168+i*.082,1.072),(.055,.051,.53),G,.008)
        for j in range(3):
            y=-.322+j*.094
            for z in (.46,1.10):
                a,b=(1.194*s,y,z-.154),(1.194*s,y+.047,z+.148)
                sleeve(a,b,0,1,.031,T)
                for k in range(4):
                    sleeve(a,b,k*.23,k*.23+.097,.046,S)
        for i in range(3):
            y=.1+i*.044
            tube([(1.178*s,-.15,.29+i*.06),(1.18*s,y,.59+i*.053),
                  (1.184*s,.459,.59+i*.05),(1.185*s,.63,.447+i*.05),
                  (1.18*s,.96,.447+i*.05)],.021,S)
        for i in range(2):
            a,b=(1.20*s,.26,.384+i*.067),(1.20*s,.69,.384+i*.067)
            sleeve(a,b,0,1,.024,R)
            sleeve(a,b,.14,.21,.037,C)
            sleeve(a,b,.85,.92,.037,C)
        for color,z in [(K,1.12),(K,1.17),(T,1.42),(T,1.46)]:
            tube([(1.195*s,.02,z-.017),(1.21*s,.176,z),(1.195*s,.64,z)],.019,color)
        for j in range(5):
            sidebolt(1.268*s,.75,.23+j*.27,.036,s)
    # Heavy two-window outer rail
    for shape in (
        [(-.56,.07),(-.54,.57),(-.43,.76),(-.39,1.00),(-.38,1.48),(-.27,1.46),
         (-.28,.88),(-.36,.67),(-.44,.54),(-.46,.08)],
        [(-.71,.05),(.56,-.002),(.9,.34),(.80,.41),(.49,.132),(-.67,.184)],
        [(.68,1.43),(.93,1.13),(.91,.41),(.79,.31),(.709,.51),(.78,1.13),(.56,1.36)],
        [(-.42,.70),(-.057,.69),(.065,.82),(.011,.91),(-.101,.81),(-.406,.83)],
        [(-.18,.12),(.07,.81),(.18,.84),(-.035,.096)],
        [(-.30,1.38),(.64,1.35),(.79,1.5),(-.31,1.52)]):
        yz(1.167*s,shape,.111*s,G,.015)
    for y,z in [(-.37,.71),(.027,.8),(.75,.38),(-.61,.12),(-.21,1.45),(.57,1.42)]:
        sidebolt(1.276*s,y,z,.036,s,S)
    # Bottom bevel and small shields over the capacitors.
    if refined:
        yz(1.253*s,[(-.808,.052),(-.80,.65),(-.684,1.045),(-.68,1.51),
                    (-.62,1.51),(-.62,1.052),(-.741,.634),(-.751,.083)],.048*s,G,.01)
        for j in range(5):
            z=.31+j*.261
            y=-.788+.25*max(0,min(z-.6,.44))
            box((1.264*s,y+.151,z),(.088,.351,.038),G,.008)
        sidebolt(1.279*s,-.637,1.512,.045,s)
        yz(1.231*s,[(-.09,.712),(.041,.898),(.178,.962),(.313,.858),
                    (.171,.73),(.056,.664)],.054*s,G,.008)
        sidebolt(1.28*s,.111,.824,.07,s,T)
    # Rear assembly has its own inspection piping and removable part #04 / #05
    box((.53*s,.992,.721),(1.008,.37,1.30),D,.11)
    box((.57*s,1.164,.67),(.893,.138,1.110),G,.06)
    if refined:
        for j in (0,1):
            x=.079*j
            tube([((.27+x)*s,1.24,.38),((.42+x)*s,1.24,.38),
                  ((.658+x)*s,1.245,.62),((.65+x)*s,1.246,.81),
                  ((.48+x)*s,1.244,.951),((.361+x)*s,1.244,.951)],.023,S)
        for j in range(3):
            z=.34+j*.292
            cyl((.274*s,1.228,z),(.274*s,1.255,z),.063,K,20)
            box((.29*s,1.257,z),(.095,.008,.010),D,.001,(0,.7,0))
        box((s*.42,1.24,.615),(.271,.072,.18),C,.01)
        for z in (.565,.61,.655):
            box((s*.405,1.279,z),(.197,.015,.012),R,.002)
    box((.858*s,1.024,1.35),(.45,.26,.45),N,.04,(.325,0,0))
    part(4 if s>0 else 5,'Occipital_Rail')
    outline=[(.115,.122),(.806,.122),(.968,.297),(.968,1.077),(.83,1.197),(.59,1.197),
             (.514,1.124),(.13,1.124),(.13,.783),(.09,.69),(.09,.55),(.115,.457),(.115,.122)]
    frame_strip([(x*s,1.267,z) for x,z in outline],.094,.097,G)
    for x,z in [(.115,.34),(.966,.515),(.921,.984)]:
        cyl((s*x,1.23,z),(s*x,1.31,z),.044,T,16)


def upper_scanner(refined):
    part(13,'Optical_Spine')
    # Three-level retractable mount for the main sensor
    box((0,-.036,2.08),(.622,.863,.445),D,.047)
    box((0,-.032,2.284),(.741,.929,.153),G,.028)
    for j in range(6):
        x=(j-2.5)*.093
        cyl((x,-.49,2.275),(x,-.50,2.69),.033,T,16,.003)
    yz(-.27,[(-.51,2.31),(-.51,2.63),(-.90,2.74),(-.92,2.93),(-.61,3.07),
              (-.26,3.12),(.08,3.127),(.81,2.721),(.81,2.441),(.331,2.234)],.54,D,.04)
    box((0,-.112,3.088),(.68,.591,.155),G,.033,(.065,0,0))
    box((0,-.132,3.166),(.455,.45,.043),T,.015,(.04,0,0))
    if refined:
        for s in (-1,1):
            for j in range(4):
                y=-.247+j*.083
                box((s*.155,y,3.19+y*.04),(.081,.024,.01),D,.002,(.04,0,0))
            a=(.101*s,.02,3.084);b=(.102*s,.842,2.651)
            tube([a,(s*.11,.317,2.997),(s*.116,.562,2.864),b],.026,S)
            yz(.295*s,[(-.59,2.31),(-.453,2.627),(-.308,2.703),(-.137,2.637),
                       (-.148,2.339)],.054*s,G,.01)
            sidebolt(.343*s,-.314,2.562,.062,s,T)
    # Forward lens with stepped bayonet collar
    a,b=(0,-.621,2.835),(0,-1.113,2.835)
    for t0,t1,r,m in [(0,.81,.204,G),(.19,.27,.226,D),(.66,.775,.223,T),
                       (.8,.87,.198,S),(.86,.91,.166,B),(.89,.96,.119,T),
                       (.95,.985,.086,'glass'),(.96,.981,.052,'cyan')]:
        sleeve(a,b,t0,t1,r,m,32)
    torus((0,-1.105,2.835),(0,1,0),.093,.019,S)
    for j in range(10):
        t=j*pi/5
        x=.18*cos(t);z=2.835+.18*sin(t)
        cyl((x,-1.012,z),(x,-1.063,z),.015,S,10,.002)
    cyl((0,.71,2.583),(0,1.052,2.583),.177,G,32)
    cyl((0,1.046,2.583),(0,1.072,2.583),.115,'cyan',32)
    torus((0,1.066,2.583),(0,1,0),.116,.026,T)
    for s in (-1,1):
        tube([(.12*s,-.818,2.974),(.132*s,-.67,3.077),(.111*s,-.39,3.116),
              (.111*s,-.249,3.106)],.043,R)
        a,b=(.264*s,-.49,3.01),(.264*s,.11,2.963)
        sleeve(a,b,0,1,.078,R)
        for j in range(4):
            sleeve(a,b,j*.22+.18,j*.22+.25,.097,C)
        sidebolt(.308*s,-.606,2.854,.175,s,G)
        sidebolt(.328*s,.381,2.768,.142,s,T)
        yz(.26*s,[(.012,2.347),(.062,2.593),(.249,2.68),(.764,2.466),
                  (.717,2.352),(.383,2.26)],.07*s,G,.019)
        if refined:
            tube([(.309*s,-.426,2.343),(.311*s,-.401,2.637),(.331*s,-.561,2.673),
                  (.33*s,-.716,2.71),(.249*s,-.837,2.862)],.026,T)
            tube([(.283*s,-.066,2.322),(.284*s,-.021,2.758),(.291*s,.057,2.875),
                  (.289*s,.319,2.921),(.281*s,.604,2.80),(.189*s,.689,2.673),
                  (.169*s,.891,2.625)],.026,S)
            tube([(.334*s,.041,2.619),(.334*s,.169,2.626),
                  (.334*s,.588,2.487),(.333*s,.702,2.42)],.018,T)
            for y,z in [(.122,2.54),(.541,2.451),(.462,2.392),(-.372,2.702)]:
                sidebolt(.339*s,y,z,.027,s,S,False)


def face(refined):
    part(14,'Face_Optics')
    # The cheek surfaces turn back towards the hinge, with a flat section at
    # the respirator rather than a single coplanar plate.
    yz(-.32,[(-1.33,.17),(-1.44,.53),(-1.405,1.05),(-1.251,1.36),(-.72,1.4),
              (-.23,.81),(-.68,.22)],.64,B,.055)
    for s in (-1,1):
        def surface(x,z,offset=0):
            return (s*x,-1.426+.68*(x-.29)+offset,z)
        def shield(points,off,deep,m,bvl=.009):
            poly([surface(x,z,off) for x,z in points], (0,deep,0),m,bvl)
        shield([(.256,.228),(.812,.381),(.87,1.06),(.654,1.263),(.246,1.036)],0,.413,D,.032)
        shield([(.278,.292),(.476,.31),(.691,.422),(.781,.764),(.757,1.019),
                (.276,.892)],-.021,.087,G)
        shield([(.33,.83),(.746,.937),(.761,.778),(.548,.395),(.476,.359),
                (.341,.363)],-.04,.035,B)
        for j in range(12):
            z=.427+.036*j
            x=.561+.147*j/11
            rod(surface(.44,z,-.046),surface(x,z+.063,-.046),.014,T,.002)
        for j in range(3):
            z=.349+j*.147
            shield([(.318,z),(.448+j*.038,z+.032),(.437+j*.053,z+.128),
                   (.318,z+.116)],-.065,.035,'brass',.004)
        barrel_a,barrel_b=surface(.307,.763,-.092),surface(.786,.878,-.092)
        sleeve(barrel_a,barrel_b,0,1,.031,'gold')
        for t in (0,.12,.61,.81):
            sleeve(barrel_a,barrel_b,t,t+.07,.043,K)
        # Left and right sensor supports
        box((.782*s,-.638,1.064),(.26,.623,.563),D,.04)
        shield([(.285,.927),(.837,1.049),(.85,1.373),(.285,1.139)],-.012,.282,K)
        shield([(.329,1.045),(.735,1.17),(.795,1.336),(.31,1.154)],-.04,.073,B)
        shield([(.406,1.094),(.721,1.208),(.757,1.29),(.4,1.171)],-.058,.045,'amber')
        for j in range(4):
            x=.41+j*.108
            a=surface(x,.986+.022*j,-.046)
            cyl(a,(a[0],a[1]-.022,a[2]),.017,S,12,.002)
        yz(.787*s,[(-1.03,.427),(-.68,.532),(-.45,.985),(-.48,1.178),
                   (-.889,1.198)],.079*s,G,.017)
        # Positive locking tabs at the rear of the face
        cyl((.66*s,-.55,1.13),(.997*s,-.55,1.13),.127,G,24)
        for j in range(3):
            sidebolt(.858*s,-.94+j*.096,.716+.091*j,.027,s,T,False)
        # Micro-coil pair with perimeter armor
        xz(-1.425,[(0,.295),(.134*s,.329),(.311*s,.528),(.311*s,.891),
                    (.147*s,.995),(0,.992)],.348,G,.022)
        xz(-1.449,[(0,.406),(.299*s,.601),(.298*s,.833),(0,.883)],.055,D,.007)
        box((s*.097,-1.445,.727),(.171,.071,.361),K,.034)
        box((s*.097,-1.485,.727),(.141,.033,.309),D,.017)
        for j in range(10):
            box((s*.097,-1.507,.597+j*.029),(.133,.019,.018),'gold',.003)
        if refined:
            for j in range(3):
                tube([(.165*s,-1.48,.503+.104*j),(.201*s,-1.479,.572+.104*j),
                      (.256*s,-1.478,.584+.104*j),(.302*s,-1.467,.641+.104*j)],
                     .013,S if j!=1 else R)
        xz(-1.374,[(0,.08),(.149*s,.115),(.11*s,.294),(.079*s,.326),(0,.353)],.255,K,.009)
        rod((.036*s,-1.392,.117),(.076*s,-1.392,.31),.032,T,.007)
    xz(-1.383,[(-.31,.891),(0,.845),(.31,.891),(.32,1.218),(0,1.313),(-.32,1.218)],.52,K)
    xz(-1.402,[(-.307,1.045),(0,.994),(.307,1.045),(.311,1.205),(-.311,1.205)],.04,D)


def crest(combined,refined):
    part(9,'Antenna_Hinge')
    z=2.391 if combined else 1.956
    y=-1.943 if combined else -1.473
    if combined:
        rod((0,y,z),(0,-1.195,2.023),.198,D,.025)
    box((0,y+.089,z),(.318,.34,.207),G,.036)
    box((0,y-.086,z+.056),(.317,.012,.089),S,.007)
    for s in (-1,1):
        box((s*.078,y-.099,z+.06),(.121,.021,.058),B,.006)
        cyl((s*.092,y+.06,z-.043),(s*.269,y+.06,z-.043),.068,D,16)
    for s in (-1,1):
        part(10 if s<0 else 11,'Antenna_Core')
        a=(.141*s,y+.025,z-.025)
        b=(2.037*s,-1.599,3.469)
        if combined:
            # Enter the two hollow white antenna caps along their actual axes.
            elbow=(.652*s,-2.049,2.702)
            tip=(2.259*s,-1.979,4.032)
            sleeve(a,elbow,0,1,.086,G,8,.004,.063)
            sleeve(elbow,tip,0,1,.061,G,8,.002,.003)
            for j in range(8):
                t=.049*j
                sleeve(elbow,tip,t,t+.013,.069*(1-t),T if j%2 else G,10,.002)
            continue
        sleeve(a,b,0,1,.081,G,8,.004,.007)
        sleeve(a,b,0,.29,.094,D,6,.004,.064)
        for j in range(9):
            t=.21+.048*j
            sleeve(a,b,t,t+.011,.09-.006*j,T if j%2 else G,10,.003)
        if refined:
            rod((.189*s,y-.036,z-.021),(.709*s,y-.066,z+.369),.044,G,.006)
            sidebolt(.203*s,y+.019,z-.018,.062,s)
    part(12,'Frontal_Visor')
    # Bent brow band below the antenna. Each vertical section records the
    # height of the corresponding break in the armoured rim.
    for s in (-1,1):
        sections=[(0,-1.443,1.521,1.261),(.22,-1.411,1.53,1.305),
                  (.56,-1.32,1.553,1.39),(.766,-1.227,1.757,1.449),
                  (1.02,-.909,1.626,1.507)]
        verts=[];faces=[]
        for i,(x,y,top,btm) in enumerate(sections):
            verts.extend([(s*x,y,top),(s*x,y-.047,btm),(s*x,y+.108,btm),(s*x,y+.143,top)])
            if i:
                for j in range(4):
                    q=4*i+j;r=4*i+(j+1)%4
                    faces.append([q-4,r-4,r,q])
        mesh(verts,faces+[[0,1,2,3],[19,18,17,16]],G,.013)
        box((.256*s,-1.16,1.62),(.489,.286,.154),B,.021)
        frame_strip([(.038*s,-1.342,1.702),(.54*s,-1.285,1.715),(.87*s,-.984,1.779)],.085,.108,G)
        rod((.096*s,-1.354,1.714),(.263*s,-1.257,1.931),.143,D,.023)


def head(combined,refined):
    for s in (-1,1):
        side_case(s,refined)
    upper_scanner(refined)
    crest(combined,refined)
    face(refined)
    if not combined:
        part(2,'Rear_Access_Hatch')
        for i in range(-2,3):
            x=i*.218
            y=1.263-abs(x)*.133
            box((x,y,1.37),(.209,.182,.61),N if abs(i)==2 else G,.017,(.27,0,0))
            box((x,y+.116,1.288),(.202,.031,.024),D,.002,(.27,0,0))
            box((x,y+.12,1.312),(.041,.047,.059),T,.006,(.27,0,0))





def neck_socket(z):
    part(15,'Neck_Saddle')
    corners=[(-.26,-.873),(.26,-.873),(.29,-.67),(.51,-.577),(.514,.363),
             (.327,.578),(-.327,.578),(-.514,.363),(-.51,-.577),(-.29,-.67)]
    poly([(x,y,z-.172) for x,y in corners],(0,0,.206),G,.033)
    poly([(x*.966,y*.96,z+.026) for x,y in corners],(0,0,.05),D,.012)
    frame_strip([(x*.935,y*.932,z+.09) for x,y in [*corners,corners[0]]],.037,.047,T)
    cyl((0,0,z+.026),(0,0,z+.134),.302,T,24)
    cyl((0,0,z+.118),(0,0,z+.15),.235,G,24)
    cyl((0,0,z+.124),(0,0,z+.351),.193,D,32)
    ball((0,0,z+.351),.237,G)
    cyl((-.745,0,z+.357),(.745,0,z+.357),.106,T,32)
    for sign in (-1,1):
        cyl((sign*.422,0,z+.357),(sign*.589,0,z+.357),.142,G,24)
        torus((sign*.458,0,z+.357),(1,0,0),.144,.015,K)
    torus((0,0,z-.148),(0,0,1),.237,.076,D)
    for s in (-1,1):
        for y,y1 in [(.242,.424),(-.431,-.546)]:
            # Offset the ball sockets outboard of the removable neck shields.
            rod((s*.396,y,z-.095),(s*.676,y1,z-.142),.158,G,.024)
            cyl((s*.664,y1,z-.205),(s*.664,y1,z-.049),.118,G,20)
            cyl((s*.664,y1,z-.052),(s*.664,y1,z-.04),.066,D,12,.002)
        for y in (-.19,.084):
            box((.576*s,y,z-.051),(.369,.137,.147),G,.027)
            box((.724*s,y,z+.007),(.061,.137,.048),T,.009)
            cyl((.608*s,y,z-.111),(.608*s,y,z+.035),.038,B,20,.003)
        for y in (.242,-.431):
            x=.407*s
            cyl((x,y,z-.25),(x,y,z+.089),.095,T)
            cyl((x,y,z+.08),(x,y,z+.10),.068,B,16,.002)
            sidebolt(.50*s,y,z-.062,.044,s)
            rod((.174*s,.048,z+.087),(x,y,z+.087),.04,T,.006)
            cyl((.283*s,y,z+.041),(.283*s,y,z+.1),.051,T,16)
            cyl((.283*s,y,z+.097),(.283*s,y,z+.109),.031,B,12)
        frame_strip([(.145*s,-.765,z+.09),(.235*s,-.607,z+.09),
                     (.186*s,-.41,z+.09),(.126*s,-.22,z+.09)],.042,.036,T)
    rod((-.22,-.581,z+.09),(.22,-.581,z+.09),.035,T,.007)


def fork(z):
    part(6,'Twin_Throttle')
    yz(-.196,[(-.14,z-.299),(-.516,z-.285),(-1.153,z-1.160),
              (-1.146,z-1.334),(-.79,z-1.307),(-.21,z-.742)],.392,N,.034)
    for y,h,m,r in [(-.549,-.421,'gold',.1),(-1.159,-1.263,T,.081)]:
        cyl((-.233,y,z+h),(.233,y,z+h),r,m,28,.008)
        for s in (-1,1):
            sidebolt(.237*s,y,z+h,r*.71,s,m)
    for s in (-1,1):
        a=(s*.114,-.547,z-.417);b=(s*.114,-1.156,z-1.267)
        sleeve(a,b,0,1,.078,S)
        sleeve(a,b,.031,.549,.095,'gold')
        for t in (.105,.49):
            sleeve(a,b,t,t+.046,.101,K)
        sleeve(a,b,.526,.554,.093,T)


def hub(sign,combined):
    s=sign
    part(1,'Shoulder_Rotor','L' if s>0 else 'R')
    o=Vector((1.52*s,.0,4.12) if combined else (1.02*s,1.263,0))
    v=Vector((s,0,0) if combined else (0,0,1))
    if combined:
        o-=.169*v
    a,b=o,o+v
    for low,up,r,m,r_end in [
            (.0,.074,.572,N,.572),(.058,.131,.574,N,.574),
            (.114,.295,.574,N,.521),(.285,.318,.521,N,.521),
            (.312,.319,.439,D,.438),(.315,.33,.402,T,.401),(.321,.34,.353,B,.353),
            (.32,.349,.291,G,.29),(.345,.392,.207,T,.18),(.38,.397,.144,D,.144),
            (.392,.402,.095,S,.095)]:
        sleeve(a,b,low,up,r,m,48,.005,r_end)
    torus(o+v*.335,v,.313,.021,S)
    torus(o+v*.333,v,.432,.027,N)
    for j in range(10):
        u=j*pi/5
        t=Vector((0,cos(u),sin(u))) if combined else Vector((cos(u),sin(u),0))
        cyl(o+v*.325+t*.353,o+v*.344+t*.353,.022,G,12,.002)


def piston(sign,top,base,shaft,casing,copy,refined):
    s=sign
    a,b=Vector(top),Vector(base)
    index='L' if s>0 else 'R'
    part(shaft,('Hinged_Rod' if shaft==16 else 'Ball_Rod'),copy)
    sleeve(a,b,.03,.647,.069,S)
    sleeve(a,b,.034,.076,.082,G)
    sleeve(a,b,.065,.08,.096,T)
    if shaft==17:
        ball(a,.094,T)
        sleeve(a,b,.054,.087,.078,D)
    else:
        ball(a,.114,G)
        cyl(a-Vector((.305*s,0,0)),a+Vector((.056*s,0,0)),.093,G,20)
        sidebolt(a.x+.062*s,a.y,a.z,.077,s,T)
    part(casing, {18:'Rear_Actuator',19:'Jaw_Actuator',20:'Jaw_Actuator',
                  21:'Pivot_Actuator'}[casing],index if casing in (18,21) else '')
    sleeve(a,b,.334,.903,.146,R,32,.015)
    sleeve(a,b,.311,.366,.16,R)
    sleeve(a,b,.332,.34,.162,C)
    sleeve(a,b,.365,.406,.169,R)
    sleeve(a,b,.783,.873,.162,R)
    sleeve(a,b,.799,.808,.163,C)
    sleeve(a,b,.878,.913,.123,C)
    sleeve(a,b,.316,.324,.109,B)
    if refined:
        stripe=Vector((.134*s,-.044,0))
        sleeve(a+stripe,b+stripe,.398,.817,.019,R,12,.002)
        # Small white calibration ticks wrapped around the external cylinder
        for j in range(4):
            t=.429+.01*j if casing in (19,20) else .74+.01*j
            p=a.lerp(b,t)
            v=(b-a).normalized()
            normal=Vector((.45*s,-1,0))
            normal=(normal-v*normal.dot(v)).normalized()
            w=v.cross(normal)
            span=.39 if j!=1 else .265
            line([p+.146*(normal*cos(t2)+w*sin(t2)) for t2 in (-span,-.18,0,.18,span)],.005,'pearl')
    sleeve(a,b,.905,.993,.092,R)
    if casing==21:
        # Pivot yoke lands on either the flat base or the standalone rotor
        ball(b,.135,G)
        sidebolt(b.x+.117*s,b.y,b.z,.114,s,T)
        t=b-Vector((0,0,.179))
        for j in (-1,1):
            rod(b+Vector((j*.086,0,0)),t+Vector((j*.086,.157,0)),.095,G,.015)
        cyl(t+Vector((-.133,.157,0)),t+Vector((.133,.157,0)),.078,T)
        cyl(b,t-Vector((0,0,.082)),.072,D)
    elif casing==18:
        ball(b,.101,G)
        cyl(b-Vector((s*.278,0,0)),b+Vector((s*.022,0,0)),.081,G,24)
        sidebolt(b.x+s*.043,b.y,b.z,.087,s,T)
    else:
        sleeve(a,b,.859,1,.11,R,8,.014)
        ball(b,.107,R)
        cyl(b-Vector((s*.316,0,0)),b+Vector((s*.04,0,0)),.064,T,24)
        sidebolt(b.x+s*.092,b.y,b.z,.061,s,S,False)



def actuator_carrier(s,combined,refined):
    # This is the hinged arm of preassembled item 03. Swivel the complete
    # side teardrop, including its service lines, about the large rear pin.
    part(3,'Swing_Arm','B' if s<0 else 'C')
    origin=Vector((s*.56,1.145,4.167) if combined else (s*.56,.298,.515))
    ang=.849 if combined else 0.0
    rotation=Matrix.Rotation(ang,3,'X')
    def p(x,y,z): return origin+rotation@Vector((x*s,y,z))
    def plate(x,pts,thickness,m,bvl=.017):
        poly([p(x,y,z) for y,z in pts], (thickness*s,0,0),m,bvl)
    def cap(x,y,z,r,m):
        pos=p(x,y,z)
        sidebolt(pos.x,pos.y,pos.z,r,s,m)
    outline=[(-1.612,-.443),(-1.668,-.198),(-1.405,-.156),(-1.272,.127),
             (-.664,.14),(-.457,.347),(-.298,.38),(-.033,.43),(.26,.315),
             (.417,.141),(.414,-.123),(.268,-.33),(.045,-.471)]
    plate(-.189,outline,.38,D,.045)
    plate(.161,[(-1.493,-.418),(-1.264,-.299),(-.808,-.294),(-.61,-.161),
                (-.29,-.11),(-.198,-.403),(-.237,-.462),(-1.548,-.486)],.116,G,.018)
    plate(-.192,[(-1.632,-.416),(-1.625,-.504),(-.125,-.515),(-.201,-.343),
                 (-.811,-.329),(-.939,-.412)],.353,G,.013)
    cyl(p(-.204,-1.637,-.308),p(.215,-1.637,-.308),.178,G)
    cyl(p(.206,-1.637,-.308),p(.227,-1.637,-.308),.105,B)
    plate(.148,[(-1.29,-.261),(-1.238,.054),(-.874,.057),(-.888,-.254)],.141,N)
    cap(.28,-1.074,-.092,.137,D)
    cyl(p(-.22,0,0),p(.246,0,0),.423,G,40,.023)
    cyl(p(.209,0,0),p(.263,0,0),.373,B,36,.007)
    cyl(p(.259,0,0),p(.28,0,0),.34,T,32,.009)
    for y,h,r in [(.024,.044,.151),(.172,.224,.089),(.12,-.216,.113),(-.216,.138,.075)]:
        cap(.286,y,h,r,'gold')
    cap(.303,.277,-.03,.081,G)
    if refined:
        a=p(.226,-.251,-.086)
        b=p(.226,-.702,-.086)
        sleeve(a,b,0,1,.076,C)
        sleeve(a,b,.075,.921,.071,R)
        for k in (.092,.124,.155):
            sleeve(a,b,k,k+.015,.078,'pearl',16,.001)
        for j in range(2):
            h=j*.066
            tube([p(.245,-1.031,-.053+h),p(.243,-.764,.073+h),
                  p(.248,-.481,.075+h),p(.245,-.382,.16+h),
                  p(.25,-.236,.15+h)],.027,S)
            cyl(p(.241,-.7,.079+h),p(.241,-.651,.079+h),.04,K)
        for y in (-1.33,-1.194,-.809,-.763):
            cap(.211,y,-.217,.023,T)
        for j in range(7):
            plate(.179,[(-.475+j*.044,.041),(-.431+j*.044,.081),
                        (-.475+j*.044,.319)],.031,T,.003)
    # Small internal strut swings to the cross-member when combined
    a=p(.0,-1.317,.034)
    b=(s*.72,.365,4.786) if combined else p(.0,-.065,.664)
    sleeve(a,b,0,1,.071,T)
    for j in (.088,.189,.272,.43,.535,.604,.79):
        sleeve(a,b,j,j+.057,.093,G)
    cyl(Vector(b)-Vector((s*.24,0,0)),Vector(b)+Vector((s*.098,0,0)),.129,G)
    sidebolt(b[0]+s*.091,b[1],b[2],.127,s,T)
    return p(.268,-1.637,-.308),p(.271,-1.074,-.092)


def cradle(combined,z,refined):
    part(3,'Articulated_Cradle','A')
    y,h=(1.145,4.167) if combined else (.298,.515)
    cyl((-.728,y,h),(.728,y,h),.336,D)
    for i in range(-2,3):
        x=i*.114
        cyl((x-.035,y,h),(x+.035,y,h),.48,G,14,.011)
    if combined:
        box((0,.993,3.685),(.49,.624,.628),G,.042)
        cyl((-.84,.923,3.60),(.84,.923,3.60),.153,G)
        box((0,.286,4.339),(.731,1.69,.463),D,.07)
        for i in range(9):
            box((0,-.213+i*.111,4.409),(.94,.047,.598),G,.011)
    else:
        box((0,.101,.684),(.575,.689,.562),D,.04)
        for j in range(6):
            box((0,.242,.211+.108*j),(.687,.689,.042),G,.01)
    # Blue swivel housing below the head. The head clips onto #15 over this ball.
    yz(-.34,[(-.418,z-.511),(-.331,z-1.373),(.213,z-1.437),(.514,z-1.213),
              (.432,z-.611),(.25,z-.509),(.16,z-.231)],.68,N,.045)
    for s in (-1,1):
        yz(.324*s,[(-.38,z-.568),(-.44,z-1.236),(-.199,z-1.189),(-.076,z-.671)],
           s*.064,N)
        for y0,z0 in [(.176,-1.01),(-.24,-.761)]:
            cyl((.297*s,y0,z+z0),(.414*s,y0,z+z0),.155,N)
            cyl((.408*s,y0,z+z0),(.425*s,y0,z+z0),.094,B,16)
    cyl((-.536,.02,z-.44),(.536,.02,z-.44),.225,N,8,.024)
    box((0,.086,z-.349),(.524,.589,.293),N,.063)
    ball((0,0,z-.222),.212,N)
    mounts={}
    for s in (-1,1):
        mounts[s]=actuator_carrier(s,combined,refined)
    return mounts


def build(combined=False,refined=True):
    head(combined,refined)
    z=6.0 if combined else 2.40
    mounts=cradle(combined,z,refined)
    neck_socket(z)
    fork(z)
    for s in (-1,1):
        marker='L' if s>0 else 'R'
        hub(s,combined)
        nose,rear=mounts[s]
        # 16 is hinged, while the four neck rods 17 have spherical rod ends.
        # The combined build reassigns the 21 yokes to the lower mounts.
        front_tip=(s*1.116,-.865,3.752) if combined else nose
        eye=(s*.664,-.546,z-.206)
        piston(s,eye,front_tip,17,19 if s>0 else 20,'Front_'+marker,refined)
        eye=(s*.664,.424,z-.206)
        if combined:
            piston(s,eye,rear,17,18,'Rear_'+marker,refined)
            piston(s,(s*.858,.14,2.19),(s*1.635,-1.25,.777),16,21,marker,refined)
        else:
            piston(s,eye,(s*1.02,1.263,.603),17,21,'Rear_'+marker,refined)
            piston(s,(s*.735,.02,z-.435),rear,16,18,marker,refined)
