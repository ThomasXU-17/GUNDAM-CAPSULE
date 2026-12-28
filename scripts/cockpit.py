# SPDX-License-Identifier: GPL-3.0-or-later
"""Capsule 03. Each manual part is drawn in its own local attachment frame."""
from geometry import *
from mathutils import Euler,Quaternion
from math import acos, tan
from mathutils.geometry import delaunay_2d_cdt

G='gunmetal'
D='dark'
N='navy'
B='black'
S='steel'
A='silver'
F='gold'
T='rubber'
P='pearl'
H='brass'
W='white'
Y='yellow'
R='red'
K='gray'
UP=(0,0,0)
FRONT=(pi/2,0,0)
SIDES=((-1,'R'),(1,'L'))   # Pilot faces -Y.



def arc_corners(loop, radius, closed=True, steps=5):
    """Trim intersecting straight lengths at tangency, then sample their fillet."""
    path=[Vector(pt) for pt in loop]
    out=[]
    for i,v in enumerate(path):
        if not closed and (i==0 or i==len(path)-1):
            out.append(v)
            continue
        a=path[i-1]-v
        b=path[(i+1)%len(path)]-v
        limit=.445*min(a.length,b.length)
        a.normalize(); b.normalize()
        half=acos(max(-1,min(1,a.dot(b))))*.5
        if half<.01 or half>1.55:
            out.append(v)
            continue
        trim=min(limit,radius/tan(half))
        r=trim*tan(half)
        centre=v+(a+b).normalized()*r/sin(half)
        u=(v+a*trim-centre).normalized()
        w=(v+b*trim-centre).normalized()
        for j in range(steps+1):
            out.append(centre+r*u.slerp(w,j/steps))
    return out


def disc(x,y,r,n=20):
    return [(x+r*cos(j*2*pi/n),y+r*sin(j*2*pi/n)) for j in range(n)]


def filled(point,loops):
    """Even-odd fill of planar profiles, including all cut-outs."""
    x,y=point
    inside=False
    for loop in loops:
        a,b=loop[-1]
        for c,d in loop:
            if (b>y)!=(d>y) and x<a+(c-a)*(y-b)/(d-b):
                inside=not inside
            a,b=c,d
    return inside


class Pose:
    """Local rigid transforms allow one pattern to be mounted at different joints."""
    def __init__(self, pos=(0,0,0), ang=UP):
        self.o=Vector(pos)
        self.m=Euler(ang).to_matrix()
    def p(self,x): return tuple(self.o+self.m@Vector(x))
    def v(self,x): return tuple(self.m@Vector(x))
    def rot(self,a): return tuple((self.m@Euler(a).to_matrix()).to_euler())
    def b(self,p,d,m,r=.018,a=UP):
        box(self.p(p),d,m,r,self.rot(a))
    def c(self,a,b,r,m,n=24,k=.009,r2=None):
        cyl(self.p(a),self.p(b),r,m,n,k,r2)
    def cy(self,p,i,r,d,m,n=24,k=.008):
        a=list(p); a[i]-=d*.5
        b=list(p); b[i]+=d*.5
        self.c(a,b,r,m,n,k)
    def q(self,p,r,m,s=(1,1,1)):
        ball(self.p(p),r,m,s)
    def bar(self,a,b,d,m,k=.012):
        rod(self.p(a),self.p(b),d,m,k)
    def tube(self,points,r,m,bend=None,steps=16,profile=None):
        # Parallel transport keeps section rolls continuous around tight elbows.
        path=arc_corners(points,bend or r*1.85,False,8) if bend!=0 else list(map(Vector,points))
        verts=[]
        faces=[]
        if profile is None:
            profile=tuple((r*cos(t*2*pi/steps),r*sin(t*2*pi/steps)) for t in range(steps))
        n=len(profile)
        for i,v in enumerate(path):
            tangent=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
            if i==0:
                u=tangent.orthogonal().normalized()
            else:
                u=(u-tangent*u.dot(tangent)).normalized()
            w=tangent.cross(u)
            verts.extend(self.p(v+a*u+b*w) for a,b in profile)
            if i>0:
                for j in range(n):
                    l=i*n+j;k=i*n+(j+1)%n
                    faces.append((l-n,k-n,k,l))
        faces.extend([list(reversed(range(n))),list(range(len(verts)-n,len(verts)))])
        mesh(verts,faces,m,smooth=True)
    def grid(self,rows,m,t=.0,direction=(0,0,1)):
        """Loft a smooth, constant-topology panel, with optional rim and inner skin."""
        w,h=len(rows[0]),len(rows)
        verts=[Vector(pt) for row in rows for pt in row]
        faces=[(a,a+1,a+w+1,a+w) for i in range(h-1) for j in range(w-1) for a in (i*w+j,)]
        if t:
            n=w*h
            verts+=[point-(Vector(direction(point)) if callable(direction) else Vector(direction))*t for point in verts]
            faces+=[tuple(i+n for i in reversed(face)) for face in faces]
            border=list(range(w))+[i*w-1 for i in range(2,h+1)]
            border+=list(range(n-2,n-w-1,-1))+[j*w for j in range(h-2,0,-1)]
            faces.extend((a,b,b+n,a+n) for a,b in zip(border,border[1:]+border[:1]))
        mesh([self.p(v) for v in verts],faces,m,smooth=True)
    def cut(self,axis,h,outline,holes,d,m,k=.008,warp=None):
        """One perforated plate with true windows, integral webs and beveled rims."""
        loops=[list(map(Vector,loop)) for loop in (outline,*holes)]
        xy=[];links=[]
        for loop in loops:
            first=len(xy)
            links.extend((first+i,first+(i+1)%len(loop)) for i in range(len(loop)))
            xy.extend(loop)
        pts,_,tris,*_=delaunay_2d_cdt(xy,links,[],0,1e-6)
        lower=[];rim={}
        for f in tris:
            if not filled(sum((pts[i] for i in f),Vector((0,0)))/3,loops):
                continue
            lower.append(tuple(f))
            for a,b in zip(f,f[1:]+f[:1]):
                if (b,a) in rim: del rim[(b,a)]
                else:rim[(a,b)]=True
        n=len(pts)
        verts=[]
        for z in (h-.5*d,h+.5*d):
            for point in pts:
                v=list(point);v.insert(axis,z)
                verts.append(self.p(warp(*v) if warp else v))
        faces=lower+[tuple(i+n for i in reversed(f)) for f in lower]
        faces.extend((a,b,b+n,a+n) for a,b in rim)
        mesh(verts,faces,m,k)
    def plate(self,i,h,pts,d,m,k=.012):
        # Extrude in X, Y or Z respectively. Input plane uses remaining axes in order.
        off=[0.,0.,0.];off[i]=d
        coords=[]
        for pt in pts:
            v=list(pt)
            v.insert(i,h-.5*d)
            coords.append(self.p(v))
        poly(coords,self.v(off),m,k)
    def txt(self,t,p,z,m,a=UP):
        label(t,self.p(p),z,m,self.rot(a),.001)
    def bolt(self,p,i,r=.05,sign=1):
        self.cy(p,i,r,.031,T,24,.003)
        c=list(p);c[i]+=.013*sign
        self.cy(c,i,r*.72,.021,A,6,.002)
        c[i]+=.011*sign
        self.cy(c,i,r*.35,.008,D,6,.001)
    def loft(self,sections,m,k=.01):
        # Elliptical or polygonal ribs with matching indices, cross-sections perpendicular to Y.
        n=len(sections[0][1]);f=[tuple(range(n))]
        v=[]
        for y,row in sections:
            base=len(v)
            v.extend(self.p((x,y,z)) for x,z in row)
            if base:
                for i in range(n):
                    a=base+i; b=base+(i+1)%n
                    f.append((a-n,b-n,b,a))
        f.append(tuple(range(len(v)-n,len(v))))
        mesh(v,f,m,k)


