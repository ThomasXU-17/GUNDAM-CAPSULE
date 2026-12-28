"""Capsule 01 display frame and collar.

The same collar, louvre and hinge components index to the free-standing
display and the combined breastplate. Stand centreline runs along +Y.
Plate 31 is the marked front crosspiece in the inventory. Part 27, the
plain rear bridge, is also called out as 27 in the last standalone panel.
"""
from math import atan2, sqrt, sin, cos
from geometry import (Vector, pi, part, poly, box, cyl, torus, label,
                      line, mesh)


def _round_loop(points, radius, n=4):
    """A rounded section with corresponding corner stations for lofting."""
    out=[]
    pts=list(map(Vector,points))
    for j,b in enumerate(pts):
        a,c=pts[j-1],pts[(j+1)%len(pts)]
        reach=min(radius,.42*(b-a).length,.42*(c-b).length)
        p=b+reach*(a-b).normalized()
        q=b+reach*(c-b).normalized()
        for i in range(n+1):
            t=i/n
            out.append((1-t)**2*p+2*t*(1-t)*b+t*t*q)
    return out


def _ring(loops, material, bevel=.008):
    """Bridge closed paths in sequence, then join the final path to the first."""
    n=len(loops[0])
    count=len(loops)*n
    faces=[]
    for i in range(count):
        j=i+1 if (i+1)%n else i+1-n
        faces.append((i,j,(j+n)%count,(i+n)%count))
    mesh([p for path in loops for p in path],faces,material,bevel)


def _screw(center, normal, r=.05, rim='steel'):
    p, n = Vector(center), Vector(normal).normalized()
    cyl(p - .12*r*n, p + .08*r*n, r, 'dark', 20, r*.055)
    cyl(p + .06*r*n, p + .24*r*n, r*.78, rim, 16, r*.075)
    cyl(p + .22*r*n, p + .27*r*n, r*.43, 'black', 6, r*.02)


def _slotted(center, normal, radius, angle, cap='silver'):
    """Flush slotted fastener with a raised annular seat and a chamfered head."""
    p=Vector(center)
    n=Vector(normal).normalized()
    u=Vector((0,1,0))
    u=(u-n*n.dot(u)).normalized()
    v=n.cross(u)
    r=radius
    def band(a,b,outer,inner,paint):
        cyl(p+n*a*r,p+n*b*r,r*outer,paint,28,0,r*inner)
    band(-.21,.025,1.09,1.09,'dark')
    band(.023,.13,1.04,.904,'steel' if cap=='silver' else 'brass')
    band(.127,.134,.825,.825,'black')
    band(.129,.24,.737,.666,cap)
    d=(cos(angle)*u+sin(angle)*v)*r
    w=n.cross(d)
    line_center=p+.239*r*n
    poly([line_center+i*.639*d+j*.124*w for i,j in
          [(-1,-1),(1,-1),(1,1),(-1,1)]],n*.024*r,'black',.0005)


