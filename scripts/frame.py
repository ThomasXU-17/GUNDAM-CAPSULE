"""Capsule 02 — exposed head mechanism, linked cradle and hydraulic components.

Coordinates use X port/starboard, Y aft, Z up.  The head always uses a local
neck datum at z = 0.  Assembly translation is assigned by the scene builder.
"""
import numpy as np

import geometry
import head_joints
from geometry import *
from materials import COLORS

G, D, B, T, S, K, R, N = 'gunmetal','dark','black','steel','silver','brass','red','navy'
C = 'crimson'


def yz(x, yz_path, depth, color, b=.016):
    poly([(x,y,z) for y,z in yz_path], (depth,0,0), color, b)


def xz(y, xz_path, depth, color, b=.016):
    poly([(x,y,z) for x,z in xz_path], (0,depth,0), color, b)


def sidebolt(x,y,z,r,sgn,m=T,slot=True):
    """Low profile captive screw with a recessed drive mark."""
    cyl((x-sgn*max(.027,r*.39),y,z),(x+sgn*r*.18,y,z),r,B,24,.002)
    cyl((x+sgn*r*.14,y,z),(x+sgn*r*.31,y,z),r*.83,m,20,.002)
    if slot:
        box((x+sgn*r*.316,y,z),(.003,r*1.33,r*.152),D,.001,(.77,0,0))


def sleeve(a,b,t0,t1,r,m,n=24,bvl=.006,r2=None):
    a,b=Vector(a),Vector(b)
    cyl(a.lerp(b,t0),a.lerp(b,t1),r,m,n,bvl,r2)


# A low-saturation copper finish on the face circuitry differentiates it from
# the bright brass cooling fins. The palette is local to this capsule.
COPPER='frame_copper'
PEWTER='frame_pewter'
BLUED='frame_blued'
COLORS.setdefault(COPPER,('C99983',.71,.31))
COLORS.setdefault(PEWTER,('89959D',.68,.38))
COLORS.setdefault(BLUED,('273845',.62,.32))


def spline(controls,steps=6):
    """Cubic interpolating path through the supplied section centers."""
    v=list(map(Vector,controls))
    pts=[]
    for i in range(len(v)-1):
        a,b,c,d=v[max(0,i-1)],v[i],v[i+1],v[min(i+2,len(v)-1)]
        for j in range(steps):
            t=j/steps
            pts.append(b+.5*((c-a)*t+(2*a-5*b+4*c-d)*(t*t)+
                             (3*(b-c)+d-a)*(t**3)))
    return pts+v[-1:]


def loft_sections(rows,material,bevel=.0,smooth=True,closed=False):
    """Join regularly sampled, consistently oriented perimeter loops."""
    n=len(rows[0])
    end=(len(rows)-1)*n
    faces=[]
    for i in range(len(rows) if closed else len(rows)-1):
        a=i*n; b=n*((i+1)%len(rows))
        for j in range(n):
            k=(j+1)%n
            faces.append([a+j,a+k,b+k,b+j])
    if not closed:
        faces.extend([list(reversed(range(n))),list(range(end,end+n))])
    mesh([pt for row in rows for pt in row],faces,material,bevel,smooth)


def rounded_path(path,fillet=.055):
    points=list(map(Vector,path))
    out=[points[0]]
    for a,b,c in zip(points,points[1:],points[2:]):
        v,w=a-b,c-b
        d=min(fillet,v.length*.42,w.length*.42)
        incoming=b+v.normalized()*d
        outgoing=b+w.normalized()*d
        for j in range(6):
            t=j/5
            out.append(incoming*(1-t)**2+b*(2*t*(1-t))+outgoing*t*t)
    return out+[points[-1]]


def pipe_sections(path,radial):
    # Parallel transport prevents a kink where a pipe changes local axis.
    pts=list(map(Vector,path))
    u=(pts[1]-pts[0]).orthogonal().normalized()
    for i,p in enumerate(pts):
        normal=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        u=(u-normal*u.dot(normal)).normalized()
        v=normal.cross(u)
        yield [p+u*c+v*d for c,d in radial]


def pipe(path,r,m,n=12):
    ring=[(r*cos(i*2*pi/n),r*sin(i*2*pi/n)) for i in range(n)]
    loft_sections(list(pipe_sections(path,ring)),m)


def tube(path,r,m):
    pipe(rounded_path(path,r*3.6),r,m)


def rail(path,w,d,m,bevel=.008):
    # A continuous rectangular rib with curved corners.
    loft_sections(list(pipe_sections(path,[(-w,-d),(w,-d),(w,d),(-w,d)])),m,bevel)


def turn(a,b,profile,m,n=56):
    """Revolve a closed radial section. Distances measured along axis a to b."""
    a,b=Vector(a),Vector(b)
    v=b-a
    u=v.orthogonal().normalized()
    w=v.normalized().cross(u)
    rows=[]
    for i in range(n):
        t=i*2*pi/n
        direction=u*cos(t)+w*sin(t)
        rows.append([a+v*z+direction*r for z,r in profile])
    loft_sections(rows,m,closed=True)


def hardline(path,r,m,join='steel'):
    """Conduit with end ferrules and strain relief."""
    tube(path,r,m)
    for a,b in (path[:2],path[:-3:-1]):
        p=Vector(a);q=p+(Vector(b)-p).normalized()*(r*1.55)
        cyl(p,q,r*1.42,join,16,.002)
        sleeve(p,q,.72,.84,r*1.5,D,16,.001)