def base(refined):
    p=Pose((0,-.7,0))
    part(1,'Display_Plinth')
    for z,r,h,m in [(.044,2.13,.088,T),(.211,2.25,.34,N),(.386,2.23,.045,D),(.451,2.215,.099,N),(.504,2.12,.025,N)]:
        p.cy((0,0,z),2,r,h,m,192,min(.031,h*.28))
    for z,r,m in ((.094,2.24,S),(.391,2.22,N),(.495,2.135,G)):
        torus(p.p((0,0,z)),(0,0,1),r,.012,m,144)
    if refined:
        # Flush curved hazard markings on the port and starboard sides of the plinth.
        for start in (pi/2-.67,-pi/2-.67):
            for j in range(20):
                v=[]
                for radius in (2.254,2.244):
                    for k in range(8):
                        z=.097+k*.255/7
                        for t in range(5):
                            theta=start+.061*j+.0606*t/4+.111*k/7
                            v.append(p.p((radius*sin(theta),-radius*cos(theta),z)))
                faces=[]
                for off in (0,40):
                    for k in range(7):
                        for t in range(4):
                            a=off+k*5+t
                            face=(a,a+1,a+6,a+5)
                            faces.append(face if not off else tuple(reversed(face)))
                border=[0,1,2,3,4,9,14,19,24,29,34,39,38,37,36,35,30,25,20,15,10,5]
                faces.extend((a,b,b+40,a+40) for a,b in zip(border,border[1:]+border[:1]))
                mesh(v,faces,Y if j%2 else B,0,True)
    for s,side in SIDES:
        p.b((s*1.35,0,.521),(.022,3.35,.008),D,.002)
        p.b((s*.72,0,.521),(.015,4,.008),D,.002)
        for yy in (-1.32,0,1.32):
            p.b((s*.69,yy,.526),(1.33,.23,.02),G,.004)
            p.b((s*.69,yy,.536),(1.31,.195,.015),N,.004)
            for k in range(12):
                for side_row in (-1,1):
                    p.cy((s*(.11+.105*k),yy+side_row*.054,.544),2,.015,.004,D,10,.001)
            p.b((s*.692,yy,.545),(1.306,.017,.005),G,.002)
        for x,y in ((.44,-.52),(.86,.91),(.68,-1.06),(1.82,.06)):
            p.cy((s*x,y,.52),2,.102,.014,G)
            p.cy((s*x,y,.528),2,.074,.019,B)
            p.cy((s*x,y,.538),2,.038,.017,S,6)
        p.cy((s*.69,-1.6,.561),2,.094,.093,N)
        p.b((0,s*2.045,.569),(.334,.139,.127),N,.021)
        p.b((0,s*2.103,.586),(.188,.036,.071),G,.009)
        for yy in (-.647,.647):
            p.cy((s*.77,yy,.527),2,.084,.034,K,32,.005)
            p.cy((s*.77,yy,.545),2,.064,.008,T,28,.002)
        p.cy((s*1.485,.039,.523),2,.033,.020,G,12,.003)
    # Three locating posts for the pedestal shoe. The unused posts stay
    # in the base when the flight model is displayed.
    for x,y in ((-.489,1.431),(.489,1.431)):
        p.cy((x,y,.552),2,.073,.143,N,40,.008)
    p.b((0,.05,.518),(.021,4.08,.017),D,.002)
    p.b((0,1.17,.527),(.13,.36,.030),T)
    for s,side in SIDES[1:]:
        part(13,'Deck_Stop',side)
        x,y=s*1.34,1.18
        p.cy((x,y,.496),2,.121,.186,D,40)
        p.cy((x,y,.608),2,.24,.183,D,36)
        p.cy((x,y,.707),2,.223,.037,G,36)
        p.cy((x,y,.729),2,.185,.014,G,42)
        p.cy((x,y,.737),2,.158,.006,S,42)
        p.cy((x,y,.741),2,.097,.009,G,40)
        p.b((x,y,.75),(.011,.138,.016),D,.002)
        p.b((x,y,.749),(.129,.012,.013),D,.003)
        for i in (-1,1):p.bolt((x+i*.103,y,.736),2,.034)
    part(19,'Stand_Receiver')
    p=Pose((0,-1.55,.52))
    p.plate(2,.086,[(-.91,-.16),(-.59,-.46),(.59,-.46),(.91,-.16),(.91,.19),(.62,.42),(-.62,.42),(-.91,.16)],.17,G,.026)
    for s,side in SIDES:
        p.plate(0,s*.391,arc_corners([(-.432,.134),(-.331,.284),(-.166,.319),(.151,.319),
                                           (.324,.286),(.395,.134)],.021),.558,D,.015)
        p.b((s*.594,.012,.188),(.241,.731,.134),G,.013)
        p.b((s*.764,.011,.171),(.029,.533,.021),K,.008)
        for yy in (-.26,.23):
            p.cy((s*.445,yy,.306),2,.161,.254,G,8)
            p.cy((s*.445,yy,.417),2,.149,.047,K,8)
            p.cy((s*.445,yy,.438),2,.079,.014,B,20)
            p.cy((s*.445,yy,.446),2,.056,.008,D,16)
        p.b((s*.145,0,.34),(.17,.27,.134),S)
    for s,_ in SIDES:
        p.cy((s*.575,.04,-.042),2,.072,.182,G,32)
    p.cy((0,0,.245),0,.126,.65,G)
    p.b((0,0,.353),(.209,.225,.087),G)

def landing(fixture=False):
    part(23,'Landing_Strut','Gauge' if fixture else '')
    p=Pose((0,.48,.52))
    p.cy((0,0,.095),2,.09,.38,S)
    p.cy((0,0,.305),0,.081,.493,S,48,.003)
    p.c((0,0,.277),(0,.22,.72),.109,P)
    p.c((0,.20,.68),(0,.469,1.208),.125,P)
    for i in range(4):
        p.c((0,.295+.036*i,.85+.072*i),(0,.316+.036*i,.89+.072*i),.142,A)
    p.b((0,.513,1.24),(.32,.396,.25),P,.043)
    p.b((0,.53,1.325),(.2,.28,.216),S)
    for s,side in SIDES:
        p.c((s*.112,.01,.35),(s*.073,.16,.693),.04,A)
        p.tube([(s*.086,.21,.695),(s*.081,-.268,.633),(s*.081,-.386,.586),(s*.086,-.563,.43)],.042,P,.118)
        p.tube([(s*.079,.267,.736),(s*.05,.078,.823),(s*.053,.213,1.087)],.016,K,.109)
    p.cy((0,-.568,.428),0,.046,.32,P)
    p.cy((0,.2,.7),0,.079,.316,S)
    if fixture:
        return
    # C11–12. The two stays turn back behind the sloping post. The
    # crosshead closes the front fork but leaves the rear triangles open.
    for s,_ in SIDES:
        elbow=(s*.056,.432,.359)
        p.c((s*.056,.200,.700),elbow,.025,K,24,.003)
        p.c(elbow,(s*.056,.060,.335),.025,K,24,.003)
        p.q(elbow,.033,S)
    blade=[(-.554,.464),(-.406,.594),(-.275,.655),(.193,.722),
           (.205,.671),(-.262,.609),(-.377,.562),(-.534,.427)]
    p.plate(0,0,arc_corners(blade,.020),.134,P,.007)
    for s,side in SIDES[1:]:
        part(24,'Landing_Wheel',side)
        # Two raised tread lands and a rain groove. Keep their radius
        # below the deck's nearest relief throughout a full revolution.
        p.cy((s*.177,0,.305),0,.296,.11,T,80,.022)
        for dx in (-.020,.020):
            p.cy((s*(.177+dx),0,.305),0,.3052,.033,T,96,.004)
        torus(p.p((s*.206,0,.305)),(1,0,0),.241,.021,B,48)
        torus(p.p((s*.145,0,.305)),(1,0,0),.242,.018,B,48)
        for j in range(8):
            angle=pi*j/4
            p.cy((s*.254,.119*cos(angle),.305+.119*sin(angle)),0,.017,.024,S,10,.002)
        for x,r,m in ((.223,.166,A),(.238,.141,K),(.25,.1,G),(.261,.061,S)):
            p.cy((s*x,0,.305),0,r,.027,m,40,.004)
        p.bolt((s*.272,0,.305),0,.052,s)


