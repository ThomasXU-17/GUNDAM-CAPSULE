"""Capsule 01 display frame and collar.

The same collar, louvre and hinge components index to the free-standing
display and the combined breastplate.  Stand centreline runs along +Y.
Plate 31 is the marked front crosspiece in the inventory. Part 27, the
plain rear bridge, is also called out as 27 in the last standalone panel.
"""
from math import atan2, sqrt
from geometry import Vector, pi, part, poly, box, rod, cyl, torus, label


def _rail_x(y):
    # Tapered rail extends from the shoulder to a narrower leading edge.
    return 1.51 + .236 * min(y + .93, 0)


def _screw(center, normal, r=.05, rim='steel'):
    p, n = Vector(center), Vector(normal).normalized()
    cyl(p - .12*r*n, p + .08*r*n, r, 'dark', 20, r*.055)
    cyl(p + .06*r*n, p + .24*r*n, r*.78, rim, 16, r*.075)
    cyl(p + .22*r*n, p + .27*r*n, r*.43, 'black', 6, r*.02)


def _side_badge(p, s, text, size=.085, col='dark', angle=0.0):
    label(text, p, size, col, rot=(pi*.5, 0, s*pi*.5 + angle))


def _shoulder_rails(dz, refined):
    """The outer rails have separately moulded, keyed yellow/black inserts."""
    for s, number in ((-1, 29), (1, 30)):
        part(number, 'Collar_Rail')
        def sheet(profile, depth, material, inset=0, bevel=.014):
            pts=[(s*(_rail_x(y)-inset), y, dz+z) for y,z in profile]
            poly(pts, (-s*depth,0,0),material,bevel)
        # The second pass cuts the bottom corner back to clear the 0.574
        # radius of Frame 01. This same moulding fits the standalone cradle.
        tab = ([(.0,4.75),(-.117,4.738),(-.261,4.69),(-.388,4.592),
                (-.478,4.579),(-.581,4.82)] if refined else
               [(.0,4.59),(-.35,4.56),(-.50,4.82)])
        sheet([(-.93,4.81),(-.93,5.51),(-.70,5.59),(.94,5.54),
               (1.17,4.87),(.98,4.87),(.97,5.00),(.925,5.00),(.895,4.89),
               (.09,4.88),(.09,5.00),(.045,5.00),*tab], .145,'yellow',bevel=.026)
        sheet([(.1,4.88),(.1,5.09),(.95,5.09),(.95,4.88)],
              .12,'dark',.081,.009)
        sheet([(-.90,4.83),(-.90,5.45),(-.63,5.51),(.87,5.49),
               (1.04,4.93),(.04,4.93),(-.09,4.77),(-.37,4.77),(-.49,4.83)],
              .079,'dark',.139)
        for yy in (-.26,.24,.73):
            box((1.28*s,yy,dz+5.223),(.07,.35,.41),'gunmetal',.019)
        for yy in (-.5,.82):
            _screw((s*1.51,yy,dz+5.455),(s,0,0),.049,'silver')
        if refined:
            for yy in (.2,.45,.7):
                box((1.39*s,yy,dz+4.891),(.067,.11,.072),'gunmetal',.008)
            _side_badge((1.516*s,-.251,5.465+dz),s,'CAUTION',.071)
            _side_badge((1.516*s,.53,4.986+dz),s,'E.F.S.F.',.077)
            for yy,zz in ((-.24,5.394),(.53,4.936)):
                for i in range(2):
                    box((s*1.513,yy,dz+zz-.025*i),(.007,.23-i*.07,.012),'dark',.001)
            for i in range(3):
                box((s*1.515,-.515+.03*i,dz+5.366),(.01,.017,.033),'dark',.002,(-.35,0,0))

        # Outer trim and diagonal collar brace. The visible aperture in the
        # forward skirt exposes the port and its brass fastener.
        part(number+3,'Collar_Insert')
        sheet([(-2.929,4.591),(-2.929,5.004),(-.944,5.507),
               (-.944,4.812)],.145,'yellow',bevel=.021)
        sheet([(-2.72,4.684),(-2.71,4.94),(-.995,5.37),
               (-.967,4.86)],.085,'dark',.14)
        sheet([(-1.46,4.97),(-1.46,5.25),(-.955,5.367),
               (-.947,4.852),(-1.16,4.847)],.033,'gunmetal',.224)
        sheet([(-1.68,4.896),(-1.607,5.183),(-1.229,5.307),
               (-1.131,4.941),(-1.178,4.900)],.016,'gold',-.003,.006)
        sheet([(-1.636,4.922),(-1.577,5.157),(-1.250,5.261),
               (-1.166,4.956),(-1.194,4.931)],.014,'black',-.015,.004)
        for yy,zz in ((-1.505,5.053),(-1.34,5.123)):
            _screw((s*(_rail_x(yy)+.02),yy,dz+zz),(s,-.236,0),.078,'brass')
        if refined:
            for yy in (-1.577,-1.459):
                p=(s*(_rail_x(yy)+.021),yy,4.946+dz)
                q=(s*(_rail_x(yy+.036)+.021),yy+.036,5.162+dz)
                rod(p,q,.019,'silver',.003)
            for i in range(3):
                yy=-2.703+.057*i
                p=(s*(_rail_x(yy)+.003),yy,4.735+dz)
                q=(s*(_rail_x(yy+.033)+.003),yy+.033,4.813+dz)
                rod(p,q,.016,'dark',.002)
        # Rear of the black insert, with the collar's inboard pivot bush.
        poly([(s*1.275,y,z+dz) for y,z in
              [(-1.05,4.878),(-1.05,5.296),(-.675,5.282),(-.31,4.989),
               (-.415,4.781),(-.83,4.798)]],(-s*.113,0,0),'dark',.024)
        c=Vector((s*1.26,-.59,4.875+dz))
        v=Vector((-s,0,0))
        cyl(c,c+v*.242,.137,'gunmetal',32,.018)
        cyl(c+v*.239,c+v*.246,.094,'black',32,.003)
        torus(c+v*.241,v,.114,.012,'steel')

    part(27,'Collar_Back_Bridge')
    poly([(-1.423,1.14,dz+4.88),(-1.151,1.14,dz+4.88),
          (-1.129,1.14,dz+5.138),(1.129,1.14,dz+5.138),
          (1.151,1.14,dz+4.88),(1.423,1.14,dz+4.88),
          (1.423,1.14,dz+5.492),(-1.423,1.14,dz+5.492)],
         (0,-.131,0),'yellow',.026)
    for s in (-1,1):
        box((s*1.321,.986,dz+5.196),(.136,.137,.467),'yellow')
        _screw((s*1.251,1.14,dz+5.353),(0,1,0),.048)
    part(31,'Collar_Front_Bridge')
    poly([(x,-2.964,z+dz) for x,z in
          [(-1.052,4.591),(-.617,4.591),(-.576,4.794),(.576,4.794),
           (.617,4.591),(1.052,4.591),(1.052,5.008),(-1.052,5.008)]],
         (0,.119,0),'yellow',.019)
    label('E.F.S.F.',(-.797,-2.968,dz+4.895),.117,'dark')
    label('RX-78-2',(.797,-2.968,dz+4.895),.102,'dark')
    if refined:
        for s in (-1,1):
            box((s*.798,-2.968,dz+4.817),(.31,.006,.013),'dark',.002)
            _screw((s*.902,-2.855,5.008+dz),(0,0,1),.031)