def conform_case(recess=False):
    """Form the inventory pieces around the egg-shaped cranial profile.

    Map side plates and back detail through the same curvature field so the
    inspection rails and removable rear hatch stay registered to the case.
    """
    obj=finish()
    data=obj.data
    verts=np.empty(len(data.vertices)*3,dtype=np.float32)
    data.vertices.foreach_get('co',verts)
    arr=verts.reshape((-1,3))
    points=arr+np.asarray(obj.location-geometry.OFFSET)
    x,y,z=points.T
    q=np.clip((np.abs(x)-.40)/.58,0.,1.)
    q=q*q*(3-2*q)
    # Crown recedes from the midline. Rear plates meet on an uninterrupted arc.
    arr[:,0]-=x*q*(.118*np.maximum(y-.12,0)**2+.082*np.maximum(-y-.36,0)**2+
                    .037*(z-.88)**2)
    arr[:,1]-=.204*x*x*np.clip((y-.21)*1.16,0.,1.)
    # Allow the cheek cowls to flare slightly toward the lower edge.
    arr[:,1]-=.147*q*np.clip(-y/.73,0,1)*np.clip((1.27-z)/.99,0,1)
    if obj['manual_number'] in (7,8):
        fixed=(z>2.335) & (y<-.79) & (y>-1.102) & (np.abs(x)>.49) & (np.abs(x)<.82)
        arr[fixed]=points[fixed]-np.asarray(obj.location-geometry.OFFSET)
    if recess:
        # Roll the intake back below the brow, leaving the mask hooks,
        # shell keys and the contacts along the centre seam on their datums.
        x1,y1,z1=(arr+np.asarray(obj.location-geometry.OFFSET)).T
        blend=np.clip((1.495-z1)/.48,0.,1.)
        edge=np.clip((np.abs(x1)-.538)/.157,0.,1.)
        arr[:,1]+=.265*np.maximum(-.232-y1,0.)*blend*edge
        # Roll the five banks and their support as a single casting.
        # The return steepens towards the brow. Stop short of the neck
        # journal and the pads on the first longitudinal wall.
        x2,y2,z2=(arr+np.asarray(obj.location-geometry.OFFSET)).T
        level=np.clip((1.716-z2)/.15,0.,1.)
        edge=np.clip((np.abs(x2)-.678)/.043,0.,1.)
        rake=.391+.12*np.clip((z2-.92)/.478,0.,1.)
        arr[:,1]+=level*edge*rake*np.maximum(-.209-y2,0.)
    data.vertices.foreach_set('co',verts)
    data.update()


def gantry(s,refined,fixture):
    """Raised arch, coolant manifold, cutaway cannon port and crown slats."""
    # Longitudinal crown arch with an inboard shadow reveal.
    path=spline([(.70*s,-1.25,1.81),(.688*s,-1.15,2.035),(.651*s,-.915,2.234),
                 (.617*s,-.572,2.37),(.618*s,-.099,2.407),(.647*s,.28,2.321),
                 (.714*s,.605,2.111),(.845*s,.841,1.743),(.875*s,.849,1.512)],5)
    sections=[]
    for i,p in enumerate(path):
        tangent=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
        radial=Vector((0,-tangent.z,tangent.y)).normalized()
        outward=Vector((s,0,0))
        section=[(-.108,-.059),(.088,-.059),(.105,-.033),(.094,.045),
                 (.066,.071),(-.074,.071),(-.108,.042)]
        sections.append([p+outward*e+radial*h for e,h in section])
    loft_sections(sections,G,.008)
    pipe([p+Vector((.083*s,0,.026)) for p in path[3:33]],.011,T)
    # Curved radiator wall beneath, with the central bay explicitly open.
    yz(.204*s,[(-1.244,1.768),(-1.064,2.041),(-.726,2.222),(-.398,2.307),
              (.36,2.213),(.787,1.91),(.897,1.506),(.864,1.179),(-.243,1.21),
              (-.952,1.472)],.551*s,D,.044)
    yz(.671*s,[(-1.096,1.604),(-.742,2.051),(-.112,2.129),(.512,1.994),
               (.803,1.738),(.835,1.46),(.14,1.369),(-.73,1.529)],.279*s,B,.04)
    # Louvered return over the forehead.  Each vane follows the arc above.
    arch=spline([(.09*s,-1.316,1.853),(.106*s,-1.136,2.113),
                 (.154*s,-.77,2.316),(.169*s,-.352,2.394),(.166*s,.054,2.392)],5)
    loft_sections([[p+Vector((dx*s,dy,dz)) for dx,dy,dz in
                      ((-.094,0,-.08),(.42,0,-.113),(.422,-.033,.003),
                       (.023,-.031,.033),(-.094,0,.009))] for p in arch],G,.002)
    for i in range(5):
        y=-.981+.117*i
        z=2.251+.069*i-.0066*i*i
        a=.552-.091*i
        box((.367*s,y,z),(.324,.097,.048),B,.012,(a,0,0))
        box((.369*s,y+.003,z+.014),(.277,.061,.046),PEWTER,.009,(a,0,0))
    # The old round ferrule remains a gauge only, never an extra part.
    # Finish the new shroud on the seated arch in temple.py.
    if fixture:
        # Outer shroud designed around an elliptical bore, with a genuine depth
        # transition between the rolled lip and the inset sleeve.
        pos=Vector((.927*s,-1.091,1.948))
        normal=Vector((.695*s,-.667,.393)).normalized()
        tangent=Vector((.696*s,.699,0)).normalized()
        vertical=normal.cross(tangent).normalized()*s
        tangent=vertical.cross(normal)*s
        # The axis follows the turret's local pitch, not the global Y axis.
        loops=[]
        for j in range(60):
            u=2*pi*j/60
            a,b=cos(u),sin(u)
            axis=tangent*(a*.326)+vertical*(b*.183+a*.076)
            loops.append([pos+normal*h+axis*r for h,r in
                         ((-.169,1.44),(.005,1.39),(.061,1.257),(.072,1.009),
                          (.058,.966),(-.049,.91),(-.062,.891),(-.162,.888))])
        loft_sections(loops,G,.002,True,True)
        loops=[]
        for j in range(60):
            u=j*pi/30
            a,b=cos(u),sin(u)
            axis=tangent*(a*.326)+vertical*(b*.183+a*.076)
            loops.append([pos+normal*h+axis*r for h,r in
                          ((.053,1.005),(.059,.941),(-.062,.854),(-.096,.933),(-.097,1.012))])
        loft_sections(loops,BLUED,.0,True,True)
        poly([pos-normal*.069+tangent*(cos(t*pi/30)*.309)+vertical*(sin(t*pi/30)*.17+
              cos(t*pi/30)*.069) for t in range(60)],-normal*.138,B,.008)
        center=pos+tangent*.049+vertical*.016
        turn(center,center+normal,[(-.071,.119),(.028,.119),(.044,.104),(.044,.083),
                                    (.039,.075),(-.071,.077)],G,40)
        turn(center,center+normal,[(-.062,.079),(.033,.079),(.041,.074),(.036,.063),
                                    (-.065,.064)],T,40)
    # Dorsal bank, exposed fluid pipes and ribbed loom.
    for j in range(5):
        y=-.708+j*.128
        pts=spline([(.649*s,y,2.301),(.78*s,y,2.25),(.953*s,y,2.075),
                    (1.024*s,y,1.853),(1.034*s,y,1.562)],5)
        pipe(pts,.048,G if j%2==0 else T)
        if refined:
            pipe([p+Vector((.026*s,0,.03)) for p in pts],.012,S if j%2 else D)
    a,b=(1.038*s,-.667,1.996),(1.035*s,.435,1.92)
    sleeve(a,b,0,1,.07,T,36)
    for t in (.02,.124,.15,.39,.52,.56,.81,.94):
        sleeve(a,b,t,t+.034,.089,G,24)
    sleeve(a,b,.679,.767,.087,G,36)
    for k in range(14):
        u=k*pi/7
        dx,dz=.097*s*cos(u),.097*sin(u)
        box((1.035*s+dx,.131,1.94+dz),(.033,.054,.037),PEWTER,.005,(0,-s*u,0))
    sidebolt(1.136*s,.13,1.934,.092,s,G)
    for j in range(6):
        y=.132+j*.048
        box((1.04*s,y,1.728),(.113,.029,.326),K,.006,(.22,0,0))
    if refined:
        for i in range(3):
            y=.342+i*.079
            hardline([(.519*s,y,2.163),(.701*s,y,2.125),(.936*s,y,1.941),
                      (1.054*s,y,1.71)],.023,'gold' if i==1 else K)
        sidebolt(1.012*s,.516,1.839,.089,s,K)
        for j in range(3):
            y=-.398+j*.158
            hardline([(1.028*s,y,1.958),(1.13*s,y,1.817),
                      (1.139*s,y+.08,1.749),(1.147*s,y+.08,1.503)],.017,T)
    # Swept temple rim, its radius tightening near the muzzle and the nape.
    front=([(.688*s,-1.202,1.647),(.915*s,-1.13,1.61),(1.072*s,-.929,1.554)]
           if fixture else [(.688*s,-.986,1.647),(.915*s,-.959,1.618),(1.072*s,-.851,1.572)])
    path=spline(front+[(1.119*s,-.705,1.572),(1.181*s,-.487,1.523),
                 (1.2*s,-.23,1.483),(1.202*s,.474,1.52),(1.09*s,.85,1.585),
                 (.83*s,1.081,1.535),(.487*s,1.194,1.503)],5)
    loops=[]
    for i,p in enumerate(path):
        u=path[min(i+1,len(path)-1)]-path[max(0,i-1)]
        n=Vector((s*u.y,-s*u.x,0)).normalized()
        loops.append([p+n*w+Vector((0,0,h)) for w,h in
                      ((-.126,-.069),(.031,-.092),(.094,-.071),(.102,.048),
                       (.074,.061),(-.107,.082))])
    loft_sections(loops,G,.009)
    pipe([r[4] for r in loops[3:-5]],.008,T)