def _shoulder_rails(dz, refined, fixture=False):
    """Separate rear and forward mouldings with black inboard pivot inserts."""
    # The mating edge leans forward, as seen in 00_img_23. Both front
    # and rear mouldings swell outward slightly at the lower edge.
    for s, number in ((-1,29),(1,30)):
        def back(y,z,depth=0):
            return Vector((s*(1.51-.105*(z-5.12)-depth),y,dz+z))
        def front(y,z,depth=0):
            seam=-.83-.255*(z-4.81)
            return back(y,z,depth-.236*(y-seam))
        def panel(points,depth,width,paint,bev=.01,face=back):
            poly([face(y,z,depth) for y,z in points],(-s*width,0,0),paint,bev)
        suffix='Gauge' if fixture else ''
        part(number, 'Collar_Rail',suffix)
        # The lower corner sits clear of the shoulder rotor on Frame 01.
        tab=([(-.038,4.739),(-.139,4.722),(-.227,4.693),(-.322,4.639),
              (-.428,4.576),(-.481,4.57),(-.615,4.819)] if refined else
             [(-.038,4.59),(-.35,4.56),(-.50,4.819)])
        rear=[(-.824,4.812),(-.996,5.493),(-.718,5.594),(-.646,5.598),
              (.938,5.56),(1.172,4.864),(.959,4.87),(.924,5.077),
              (.887,5.076),(.898,4.872),(.074,4.875),(.062,5.095),
              (.023,5.095),*tab]
        panel(rear,0,.116,'yellow',.026)
        # Moulded reinforcing wall, clip lugs and shallow rectangular ribs.
        panel([(-.834,4.94),(-.756,5.511),(-.52,5.52),(.004,5.508),
               (-.051,4.959),(-.32,4.835)],.107,.037,'yellow',.012)
        panel([(.014,4.90),(.023,5.464),(.856,5.446),(1.023,4.929),
               (.91,4.868),(.09,4.862)],.106,.078,'dark',.015)
        for yy in (.247,.687):
            panel([(yy-.18,4.88),(yy-.18,5.333),(yy+.144,5.334),
                   (yy+.17,4.877)],.177,.083,'gunmetal',.019)
        panel([(-.88,5.372),(-.815,5.444),(-.478,5.447),(-.212,5.146),
               (-.224,4.877),(-.796,4.862)],.121,.057,'dark',.014)
        for yy in (.204,.457,.702):
            panel([(yy-.075,4.905),(yy-.075,4.844),(yy-.039,4.802),
                   (yy+.039,4.802),(yy+.075,4.844),(yy+.075,4.905)],
                  .134,.044,'gunmetal',.008)
        for y,z in [(-.53,5.452),(.797,5.43)]:
            _slotted(back(y,z),(s,0,.105),.055,.89)
        if refined:
            def ink(x,z,w,h,colour='dark'):
                panel([(x,z),(x+w,z),(x+w,z+h),(x,z+h)],-.002,.003,colour,.0003)
            def marking(text,y,z,size,colour='dark'):
                label(text,back(y,z,-.002),size,colour,
                      rot=(pi/2-atan2(.105,1),0,s*pi/2),depth=.0015)
            # Curved index marks for the two silver fasteners. Registration
            # bars and fine print follow the orientation of each mould half.
            for yy,zz,flip in [(-.53,5.452,1),(.797,5.43,-1)]:
                line([back(yy+flip*.085*cos(a),zz+.085*sin(a),-.001)
                      for a in [-2.05+i*.13 for i in range(17)]],.007,'dark')
            ink(-.418,5.429,.294,.074)
            marking('CAUTION',-.27,5.468,.059,'yellow')
            for y,z,w in [(-.396,5.405,.242),(-.387,5.38,.165),
                          (-.376,5.355,.215),(.502,5.489,.159),
                          (.502,5.466,.117),(.525,5.442,.077)]:
                ink(y,z,w,.011)
            ink(.484,4.975,.292,.056)
            marking('SERVICE' if fixture else 'CAUTION',.63,5.005,.044,'yellow')
            ink(.451,4.949,.341,.01)
            ink(.547,4.925,.245,.011)
            ink(.529,5.341,.073,.064)
            ink(.539,5.351,.053,.044,'yellow')

        part(number+3,'Collar_Insert',suffix)
        # Pierced yellow forward rail with a genuinely recessed inspection
        # window. Both apertures expose the dark backing and slotted studs.
        outside=[(-2.927,4.594),(-2.927,5.003),(-1.012,5.489),(-.839,4.81)]
        aperture=[(-1.704,4.863),(-1.664,5.166),(-1.237,5.306),(-1.153,4.986)]
        if refined:
            rim=_round_loop(outside,.025)
            bore=_round_loop(aperture,.057)
            _ring([[front(y,z,t) for y,z in path]
                   for path,t in [(rim,0),(bore,0),(bore,.092),(rim,.092)]],
                  'yellow',.013)
        else:
            panel(outside,0,.092,'yellow',.015,front)
        # Boxed rail sides, including the socket for the front crosspiece.
        for ys in ([(-2.927,4.594),(-2.927,4.666),(-.861,4.883),(-.839,4.81)],
                   [(-2.927,4.928),(-2.927,5.003),(-1.012,5.489),(-.991,5.422)]):
            panel(ys,.076,.092,'yellow',.009,front)
        panel([(-2.334,4.741),(-2.297,5.081),(-1.05,5.423),
               (-.923,4.851)],.09,.087,'dark',.011,front)
        for yy in (-2.18,-1.854,-1.158):
            h=4.785+(yy+2.18)*.1
            panel([(yy,h),(yy-.042,h+.226),(yy+.019,h+.24),
                   (yy+.07,h+.007)],.166,.044,'gunmetal',.007,front)
        if refined:
            for yy,zz,r in [(-1.383,5.189,.063),(-1.292,5.07,.071)]:
                _slotted(front(yy,zz,.083),(s,-.236,.045),r,-.83*s,'gold')
            if fixture:
                for delta in (0,.101):
                    route=[(-1.703,4.94+delta),(-1.536,5.003+delta),
                           (-1.508,5.031+delta),(-1.50,5.163+delta)]
                    line([front(y,z,.072) for y,z in route],.017,'silver')
            else:
                # Sweep two stepped pipes into the backing. Staggering the
                # elbows in both axes keeps the upper lengths separate.
                first=[(-1.641,.749),(-1.633,.907),(-1.629,.918),(-1.619,.925),
                       (-1.584,.943),(-1.573,.951),(-1.570,.962),(-1.564,1.110)]
                second=[(-1.571,.761)]+[(y+.070,z-.049) for y,z in first[1:-1]]+[(-1.494,1.117)]
                for route in (first,second):
                    line([front(y,z+4.12,.080) for y,z in route],.017,'silver')
            panel([(-2.86,4.703),(-2.861,4.803),(-2.401,4.86),
                   (-2.387,4.754)],.087,.015,'gold',.005,front)
        # Recessed tongue locks the forward insert to the rear shoulder.
        panel([(-1.113,4.945),(-1.126,5.261),(-.764,5.325),(-.615,5.171),
               (-.651,4.951)],.104,.161,'dark',.011)
        # Pivot and fork for #07. The insert continues behind #29 or #30.
        poly([(s*1.275,y,z+dz) for y,z in
              [(-1.14,4.879),(-1.108,5.292),(-.72,5.291),(-.31,4.989),
               (-.415,4.781),(-.83,4.798)]],(-s*.113,0,0),'dark',.024)
        c=Vector((s*1.26,-.59,4.875+dz))
        v=Vector((-s,0,0))
        cyl(c,c+v*.242,.137,'gunmetal',32,.018)
        cyl(c+v*.239,c+v*.246,.094,'black',32,.003)
        torus(c+v*.241,v,.114,.012,'steel',28)
        # The return inside the rail lands on the two shoulder pins in Armor.
        # In Combined the same rail sits one storey above the rotor sockets.
        poly([(s*1.158,y,z+dz) for y,z in
              [(-.69,4.843),(-.517,4.81),(.528,4.997),(.607,5.199),
               (.484,5.295),(-.29,5.177),(-.68,5.109)]],
             (s*.084,0,0),'dark',.02)
        cyl((s*1.014,.501,5.142+dz),(s*1.294,.501,5.142+dz),.157,'gunmetal',36,.012)
        torus((s*1.024,.501,5.142+dz),(1,0,0),.129,.015,'steel',32)
    if not fixture:
        _bridges(dz,refined)