def _grille(dz,refined):
    """A stamped radiator assembly and a blue transverse bumper."""
    part(28,'Chest_Louvre')
    def deck(points,mat,z,depth,bev=.012):
        poly([(x,y,z+dz) for x,y in points],(0,0,-depth),mat,bev)
    deck([(-.956,-1.337),(-.755,-2.732),(.755,-2.732),(.956,-1.337)],
         'dark',4.72,.162,.028)
    deck([(-.94,-1.262),(-.735,-2.712),(-.527,-2.712),
          (-.527,-2.482),(.527,-2.482),(.527,-2.712),(.735,-2.712),
          (.94,-1.262),(.74,-1.262),(.704,-1.405),(-.704,-1.405),
          (-.74,-1.262)],'yellow',4.822,.117,.022)
    box((0,-2.869,dz+4.629),(1.065,.847,.118),'black',.023)
    for i in range(-7,8):
        x=i*.067
        box((x,-2.874,dz+4.727),(.043,.818,.139),'silver',.008)
        if refined:
            box((x,-2.871,dz+4.799),(.012,.783,.009),'pearl',.003)
    for s in (-1,1):
        for yy,x in [(-1.539,.764),(-1.813,.621),(-2.015,.691),
                     (-2.267,.573),(-2.57,.63)]:
            _screw((s*x,yy,4.822+dz),(0,0,1),.059,'silver')
        box((s*.771,-1.731,dz+4.562),(.24,.41,.21),'gunmetal')
        cyl((s*.82,-1.781,dz+4.56),(s*.973,-1.781,dz+4.56),.097,'steel')
    for yy,w in ((-1.89,1.663),(-2.174,1.582)):
        box((0,yy,dz+4.824),(w,.009,.006),'gold',.001)
    box((0,-3.19,4.435+dz),(.326,.357,.251),'gunmetal',.031)
    cyl((-.179,-3.242,4.403+dz),(.179,-3.242,4.403+dz),.087,'steel')
    if refined:
        for s in (-1,1):
            _screw((s*.179,-3.242,4.403+dz),(s,0,0),.06)
        label('CAUTION',(0,-1.605,4.826+dz),.068,'gold',(0,0,0))
    part(34,'Chest_Blue_Spoiler')
    poly([(x,y,4.628+dz) for x,y in
          [(-.931,-3.483),(-.931,-3.08),(-.546,-3.08),(-.522,-3.264),
           (.522,-3.264),(.546,-3.08),(.931,-3.08),(.931,-3.483)]],
         (0,0,-.104),'blue',.019)
    for s in (-1,1):
        box((s*.756,-3.371,dz+4.474),(.301,.239,.105),'gunmetal',.012)
        box((s*.756,-3.487,dz+4.477),(.251,.019,.063),'steel',.008)
        if refined:
            for i in (-1,0,1):
                box((s*.756+.055*i,-3.498,dz+4.477),(.018,.009,.028),'dark',.002)