def frame_strip(path,width,depth,color):
    for a,b in zip(path,path[1:]):
        rod(a,b,width,color,min(.014,width*.14),depth=depth)


def side_case(sign,refined,fixture=False):
    # The #07 half is on the far side of the shell in the exploded diagram.
    s=sign
    part(7 if s<0 else 8,'Cranial_Chassis','Gauge' if fixture else '')
    # Inboard pivot bush on the cranial chassis. The through-pin is part of 15.
    cyl((s*.639,0,.357),(s*.944,0,.357),.202,G,32,.014)
    cyl((s*.611,0,.357),(s*.662,0,.357),.164,T,32,.009)
    torus((s*.616,0,.357),(1,0,0),.125,.026,B)
    # Recessed casing below the inspection rails
    yz(.83*s,[(-.63,.04),(.68,.04),(1.16,.30),(1.22,1.19),(.82,1.60),
              (-.35,1.7),(-.69 if fixture else -.608,1.49),(-.73,.80)],.318*s,D,.058)
    gantry(s,refined,fixture)
    # Lateral gold heatsinks and stepped carrier casting
    front=-.69 if fixture else -.65
    lip=[(-.78,.04),(-.80,.66),(front,1.10),(front,1.53),(-.37,1.52),
         (-.38,1.07),(-.51,.66),(-.51,.05)]
    yz(.75*s,lip,.47*s,G,.027)
    box((s*.83,-.58,.088),(.42,.44,.16),G,.036)
    for j in range(5):
        z=.20+.261*j
        y=-.776+max(0,min(z-.63,.44))*.25
        box((1.21*s,y+.136,z),(.084,.282,.213),B,.011)
        box((1.114*s,y-.002,z),(.205,.047,.231),B,.013)
        box((1.011*s,y-.012,z),(.037,.057,.231),G,.007)
        for i in range(5):
            box((1.248*s,y+.111,z-.078+i*.039),(.086,.231,.029),K,.004)
            box((1.13*s,y-.019,z-.078+i*.039),(.192,.05,.024),K,.004)
    for j in (-1,1):
        y=.005 if j<0 else .71
        z=.42 if j<0 else .89
        cyl((1.1*s,y,z),(1.219*s,y,z),.21,B,24)
        torus((1.208*s,y,z),(1,0,0),.17,.025,T,24)
        sidebolt(1.214*s,y,z,.104,s,K)
    if refined:
        for i in range(7):
            box((1.131*s,.168+i*.082,1.072),(.117,.051,.557),G,.008)
        for j in range(3):
            y=-.322+j*.094
            for z in (.46,1.10):
                a,b=(1.194*s,y,z-.154),(1.194*s,y+.047,z+.148)
                sleeve(a,b,0,1,.031,T)
                for t in (.061,.748):
                    x0,y0,z0=Vector(a).lerp(Vector(b),t)
                    cyl((s*1.095,y0,z0),(x0,y0,z0),.028,G,16,.003)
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
            cyl((.274*s,1.207,z),(.274*s,1.255,z),.063,K,20)
            box((.29*s,1.257,z),(.095,.008,.010),D,.001,(0,.7,0))
        box((s*.42,1.24,.615),(.271,.072,.18),C,.01)
        for z in (.565,.61,.655):
            box((s*.405,1.279,z),(.197,.015,.012),R,.002)
    box((.858*s,1.024,1.35),(.45,.26,.45),N,.04,(.325,0,0))
    head_joints.port(s,recessed=not fixture)
    # A gusset under the new hood joins the key to the ribbed arch.
    rod((s*.61,-.928,2.25),(s*.65,-.85,2.128),.141,G)
    conform_case(recess=not fixture)
    if fixture:
        return
    from cannon_rim import frame_rim
    frame_rim(s)
    part(4 if s>0 else 5,'Occipital_Rail')
    outline=[(.115,.122),(.806,.122),(.968,.297),(.968,1.077),(.83,1.197),(.59,1.197),
             (.514,1.124),(.13,1.124),(.13,.783),(.09,.69),(.09,.55),(.115,.457),(.115,.122)]
    frame_strip([(x*s,1.267,z) for x,z in outline],.094,.097,G)
    for x,z in [(.115,.34),(.966,.515),(.921,.984)]:
        cyl((s*x,1.23,z),(s*x,1.31,z),.044,T,16)


    conform_case()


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
                       (.95,.965,.086,'black')]:
        sleeve(a,b,t0,t1,r,m,32)
    # F13, manual Frame p.6. Recess the optic within a turned annular
    # shoulder. The outer bezel and bearing datums do not move.
    turn(a,b,[(.952,.082),(.975,.082),(.985,.078),(.985,.068),
              (.98,.064),(.952,.064)],BLUED,64)
    sleeve(a,b,.96,.977,.066,'glass',64,.003,.060)
    sleeve(a,b,.973,.98,.042,'lens',64,.002,.036)
    torus((0,-1.105,2.835),(0,1,0),.093,.019,S)
    for j in range(10):
        t=j*pi/5
        x=.18*cos(t);z=2.835+.18*sin(t)
        cyl((x,-1.012,z),(x,-1.063,z),.015,S,10,.002)
    cyl((0,.71,2.583),(0,1.052,2.583),.177,G,32)
    cyl((0,1.046,2.583),(0,1.072,2.583),.115,'cyan',32)
    torus((0,1.066,2.583),(0,1,0),.116,.026,T)
    for s in (-1,1):
        hose=spline([(.117*s,-.839,2.937),(.121*s,-.777,3.021),
                     (.123*s,-.643,3.098),(.112*s,-.48,3.126),
                     (.105*s,-.332,3.106)],7)
        pipe(hose,.038,R,16)
        # Flexible red sleeving, with positive ferrule seats at each end.
        for j in range(2,len(hose)-2,2):
            t=(hose[j+1]-hose[j-1]).normalized()
            length=.007 if 2<j<24 else .016
            cyl(hose[j]-length*t,hose[j]+length*t,.043,
                C if 2<j<24 else T,16,.002)
        a,b=(.264*s,-.49,3.01),(.264*s,.11,2.963)
        sleeve(a,b,0,1,.078,R)
        for j in range(4):
            sleeve(a,b,j*.22+.18,j*.22+.25,.097,C)
        # Two stepped bearing plates on each side, with a recessed screw
        # surrounded by radial pawl teeth and an inset retaining ring.
        for y,z,r in ((-.606,2.854,.175),(.381,2.768,.142)):
            a=Vector((.244*s,y,z))
            b=Vector((.367*s,y,z))
            sleeve(a,b,0,.92,r,D,40)
            turn(a,b,[(.75,r*.69),(.79,r*.98),(.84,r),(.96,r),
                      (1.01,r*.94),(1.01,r*.79),(.96,r*.74),(.75,r*.67)],G,48)
            for i in range(14):
                t=2*pi*i/14
                box((s*.368,y+.874*r*cos(t),z+.874*r*sin(t)),
                    (.014,.143*r,.081*r),PEWTER,.002,(t,0,0))
            sidebolt(.352*s,y,z,r*.66,s,T)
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
                cyl((.317*s,y,z-.043),(.317*s,y,z),.018,G,16,.002)
                sidebolt(.339*s,y,z,.027,s,S,False)