def _bridges(dz,refined):
    part(27,'Collar_Back_Bridge')
    rear=[(-1.439,4.875),(-1.149,4.875),(-1.146,5.069),(-1.129,5.109),
          (-1.086,5.135),(1.086,5.135),(1.129,5.109),(1.146,5.069),
          (1.149,4.875),(1.439,4.875),(1.393,5.516),(-1.393,5.516)]
    poly([(x,1.149-.25*(z-4.875),dz+z) for x,z in rear],(0,-.112,0),'yellow',.025)
    for s in (-1,1):
        poly([(s*1.287,y,dz+z) for y,z in
              [(.895,4.925),(1.084,4.925),(.983,5.433),(.768,5.442)]],
             (s*.087,0,0),'yellow',.019)
        box((s*1.368,.887,dz+5.278),(.132,.144,.149),'yellow',.009)
        box((s*1.35,.966,dz+5.016),(.144,.15,.085),'yellow',.006)
    part(31,'Collar_Front_Bridge')
    def front(x,z,depth=0):
        return (x,-2.987+.103*(z-4.59)+depth,z+dz)
    # A16. The bridge slides across the blue front lip before reaching its seats.
    profile=[(-1.054,4.648),(-.607,4.648),(-.566,4.741),(-.551,4.773),
             (-.532,4.79),(-.501,4.798),(.501,4.798),(.532,4.79),
             (.551,4.773),(.566,4.741),(.607,4.648),(1.054,4.648),
             (1.03,4.977),(1.013,5.005),(-1.013,5.005),(-1.03,4.977)]
    poly([front(x,z) for x,z in profile],(0,.129,0),'yellow',.017)
    for s in (-1,1):
        box((s*.951,-2.783,dz+4.785),(.086,.22,.203),'yellow',.017)
        box((s*.912,-2.731,dz+4.786),(.055,.064,.103),'yellow',.006)
    # Compact block stencils, including the anchor next to E.F.S.F.
    def mark(coords):
        poly([front(x,z,-.002) for x,z in coords],(0,.0032,0),'dark',0)
    paths={
        'E': [(0,0),(5,0),(5,1.8),(2,1.8),(2,4.1),(4.6,4.1),(4.6,5.87),
              (2,5.87),(2,8.22),(5,8.22),(5,10),(0,10)],
        'F': [(0,0),(2,0),(2,4.25),(4.56,4.25),(4.56,6),(2,6),(2,8.22),
              (5,8.22),(5,10),(0,10)],
        'S': [(0,1.16),(1.14,0),(4.15,0),(5.16,1.12),(5.16,4.54),(2.03,6.68),
              (2.03,8.22),(3.13,8.22),(3.13,7.06),(5.16,7.06),(5.16,8.94),
              (4.15,10),(1.13,10),(0,8.94),(0,5.73),(3.13,3.61),(3.13,1.75),
              (2.03,1.75),(2.03,3.14),(0,3.14)],
        '.': [(0,0),(1.69,0),(1.69,1.88),(0,1.88)],
        'X': [(0,0),(1.82,0),(2.79,3.33),(3.79,0),(5.67,0),(4.03,5.07),
              (5.58,10),(3.75,10),(2.79,6.74),(1.88,10),(.03,10),(1.59,5.07)],
        '-': [(0,4.23),(3.24,4.23),(3.24,5.84),(0,5.84)],
        '7': [(0,8.17),(3.17,8.17),(.78,0),(2.93,0),(5.4,8.69),(5.4,10),(0,10)],
        '2': [(0,0),(5.4,0),(5.4,1.84),(2.07,1.84),(2.07,3.19),(5.4,6.56),
              (5.4,8.96),(4.42,10),(1.06,10),(0,8.96),(0,6.92),(2.05,6.92),
              (2.05,8.22),(3.33,8.22),(3.33,6.91),(0,3.49)],
        'R': [(0,0),(1.98,0),(1.98,3.89),(2.49,3.89),(3.76,0),(5.8,0),
              (4.26,4.07),(5.35,5.09),(5.35,8.87),(4.21,10),(0,10)],
        '8': [(0,1),(1,0),(4.44,0),(5.44,1),(5.44,4.16),(4.76,5.01),(5.44,5.84),
              (5.44,8.98),(4.44,10),(1,10),(0,8.98),(0,5.84),(.67,5),(0,4.16)]
    }
    def word(text,start,unit,z):
        offset=start
        for ch in text:
            pts=paths[ch]
            mark([(offset+x*unit,z+y*unit) for x,y in pts])
            # These are opaque yellow counter shapes printed over the ink layer.
            for yy in ([5.72] if ch=='R' else [1.74,5.81] if ch=='8' else []):
                poly([front(offset+x*unit,z+(yy+y)*unit,-.0025)
                      for x,y in [(1.95,0),(3.38,0),(3.38,2.39),(1.95,2.39)]],
                     (0,.001,0),'yellow',.0001)
            offset+=unit*(max(x for x,y in pts)+1)
    word('E.F.S.F.',-.863,.00842,4.829)
    word('RX-78-2',.649,.00835,4.829)
    if refined:
        anchor=[(0,-.057),(.053,-.018),(.057,.002),(.01,-.025),(.006,.021),
                (.047,.014),(.049,.027),(.006,.034),(0,.062),
                (-.006,.034),(-.049,.027),(-.047,.014),(-.006,.021),
                (-.01,-.025),(-.057,.002),(-.053,-.018)]
        mark([(-.937+.869*x,4.871+.869*y) for x,y in anchor])