def _shoe(base, refined):
    part(5,'Pedestal_Foot')
    # Rear channel and rectangular through-hole are left open.
    for s in (-1,1):
        outline=[(.275,-.299),(.640,-.299),(.640,-.05),(.763,.047),(.763,.295),
                 (.682,.358),(.682,.945),(.622,1.156),(.277,1.156)]
        poly([(s*x,y,base) for x,y in outline],(0,0,.243),'gunmetal',.021)
        box((s*.483,.833,base+.256),(.389,.460,.054),'dark',.011)
        _screw((s*.495,.978,base+.283),(0,0,1),.071)
        cyl((s*.41,.093,.22+base),(s*.41,.093,.417+base),.112,'dark',8,.009)
        if refined:
            for z in (.076,.121):
                box((s*.685,.652,base+z),(.011,.398,.012),'dark',.002)
            box((s*.48,-.221,base+.244),(.103,.139,.015),'steel',.003)
    box((0,-.294,base+.12),(1.28,.235,.24),'gunmetal',.021)
    box((0,.511,base+.112),(.694,.218,.224),'dark',.022)
    box((0,.525,base+.247),(1.312,.079,.038),'gunmetal',.008)
    if refined:
        box((0,-.413,base+.12),(.784,.019,.128),'dark',.01)
        label('RX-78-2',(0,-.424,base+.12),.098,'steel')
        for s in (-1,1):
            _screw((s*.504,-.412,base+.12),(0,-1,0),.05)