def conform_mask():
    """Wrap the flat sensor carrier into the narrowing curve of the jaw."""
    obj=finish()
    data=obj.data
    verts=np.empty(len(data.vertices)*3,dtype=np.float32)
    data.vertices.foreach_get('co',verts)
    arr=verts.reshape((-1,3))
    x,y,z=(arr+np.asarray(obj.location-geometry.OFFSET)).T
    forward=np.clip((-y-.49)/.719,0.,1.)
    t=np.clip((.952-z)/.87,0.,1.)
    cheek=np.clip((abs(x)-.24)/.45,0.,1.)
    arr[:,0]-=x*(.33*t**1.44+.029*t)*np.clip(forward+.22,0.,1.)
    arr[:,1]-=forward*(.039+.069*np.exp(-((z-.782)/.36)**2)+
                        .052*np.exp(-((abs(x)-.44)/.18)**2))
    arr[:,1]+=cheek*forward*.19*t
    arr[:,2]-=np.clip((.6-z)/.51,0.,1.)*.073*forward
    data.vertices.foreach_set('co',verts)
    data.update()


def face(refined):
    part(14,'Face_Optics')
    # M26: single round pin enters the lowest front bore on A26.
    cyl((0,-1.61,.792),(0,-1.313,.792),.066,G,40,.007)
    yz(-.313,[(-1.315,.17),(-1.41,.45),(-1.412,1.022),(-1.251,1.36),(-.72,1.4),
              (-.23,.81),(-.68,.22)],.626,B,.055)
    for s in (-1,1):
        def surface(x,z,offset=0):
            return (s*x,-1.426+.68*(x-.29)+offset,z)
        def shield(points,off,deep,m,bvl=.009):
            poly([surface(x,z,off) for x,z in points], (0,deep,0),m,bvl)
        def facebolt(x,z,r=.019,base=-.061,m=T):
            p=Vector(surface(x,z,base))
            n=Vector((.68*s,-1,0)).normalized()
            cyl(p-.038*n,p+.003*n,r,D,16,.002)
            cyl(p+.001*n,p+.009*n,r*.69,m,8,.001)
            cyl(p+.007*n,p+.011*n,r*.32,B,8,.0006)
        # Mandible and cooling vanes. The gold strip terminates in the return
        # sockets instead of floating above the angled surface.
        shield([(.225,.267),(.718,.337),(.855,.663),(.86,1.153),(.73,1.256),
                (.196,1.05)],0,.447,D,.04)
        shield([(.252,.305),(.666,.361),(.798,.686),(.779,1.016),
                (.269,.913)],-.036,.107,G,.019)
        shield([(.345,.894),(.729,.961),(.744,.764),(.621,.417),(.344,.392)],
               -.059,.053,B,.017)
        # Backing lands below the copper traces and all of the louver ends.
        shield([(.443,.408),(.642,.463),(.755,.795),(.717,.916),
                (.522,.873)],-.060,.088,B,.006)
        for j in range(23):
            z=.423+.0194*j
            x=.61+.107*min(1.,j/18)
            # Emboss the heat exchanger ribs into the face instead of leaving
            # the strips hovering in front of a curved panel.
            shield([(.472+.096*min(j/18,1),z),(x,z+.067),(x,z+.076),
                    (.472+.096*min(j/18,1),z+.009)],-.069,.043,T,.001)
        for j in range(3):
            z=.395+j*.142
            shield([(.31,z),(.431+j*.048,z+.026),(.458+j*.042,z+.124),
                   (.312,z+.113)],-.093,.055,COPPER,.006)
        shield([(.31,.895),(.543,.933),(.62,.911),(.318,.845)],-.075,.031,COPPER,.007)
        barrel_a,barrel_b=surface(.301,.761,-.113),surface(.783,.868,-.111)
        sleeve(barrel_a,barrel_b,0,1,.031,'gold')
        for t in (0,.11,.61,.81):
            sleeve(barrel_a,barrel_b,t,t+.066,.041,K)
        for t in (0,.85):
            sleeve(barrel_a,barrel_b,t,t+.119,.042,'gold',6)
        # Optical block, copper conductor surround and protective black glass.
        # The exposed frame has dark lenses under the brow. The golden irises
        # belong to the separate outer optical visor in the Armor kit.
        box((.762*s,-.64,1.064),(.267,.619,.533),D,.04)
        shield([(.194,.884),(.758,1.032),(.861,1.142),(.837,1.392),
                (.238,1.172)],-.024,.28,COPPER)
        shield([(.282,.963),(.601,1.042),(.763,1.119),(.771,1.203),(.362,1.083)],
               -.052,.061,K,.008)
        shield([(.265,1.071),(.683,1.151),(.822,1.255),(.774,1.353),(.265,1.204)],
               -.067,.091,D,.019)
        shield([(.313,1.107),(.672,1.177),(.786,1.254),(.748,1.327),(.303,1.211)],
               -.077,.053,B,.011)
        shield([(.353,1.138),(.647,1.196),(.742,1.257),(.704,1.287),(.337,1.193)],
               -.084,.046,BLUED,.009)
        for i in range(5):
            x=.37+.061*i
            cyl(surface(x,1.173+i*.009,-.092),surface(x,1.173+i*.009,-.05),.007,K,12,.001)
            pipe([surface(x,1.173+i*.009,-.088),
                  surface(x+.037,1.196+i*.01,-.088)],.008,K)
        for x,z in ((.355,1.106),(.651,1.16),(.722,1.199)):
            cyl(surface(x,z,-.085),surface(x,z,-.03),.011,K,12,.001)
        tube([surface(.348,1.105,-.084),surface(.65,1.159,-.084),
              surface(.739,1.21,-.084)],.009,'gold')
        tube([surface(.303,1.056,-.068),surface(.581,1.127,-.068),
              surface(.661,1.112,-.068),surface(.784,1.19,-.068)],.009,S)
        for j in range(4):
            facebolt(.377+j*.092,.997+.025*j,.017,-.068,COPPER)
        facebolt(.784,1.077,.025,-.055,S)
        facebolt(.711,.987,.021,-.048,PEWTER)
        yz(.785*s,[(-1.067,.453),(-.678,.527),(-.447,.985),(-.49,1.202),
                   (-.869,1.226)],.083*s,G,.022)
        cyl((.66*s,-.55,1.13),(.997*s,-.55,1.13),.127,G,24)
        for j in range(3):
            sidebolt(.858*s,-.94+j*.096,.716+.091*j,.027,s,T,False)
        # Routing at each chin corner, enclosed by a chamfered lower rail.
        xz(-1.43,[(0,.267),(.148*s,.322),(.302*s,.521),(.318*s,.897),
                    (.233*s,.991),(0,.951)],.116,G,.013)
        xz(-1.458,[(0,.383),(.245*s,.447),(.307*s,.596),(.282*s,.892),
                    (.072*s,.932),(0,.923)],.04,D,.009)
        xz(-1.474,[(.119*s,.414),(.25*s,.47),(.315*s,.615),
                   (.281*s,.852),(.131*s,.837)],.052,B,.008)
        if refined:
            for j in range(3):
                hardline([(.134*s,-1.493,.451+.12*j),(.202*s,-1.495,.555+.114*j),
                          (.249*s,-1.491,.556+.114*j),(.292*s,-1.484,.642+.103*j)],
                         .014,S if j!=1 else C)
        # Copper bow around the lower chin connector.
        xz(-1.389,[(0,.082),(.204*s,.157),(.154*s,.275),(.09*s,.344),(0,.347)],.275,COPPER)
        xz(-1.405,[(.021*s,.117),(.148*s,.169),(.103*s,.244),(.079*s,.25),
                   (.043*s,.201)],.031,K,.005)
        rod((.045*s,-1.423,.118),(.103*s,-1.423,.316),.034,COPPER,.009)
        hardline([(.038*s,-1.420,.123),(.093*s,-1.420,.096),
                  (.179*s,-1.419,.113),(.184*s,-1.393,.179)],.011,COPPER)
        # Recessed heat exchanger with stamped, bowed vent blades.
        box((s*.091,-1.486,.681),(.181,.097,.36),G,.041)
        box((s*.091,-1.534,.684),(.174,.038,.341),K,.023)
        box((s*.091,-1.558,.684),(.146,.023,.31),D,.013)
        for j in range(14):
            z=.549+j*.0206
            arch=[(s*x,-1.572-.007*sin(pi*(x-.027)/.131),z)
                  for x in [.027,.063,.108,.158]]
            loft_sections([[(x,y,z-.007),(x,y-.009,z+.001),(x,y-.008,z+.008),(x,y+.022,z+.004)]
                           for x,y,z in arch],'gold',.002)
        for x in [.017,.166]:
            cyl((s*x,-1.571,.542),(s*x,-1.571,.831),.011,K,16,.002)
        # Surround for the nose bridge and routing on the central optical board.
        xz(-1.447,[(0,.902),(.301*s,.928),(.325*s,1.067),(.267*s,1.182),
                   (0,1.264)],.165,COPPER)
        xz(-1.462,[(0,1.042),(.286*s,1.071),(.292*s,1.219),
                   (0,1.275)],.085,D)
        xz(-1.469,[(.031*s,1.041),(.245*s,1.083),(.269*s,1.155),
                   (.09*s,1.185)],.03,BLUED,.007)
        tube([(.072*s,-1.46,.964),(.207*s,-1.46,.984),(.271*s,-1.46,1.028)],.01,K)
        for i in range(3):
            cyl((s*(.09+i*.063),-1.434,1.002+.011*i),
                (s*(.09+i*.063),-1.473,1.002+.011*i),.009,S,12,.001)
    xz(-1.503,[(-.065,.964),(0,.944),(.065,.964),(.048,1.162),(0,1.204),(-.048,1.162)],.126,COPPER)
    xz(-1.534,[(-.031,1.014),(.031,1.014),(.031,1.153),(-.031,1.153)],.04,G,.009)
    conform_mask()