def hatch(refined):
    # Part 17 doubles as the lower fuselage and the large hinged chest door.
    p=Pose()
    part(17,'Ventral_Hatch')
    p.plate(2,0,[(-.605,.0),(-.70,.12),(-.70,2.53),(-.53,2.759),(.53,2.759),(.70,2.53),(.70,.12),(.605,0)],.353,G,.045)
    p.plate(2,-.177,[(-.47,0),(-.61,.16),(-.61,2.54),(-.51,2.631),(.51,2.631),(.61,2.54),(.61,.16),(.47,0)],.058,D)
    p.b((0,.844,.199),(1.025,1.54,.182),D,.028)
    p.b((0,2.38,.217),(1.34,.365,.181),G,.013)
    for side in (-1,1):
        p.b((side*.57,1.524,.24),(.123,2.152,.148),G,.021)
        for u in (.569,1.159,1.91,2.512):
            p.cy((side*.559,u,.322),2,.063,.031,S,12,.004)
    # Recess in the casting and the strut receiver are milled in seats.py.
    # Fixed knuckles flank the lugs on two separately mounted doors.
    for s,_ in SIDES:
        for y in (.39,.773,1.12):
            p.b((s*.418,y,-.239),(.132,.087,.082),K,.007)
            p.cy((s*.365,y,-.267),1,.041,.087,S,24,.004)
        p.cy((s*.365,.755,-.267),1,.020,.846,S,40,.002)
    p.b((0,1.9,-.214),(1.049,1.104,.05),B,.044)
    p.b((0,1.9,-.247),(.925,.913,.041),S)
    p.b((0,1.9,-.271),(.811,.85,.015),A)
    for s,_ in SIDES:
        p.b((s*.472,.748,-.205),(.138,1.19,.065),K)
        for yy in (.18,1.21,2.516):
            p.bolt((s*.523,yy,-.238),2,.044,-1)
        for t in (-1,1):
            p.b((s*.541,1.9+t*.448,-.24),(.029,.149,.023),Y,.003)
            p.b((s*.48,1.9+t*.514,-.24),(.155,.029,.023),Y,.003)
    p.b((0,.16,-.229),(.428,.271,.078),S)
    p.b((0,1.292,-.205),(.58,.155,.095),S)
    # The upper axle is on the outside of the tongue, below the blue lip.
    # Leaving the inside of the door flat allows a 90 degree swing.
    p.cy((0,.054,-.257),0,.069,1.116,S,40,.004)
    for s,_ in SIDES:
        p.b((s*.479,.106,-.206),(.133,.184,.178),G,.02)
        p.cy((s*.479,.054,-.257),0,.092,.125,D,36,.006)
        p.bolt((s*.544,.054,-.257),0,.064,s)
    if refined:
        for side in (-1,1):
            p.plate(2,-.199,[(side*x,y) for x,y in [(0,.108),(.46,.108),(.649,.265),
                (.649,2.42),(.532,2.613),(.42,2.613),(.42,2.382),(.559,2.382),
                (.559,1.361),(.331,1.361),(.331,1.15),(.409,1.15),(.409,.436),(.334,.436),
                (.334,.286),(0,.286)]],.122,G,.011)
            for y in (.294,2.451):
                p.bolt((side*.517,y,-.259),2,.041,-1)
            p.b((side*.175,1.274,-.261),(.295,.157,.053),S,.008)
        p.b((0,.208,-.267),(.426,.158,.061),S,.007)
        p.b((0,2.685,-.05),(.716,.133,.278),N,.014)
        # Paired hinge leaves, latch rails and the sunken ID plate on the belly.
        for s in (-1,1):
            for j in range(4):
                p.b((s*.55,1.693+j*.135,-.224),(.036,.089,.067),G,.006)
            p.b((s*.26,1.472,-.281),(.143,.047,.019),K,.008)
            for y in (1.546,2.25):
                p.bolt((s*.354,y,-.273),2,.023,-1)
        p.b((0,2.49,-.216),(.74,.136,.052),K,.009)
        p.b((0,2.49,-.242),(.403,.086,.009),D,.001)
        p.txt('CAUTION',(0,2.492,-.249),.07,Y,(pi,0,0))
        for y,w in ((2.578,.48),(2.595,.39)):
            p.b((0,y,-.21),(w,.008,.012),Y,.001)
    for s,side in SIDES:
        part(17,'Access_Door','Door_'+side)
        # Closed pose in hatch space. The belly assembly opens them outwards.
        p.b((s*.175,.755,-.227),(.344,.872,.06),G,.012)
        p.b((s*.012,.755,-.258),(.018,.841,.01),T,.002)
        for y in (.548,.955):
            p.b((s*.311,y,-.246),(.089,.107,.093),K,.008)
            p.cy((s*.365,y,-.267),1,.039,.158,G,28,.004)
        if s<0:
            p.txt('E.F.S.F.',(-.182,.77,-.264),.081,P,(pi,0,0))
            for i in range(4):
                p.b((-.176,.829+i*.019,-.261),(.226-.021*i,.009,.014),P,.001)
        else:
            p.b((.178,.413,-.261),(.211,.032,.015),T,.003)
            p.b((.145,.411,-.269),(.094,.011,.008),K,.002)
        for y in (.402,1.108):
            p.bolt((s*.285,y,-.255),2,.021,-1)


def pilot(p,refined,fixture=False):
    """Pilot in thermal suit, three-point harness, visor, stick and pedals."""
    p.q((0,.097,.55),.25,P,(1.17,1,.57))
    p.c((0,.107,.57),(0,.174,1.182),.210,W,28,.023,.29)
    p.q((0,.157,1.139),.25,W,(1.12,.79,.72))
    p.c((0,.116,.755),(0,.129,.885),.235,N)
    p.b((0,-.107,.828),(.146,.051,.119),G)
    p.b((0,-.14,.829),(.109,.026,.082),S)
    p.c((0,.184,1.183),(0,.164,1.355),.167,T)
    p.q((0,.159,1.447),.251,W,(.957,1.07,1.161))
    # Three-quarter helmet shell with a painted stripe, curved visor and jaw guard.
    def dome(a,b,inflate):
        return (inflate*.245*sin(b)*cos(a),.134-inflate*.268*cos(b)*cos(a),1.447+inflate*.288*sin(a))
    shell=[]
    for j in range(23):
        a=-.499+1.989*j/22
        width=1.221 if a<.419 else 1.533
        shell.append([dome(a,k*width/14,1.018) for k in range(-14,15)])
    inward=lambda point:(point-Vector((0,.134,1.447))).normalized()
    p.grid(shell,W,.044,inward)
    p.grid([[dome(.414+j*.026,.092*k,1.029) for k in (-1,0,1)] for j in range(45)],R,.011,inward)
    p.grid([[dome(.462+j*.098,.214*k,1.037) for k in (-1,0,1)] for j in range(2)],R,.011,inward)
    # Helmet-mounted communications housings.
    p.tube([dome(.429+.057*cos(k/10),k*.080,1.019) for k in range(-14,15)],.012,P,0)
    p.b((0,-.214,1.318),(.149,.019,.054),W,.008)
    for w in (-1,1):
        p.tube([(w*.171,-.057,1.473),(w*.224,.038,1.49),
                (w*.226,.151,1.409),(w*.133,.361,1.315)],.028,P)

    p.q((0,-.023,1.446),.221,B,(1.041,.852,.697))
    p.q((0,-.049,1.447),.208,N,(1.022,.802,.607))
    p.q((0,-.027,1.308),.219,W,(.88,.829,.441))
    p.b((0,-.227,1.307),(.094,.018,.024),K,.004)
    for s in (-1,1):
        p.cy((.22*s,.164,1.45),0,.099,.078,P)
        p.cy((.263*s,.164,1.45),0,.073,.024,G)
        p.cy((.279*s,.164,1.45),0,.038,.02,N)
        p.tube([(s*.169,-.055,.838),(s*.21,-.036,1.088),(s*.227,.045,1.249),(s*.23,.202,1.255)],.056,N)
        p.q((s*.282,.132,1.124),.126,N,(1,1.1,1.1))
        p.c((s*.285,.141,1.129),(s*.292,.045,1.066),.125,'blue',28,.013)
        p.c((s*.292,.046,1.066),(s*.294,.026,1.054),.127,P,24,.006)
        p.c((s*.294,.021,1.051),(s*.296,.006,1.041),.121,N,24,.004)
        p.tube([(s*.216,.023,1.209),(s*.137,-.089,1.03),(s*.067,-.131,.868)],.034,N)
        p.tube([(s*.129,-.099,1.051),(s*.043,-.113,.928)],.017,'crimson')
        p.b((s*.14,-.11,.877),(.097,.028,.09),K,.009)
        p.b((s*.143,-.128,.878),(.068,.011,.053),G,.003)
        p.c((s*.286,.133,1.12),(s*.306,-.22,.905),.105,W,18,.009,.087)
        p.q((s*.306,-.22,.905),.09,W)
        p.c((s*.306,-.22,.905),(s*.129,-.519,.851),.091,W,18,.01,.071)
        p.c((s*.17,-.45,.862),(s*.109,-.542,.847),.088,N)
        p.q((s*.072,-.548,.845),.1,N,(.953,1.161,.815))
        p.c((s*.145,-.487,.857),(s*.173,-.441,.862),.091,K,20,.006)
        p.q((s*.043,-.531,.896),.061,N,(.72,1.081,1.031))
        for j in range(4):
            p.tube([(s*.117,-.62,.796+.029*j),(s*.082,-.652,.798+.029*j),
                    (s*.032,-.653,.792+.029*j)],.017,N)
        p.c((s*.127,.106,.579),(s*.18,-.489,.525),.147,W,22,.012,.107)
        p.q((s*.18,-.49,.523),.109,W)
        p.c((s*.181,-.491,.519),(s*.192,-.867,.291),.104,W,18,.01,.075)
        p.c((s*.19,-.692,.393),(s*.193,-.928,.239),.087,N)
        p.q((s*.199,-.972,.273),.106,N,(.903,1.408,.785))
        if fixture:
            p.b((s*.195,-1.034,.236),(.202,.22,.054),D,.014)
        else:
            # This underside used to disappear inside the seat blank. A
            # continuous sole follows the two heel wells while leaning out.
            p.b((s*.195,-.923,.241),(.195,.231,.070),D,.022,(-.309,0,0))
        if refined:
            for j in range(3):
                p.c((s*.046,-.632,.809+j*.028),(s*.129,-.615,.809+j*.028),.014,K,10,.003)
            p.tube([(s*.255,.021,.568),(s*.183,-.117,.608),(s*.055,-.07,.672)],.018,R)
    p.c((0,-.50,.23),(0,-.55,.927),.041,T)
    p.cy((0,-.55,.92),2,.055,.064,R)
    p.b((0,-.114,.963),(.055,.026,.139),'crimson',.006)
    p.b((0,-.129,.999),(.078,.019,.068),P,.008)