def _spine(base,combined,refined):
    part(11,'Articulated_Spine')
    outline=[(.034,.263),(.298,.169),(.590,.285),(.580,.690),
             (.797,.95),(.738,1.324),(.607,1.692),
             (.263,1.948),(-.197,1.728),(-.211,1.391),
             (.105,1.224),(.258,.991),(.305,.658),(.166,.511),(.034,.501)]
    poly([(-.258,y,z+base) for y,z in outline],(.516,0,0),'dark',.036)
    box((0,.369,.402+base),(.634,.443,.282),'gunmetal',.056)
    # Three axle centres are shared by the outer arms or the pedestal.
    for i,(y,z,r,w) in enumerate(((.10,.387,.16,.524),(.501,1.002,.237,.387),
                                  (.14,1.67,.19,.58),(.397,1.805,.15,.28))):
        cyl((-w,y,z+base),(w,y,z+base),r,'gunmetal',8 if i==1 else 32,.012)
        for s in (-1,1):
            cyl((w*s,y,z+base),((w+.012)*s,y,z+base),r*.67,'black',6,.004)
            if refined:
                cyl(((w+.012)*s,y,z+base),((w+.021)*s,y,z+base),r*.39,'steel',6,.002)
                _screw((s*(w+.019),y,z+base),(s,0,0),r*.33)
    for s in (-1,1):
        poly([(s*.257,y,z+base) for y,z in
              [(.208,.438),(.502,.432),(.716,.787),(.627,.911),(.349,.814)]],
             (s*.078,0,0),'gunmetal',.019)
        if refined:
            _screw((s*.336,.456,base+.65),(s,0,0),.059)
    box((0,.358,1.315+base),(.483,.427,.233),'gunmetal',.018)
    for z in (.617,.745,.877,1.201):
        box((0,.592,z+base),(.583,.151,.066),'steel',.008)

    # This ram swivels down along the spine in the transport capsule. It
    # plugs into the head when displayed and into Frame 03 when combined.
    a=Vector((0,.396,1.806+base))
    # Keep the physical ram length constant at both hinge positions.
    length2=(.95-.396)**2+(3.48-1.806-.52)**2
    b=Vector((0,.95,3.48) if combined else
             (0,.103,a.z+sqrt(length2-(.396-.103)**2)))
    v=(b-a).normalized()
    def piston(t0,t1,r,m,n=32):
        cyl(a.lerp(b,t0),a.lerp(b,t1),r,m,n,.009)
    piston(0,1,.115,'crimson')
    piston(.069,.885,.146,'red')
    piston(.104,.182,.187,'red')
    piston(.168,.186,.19,'crimson')
    piston(.731,.812,.170,'crimson')
    piston(.763,.91,.197,'red')
    piston(.861,.879,.203,'crimson')
    piston(.962,1.052,.086,'red')
    for t in (.0,.925):
        c=a.lerp(b,t)
        cyl(c-Vector((.296,0,0)),c+Vector((.296,0,0)),.083,'crimson')
        for s in (-1,1):
            cyl(c+Vector((s*.216,0,0)),c+Vector((s*.277,0,0)),.114,'red')
    guide=Vector((0,v.z,-v.y))*.189
    cyl(a.lerp(b,.116)+guide,a.lerp(b,.837)+guide,.045,'silver')
    for f in (.127,.814):
        c=a.lerp(b,f)+guide
        cyl(c-.077*v,c+.077*v,.073,'red')
    if refined:
        c=a.lerp(b,.26)
        for s in (-1,1):
            box((s*.143,c.y,c.z),(.014,.081,.218),'crimson',.003,
                (atan2(-v.y,v.z),0,0))