def _grille(dz,refined):
    """Three overlapping plates feed a sloping bank of seventeen cooling vanes."""
    part(28,'Chest_Louvre')
    def deck(points,mat,z,depth,bev=.012):
        poly([(x,y,z+dz) for x,y in points],(0,0,-depth),mat,bev)
    deck([(-.956,-1.337),(-.755,-2.732),(.755,-2.732),(.956,-1.337)],
         'dark',4.712,.154,.028)
    # Vertical studs remain the same on the bare stand and in the chest.
    for s in (-1,1):
        cyl((s*.158,-1.496,dz+4.474),(s*.158,-1.496,dz+4.616),.050,'dark',40,.006)
    # Separate panel edges provide the fine join lines visible from above.
    for pts in [
        [(-.94,-1.248),(-.86,-1.782),(.86,-1.782),(.94,-1.248),
         (.74,-1.248),(.704,-1.405),(-.704,-1.405),(-.74,-1.248)],
        [(-.859,-1.786),(-.801,-2.189),(.801,-2.189),(.859,-1.786)],
        [(-.800,-2.193),(-.727,-2.69),(-.525,-2.69),(-.525,-2.451),
         (.525,-2.451),(.525,-2.69),(.727,-2.69),(.800,-2.193)]]:
        deck(pts,'yellow',4.822,.116,.009)
    for s in (-1,1):
        for j in range(3):
            # Three slotted studs alternating with square panel latches.
            y=-1.516-.407*j
            x=s*(.782-.069*j)
            _slotted((x,y,dz+4.822),(0,0,1),.054,.085*pi if j!=1 else .513*pi)
            xx=s*(.585-.023*j)
            yy=y-.157
            box((xx,yy,dz+4.824),(.081,.139,.013),'dark',.003)
            box((xx,yy,dz+4.83),(.073,.081,.015),'silver',.004)
            if refined:
                for t in (-1,1):
                    box((xx+t*.036,yy,dz+4.841),(.013,.053,.015),'gunmetal',.001)
                    box((xx,yy+t*.054,dz+4.835),(.046,.009,.016),'steel',.001)
        # Receiver under the grille and two captive hinge sleeves at the sides.
        box((s*.771,-1.731,dz+4.562),(.24,.41,.21),'gunmetal')
        cyl((s*.82,-1.781,dz+4.56),(s*.973,-1.781,dz+4.56),.097,'steel')
        for yy in (-1.783,-2.175):
            xx=s*(.928 if yy>-2 else .856)
            cyl((xx,yy-.154,dz+4.64),(xx,yy+.154,dz+4.64),.066,'gunmetal',24)
            cyl((xx,yy-.066,dz+4.64),(xx,yy+.066,dz+4.64),.068,'dark',24,.003)
    # Longitudinal vanes descend from the deck to the upper face of #34.
    # Their buried lower return locks into the black moulding.
    def vane(x,width,path,mat,b):
        poly([(x-width*.5,y,z+dz) for y,z in path],(width,0,0),mat,b)
    vane(0,1.04,[(-3.306,4.556),(-3.287,4.603),(-2.484,4.774),(-2.426,4.77),
                 (-2.426,4.575),(-2.695,4.562)],'black',.013)
    for i in range(-8,9):
        x=i*.06
        vane(x,.035,[(-3.286,4.572),(-3.286,4.626),(-3.222,4.644),(-2.494,4.804),
                     (-2.433,4.804),(-2.433,4.722)],'silver',.005)
    box((0,-3.134,4.422+dz),(.366,.396,.226),'gunmetal',.027)
    cyl((-.195,-3.242,4.403+dz),(.195,-3.242,4.403+dz),.087,'steel')
    for s in (-1,1):
        # The two lower hinge leaves receive Cockpit 17's through pin.
        box((s*.242,-3.181,4.356+dz),(.186,.198,.292),'gunmetal',.026)
        cyl((s*.175,-3.182,4.197+dz),(s*.329,-3.182,4.197+dz),.111,'gunmetal',40,.01)
    if refined:
        for s in (-1,1):
            _screw((s*.195,-3.242,4.403+dz),(s,0,0),.067)
            box((s*.424,-2.811,dz+4.541),(.12,.342,.067),'gunmetal',.016)
        box((0,-2.896,4.548+dz),(.603,.582,.11),'dark',.019)
        box((0,-2.679,4.494+dz),(.355,.244,.04),'gunmetal',.012)

    part(34,'Chest_Blue_Spoiler')
    lip=[(-.929,-3.502),(-.959,-3.469),(-.959,-3.08),(-.56,-3.08),
         (-.54,-3.104),(-.539,-3.214),(-.518,-3.241),(.518,-3.241),
         (.539,-3.214),(.54,-3.104),(.56,-3.08),(.959,-3.08),
         (.959,-3.469),(.929,-3.502)]
    poly([(x,y,4.641+dz) for x,y in lip],(0,0,-.086),'blue',.013)
    for s in (-1,1):
        poly([(s*x,-3.473,dz+z) for x,z in
              [(.679,4.453),(.877,4.453),(.938,4.531),
               (.938,4.566),(.631,4.566),(.631,4.531)]],
             (0,.218,0),'gunmetal',.008)
        box((s*.777,-3.47,dz+4.508),(.25,.014,.073),'steel',.009)
        if refined:
            for i in (-1,1):
                _screw((s*.777+i*.083,-3.477,dz+4.508),(0,-1,0),.018)
            cyl((s*.789,-3.212,4.525+dz),(s*.789,-3.212,4.562+dz),.076,'navy')