def seat_blank(p,refined,fixture=False):
    """Guide rails, cushions and the raised key stay with the bucket."""
    part(2,'Pilot_Seat','A_Gauge' if fixture else 'A')
    p.b((0,0,.122),(.992,2.196,.236),N,.043)
    p.b((0,-.41,.252),(.781,1.37,.096),D,.035)
    p.b((0,.118,.366),(.729,.753,.17),T,.046)
    p.b((0,.579,.884),(.736,.255,1.307),N,.046,(-.241,0,0))
    p.b((0,.697,1.519),(.74,.34,.343),N,.047)
    p.b((0,.604,1.612),(.581,.202,.229),T,.032)
    p.b((0,.795,1.686),(.671,.138,.204),N,.021)
    p.cy((0,.843,1.811),0,.111,.772,N,48)
    for s,_ in SIDES:
        p.b((s*.482,-.045,.187),(.104,2.065,.154),K,.027)
        p.cy((s*.474,.658,.491),1,.087,1.147,G)
        # A pressed side member joins all four ribs to the seat back.
        p.b((s*.413,.576,.629),(.213,.198,.714),N,.018)
        for i in range(4):
            p.b((s*.484,.623,.365+.179*i),(.146,.517,.089),N)
        p.c((s*.345,.382,.675),(s*.345,.558,1.428),.039,S)
        p.b((s*.384,.043,.59),(.119,.917,.129),N)
    p.b((0,.338,.604),(.675,.23,.595),T,.075,(-.25,0,0))
    p.b((0,.487,1.139),(.541,.241,.64),T,.086,(-.25,0,0))
    if fixture:
        pilot(p,refined,fixture=True)
    else:
        # The short sloping bolster links the two cushions at the waist.
        # A reverse lip here would catch the pilot during the first degree
        # of forward tilt. Leave both outer runners and the armrests alone.
        p.plate(0,0,[(.261,.779),(.357,.779),(.422,1.055),(.339,1.055)],.516,T,.009)
        from placements import MECHANISMS
        spec=MECHANISMS['removable_pilot']
        p.b(spec['key_center_in_seat'],spec['key_size'],N,.013)


def flightdeck(refined):
    from placements import MECHANISMS
    o=MECHANISMS['removable_pilot']['seat_origin']
    p=Pose(o)
    seat_blank(p,refined)
    part(2,'Pilot','H')
    pilot(p,refined)
    part(2,'Console','B')
    p.plate(1,-1.194,[(-.396,.17),(.396,.17),(.454,.682),(.281,1.066),(-.281,1.066),(-.449,.682)],.241,N,.034)
    p.b((0,-1.167,.16),(.841,.345,.137),N)
    for s,_ in SIDES:
        p.b((s*.413,-.964,.565),(.079,.56,.121),N)
        p.cy((s*.448,-.853,.574),0,.051,.104,S,12)
    p.b((0,-1.156,1.036),(.516,.268,.109),K,.026)
    for s,_ in SIDES:
        # The instrument wings stay on the console when the lens is removed.
        p.b((s*.377,-.978,.608),(.059,.184,.048),N,.007)
        p.b((s*.377,-.784,.599),(.104,.277,.087),D,.018)
        for i in range(4):
            p.cy((s*.372,-.861+i*.057,.645),2,.018,.019,['amber',B,'lens','cyan'][i],14,.002)
    # C02 / M07. Seat decal 09 from the rear of the clear instrument
    # lens before inserting the two posts into the console.
    part(2,'Instrument_Lens','G')
    lens=[(-.377,.516),(-.244,1.016),(.244,1.016),(.377,.516),(.24,.317),(-.24,.317)]
    p.plate(1,-1.001,lens,.091,'glass',.007)
    for s,_ in SIDES:
        p.cy((s*.148,-1.101,.378),1,.036,.223,'glass',32,.005)
    part(9,'Instrument_Decal')
    p.plate(1,-1.055,[(-.348,.521),(-.23,.994),(.23,.994),(.353,.527),(.249,.439),(-.242,.439)],.025,'blue',.004)
    for s,_ in SIDES:
        for x,z in ((.138,.62),(.236,.62),(.19,.523)):
            p.cy((s*x,-1.046,z),1,.033,.017,'lens' if z>.6 else W,16,.003)
        p.b((s*.025,-1.045,.574),(.024,.019,.209),'cyan',.002)
    p.cy((0,-1.041,.825),1,.095,.019,'cyan')
    p.cy((0,-1.028,.825),1,.061,.012,N)
    for d in range(16):
        a=d*pi/8
        p.cy((.129*cos(a),-1.039,.823+.129*sin(a)),1,.008,.017,P,8,.001)
    p.b((0,-1.017,.824),(.107,.007,.012),'cyan',.002)
    p.b((0,-1.018,.821),(.009,.011,.117),'cyan',.002)
    p.b((0,-1.012,.826),(.025,.006,.022),'lens',.002)
    for s,_ in SIDES:
        for i in range(5):
            p.b((s*(.128+i*.02),-1.039,.701),(.013,.018,.016),'cyan',.002)

    for s,side in SIDES:
        part(2,'Sliding_Wall','D' if s>0 else 'C')
        k=p
        k.plate(0,s*.594,[(-1.299,.793),(-.571,.029),(.88,.033),(1.195,.349),(1.195,.84),(-1.121,.84)],.16,N,.022)
        k.plate(0,s*.688,[(-.392,.658),(.416,.658),(.51,.504),(.205,.319),(.146,.085),(-.195,.085)],.064,S,.019)
        k.b((s*.621,-.117,.85),(.198,2.23,.081),N,.014)
        k.plate(0,s*.679,[(-.682,.361),(-.523,.155),(-.329,.173),(-.422,.344)],.023,K,.009)
        k.plate(0,s*.698,[(-.634,.336),(-.508,.189),(-.384,.194),(-.442,.318)],.017,T,.007)
        k.plate(0,s*.709,[(-.477,.585),(-.342,.374),(-.421,.303),(-.624,.522)],.055,N,.009)
        k.plate(0,s*.741,[(-.473,.552),(-.398,.406),(-.427,.389),(-.563,.521)],.018,D,.005)
        k.b((s*.379,.908,1.252),(.285,.341,.833),N,.028)
        k.b((s*.482,.99,1.432),(.122,.24,.207),G,.021)
        for j in range(4):k.b((s*.593,.87,1.188+j*.073),(.054,.194,.026),D,.005)
        for a,b,r in ((-.219,.519,.072),(.278,.529,.072),(.048,.27,.093),(-.547,.671,.052),(.89,.293,.126),(.881,.676,.095)):
            k.cy((s*.685,a,b),0,r*1.351,.055,G,8)
            k.cy((s*.722,a,b),0,r,.037,T,16)
            if a>-.4:k.bolt((s*.748,a,b),0,r*.921,s)
        k.plate(0,s*.507,[(.241,.85),(.699,1.754),(.789,1.808),(.86,1.681),(1.047,1.567),(1.173,1.409),(1.15,.7)],.16,N,.025)
        k.b((s*.518,.891,1.162),(.188,.67,.088),K)
        for z in (.912,1.012):
            k.b((s*.54,.953,z),(.139,.43,.056),D)
        # C03. A downward L at the leading corner drops behind a shelf.
        front=Pose()
        lug=[(-2.428,2.656),(-2.428,2.806),(-2.168,2.912),(-2.033,2.768),
             (-2.109,2.733),(-2.337,2.733),(-2.337,2.644),(-2.407,2.644)]
        front.plate(0,s*.572,arc_corners(lug,.013),.114,N,.008)
        # Reused pilot pin. It crosses the vane in C05 and the round
        # bearing in the longeron when the cabin wall stands upright.
        front.cy((s*.666,-.125,2.565),0,.099,.185,G,32,.007)
        front.cy((s*.895,-.125,2.565),0,.057,.383,S,36,.005)
        front.c((s*1.081,-.125,2.565),(s*1.108,-.125,2.565),.057,S,36,.002,.043)
        k.cy((s*.524,.843,1.811),0,.116,.176,G,48)
        k.c((s*.579,.843,1.811),(s*.736,.843,1.811),.051,S,36,.002)
    canopy(p)
    return_elbow()