def brow():
    part(12,'Frontal_Visor')
    # Centre key for the mask spine. In the open frame the same tab
    # is concealed between the two halves of the visor.
    box((0,-1.347,1.339),(.164,.317,.084),G,.010)
    # The leading edge is one continuous band with offset inner and outer
    # rails.  Station spacing controls the transitions at the flared corners.
    stations=spline([(0,-1.552,1.51,1.226),(.206,-1.53,1.516,1.246),
                     (.459,-1.472,1.525,1.302),(.666,-1.396,1.54,1.362),
                     (.768,-1.345,1.625,1.394),(.827,-1.282,1.764,1.421),
                     (.918,-1.17,1.717,1.458),(1.027,-.925,1.654,1.526)],5)
    rows=[]
    for x,y,t,b in stations:
        rows.append([(x,y,t),(x,y-.049,b+.031),(x,y-.034,b),(x,y+.09,b+.014),
                     (x,y+.173,t)])
    loft_sections([[(-x,y,z) for x,y,z in row] for row in rows[:0:-1]]+rows,G,.009)
    for s in (-1,1):
        pts=[(x*s,y+.061,z+.009) for x,y,z,b in stations]
        pipe(pts,.014,PEWTER)
        # Forked backing clears the sliding face spine below the inner V.
        xz(-1.355,[(.17*s,1.472),(.602*s,1.516),(.724*s,1.698),
                   (.578*s,1.755),(.17*s,1.732)],.244,B)
        inner=spline([(.175*s,-1.446,1.727),(.253*s,-1.424,1.731),
                      (.537*s,-1.369,1.738),(.873*s,-1.117,1.817)],5)
        rail(inner,.044,.047,D)
        for j in range(3):
            x=s*(.225+.123*j)
            y=-1.453+.027*j
            box((x,y,1.654),(.096,.032,.062),BLUED,.008,(0,0,s*.21))
            box((x,y-.02,1.65),(.062,.012,.013),T,.003,(0,0,s*.21))
        for i in (24,30):
            x,y,t,b=stations[i]
            p=Vector((s*x,y-.034,b+.079))
            n=Vector((s*.61,-1,0)).normalized()
            cyl(p-.017*n,p+.006*n,.022,D,16,.002)
            cyl(p+.005*n,p+.011*n,.013,T,12,.001)
        rod((.255*s,-1.354,1.688),(.359*s,-1.262,1.787),.077,D,.012)