def _shoe(base, refined):
    part(5,'Pedestal_Foot')
    # Rear channel and rectangular through-hole are left open.
    for s in (-1,1):
        outline=[(.275,-.299),(.640,-.299),(.640,-.05),(.763,.047),(.763,.295),
                 (.682,.358),(.682,.945),(.622,1.156),(.277,1.156)]
        poly([(s*x,y,base) for x,y in outline],(0,0,.243),'gunmetal',.021)
        # Two low runners level the free-standing support on the same
        # plane as the bottom of the forward grille hinge. At M06 the
        # very same runners enter shallow pockets in the deck.
        for center,length in ((.153,.612),(.969,.191)):
            box((s*.511,center,base-.008),(.201,length,.052),'dark',.009)
        box((s*.483,.833,base+.256),(.389,.460,.054),'dark',.011)
        _screw((s*.495,.978,base+.283),(0,0,1),.071)
        cyl((s*.41,.093,.22+base),(s*.41,.093,.417+base),.112,'dark',8,.009)
        if refined:
            for z in (.076,.121):
                box((s*.685,.652,base+z),(.011,.398,.012),'dark',.002)
            box((s*.48,-.221,base+.244),(.103,.139,.015),'dark',.003)
            box((s*.495,.978,base+.282),(.188,.181,.031),'gunmetal',.012)
            box((s*.504,.462,base+.25),(.346,.053,.016),'dark',.006)
    box((0,-.294,base+.12),(1.28,.235,.24),'gunmetal',.021)
    box((0,.511,base+.112),(.694,.218,.224),'dark',.022)
    box((0,.525,base+.247),(1.312,.079,.038),'gunmetal',.008)
    if refined:
        box((0,-.356,base+.247),(1.272,.086,.04),'gunmetal',.01)
        for s in (-1,1):
            _screw((s*.504,-.412,base+.12),(0,-1,0),.05)