def return_elbow(fixture=False):
    """The two bends are concentric, with four side-by-side mouths on p.7."""
    part(14,'Return_Elbow','Gauge' if fixture else '')
    k=Pose((0,2.598,2.731))
    if fixture:
        k.tube([(-.545,0,-.132),(-.544,.036,.084),(-.372,.098,.231),(.372,.098,.231),(.544,.036,.084),(.545,0,-.132)],.124,G)
        k.b((0,.096,.207),(.485,.28,.312),D,.03)
        k.b((0,.222,.216),(.393,.093,.253),K,.021)
        for sign in (-1,1):
            k.bolt((sign*.133,.272,.212),1,.041)
        for s,_ in SIDES:
            k.cy((s*.545,0,-.156),2,.153,.15,S)
            k.cy((s*.718,-.026,-.156),0,.058,.222,G,32,.006)
        return
    # Rounded knees follow the independent inner and outer bend radii.
    # Both limbs end in a straight portion for the socket cutters.
    for sign in (-1,1):
        x=.545+sign*.070
        crest=.209+sign*.056
        knee=.569 if sign>0 else .460
        p=[(x,.119,-.160),(x,.119,-.127),(.534+sign*.065,.117,-.094),
           (.519+sign*.058,.111,-.065),(knee,.104,-.032)]
        for i in range(1,15):
            a=i*pi/28
            p.append((.265+(knee-.265)*cos(a),.104-.005*sin(a),
                      -.032+(crest+.032)*sin(a)))
        pts=[(-u,v,w) for u,v,w in p]+p[::-1]
        k.tube(pts,.068,G,bend=0,steps=36)
        for side,_ in SIDES:
            # Paired rolled lips with a common web at the waist.
            k.cy((side*x,.119,-.155),2,.074,.138,G,40,.004)
            k.cy((side*x,.119,-.110),2,.079,.028,S,40,.004)
            k.cy((side*x,.119,-.217),2,.080,.026,G,40,.004)
    k.b((0,.096,.207),(.485,.28,.312),D,.03)
    k.b((0,.222,.216),(.393,.093,.253),K,.021)
    k.plate(0,0,[(.156,.326),(.216,.303),(.248,.326),(.208,.361)],.058,G,.006)
    for s,_ in SIDES:
        k.cy((s*.129,.101,.049),2,.051,.017,G,32,.003)
        # A short rectangular key enters the existing guide. The inner
        # shoulder stops against the longeron as the two halves close.
        k.b((s*.725,-.026,-.156),(.195,.080,.084),G,.009)
        k.b((s*.6423,.009,-.157),(.062,.186,.110),G,.004)
        # A concealed land rests on the ledge of 07/08 in C05 and on
        # 02_C/D in M08. Leave the tube lips clear of the supporting web.
        k.b((s*.639,-.002,-.1988),(.044,.146,.063),G,.004)
    k.cy((0,.099,.049),2,.016,.012,G,28,.002)


def scope(p):
    part(2,'Gunsight','F')
    # The forward arm slopes with the windscreen. The scope can be
    # stowed under the closed canopy before being taken out at C01.
    p.plate(0,0,[(-.389,1.690),(-.304,1.690),(.018,1.790),(.721,1.790),
                 (.721,1.852),(.007,1.852),(-.305,1.753),(-.389,1.753)],.43,N,.009)
    p.b((0,-.358,1.633),(.468,.182,.204),N)
    p.b((0,-.45,1.631),(.338,.037,.125),D)
    p.b((0,-.472,1.632),(.18,.018,.06),'cyan')
    for s in (-1,1):
        p.c((s*.196,.711,1.564),(s*.196,.711,1.838),.055,G,32,.007)

def spare():
    scope(Pose((3.68,.44,-1.604)))


def canopy(p):
    """02E. Arched windscreen bounded by two tapered rails and a transverse hinge."""
    part(2,'Canopy','E')
    # Opaque keeper under the centre of the glazing bead.
    box((0,-2.576,3.426),(.178,.151,.071),G,.012)
    rows=[]
    for i in range(41):
        t=i/40
        y=-1.495+2.214*t
        z=1.226+1.337*t-.62*t*t
        w=.449+.115*t-.046*t*t
        crown=.047+.029*sin(t*pi)
        rows.append([(u*w,y,z+crown*(1-u*u)) for u in [j/10 for j in range(-10,11)]])
    # Inner and outer panes, with a closed rim under the seal.
    p.grid(rows,'glass',.021)
    p.tube(rows[0],.024,S,0)
    p.tube(rows[-1],.028,S,0)
    p.tube(rows[-5],.049,G,0)
    for sign,side in SIDES:
        top=[row[0 if sign<0 else -1] for row in rows]
        p.tube(top,.022,S,0)
        bottom=[]
        pane=[]
        for i,(x,y,z) in enumerate(top):
            t=i/40
            xx=sign*(.666+.012*sin(pi*t))
            yy=-1.13+1.435*t
            zz=.908
            bottom.append((xx,yy,zz))
            pane.append([(x*(1-u)+xx*u+sign*.031*sin(pi*u),y*(1-u)+yy*u,z*(1-u)+zz*u)
                         for u in [j/9 for j in range(10)]])
        p.grid(pane,'glass',.021,(sign,0,.27))
        p.tube(pane[0],.033,S,0)
        p.tube(pane[-1],.034,S,0)
        p.tube(bottom,.037,S,0)
        p.tube([(x,y,z-.024) for x,y,z in bottom],.026,T,0)
        # Rear border follows the side light and terminates at the actual pivot.
        pillar=[]
        for a,b,c in pane[-1]:
            dx=abs(c-.908)
            pillar.append([(a,b,c),(a+sign*.058,b+.026,c),(sign*(.686-.048*dx),b+.231,c)])
        p.grid(pillar,S,.037,(sign,0,0))
        p.plate(0,sign*.636,arc_corners([(.291,.883),(.557,.883),(.99,1.769),(.896,1.937),(.69,1.948)],.042),.047,S,.008)
        p.cy((sign*.681,.843,1.811),0,.147,.102,S,40)
        p.cy((sign*.72,.843,1.811),0,.109,.028,D,32)
        p.bolt((sign*.741,.843,1.811),0,.077,sign)
        p.b((sign*.611,.868,1.955),(.14,.187,.096),G,.019)
        p.b((sign*.44,.815,1.92),(.233,.207,.131),N,.042)
    p.b((0,.784,1.981),(.76,.22,.073),N,.022)
    p.b((0,.81,1.984),(.473,.166,.057),G,.013)
    for i in (-1,1):
        p.cy((i*.273,.726,1.962),0,.066,.107,K,24)


def nose(refined):
    """22 splits on the centreline. The gold and steel pistons sit inside its cutouts."""
    p=Pose((0,-4.719,2.175))
    for s,side in SIDES:
        part(22,'Nose_Lattice',side)
        def half_width(y):return .455+.084*y
        def skin(x,y,z):return (s*(x+half_width(y)),y,z)
        def side_loop(coords,r=.025):return arc_corners(coords,r)
        shell=[(.02,.765),(.146,.523),(.443,.275),(.647,.228),(2.996,-.002),(3.146,.054),(2.359,.787),(.049,.791)]
        windows=[
            side_loop([(.229,.623),(.456,.384),(.58,.37),(.635,.633)]),
            side_loop([(.745,.351),(.953,.654),(1.603,.66),(1.612,.276)]),
            disc(1.79,.555,.10),
            side_loop([(1.733,.255),(1.735,.368),(1.887,.372),(2.046,.681),(2.136,.68),(1.928,.233)]),
            disc(2.09,.221,.087),
            side_loop([(2.287,.682),(2.363,.684),(2.54,.508),(2.464,.203),(2.275,.211)]),
            disc(2.697,.197,.089)
        ]
        p.cut(0,0,side_loop(shell,.036),windows,.111,G,.011,skin)
        # One notch and one capsule-shaped slot pass completely through the skin.
        plan=[(.004,.019),(.205,.024),(.384,.04),(.502,.087),(.692,2.322),(.003,2.33),
              (.003,.791),(.205,.791),(.26,.772),(.274,.715),(.26,.659),(.205,.639),(.003,.639),
              (.003,.405),(.217,.405),(.217,.238),(.003,.238)]
        p.plate(2,.736,[(s*x,y) for x,y in arc_corners(plan,.014)],.104,G,.006)
        # Thin curved prow and the recess below the two open fastening slots.
        p.plate(0,s*.208,side_loop([(.026,.782),(.049,.669),(.171,.498),(.439,.269),(.568,.235),(.611,.299),(.254,.574),(.133,.729)],.024),.412,G,.013)
        p.plate(0,s*.253,[(.45,.291),(1.892,.185),(3.12,.02),(3.146,.084),(1.543,.315),(.52,.371)],.511,G,.01)
        p.plate(2,.083,[(0,1.989),(s*.646,2.01),(s*.746,3.057),(0,3.108)],.127,G,.017)
        p.b((s*.173,.264,.472),(.344,.063,.118),B,.011,(.581,0,0))
        if refined:
            p.c((s*.378,.569,.371),(s*.523,2.339,.371),.071,A)
            p.c((s*.386,.616,.536),(s*.528,2.338,.536),.048,S)
            p.c((s*.386,.586,.468),(s*.528,2.246,.468),.036,S)
            for yy in (.674,.956,1.076,1.459,1.907,2.054):
                p.cy((s*(half_width(yy)-.161),yy,.448),1,.145,.055,S,8)
            p.b((s*.346,1.316,.437),(.131,.459,.345),G,.015)
            p.b((s*.395,.944,.429),(.137,.281,.317),S,.022)
            for k in range(13):
                y=.318+k*.142
                if k in (5,9):continue
                p.b((s*(half_width(y)+.057),y,.712),(.006,.029,.106),K,.002,(.23,0,-.084*s))
        # Paired seats for the two L feet of the flight deck.
        Pose().b((s*.593,-2.277,2.664),(.232,.392,.205),G,.024)
        # A24 / A25 attach underneath the split keel. Both side plates
        # share the same pin station, independently of the pilot's wall.
        p.plate(0,s*.351,[(1.416,.255),(1.763,.231),(1.704,-.146),
                           (1.636,-.204),(1.49,-.201),(1.426,-.14)],.14,G,.017)
        p.cy((s*.351,1.57747,-.11252),0,.118,.143,G,36,.006)
        p.cy((s*(half_width(.872)-.039),.872,.477),0,.123,.162,S,28)
        p.cy((s*(half_width(.872)+.044),.872,.477),0,.089,.023,R,28)
        # Backed sockets read as holes from side views with a bright bevel at the rim.
        for y,z,r in ((1.79,.555,.102),(2.09,.221,.086),(2.697,.197,.087)):
            p.cy((s*(half_width(y)-.092),y,z),0,r+.033,.079,D)
            p.cy((s*(half_width(y)-.052),y,z),0,r,.011,B)
        for y in (1.269,2.059):
            p.b((s*(half_width(y)-.055),y,.788),(.082,.018,.008),K,.002)
    part(18,'Nose_Cowl')
    box((0,-2.568,3.231),(.273,.244,.349),G,.021)
    # Rear edge meets the windscreen exactly, including the shallow transverse crown.
    fan=[]
    for i in range(19):
        u=i/18
        y=.933+1.199*u
        width=.331+.147*u-.042*max(0,1-u*8)**2
        top=.85+.39*u+.034*u*u
        row=[(-width-.026,.777),(-width,.81+u*.094),(-width*.941,top-.019)]
        row.extend((width*.927*t,top+(.014+.033*u)*(1-t*t)) for t in [k/8 for k in range(-8,9)])
        row+= [(-a,b) for a,b in row[2::-1]]
        fan.append((y,row))
    p.loft(fan,G,.008)
    # Flush access hatch and a sunken-looking six-channel grille.
    p.b((0,1.345,1.007),(.524,.542,.027),D,.009,(.329,0,0))
    p.b((0,1.339,1.022),(.493,.516,.021),G,.009,(.329,0,0))
    p.b((0,1.839,1.197),(.679,.353,.036),T,.017,(.373,0,0))
    for i in range(-3,4):
        p.b((i*.092,1.839,1.214),(.065,.308,.024),G,.01,(.373,0,0))
    for sign,_ in SIDES:
        p.cy((sign*.213,1.367,.747),2,.069,.218,D,36,.009)
        # Sealing flanges close the wedges where the front canopy pillars land.
        profile=[(1.188,.78),(2.109,1.237),(2.526,.892),(2.317,.776)]
        p.cut(0,0,arc_corners(profile,.031),[],.158,G,.01,
              lambda x,y,z:(sign*(.465+.166*(y-2.085)-.081*(z-1)+x),y,z))
        p.plate(0,sign*.524,[(1.679,.842),(2.053,1.127),(2.184,.842)],.018,D,.004)
        p.plate(0,sign*.537,[(1.761,.854),(2.049,1.059),(2.13,.852)],.018,G,.004)
        p.tube([(sign*.459,2.137,1.23),(sign*.673,2.507,.901),(sign*.68,2.58,.899)],.035,S)
        p.b((sign*.586,2.41,.883),(.179,.172,.164),G,.049)