def _link_pair(combined,base,refined):
    """Two four-window links swing between the two sets of support points."""
    for s,number in ((-1,24),(1,25)):
        part(number,'Pivot_Truss')
        origin=Vector((s*.507,.14,1.67+base))
        # The same rigid link is pivoted forward and up in the bust.
        span2=(.83+.14)**2+(3.42-2.19)**2
        tip=Vector((s*.507,-.83,3.42) if combined else
                   (s*.507,-.48,1.67-sqrt(span2-(.48+.14)**2)))
        vec=(tip-origin).normalized()
        across=Vector((0,-vec.z,vec.y))
        out=Vector((s,0,0))
        length=(tip-origin).length
        def xy(t,j=0,k=0):
            return origin + vec*(length*t)+across*j+out*k
        def rail(a,b,w,mat):
            v=(b-a).normalized()
            v=Vector((0,-v.z,v.y))*w*.5
            poly([a+v,b+v,b-v,a-v],out*.121,mat,.012)
        for sign in (-1,1):
            rail(xy(-.022,.164*sign),xy(1,.164*sign),.083,'gunmetal')
        for i in range(4):
            sg=1 if i%2==0 else -1
            rail(xy(.169+i*.15,sg*.157),xy(.319+i*.15,-sg*.157),.062,'gunmetal')
        for t in (.167,.77):
            rail(xy(t,-.166),xy(t,.166),.079,'steel')
        for t,r in ((.0,.216),(.914,.187)):
            p=xy(t)
            cyl(p-out*.147,p+out*.151,r,'gunmetal',8,.015)
            cyl(p+out*.15,p+out*.166,r*.642,'dark',24,.003)
            cyl(p+out*.165,p+out*.18,r*.442,'black',8,.007)
            if refined:
                torus(p+out*.165,out,r*.597,.009,'steel',24)
        poly([xy(.78,-.19),xy(1,-.19),xy(1.077,-.049),
              xy(1.077,.089),xy(.956,.191),xy(.78,.191)],out*.115,'gunmetal',.016)
        # Moulded pin reaches inward to the internal sidewalls.
        cyl(xy(.97,0,-.19),xy(.97,0,.08),.072,'steel')
        if refined:
            _screw(xy(1.017,0,.124),out,.041)
        part(8,'Double_Clevis','R' if s<0 else 'L')
        cyl(xy(0,0,-.354),xy(0,0,.289),.086,'steel')
        box(xy(0,0,.266),(.143,.24,.163),'gunmetal')
        for sign in (-1,1):
            c=xy(0,.081*sign,.308)
            cyl(c-out*.086,c+out*.069,.091,'gunmetal',20,.013)
            cyl(c+out*.068,c+out*.078,.054,'black',16,.003)
            if refined:
                torus(c+out*.076,out,.069,.009,'steel',20)

        part(7,'Shoulder_Pin','R' if s<0 else 'L')
        pos=Vector((s*1.52,0,4.12)) if combined else Vector((s*1.133,.50,1.022))
        def piece(t0,t1,r,m):
            cyl(pos+t0*out,pos+t1*out,r,m,24,.007)
        piece(-.861,.12,.078,'gunmetal')
        piece(-.395,-.104,.143,'navy')
        piece(-.133,-.091,.143,'gunmetal')
        piece(-.108,.115,.071,'steel')
        piece(.113,.119,.052,'dark')


def _deck_mount(dz,refined):
    """Blue bolt-on intermediate plate between the louvre and the neck."""
    part(23,'Chest_Cradle')
    z=4.635+dz
    path=[(-.415,-.285),(-.48,-.442),(-.485,-.599),
          (-.697,-.769),(-.756,-1.329),(-.655,-1.489),
          (-.311,-1.583),(-.239,-1.673),(.239,-1.673),(.311,-1.583),
          (.655,-1.489),(.756,-1.329),(.697,-.769),(.485,-.599),
          (.48,-.442),(.415,-.285)]
    poly([(x,y,z) for x,y in path],(0,0,-.16),'navy',.023)
    box((0,-.173,z-.13),(.711,.529,.194),'navy',.044)
    box((0,-.88,z+.016),(.315,.382,.077),'dark',.012)
    box((0,-.88,z+.061),(.192,.306,.041),'steel',.012)
    for s in (-1,1):
        for yy,r in ((-1.037,.124),(-1.328,.077)):
            x=s*(.536 if yy> -1.2 else .553)
            cyl((x,yy,z-.017),(x,yy,z+.065),r,'gunmetal')
            _screw((x,yy,z+.067),(0,0,1),r*.748,'gold')
        for j in range(3):
            x=s*(.345+j*.095)
            y=-1.489+j*.038
            cyl((x,y,z-.003),(x,y,z+.003),.03,'dark',16,.001)
        box((s*.394,-.711,z-.226),(.142,.493,.326),'navy',.022)
        cyl((s*.393,-.711,z-.337),(s*.559,-.711,z-.337),.079,'gunmetal')
    box((0,-1.314,z+.005),(.438,.176,.056),'dark',.012)
    cyl((-.17,-1.314,z+.058),(.17,-1.314,z+.058),.045,'crimson')
    for i in (-1,1):
        cyl((i*.145,-1.314,z+.058),(i*.197,-1.314,z+.058),.048,'brass')
    if refined:
        label('INLET',(0,-.525,z+.004),.069,'steel',(0,0,0))
        for s in (-1,1):
            _screw((.279*s,-.522,z),(0,0,1),.039)


def build(combined=False,refined=True):
    """Generate all 17 independently pickable non-head pieces of Armor."""
    dz = 0 if combined else -4.12
    base=.52 if combined else .0
    _shoe(base,refined)
    _spine(base,combined,refined)
    _link_pair(combined,base,refined)
    _deck_mount(dz,refined)
    _grille(dz,refined)
    _shoulder_rails(dz,refined)