def _spine(base,refined):
    part(11,'Articulated_Spine')
    for s in (-1,1):
        cyl((s*.204,.396,1.806+base),(s*.317,.396,1.806+base),.14,'gunmetal',52,.007)
        box((s*.264,.368,1.656+base),(.106,.213,.299),'dark',.027)
    outline=[(.034,.263),(.298,.169),(.590,.285),(.580,.690),
             (.797,.95),(.738,1.324),(.607,1.692),
             (.263,1.948),(-.197,1.728),(-.211,1.391),
             (.105,1.224),(.258,.991),(.305,.658),(.166,.511),(.034,.501)]
    poly([(-.258,y,z+base) for y,z in outline],(.516,0,0),'dark',.036)
    box((0,.369,.402+base),(.634,.443,.282),'gunmetal',.056)
    # This pair of pegs slopes up toward the open front of A23.
    for s in (-1,1):
        cyl((s*.151,.053,.375+base),(s*.151,-.230,.41179+base),.047,'gunmetal',40,.006)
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
    if refined:
        # Twin journal and hexagonal sockets above the truss axle.
        for s in (-1,1):
            x=Vector((s,0,0))
            p=Vector((0,-.055,base+1.877))
            poly([(s*.008,y,z+base) for y,z in
                  [(-.193,1.601),(-.205,1.89),(.04,1.968),
                   (.234,1.789),(.226,1.572)]],(.283*s,0,0),'gunmetal',.013)
            cyl(p+.004*x,p+.306*x,.158,'gunmetal',36,.008)
            cyl(p+.304*x,p+.313*x,.094,'black',6,.003)
            cyl(p+.311*x,p+.315*x,.074,'dark',6,.001)
            q=Vector((0,-.11,base+1.617))
            cyl(q+.004*x,q+.317*x,.134,'gunmetal',32,.009)
            cyl(q+.312*x,q+.322*x,.074,'black',24,.003)
            for y,z in ((.39,.546),(.475,.744),(.578,.761)):
                _screw((s*.336,y,base+z),(s,0,0),.018)
    for z in (.617,.745,.877,1.201):
        box((0,.592,z+base),(.583,.151,.066),'steel',.008)

    # A10 / M02. The central tongue seats in the rear bridge of #05.
    box((0,.480,.334),(.320,.224,.134),'gunmetal',.024)
    cyl((0,.510,.262),(0,.510,.363),.106,'steel',40,.007)

    part(11,'Swing_Ram','Ram')
    # This ram swivels down along the spine in the transport capsule. It
    # plugs into the head when displayed and into Frame 03 when combined.
    a=Vector((0,.396,1.806+base))
    # Keep the physical ram length constant at both hinge positions.
    length2=(.95-.396)**2+(3.48-1.806-.52)**2
    b=Vector((0,.103,a.z+sqrt(length2-(.396-.103)**2)))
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
    cyl(a-Vector((.329,0,0)),a+Vector((.329,0,0)),.083,'crimson',56,.004)
    # Spread the arms at M03 to pass both ends, then engage their bores.
    c=a.lerp(b,.925)
    cyl(c-Vector((.296,0,0)),c+Vector((.296,0,0)),.083,'crimson')
    for s in (-1,1):
        cyl(c+Vector((s*.216,0,0)),c+Vector((s*.277,0,0)),.114,'red')
        cyl(c+Vector((s*.258,0,0)),c+Vector((s*.531,0,0)),.071,'red',48,.007)
        cyl(c+Vector((s*.526,0,0)),c+Vector((s*.548,0,0)),.069,'red',48,.002,.055)
    guide=Vector((0,v.z,-v.y))*.189
    cyl(a.lerp(b,.116)+guide,a.lerp(b,.837)+guide,.045,'silver')
    for f in (.127,.814):
        c=a.lerp(b,f)+guide
        cyl(c-.077*v,c+.077*v,.073,'red')
    if refined:
        d=a.lerp(b,.143)+guide*.837
        for s in (-1,1):
            box((s*.17,d.y,d.z),(.047,.212,.153),'red',.009,
                (atan2(-v.y,v.z),0,0))
            for n in range(4):
                pt=d+s*Vector((.194,0,0))+(.036-n*.025)*v
                line([pt-.405*guide,pt+.405*guide],.004,'white')