def vane(s,fixture=False):
    """Two diagonally stepped foils; the spar and the link use different entries."""
    from placements import SIDE_LINK, MECHANISMS
    part(27 if s<0 else 28,'Vane_Extension','Gauge' if fixture else '')
    p=Pose((s*.76,-.557,3.024))
    if fixture:
        p.plate(0,0,[(.005,.007),(.796,.007),(1.285,-.851),(.641,-.851)],.114,G,.014)
        for j in range(2):
            a=.092+j*.211
            z=-.058-j*.352
            p.plate(0,s*.063,[(a,z),(a+.659,z),(a+.796,z-.296),(a+.196,z-.296)],.075,H,.012)
            p.plate(0,s*.097,[(a+.079,z-.046),(a+.566,z-.046),(a+.698,z-.249),(a+.212,z-.249)],.038,F,.008)
            for n in range(7):
                p.b((s*.118,a+.205+n*.064,z-.148),(.019,.022,.193),H,.004,(.573,0,0))
            p.cy((s*.116,a+.612,z-.196),0,.041,.032,A,16,.003)
        # Bronze reinforcement around the forward registration pin.
        p.cy((s*.063,.432,-.459),0,.144,.211,D,36,.007)
        p.cy((s*.143,.432,-.459),0,.119,.089,F,36,.005)
        p.cy((s*.187,.432,-.459),0,.092,.019,G,36,.003)
        p.b((0,.991,-.815),(.162,.66,.125),D,.021)
        p.cy((0,1.032,-.803),0,.113,.187,G)
        p.bolt((s*.084,1.032,-.803),0,.059,s)
        return
    # Keep the two blind pockets for the raked spar and the cross-bore for
    # the side shell. All three are generated by the original mating tools.
    p.plate(0,s*.016,[(.008,.002),(.863,.002),(.833,-.129),
                       (.625,-.129),(.612,-.167),(.129,-.167)],.136,G,.011)
    p.plate(0,s*.009,[(.044,-.087),(.666,-.087),(.800,-.230),
                       (.688,-.311),(.811,-.398),(.713,-.479),
                       (.902,-.678),(.697,-.742),(.424,-.460),
                       (.259,-.372)],.097,G,.010)
    # The boss at the intermediate station is a narrow land around a real
    # through pin. Its old wide concentric cap obscured the lower foil.
    p.cy((s*.021,.432,-.459),0,.096,.121,G,40,.007)
    p.plate(0,s*.018,[(.278,-.343),(.696,-.343),(.915,-.504),
                       (.782,-.578),(.397,-.465)],.106,D,.008)
    for j in range(2):
        a=.082+j*.298
        z=-.098-j*.298
        width=.432
        run=.241
        def strip(lo,hi,bottom,top,h,t,m,r):
            def pt(i,v):
                return a+i+v*run,z-v*.260
            p.plate(0,s*h,[pt(lo,top),pt(hi,top),pt(hi,bottom),pt(lo,bottom)],t,m,r)
        strip(-.017,width+.019,1.04,-.04,.053,.094,H,.008)
        strip(.036,width-.032,.962,.042,.098,.036,F,.005)
        for n in range(10):
            u=.050+.035*n
            strip(u,u+.017,.905,.094,.116,.026,H,.003)
        for u in (0,width-.031):
            strip(u,u+.032,1.016,-.016,.095,.042,D,.004)
        p.cy((s*.119,a+.523,z-.115),0,.018,.021,A,20,.003)
    # True rectangular port. Match the projected heel of 29/30 in the
    # plate frame; the axes differ by the side link's installation angle.
    y,z=SIDE_LINK['window_yz']
    a,b=(v/2+MECHANISMS['fit']['rail'] for v in SIDE_LINK['tab_size'])
    foot=[(.551,-.620),(.970,-.620),(.999,-.680),(1.156,-.680),
          (1.301,-.944),(.834,-.944),(.771,-.897)]
    port=[(y-a,z-b),(y+a,z-b),(y+a,z+b),(y-a,z+b)]
    p.cut(0,s*.008,arc_corners(foot,.016),[arc_corners(port,.008)],.141,G,.005)


def side_link(s,fixture=False):
    """Flight yoke slider and upright vane cleat, with a common rear journal."""
    from placements import SIDE_LINK
    part(29 if s<0 else 30,'Actuator','Gauge' if fixture else '')
    p=Pose((s*2.102,1.482,2.796))
    for z,r in ((-.119,.079),(.127,.119)):
        end=1.144 if fixture or z<0 else 1.002
        p.c((0,.17,z),(0,end,z),r*.597,S)
        p.c((0,.193,z),(0,.809,z),r,H)
        for y in (.393,.661,.756):p.cy((0,y,z),1,r*1.077,.045,F)
        p.cy((0,.856,z),1,r*.871,.082,A)
    p.plate(0,0,[(-.131,-.186),(-.186,.169),(.011,.331),(.327,.289),(.37,-.13),(.081,-.301)],.313,G,.031)
    if fixture:
        # M10. The landing actuator now bears on the lower vane's axle.
        p.cy((-s*.231,.22485,.02491),0,.057,.219,S,36,.006)
    else:
        y,z=SIDE_LINK['tab_root_yz']
        p.b((-s*.231,y,z),(.219,*SIDE_LINK['tab_size']),S,.009,
            (pi/2-SIDE_LINK['rod_angle'],0,0))
        # The shoulder of the same key stops on the intake at y=1.35985.
        # Only its long end enters the through port. The shoulder registers
        # on a shallow recess in the vane and stays outside the cabin wall.
        p.b((-s*.184,.044,-.061),(.132,.3293,.102),S,.008)
    p.bolt((s*.159,.095,.122),0,.115,s)
    p.bolt((s*.159,.185,-.111),0,.069,s)
    if fixture:
        p.cy((0,1.148,.034),0,.264,.385,D,32,.026)
        p.cy((s*.204,1.148,.034),0,.235,.05,G)
        p.cy((s*.241,1.148,.034),0,.157,.036,K)
        p.bolt((s*.272,1.148,.034),0,.071,s)
        for d in range(3):
            a=d*2*pi/3
            p.cy((s*.235,1.148+.194*cos(a),.034+.194*sin(a)),0,.017,.021,B,10,.002)
        return
    # Wide lower hub, eccentric journal on its back, and a smaller
    # stepped eye at the centre height of the thick piston.
    y,z=1.217,-.039
    p.cy((0,y,z),0,.219,.379,D,48,.019)
    p.cy((s*.191,y,z),0,.192,.070,G,48,.014)
    p.cy((s*.228,y,z),0,.162,.040,K,48,.013)
    p.bolt((s*.257,y,z),0,.062,s)
    for d in range(3):
        a=d*2*pi/3
        p.cy((s*.245,y+.128*cos(a),z+.128*sin(a)),0,.016,.021,B,16,.002)
    ey,ez=1.008,.127
    p.cy((s*.017,ey,ez),0,.124,.301,G,48,.011)
    p.cy((s*.170,ey,ez),0,.094,.038,D,40,.006)
    p.cy((s*.192,ey,ez),0,.065,.032,S,36,.004)