def crest(refined):
    part(9,'Antenna_Hinge')
    z,y=1.956,-1.473
    # The common hinge has an aft tongue that fits the head carrier.
    box((0,y+.269,z-.021),(.262,.342,.117),D,.012)
    box((0,y+.089,z),(.318,.34,.207),G,.036)
    box((0,y-.086,z+.056),(.317,.012,.089),S,.007)
    for s in (-1,1):
        box((s*.078,y-.099,z+.06),(.121,.021,.058),B,.006)
        cyl((s*.092,y+.06,z-.043),(s*.269,y+.06,z-.043),.068,D,16)
    for s in (-1,1):
        part(10 if s<0 else 11,'Antenna_Core')
        a=(.141*s,y+.025,z-.025)
        b=(2.173*s,-1.422,3.538)
        sleeve(a,b,0,1,.081,G,8,.004,.007)
        sleeve(a,b,0,.29,.094,D,6,.004,.064)
        for j in range(9):
            t=.21+.048*j
            sleeve(a,b,t,t+.011,.09-.006*j,T if j%2 else G,10,.003)
        if refined:
            rod((.189*s,y-.036,z-.021),(.709*s,y-.066,z+.369),.044,G,.006)
            sidebolt(.203*s,y+.019,z-.018,.062,s)
            # A coaxial sleeve and plated clamp anchor the antenna.
            for j in (0,1):
                t=.077+j*.054
                sleeve(a,b,t,t+.023,.095-.004*j,D,8,.003)
                sleeve(a,b,t+.002,t+.009,.096-.004*j,T,8,.002)
            rod((.234*s,y-.059,z+.021),(.474*s,y-.083,z+.209),.021,T,.004)
    brow()


def head(refined):
    for s in (-1,1):
        side_case(s,refined)
    upper_scanner(refined)
    crest(refined)
    face(refined)
    part(2,'Rear_Access_Hatch')
    # Curved exhaust deck on the removable center cover. The ends of the
    # two return pipes fold beneath it and into the optical bay.
    yz(-.239,[(.41,2.287),(.725,2.184),(.931,1.988),(1.226,1.582),
              (1.148,1.386),(.421,1.393)],.478,B,.034)
    for s in (-1,1):
        profile=spline([(.442*s,.343,2.217),(.453*s,.63,2.128),
                        (.475*s,.871,1.989),(.464*s,1.077,1.806),
                        (.376*s,1.194,1.544)],5)
        loft_sections([[p+Vector((s*dx,dy,dz)) for dx,dy,dz in
                        ((-.237,-.142,-.081),(.128,-.152,-.081),(.122,.006,.006),
                         (.089,.039,.024),(-.219,.039,.024))] for p in profile],G,.009)
        pipe([p+Vector((.033*s,.04,.016)) for p in profile],.016,T)
        hardline([(.129*s,.403,2.262),(.136*s,.682,2.254),
                  (.133*s,.943,2.036),(.104*s,1.105,1.769),
                  (.104*s,1.162,1.58)],.032,PEWTER)
        for i in range(5):
            x,y,z=profile[5+2*i]
            a=.36+i*.158
            box((x-.09*s,y+.031,z+.017),(.165,.054,.035),D,.006,(-a,0,0))
    for i in range(-2,3):
        x=i*.218
        y=1.263-abs(x)*.133
        box((x,y,1.37),(.209,.182,.61),N if abs(i)==2 else G,.017,(.27,0,0))
        box((x,y+.116,1.288),(.202,.031,.024),D,.002,(.27,0,0))
        box((x,y+.12,1.312),(.041,.047,.059),T,.006,(.27,0,0))
        for j in range(3):
            z=1.451+.041*j
            box((x,y+.073-.011*j,z),(.127,.018,.022),D,.003,(.27,0,0))
        cyl((x,y+.128,1.181),(x,y+.154,1.181),.03,B,18,.003)
        cyl((x,y+.145,1.181),(x,y+.162,1.181),.019,T,6,.002)
    conform_case()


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
    torus((0,0,z-.149),(0,0,1),.329,.035,D)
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