def _link_pair(base,refined,fixture=False):
    """Keep both pin stations fixed when the three-window links turn over."""
    from placements import TRUSS
    y,z=TRUSS['shoulder_yz']
    ey,ez=TRUSS['ear_yz']
    for s,number in ((-1,24),(1,25)):
        part(number,'Pivot_Truss','Gauge' if fixture else '')
        origin=Vector((s*.507,y,z+base))
        # The same rigid link is pivoted forward and up in the bust.
        # The .97 pin seats in #05 beneath #23. On the bust it enters C22.
        seat=Vector((s*.507,*TRUSS['foot_yz']))
        tip=origin+(seat-origin)/TRUSS['peg_t']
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
        if fixture:
            for i in range(4):
                sg=1 if i%2==0 else -1
                rail(xy(.169+i*.15,sg*.157),xy(.319+i*.15,-sg*.157),.062,'gunmetal')
        else:
            # Two raking braces form the triangular end windows and one
            # trapezoid. Leave the row of small ports on the outer rail.
            rail(xy(.169,-.158),xy(.385,.157),.077,'gunmetal')
            rail(xy(.551,.157),xy(.77,-.158),.077,'gunmetal')
            poly([xy(.075,-.155),xy(.167,-.155),xy(.167,.155),
                  xy(.075,.155)],out*.106,'gunmetal',.011)
            p=Vector((s*.507,ey,ez+base))
            rail(xy(-.004,-.112),p,.176,'gunmetal')
            cyl(p-out*.123,p+out*.124,.104,'gunmetal',48,.008)
            cyl(p-out*.176,p-out*.11,.066,'gunmetal',40,.006)
        for t in (.167,.77):
            rail(xy(t,-.166),xy(t,.166),.079,'steel')
        for t,r in ((.0,.216),(.914,.187)):
            p=xy(t)
            cyl(p-out*.147,p+out*.151,r,'gunmetal',8,.015)
            if not fixture and t>0:
                # Offset the raised hexagonal seat from the low dowel. The
                # latter remains on the original A05/C22 line in both poses.
                p=xy(TRUSS['socket_t'])
                cyl(p+out*.068,p+out*.152,.128,'gunmetal',6,.008)
            cyl(p+out*.15,p+out*.166,r*.642,'dark',24,.003)
            cyl(p+out*.165,p+out*.18,r*.442,'black',8,.007)
            if refined:
                torus(p+out*.165,out,r*.597,.009,'steel',24)
        poly([xy(.78,-.19),xy(1,-.19),xy(1.077,-.049),
              xy(1.077,.089),xy(.956,.191),xy(.78,.191)],out*.115,'gunmetal',.016)
        # Moulded pin reaches inward to the internal sidewalls.
        cyl(xy(TRUSS['peg_t'],0,-.19),xy(TRUSS['peg_t'],0,.08),TRUSS['peg_radius'],'steel')
        if refined:
            _screw(xy(1.017,0,.124),out,.041)
        if s < 0 or fixture:
            continue  # 07 and 08 each have two identical, opposed instances.
        part(8,'Double_Clevis','L')
        cyl(xy(0,0,-.354),xy(0,0,.289),.086,'steel')
        box(xy(0,0,.266),(.143,.24,.163),'gunmetal',.022)
        # Raised trunnion on the back of 08. Its bore aligns with the
        # horizontal pin of 16 when deployed in the torso.
        pivot=origin+Vector((.519,0,0))
        for d in (-1,1):
            shaft=Vector((1.390,d*.609,0.)).normalized()
            cyl(pivot-shaft*.386,pivot-shaft*.138,.132,'gunmetal',40,.01)
            cyl(pivot-shaft*.179,pivot-shaft*.126,.123,'steel',40,.005)
        tangent=Vector((s*.42,0,.9075)).normalized()
        for sign in (-1,1):
            c=xy(0,0,.306)+Vector((0,.094*sign,0))
            cyl(c-tangent*.092,c+tangent*.106,.099,'gunmetal',28,.011)
            cyl(c+tangent*.105,c+tangent*.112,.061,'black',24,.003)
            if refined:
                torus(c+tangent*.109,tangent,.073,.009,'steel',24)
                cyl(c-tangent*.024,c+tangent*.008,.103,'steel',24,.004)

        part(7,'Shoulder_Pin','L')
        pos=Vector((s*1.133,.50,1.022))
        def piece(t0,t1,r,m):
            cyl(pos+t0*out,pos+t1*out,r,m,24,.007)
        piece(-.861,.12,.078,'gunmetal')
        piece(-.395,-.104,.143,'navy')
        piece(-.133,-.091,.143,'gunmetal')
        piece(-.108,.115,.079,'steel')
        piece(.113,.122,.052,'dark')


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
    for s in (-1,1):
        cyl((s*.158,-1.496,z-.202),(s*.158,-1.496,z-.124),.093,'navy',40,.007)
    box((0,-.88,z+.016),(.315,.382,.077),'dark',.012)
    box((0,-.88,z+.061),(.192,.306,.041),'steel',.012)
    for s in (-1,1):
        for yy,r in ((-1.037,.124),(-1.328,.077)):
            x=s*(.536 if yy> -1.2 else .553)
            cyl((x,yy,z-.017),(x,yy,z+.065),r,'gunmetal')
            _slotted((x,yy,z+.067),(0,0,1),r*.724,.658*s,'gold')
        for j in range(3):
            x=s*(.345+j*.095)
            y=-1.489+j*.038
            cyl((x,y,z-.003),(x,y,z+.003),.03,'dark',16,.001)
        box((s*.394,-.711,z-.226),(.142,.493,.326),'navy',.022)
        cyl((s*.308,-.711,z-.337),(s*.448,-.711,z-.337),.121,'gunmetal')
    box((0,-1.314,z+.005),(.438,.176,.056),'dark',.012)
    cyl((-.17,-1.314,z+.058),(.17,-1.314,z+.058),.045,'crimson')
    for i in (-1,1):
        cyl((i*.021,-1.314,z+.058),(i*.107,-1.314,z+.058),.052,'gold',12,.007)
        cyl((i*.117,-1.314,z+.058),(i*.134,-1.314,z+.058),.051,'brass')
        cyl((i*.157,-1.314,z+.058),(i*.193,-1.314,z+.024),.042,'red')
    if refined:
        label('INLET',(0,-.525,z+.004),.069,'steel',(0,0,0))
        for s in (-1,1):
            _screw((.279*s,-.522,z),(0,0,1),.039)


def build(refined=True):
    # One datum per part. Only placements change when the kit is converted.
    _shoe(0,refined)
    _spine(0,refined)
    _link_pair(0,refined)
    _deck_mount(-4.12,refined)
    _grille(-4.12,refined)
    _shoulder_rails(-4.12,refined)