def cage(refined):
    """Interlocking etched frames. Ribs and lightening holes share a single skin."""
    for s,side in SIDES:
        part(25 if s<0 else 26,'Trapezoid_Spar')
        p=Pose((s*.76,-.557,3.024))
        shape=[(-.034,-.025),(.523,1.082),(2.176,1.082),(3.30,-.025)]
        open_cells=[
            [(.747,.054),(.735,.433),(1.038,.434),(.942,.066)],
            [(1.034,.065),(1.13,.433),(1.645,.434),(1.78,.062)],
            [(1.877,.063),(1.742,.435),(2.224,.435),(2.323,.061)],
            [(.732,.542),(.72,.939),(.988,.542)],
            [(.819,.982),(1.109,.982),(1.055,.615)],
            [(1.208,.985),(1.137,.547),(1.633,.543),(1.648,.984)],
            [(1.734,.542),(1.748,.981),(2.061,.983),(2.183,.545)],
            [(2.224,.894),(2.427,.689),(2.306,.537)],
            [(2.329,.422),(2.495,.62),(2.64,.484),(2.365,.259)],
            [(2.398,.164),(2.714,.402),(3.06,.059),(2.434,.056)]]
        p.cut(0,0,arc_corners(shape,.017),[arc_corners(c,.013) for c in open_cells],.106,K,.009)
        # Thin edge return at the top of each side frame.
        p.b((-s*.031,1.355,1.062),(.163,1.627,.055),G,.011)
        for i in range(6):
            z=.053+.155*i
            a=.072+.504*z
            b=.676-.048*z
            p.plate(0,s*.060,[(a,z),(b,z),(b-.007,z+.144),(a+.073,z+.144)],.066,F,.012)
            p.b((s*.096,(a+b)*.5+.019,z+.027),(.014,b-a-.045,.013),H,.003)
        for yy,zz in ((.626,1.007),(.538,.049),(2.126,1.014),(2.254,.474),(2.391,.036)):
            p.bolt((s*.055,yy,zz),0,.024,s)
        for yy in (.757,1.856,2.839):p.cy((-s*.112,yy,.038),0,.067,.256,S)
        for y in (.26,.572):
            p.b((0,y,-.036),(.067,.115,.168),G,.013)
        vane(s)
        part(7 if s<0 else 8,'Main_Longeron')
        p=Pose((s*.737,-.236,2.491))
        web=[(-.223,.558),(-.131,.706),(.309,.464),(1.138,.465),(1.349,.667),(1.607,.65),(1.795,.472),
             (2.466,.471),(2.56,.553),(2.911,.529),(2.917,-.045),(2.652,-.358),(.669,-.36)]
        cutouts=[
            [(.328,.344),(.541,.351),(.656,.086),(.576,.09)],
            [(.698,.358),(1.186,.358),(.946,.109),(.821,.108)],
            [(1.336,.36),(1.949,.36),(2.088,.151),(1.157,.119)],
            [(2.116,.368),(2.308,.365),(2.223,.181)],
            [(2.461,.366),(2.58,.365),(2.676,.18),(2.339,.175)],
            [(1.042,-.017),(2.187,.008),(2.045,-.202),(1.138,-.215)],
            disc(.793,-.152,.095),disc(2.491,-.137,.097)]
        p.cut(0,0,arc_corners(web,.024),[arc_corners(l,.012) if len(l)<9 else l for l in cutouts],.143,K,.011)
        for y,z in ((-.11,.584),(.277,.4),(1.454,.516),(2.653,.36)):
            p.cy((-s*.14,y,z),0,.109,.418,S)
            p.cy((0,y,z),0,.141,.224,G)
            p.bolt((s*.112,y,z),0,.086,s)
        for y,z in ((.799,-.151),(2.497,-.147)):
            p.cy((-s*.093,y,z),0,.147,.05,G)
            p.cy((-s*.059,y,z),0,.096,.04,T)
        p.b((s*.075,1.517,.06),(.018,.739,.038),S,.005)
        p.c((0,.925,-.242),(0,2.255,-.253),.05,H)
        p.b((-s*.122,1.033,-.286),(.215,1.087,.183),G,.014)
        p.b((-s*.159,2.598,-.115),(.198,.446,.418),G,.028)
        # The end fitting sits in front of the return elbow. Its ledge
        # supports the short land below the rectangular side key.
        p.cy((-s*.251,2.577,.145),1,.121,.182,D)
        p.cy((-s*.251,2.654,.145),1,.105,.045,S)
        p.cy((-s*.251,2.677,.145),1,.084,.022,T)
        p.cy((-s*.251,2.689,.145),1,.055,.014,D)
        p.cy((s*.019,2.808,.084),0,.113,.197,G,32,.006)
        p.cy((s*.099,2.808,.084),0,.092,.042,D,32,.004)
        # M09 bearing axis matches the locating post on wall 02C/D.
        from placements import cockpit as placement, point
        import numpy as np
        datum=placement('Combined')['Cockpit_08' if s>0 else 'Cockpit_07']
        centre=point(np.linalg.inv(datum),(s*.865,-1.180,3.849))
        Pose().cy(centre,0,.106,.262,G,40,.007)
        # Front cylinder eye, angled by the compound pitch of the pin.
        Pose().c((s*.634,.753,2.115),(s*.814,.764,2.155),.114,G,36,.008)
        # Captive transverse peg and high sidewall connectors behind the pilot.
        p.cy((-s*.302,.379,.333),0,.146,.577,G)
        p.cy((-s*.367,.379,.333),0,.157,.193,S)
        if refined:
            for j in range(5):
                p.cy((-s*.110,1.04+j*.175,.124),0,.047,.108,S)
                p.cy((-s*.163,1.04+j*.175,.124),0,.024,.016,B,12)
    aft_bulkhead()


def aft_bulkhead(fixture=False):
    part(10,'Aft_Bulkhead','Gauge' if fixture else '')
    p=Pose((0,2.693,3.011),(2.367,0,0))
    outer=[(-.762,0),(-.73,1.511),(.73,1.511),(.762,0)]
    windows=[]
    # C05. The diagonal starts high at the centre and drops toward the
    # outer rail. The top opening remains in the same narrow cross member.
    openings=([(-.663,.11),(-.649,.405),(-.061,.669),(-.061,.089)],
              [(-.061,.777),(-.649,.517),(-.618,1.169),(-.061,1.169)])
    if fixture:
        openings=([(-.663,.11),(-.663,.482),(-.061,.169),(-.061,.089)],
                  [(-.068,.274),(-.637,.585),(-.637,.707),(-.061,.707)],
                  [(-.614,.805),(-.618,1.169),(-.061,1.169),(-.061,.805)])
    upper=[(-.605,1.269),(-.599,1.419),(-.069,1.419),(-.069,1.269)]
    for s,_ in SIDES:
        for opening in (*openings,upper):
            windows.append(arc_corners([(s*x,y) for x,y in opening],.024))
    p.cut(2,0,arc_corners(outer,.032),windows,.126,G,.009)
    for s,_ in SIDES:
        # Short horizontal tongues enter the inclined frame rebates
        # from the inside. The U pipe and bulkhead travel in together.
        for run,length in ((.896,.243),(1.291,.283)):
            p.b((s*.808,run,0),(.232,length,.068),G,.008)
        p.bolt((s*.678,.769,.072),2,.036)
        p.bolt((s*.684,.054,.073),2,.033)
    p.cy((0,.909,-.098),1,.099,1.052,K)
    p.cy((0,1.243,-.098),1,.125,.317,G)
    p.b((0,1.298,-.048),(.32,.135,.118),G,.026)
    p.b((0,.74,-.133),(.184,.247,.196),G)
    p.b((0,-.032,-.089),(.714,.237,.245),D,.036)