def hub():
    part(1,'Shoulder_Rotor','L')
    o=Vector()
    v=Vector((0,0,1))
    a,b=o,o+v
    # A hollow spun housing holds the recessed race, flange and shaft.
    turn(a,b,[(.0,.532),(.0,.549),(.004,.56),(.014,.569),(.022,.572),
              (.062,.572),(.071,.57),(.077,.563),(.082,.563),
              (.087,.574),(.112,.574),(.126,.573),(.142,.569),
              (.279,.526),(.29,.524),(.305,.523),(.311,.52),
              (.316,.511),(.318,.501),(.318,.459),(.313,.442),(.309,.431),
              (.237,.431),(.221,.426),(.214,.413),(.214,.058),(.0,.058)],N,84)
    sleeve(a,b,.081,.281,.439,D,64,.008)
    sleeve(a,b,.27,.31,.405,B,64,.008)
    turn(a,b,[(.256,.414),(.306,.423),(.316,.422),(.324,.412),
              (.329,.394),(.337,.387),(.339,.374),(.339,.352),(.333,.348),
              (.268,.348)],PEWTER,72)
    sleeve(a,b,.278,.328,.349,B,64,.004)
    sleeve(a,b,.308,.344,.296,G,64,.005)
    turn(a,b,[(.326,.261),(.342,.261),(.351,.251),(.351,.216),(.36,.202),
              (.381,.189),(.393,.173),(.393,.151),(.383,.146),(.325,.146)],T,72)
    sleeve(a,b,.322,.394,.152,D,48,.004)
    sleeve(a,b,.344,.405,.106,S,12,.004)
    sleeve(a,b,.401,.406,.048,B,6,.001)
    torus(o+v*.335,v,.313,.021,S)
    torus(o+v*.333,v,.432,.027,N)
    for j in range(10):
        u=j*pi/5
        t=Vector((cos(u),sin(u),0))
        cyl(o+v*.325+t*.365,o+v*.344+t*.365,.022,G,12,.002)


def shaft_blank(shaft, length):
    # Axis +Z, zero at the spherical head or the transverse pin.
    s=1
    a,b=Vector(),Vector((0,0,length/.647))
    part(shaft,'Hinged_Rod' if shaft==16 else 'Ball_Rod','L' if shaft==16 else 'Front_L')
    if shaft==17:
        # Relieve the stem below the ball so it can face either pair of sleeves.
        # A fine spherical surface is fitted to the neck by saddle.py.
        cyl(a,(0,0,.178),.048,T,48,.004)
        cyl((0,0,.16),(0,0,.198),.048,G,48,.003,.074)
        cyl((0,0,.19),(0,0,.235),.085,D,48,.006)
        cyl((0,0,.204),(0,0,.218),.091,T,40,.003)
        cyl((0,0,.217),(0,0,length),.069,S,48,.006)
    else:
        sleeve(a,b,.03,.647,.069,S,40)
        turn(a,b,[(.028,.066),(.036,.083),(.053,.083),(.062,.089),(.071,.089),
                  (.078,.082),(.08,.067),(.079,.059),(.028,.059)],G,36)
        sleeve(a,b,.065,.075,.096,T,36,.003)
        ball(a,.114,G)
        cyl(a-Vector((.346*s,0,0)),a+Vector((.056*s,0,0)),.093,G,20)
        sidebolt(a.x+.062*s,a.y,a.z,.077,s,T)


def barrel_blank(casing,length,s,refined,fixture=False):
    # Cylinder ends have their own origins. The mounting distance is never
    # used to set a mesh dimension. See placements.actuators for the stroke.
    index='L' if s>0 else 'R'
    a,b=Vector((0,0,-length/.7)),Vector()
    part(casing, {18:'Rear_Actuator',19:'Jaw_Actuator',20:'Jaw_Actuator',
                  21:'Pivot_Actuator'}[casing],index if casing in (18,21) else 'Gauge' if fixture else '')
    # Return lip and piston bore around the telescopic chrome rod.
    turn(a,b,[(.309,.113),(.309,.143),(.311,.152),(.316,.16),(.329,.16),
              (.332,.156),(.339,.156),(.342,.16),(.356,.16),(.362,.153),
              (.365,.153),(.369,.167),(.374,.169),(.397,.169),
              (.402,.167),(.407,.152),(.409,.146),(.777,.146),
              (.783,.149),(.788,.16),(.791,.162),(.799,.162),(.801,.155),
              (.806,.155),(.809,.162),(.856,.162),(.872,.157),
              (.879,.142),(.88,.121),(.881,.11),(.881,.074),
              (.701,.074),(.701,.069),(.318,.069),(.316,.107)],R,44)
    sleeve(a,b,.331,.34,.157,C,40,.001)
    sleeve(a,b,.8,.807,.156,C,40,.001)
    sleeve(a,b,.878,.913,.123,C,40,.006)
    turn(a,b,[(.3,.074),(.301,.091),(.307,.108),(.314,.112),(.32,.108),
              (.32,.066),(.301,.066)],B,40)
    sleeve(a,b,.302,.306,.102,PEWTER,36,.002)
    if refined:
        # A hydraulic return line follows the barrel between two elbow fittings.
        v=(b-a).normalized()
        normal=Vector((.45*s,-1,0))
        normal=(normal-v*normal.dot(v)).normalized()
        w=v.cross(normal)
        q=(w*s-.29*normal).normalized()
        hardline([a.lerp(b,t)+q*d for t,d in
                  ((.387,.142),(.394,.174),(.429,.179),(.763,.179),
                   (.803,.174),(.817,.143))],.013,C,R)
        for t in (.435,.749):
            p=a.lerp(b,t)
            cyl(p+.136*q,p+.187*q,.023,R,12,.002)
        # The hard line is outboard, but the scale is read from the front
        # after mounting. Do not mirror the rear and pivot actuators.
        if casing in (19,20) and not fixture:
            normal=Vector((.45*s,1,0)).normalized()
            w=v.cross(normal)
        # Calibration ticks printed onto the curved surface.
        for j in range(4):
            t=.429+.01*j if casing in (19,20) else .734+.01*j
            p=a.lerp(b,t)
            span=.39 if j!=1 else .265
            pipe([p+.146*(normal*cos(u)+w*sin(u))
                  for u in (span*(i/4-1) for i in range(9))],.0046,'pearl',8)
    sleeve(a,b,.905,.993,.092,R)
    if casing==21:
        # The toe rotates relative to the common cylinder body.
        ball(b,.093,G)
        cyl(b-Vector((.154,0,0)),b+Vector((.154,0,0)),.052,T,40,.003)
        part(21,'Pivot_Foot','Foot_L')
        cyl((-.149,0,0),(.149,0,0),.139,G,32,.009)
        sidebolt(.148,0,0,.114,1,T)
        for j in (-1,1):
            rod((j*.086,0,0),(j*.086,.157,-.179),.095,G,.015)
        cyl((-.133,.157,-.179),(.133,.157,-.179),.078,T)
        cyl((0,0,-.087),(0,0,-.327),.072,D)
        cyl((0,0,-.212),(0,0,-.255),.103,G)
    elif casing==18:
        ball(b,.101,G)
        cyl(b-Vector((s*.278,0,0)),b+Vector((s*.022,0,0)),.081,G,24)
        sidebolt(b.x+s*.043,b.y,b.z,.087,s,T)
    else:
        sleeve(a,b,.859,1,.11,R,8,.014)
        ball(b,.107,R)
        cyl(b-Vector((s*.316,0,0)),b+Vector((s*.04,0,0)),.064,T,24)
        sidebolt(b.x+s*.092,b.y,b.z,.061,s,S,False)