def intake(s,fixture=False):
    part(15 if s<0 else 16,'Intake','Gauge' if fixture else '')

    p=Pose((s*1.614,.798,2.752))
    # Each intake lip and slat is chevron-shaped in profile, opening
    # forward along the nose. Thin interleaved cooling ribs catch light.
    p.b((0,.519,.037),(1.425,.145,1.139),B)
    for a in (-1,1):
        yz=[(-.406,.021),(-.029,.619),(.663,.619),(.655,-.519),(-.06,-.519),(-.128,-.581),(-.132,-.463)]
        p.plate(0,a*.674,arc_corners(yz,.027),.103,G,.012)
    p.b((0,.291,.576),(1.391,.693,.096),G,.024)
    p.b((0,.268,-.482),(1.393,.727,.098),G,.021)
    p.b((0,.279,.622),(1.354,.647,.018),D,.007)
    for i in range(4):
        x=s*(i-1.5)*.306
        if s<0 and not fixture:
            # C08. Four broad folded vanes, with a fine toothed channel
            # beside each. The outboard rail still receives the C20 fork.
            lip=[(-.344,.037),(-.015,.532),(.031,.527),(-.293,.039),
                 (.004,-.442),(-.046,-.443)]
            web=[(-.317,.036),(.019,.532),(.482,.534),(.468,-.442),(-.026,-.443)]
            def vane(profile,width,mat):
                verts=[p.p((x-.5*width-.086*(z-.037),y,z)) for y,z in profile]
                poly(verts,p.v((width,0,0)),mat,.005)
            vane(arc_corners(web,.015),.097,G)
            vane(lip,.225,K)
            for j in range(15):
                z=(j-7)*.062+.045
                y=-.222+.647*abs(z-.04)
                u=x-.086*(z-.037)
                p.b((u,y,z),(.315,.128,.027),D,.004)
                p.b((u,y+.049,z),(.309,.067,.037),T,.004)
            continue
        fin=[(-.328,.031),(.005,.528),(.482,.534),(.468,-.442),(-.047,-.436)]
        p.plate(0,x,arc_corners(fin,.018),.138,G,.009)
        p.plate(0,x,[(-.344,.037),(-.015,.513),(.031,.502),(-.293,.039),(.004,-.421),(-.046,-.422)],.142 if fixture else .216,K,.006)
        for j in range(15):
            z=(j-7)*.062+.045
            y=-.215+.6*abs(z-.04)
            p.b((x,y,z),(.173,.094,.038),D,.003)
            p.b((x,y+.034,z),(.169,.042,.025),T,.004)
        for a in (-1,1):
            p.plate(0,x+a*.088,[(-.264,.036),(.054,.488),(.399,.49),(.398,-.381),(.008,-.381)],.012,D,.002)
    p.cy((-s*.831,.309,.123),0,.131,.357,S)


def pods(refined):
    for s,side in SIDES:
        # Removable top covers are the port and starboard chest armor.
        part(3 if s<0 else 4,'Marked_Cover')
        p=Pose((s*1.635,2.198,3.339))
        marked_cover(p,s,refined)
        part(11 if s<0 else 12,'Guard_Rail')
        q=Pose((s*1.776,-.714,.519))
        # The horizontal tube enters the side of the drum. Keep the lower
        # register and the separate elbow identical in the two installations.
        q.tube([(s*.018,-.587,.381),(s*.018,.445,.381),
                (-s*.058,.555,.31),(-s*.239,.68,.239),(-s*.239,.68,0)],.076,K)
        q.cy((0,-.598,.232),2,.104,.467,G,32)
        q.cy((0,-.598,.525),2,.095,.162,G,32,.009)
        q.cy((-s*.239,.68,.051),2,.102,.121,G)
        # The same stepped feet seat on the plinth and the two chest panels.
        for x,y in ((0,-.598),(-s*.239,.68)):
            q.cy((x,y,-.033),2,.053,.162,S,32,.006)
        part(5 if s<0 else 6,'Neck_Shield')
        p=Pose((s*1.741,2.334,2.288))
        p.plate(2,0,[(s*x,y) for x,y in [(-.596,-.666),(.166,-.683),(.495,-.217),(.428,.354),(.596,.532),(.481,.699),(.092,.605),(.051,.429),(-.237,.437),(-.282,.661),(-.532,.673)]],.124,G,.017)
        p.b((s*.224,.18,-.081),(.281,.276,.064),D)
        p.bolt((s*.184,-.201,-.074),2,.067,-1)
        p.b((s*.318,-.193,.129),(.247,.38,.261),D)
        side_link(s)
        intake(s)
        part(20 if s<0 else 21,'Duct_Yoke')
        p=Pose((s*2.292,1.996,2.734))
        outline=[(-1.625,.046),(-1.209,.616),(.781,.614),(.836,.426),
                 (-.843,.426),(-1.089,.061),(-.804,-.286),(.647,-.286),
                 (.677,-.493),(-1.21,-.493),(-1.285,-.61),(-1.324,-.441)]
        p.plate(0,0,arc_corners(outline,.044),.135,G,.013)
        p.plate(0,s*.067,arc_corners([(-1.503,.039),(-1.165,.513),(-1.046,.513),(-1.372,.035),(-1.094,-.378),(-1.207,-.38)],.035),.028,K,.008)
        for y,z in ((-1.031,.526),(-1.054,-.413)):
            p.cy((-s*.114,y,z),0,.057,.289,S,32,.006)
        p.b((-s*.487,-.691,.368),(1.121,.25,.221),G)
        p.b((-s*.487,-.657,-.341),(1.157,.25,.208),G)
        p.b((-s*1.189,.083,-.052),(.301,1.437,.75),D,.054)
        p.b((-s*.792,.171,-.321),(.947,.209,.212),N)
        p.b((-s*.659,.458,-.292),(.604,.582,.196),G,.027)
        p.b((-s*.937,.65,.126),(.356,.375,.23),G,.03)
        for v in (-.467,.456):
            p.cy((-s*.027,v,.529),2,.062,.259,K)


def marked_cover(p,s,refined):
    """Raised lettering, stamped perimeter, retaining catch and slotted screws."""
    def outline(loop,h,depth,material,r=.024):
        p.plate(2,h,[(s*x,y) for x,y in arc_corners(loop,r)],depth,material,min(.008, .22*depth) if depth>.005 else 0)
    edge=[(-.715,-.833),(.698,-.773),(.616,.311),(.715,.815),(.623,.919),
          (.414,.706),(-.506,.727),(-.684,.538)]
    outline(edge,0,.135,G,.052)
    outline([(-.521,.392),(.402,.351),(.324,.615),(-.478,.63)],.072,.029,D)
    # Exposed rear yoke at the two cylindrical hinge pins.
    for a in (-1,1):
        p.cy((s*.52,a*.641,-.036),2,.105,.132,D)
        p.cy((s*(.553 if a>0 else -.573),.734,-.042),0,.092,.282,G)
        p.cy((s*(.553 if a>0 else -.573),.841,-.043),1,.063,.141,D)
    p.cy((0,.584,.097),2,.138,.067,T)
    p.cy((0,.584,.121),2,.101,.052,G)
    p.cy((0,.584,.151),2,.064,.015,K)
    p.b((s*.268,.618,.117),(.239,.157,.129),G)
    p.b((s*.268,.607,.174),(.111,.102,.047),K)
    path=[(-.632,-.591),(-.519,-.737),(.365,-.685),(.542,-.525),
          (.531,.199),(.419,.257),(.305,.367),(-.454,.394),(-.603,.247)]
    outline(path,.075,.024,T,.031)
    outline([(x*.945,y*.946) for x,y in path],.088,.023,G,.031)
    for i,(u,v) in enumerate(((-.494,-.565),(.405,-.516),(.434,.236),(-.494,.256))):
        p.cy((s*u,v,.094),2,.102,.04,B)
        p.cy((s*u,v,.119),2,.083,.029,A if i in (1,3) else D,28)
        p.b((s*u,v,.134),(.155,.017,.005),D if i in (1,3) else B,.001,(0,0,.43*s))
    p.b((s*.535,.463,.099),(.16,.149,.119),G,.012)
    outline([(-.695,-.52),(-.55,-.578),(-.55,.31),(-.676,.424)],.089,.083,K,.025)
    p.cy((-s*.624,-.299,.134),2,.099,.073,D)
    p.cy((-s*.624,-.299,.176),2,.069,.021,G)
    for i in range(3):
        p.b((-s*.623,.083+.068*i,.131),(.076,.039,.015),D,.005)
    if refined:
        # Printed against the long edge to read from the corresponding flank.
        def paint(t,u,v,z,col):
            p.txt(t,(s*u,v,.102),z,col,(0,0,s*pi*.5))
        paint('E.F.S.F.',-.166,-.106,.171,P)
        paint('EARTH FEDERATION',-.051,-.106,.044,P)
        paint('SPACE FORCE',.012,-.106,.043,P)
        for i in range(3):
            u=.173+i*.112
            outline([(u,-.432),(u+.087,-.352),(u+.087,-.176),(u,-.245)],.101,.0048,P,.002)
        outline([(-.318,-.459),(.108,-.459),(.176,-.385),(.117,-.321),(.04,-.387),(-.318,-.387)],.101,.0048,P,.002)
        for v in (-.308,.151):
            outline([(.239,v),(.31,v+.036),(.31,v-.036)],.101,.0048,P,.002)


def build(refined=True):
    flightdeck(refined)
    nose(refined)
    cage(refined)
    hatch(refined)
    pods(refined)
    base(refined)
    landing()