def actuator_carrier(s,refined):
    # This is the hinged arm of preassembled item 03. Swivel the complete
    # side teardrop, including its service lines, about the large rear pin.
    part(3,'Swing_Arm','B' if s<0 else 'C')
    origin=Vector((s*.56,.298,.515))
    def p(x,y,z): return origin+Vector((x*s,y,z))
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
    plate(-.192,[(-1.632,-.416),(-1.625,-.515),(-.125,-.515),(-.201,-.343),
                 (-.811,-.329),(-.939,-.412)],.365,G,.013)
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
    # The upper, rear attachment on the deployed shoulder (M19).
    cyl((s*.785,.298,.248),(s*.964,.3126,.285),.132,G,40,.009)
    cyl((s*.906,.308,.273),(s*.965,.3126,.285),.114,T,40,.006)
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
            cap(.211,y,-.217,.021,T)
        for j in range(7):
            plate(.179,[(-.475+j*.044,.041),(-.431+j*.044,.081),
                        (-.475+j*.044,.319)],.031,T,.003)
    # Link swivels on a transverse pivot rather than stretching with the arm.
    cyl(p(-.114,-1.317,.034),p(.126,-1.317,.034),.109,G)
    part(3,'Swing_Link','Link_L' if s>0 else 'Link_R')
    a=p(.0,-1.317,.034)
    b=p(.0,-.065,.664)
    cyl(a-Vector((.053,0,0)),a+Vector((.053,0,0)),.086,G)
    cyl(a+Vector((s*.031,0,0)),a+Vector((s*.175,0,0)),.055,T,44,.005)
    sleeve(a,b,0,1,.071,T)
    for j in (.088,.189,.272,.43,.535,.604,.79):
        sleeve(a,b,j,j+.057,.093,G)
    # The narrow end retracts from a different bore in the blue
    # housing when the side plate is pulled out for M03.
    cyl(b-Vector((s*.228,0,0)),b+Vector((s*.014,0,0)),.055,T,40,.006)
    cyl(b-Vector((s*.062,0,0)),b+Vector((s*.098,0,0)),.129,G,40,.005)
    sidebolt(b[0]+s*.091,b[1],b[2],.127,s,T)


def cradle(z,refined,*,fixture=False):
    part(3,'Articulated_Cradle','Gauge' if fixture else 'A')
    y,h=.298,.515
    cyl((-.704,y,h),(.704,y,h),.119,'steel',40,.009)
    cyl((-.339,y,h),(.339,y,h),.336,D)
    # Four separate ribs between the two outer shells, including the two
    # shoulders at +/- .228. The shoulders and carrier axle stay in place.
    # A separate cutting fixture retains the original pitch used to size
    # the centre bores of the two arms. It never goes into the library.
    stations=(i*.114 for i in range(-2,3)) if fixture else (-.228,-.076,.076,.228)
    for x in stations:
        cyl((x-.035,y,h),(x+.035,y,h),.48,G,14,.011)
    box((0,.101,.694),(.575,.689,.562),D,.04)
    for j in range(6):
        box((0,.242,.211+.108*j),(.687,.689,.042),G,.01)
    box((0,.106,.959),(.382,.257,.175),G,.023)
    cyl((-.307,.117,.949),(.307,.117,.949),.114,T)
    # Receiver for the two ends of the red ram's transverse axle (M03).
    # The fork is also present when the arms are folded into the frame stand.
    for s in (-1,1):
        yz(.185*s,[(-.533,.382),(-.126,.363),(.09,.532),(-.064,.74),
                    (-.537,.652)],s*.138,G,.016)
        cyl((.18*s,-.511,.519),(.33*s,-.511,.519),.161,T,36,.006)
        cyl((.326*s,-.511,.519),(.348*s,-.511,.519),.141,D,32,.006)
    # Bearing land behind the centre drum. The deployed and the
    # upright sockets are both cut into the same ribbed casting.
    box((0,.719,.569),(.462,.269,.382),D,.032)
    if fixture:
        return
    part(3,'Swivel_Housing','Neck')
    box((0,.545,1.061),(.391,.628,.186),N,.031)
    for s in (-1,1):
        box((s*.163,.581,1.147),(.059,.439,.124),N,.018)
        cyl((s*.118,.757,.857),(s*.118,.757,1.016),.084,N,40,.008)
        cyl((s*.118,.757,.617),(s*.118,.757,.895),.055,T,40,.006)
    # Blue swivel housing below the head. The head clips onto #15 over this ball.
    yz(-.34,[(-.418,z-.511),(-.331,z-1.373),(.213,z-1.437),(.514,z-1.213),
              (.432,z-.611),(.25,z-.509),(.16,z-.231)],.68,N,.045)
    for s in (-1,1):
        yz(.324*s,[(-.38,z-.568),(-.44,z-1.236),(-.199,z-1.189),(-.076,z-.671)],
           s*.064,N)
        for y0,z0 in [(.176,-1.01),(-.24,-.761)]:
            cyl((.297*s,y0,z+z0),(.414*s,y0,z+z0),.155,N)
            cyl((.408*s,y0,z+z0),(.425*s,y0,z+z0),.094,B,16)
        # Upper link has two distinct settings. A common head casting
        # carries both bearing pads, milled from the actual pivot centres.
        for y0,z0 in [(.233,1.179),(.35133,.99875)]:
            cyl((.201*s,y0,z0),(.458*s,y0,z0),.113,N,40,.008)
            cyl((.426*s,y0,z0),(.477*s,y0,z0),.094,T,40,.005)
    cyl((-.536,.02,z-.44),(.536,.02,z-.44),.225,N,8,.024)
    box((0,.086,z-.349),(.524,.589,.293),N,.063)
    # The positive ball and its undercut stem are turned with the socket.
    for s in (-1,1):
        actuator_carrier(s,refined)


def build(refined=True):
    head(refined)
    z=2.40
    cradle(z,refined)
    neck_socket(z)
    fork(z)
    hub()
    shaft_blank(16,1.138)
    shaft_blank(17,1.387)
    for number,length,side in ((18,1.311,1),(19,1.479,1),(20,1.479,-1),(21,1.32,1)):
        barrel_blank(number,length,side,refined)
