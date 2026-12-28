"""RX-78-2 helmet. Longitudinal stations trace the shell and the face plates."""
from geometry import *
import head_joints, helmet_links
from math import sqrt,atan2
from surfaces import sheet, span, spline, badge

def skin(rows,mat,thickness,bevel=.012,soft=False):
    # Grid of surface points with an inward return. All edges are closed.
    n=len(rows);m=len(rows[0]);N=m*n
    verts=[Vector(v) for row in rows for v in row]
    vs=verts+[v+Vector(thickness(v) if callable(thickness) else thickness) for v in verts]
    faces=[]
    for j in range(n-1):
        for i in range(m-1):
            k=j*m+i
            faces += [(k,k+1,k+m+1,k+m),(k+N,k+m+N,k+m+N+1,k+N+1)]
    loop=[*range(m)]+[j*m+m-1 for j in range(1,n)]+list(range(N-2,N-m-1,-1))+[j*m for j in range(n-2,0,-1)]
    for a,b in zip(loop,loop[1:]+loop[:1]):faces.append((a,b,b+N,a+N))
    mesh(vs,faces,mat,bevel,soft)

def loft(rows,mat,bevel=.012,soft=False):
    n=len(rows[0]);N=n*len(rows)
    fs=[list(range(n)), list(reversed(range(N-n,N)))]
    for k in range(0,N-n,n):
        for j in range(n):
            a=k+j;b=k+(j+1)%n
            fs.append((a,b,b+n,a+n))
    mesh([v for row in rows for v in row],fs,mat,bevel,soft)
def trim(path,r,mat):
    """Sweep a seam with shared edges and a parallel-transported frame."""
    pts=[Vector(path[0])]
    for raw in path[1:]:
        if (Vector(raw)-pts[-1]).length>r*.58:
            pts.append(Vector(raw))
    if len(pts)<2:
        return
    rows=[]
    for i,p in enumerate(pts):
        axis=(pts[min(len(pts)-1,i+1)]-pts[max(i-1,0)]).normalized()
        if not i:
            u=axis.orthogonal().normalized()
        else:
            u=prev.rotation_difference(axis)@u
        v=axis.cross(u)
        rows.append([p+(u*cos(k*pi/5)+v*sin(k*pi/5))*r for k in range(10)])
        prev=axis
    loft(rows,mat,0,True)

def yz(s,x,points,width,mat,bevel=.015):
    poly([(x*s,y,z) for y,z in points],(s*width,0,0),mat,bevel)
def frontal(points,y,d,mat,bevel=.01):
    poly([(x,y,z) for x,z in points],(0,d,0),mat,bevel)
def screw(pos,axis,r):
    p=Vector(pos);a=Vector(axis).normalized()
    cyl(p-a*.022,p+a*.009,r,'gunmetal',24,.005)
    cyl(p+a*.008,p+a*.015,r*.72,'silver',6,.003)
    cyl(p+a*.012,p+a*.017,r*.36,'black',6,0)
def little_mark(s,x,y,z,color='dark'):
    for k,w in enumerate([.145,.092,.118]):
        box((s*x,y+w/2,z-.026*k),(.007,w,.012),color,.001)

stations=[(-1.94,.37,2.09,2.32),(-1.77,.68,2.03,2.62),(-1.47,.99,1.99,2.87),
          (-1.27,1.16,1.98,3.0),(-1.03,1.32,2.0,3.13),(-.69,1.47,2.045,3.25),
          (-.35,1.55,2.08,3.32),(.0,1.58,2.11,3.35),(.4,1.54,2.14,3.32),
          (.78,1.42,2.15,3.22),(1.13,1.20,2.12,3.00),(1.37,.90,2.08,2.74),
          (1.52,.56,2.06,2.49),(1.57,.32,2.045,2.37)]
def sample(y):
    return spline(stations,y)

def hood(s,y,t,offset=0):
    w,b,h=sample(y)
    a=t*pi/2
    return Vector((s*(.255+(w-.255)*sin(a)),y,b+(h-b)*cos(a)))+Vector((s*sin(a),0,cos(a)))*offset

def helmet(refined):
    for s,idx in [(-1,3),(1,4)]:
        part(idx,'Vulcan_Cowling')
        shell=lambda y,t,d=0:hood(s,y,t,d)
        ys=span(-1.94,-1.70,7)[:-1]+span(-1.70,-.88,24)[:-1]+span(-.88,1.335,48)[:-1]+span(1.335,1.57,12)
        ts=span(0,1,40)
        # The breech sits behind a slotted, rolled aperture through the cowling.
        aperture=(7,31,14,36,-1.29,.624,.309,.132,2.83,.103)
        sheet(shell,ys,ts,'white',lambda u,v,p:shell(u,v,-min(.067,(sample(u)[0]-.255)*.57))-p,.004,[aperture])
        badge(shell,-1.296,.622,.793,.401,'black',-.043,.16,.074,.065)
        badge(shell,-.661,.642,.454,.188,'gunmetal',.008,.028,.02,-.013)
        badge(shell,-.661,.642,.421,.17,'pearl',.015,.023,.015,-.013)
        for k in range(3):
            badge(shell,-.79+.095*k,.645,.043,.108,'black',.021,.02,.012,.11)
        for y in (-.815,.342):
            badge(shell,y,.945,.019,.109,'dark',.004,.004,.011,-.121)
        if refined:
            badge(shell,.508,.685,.151,.118,'pearl',.006,.04)
            badge(shell,.508,.685,.125,.095,'dark',.011,.041)
            screw(shell(.489,.677,.017),(s,.115,.62),.046)
            for k in range(4):
                badge(shell,.652,.68+.012*k,.10 if k!=1 else .064,.006,'gunmetal',.008,.002)
            for i in range(3):
                badge(shell,.58+i*.049,.815,.029,.049,'dark',.009,.004,angle=.219)
            badge(shell,.661,.842,.208,.01,'gunmetal',.008,.002)
            badge(shell,.957,.421,.139,.07,'pearl',.009,.018)
            for i in range(3):
                badge(shell,.934,.405+.013*i,.067,.006,'red',.012,.002)
        cyl((s*.284,-.18,3.28),(s*.445,-.18,3.28),.088,'gunmetal')
    for s,num in [(-1,9),(1,10)]:
        part(num,'Vulcan_Barrel')
        head_joints.key(s)
        x=s*.937
        cyl((x,-.88,2.49),(x,-1.414,2.49),.114,'brass',48,.008)
        # Turn the lip and the bore around a common axis. The black backstop
        # sits behind the bevel, so the cavity changes with the view direction.
        def sleeve(profile,material):
            n=48
            pts=[(x+r*cos(i*2*pi/n),y,2.49+r*sin(i*2*pi/n))
                 for y,r in profile for i in range(n)]
            quads=[]
            for j in range(len(profile)):
                for i in range(n):
                    a,b=j*n+i,j*n+(i+1)%n
                    quads.append((a,b,(b+n)%len(pts),(a+n)%len(pts)))
            mesh(pts,quads,material,0,True)
        sleeve([(-1.402,.112),(-1.536,.112),(-1.548,.108),(-1.552,.101),
                (-1.552,.084),(-1.546,.077),(-1.402,.077)],'gold')
        sleeve([(-1.414,.078),(-1.544,.078),(-1.539,.069),(-1.414,.069)],'gunmetal')
        cyl((x,-1.407,2.49),(x,-1.419,2.49),.079,'black',48,.001)
        for y in [-1.409,-1.432]:
            torus((x,y,2.49),(0,1,0),.112,.0035,'brass')


from hinges import JAW, CHEEK, NAPE, CROWN, FOREHEAD


def crown(refined):
    # Two removable cheeks flank the folded sensor. Separate the bearing
    # cheeks along the centreline so the stem can actually be sandwiched.
    arch=[(-1.49,2.562),(-1.371,3.071),(-1.151,3.361),(-.476,3.51),
          (.572,3.411),(1.373,2.931),(1.534,2.334),(1.447,2.017),
          (1.285,2.11),(1.189,2.697),(.512,3.171),(-.471,3.246),
          (-1.073,3.145),(-1.233,2.542)]
    for s in (-1,1):
        part(2,'Sensor_Chassis','A' if s>0 else 'A_R')
        yz(s,.158,arch,.118,'gunmetal',.016)
        yz(s,.0004,[(-1.444,2.557),(-1.391,2.933),(-1.21,2.95),
                     (-1.219,2.553)],.222,'gunmetal',.016)
        cyl((s*.12,-.457,3.317),(.38*s,-.457,3.317),.161,'dark')
        cyl((.375*s,-.457,3.317),(.407*s,-.457,3.317),.105,'gold')
        box((.41*s,-.457,3.317),(.009,.02,.154),'brass',.003,(-.52,0,0))
        box((s*.131,1.3,2.11),(.261,.35,.34),'black')
        cyl((s*.0005,*CROWN[1:]),(s*.386,*CROWN[1:]),.086,'steel',48,.005)
        # Captive hinge lug under the forward camera.
        cyl((s*.132,*FOREHEAD[1:]),(s*.329,*FOREHEAD[1:]),.083,'steel')
        for y,z in ((-.93,3.299),(.155,3.347),(.946,3.003)):
            cyl((s*.266,y,z),(s*.286,y,z),.059,'steel',20,.004)
            cyl((s*.280,y,z),(s*.291,y,z),.031,'black',8,.002)
    part(2,'Crown_Shell','B')
    # Continuous upper profile and a scalloped edge around the pivot.
    arc=[(-1.19,3.583),(-.46,3.695),(.20,3.688),(.72,3.56),(1.37,3.172),(1.68,2.815)]
    roof=[(y,spline(arc,y)[0]) for y in span(-1.19,1.68,55)]
    inner=[(y,z-.148) for y,z in reversed(roof)]
    yz(1,-.355,roof+inner,.71,'white',.009)
    for s in (-1,1):
        yz(s,.297,[(-1.378,2.964),(-1.19,3.548),(-.46,3.61),(.19,3.61),
                 (.72,3.511),(1.34,3.13),(1.66,2.792),(1.61,2.315),
                 (1.326,2.315),(.71,2.936),(.09,3.13),(-.29,3.137),
                 (-.282,3.376),(-.395,3.491),(-.568,3.491),(-.688,3.392),(-.81,3.172)],
             .058,'white',.008)
        # The entire white ridge lifts on the pair of rear lugs.
        rod((s*.33,1.488,2.497),(s*.33,*CROWN[1:]),.076,'white',.008,.157)
        cyl((s*.285,*CROWN[1:]),(s*.377,*CROWN[1:]),.124,'gunmetal',48,.007)
    yz(1,-.355,[(1.68,2.815),(1.61,2.315),(1.472,2.315),
                 (1.536,2.838),(1.625,2.856)],.71,'white',.011)
    def lid(x,y,d=0):
        return (x,y,spline(arc,y)[0]+d)
    box((0,1.655,2.604),(.569,.094,.346),'gunmetal',.039,(-.12,0,0))
    box((0,1.699,2.603),(.49,.055,.253),'crimson',.029,(-.12,0,0))
    for s in (-1,1):
        rot=(pi/2,0,s*pi/2)
        label('E.F.S.F.',(.358*s,.124,3.49),.183,'black',rot)
        label('SPACE FORCE',(.359*s,.12,3.39),.057,'dark',rot)
        little_mark(s,.357,-.926,3.46,'red')
        for y in (-.729,1.338):
            badge(lid,s*.149,y,.097,.238,'dark',.021,.016,.032)
            badge(lid,s*.149,y,.064,.183,'gunmetal',.026,.008,.011)
    if refined:
        badge(lid,0,.422,.44,.427,'gray',.008,.021,.02)
        badge(lid,0,.422,.424,.405,'pearl',.013,.014)
        for k in range(4):
            badge(lid,-.127+.084*k,.39,.041,.201,'gunmetal',.016,.009)
        for y in (.542,.564):
            badge(lid,0,y,.26,.009,'dark',.016,.002)
    part(2,'Forehead_Camera','C')
    # Retain the stock under the window for the neighbouring gauges.
    # helmet_clearance.camera finishes the movable cheek plates on the lugs.
    box((0,-1.632,2.695),(.519,.495,.246),'white',.035)
    yz(1,-.36,[(-1.642,2.769),(-1.512,3.496),(-1.219,3.58),(-1.078,2.94),(-1.28,2.70)],.72,'white',.036)
    def window(d,w,a,h,thick,mat,r):
        poly([(x,-1.59+.176*z-d,3.121+z) for x,z in
             [(-w,-h),(w,-h),(a,h),(-a,h)]],(0,thick,0),mat,r)
    window(.05,.311,.276,.309,.116,'dark',.033)
    window(.089,.268,.225,.261,.086,'black',.024)
    window(.105,.223,.181,.218,.057,'crimson',.017)
    # A02_C has a dark reveal followed by an inset red trapezoid, not
    # a single uniformly lit plate. Keep the draw angle of the return.
    window(.114,.204,.166,.201,.045,'crimson',.016)
    window(.118,.193,.154,.193,.05,'ruby',.019)
    window(.120,.176,.139,.176,.025,'red',.013)
    for s in [-1,1]:
        little_mark(s,.361,-1.473,3.38)
    label('CAUTION',(0,-1.352,3.552),.069,'red',(.26,0,0))
    part(26,'Mask_Spine')
    # This blank reserves insertion space before the front pads are
    # counterbored. Do not let a mating part grow into a weight pocket.
    # Finish the post and both keyed bearing ledges in mask_spine.py.
    box((0,-1.325,1.598),(.294,.31,2.242),'dark',.046)
    for i in range(6):
        box((0,-1.482,.765+.31*i),(.212,.032,.119),'black',.008)
    # Keep the hinge low, below the cooling vanes of the inner mask.
    _,y,z=JAW
    rod((0,-1.315,.61),JAW,.18,'dark',.021,.154)
    cyl((-.105,y,z),(.105,y,z),.096,'gunmetal',48,.008)
    cyl((-.219,y,z),(.219,y,z),.054,'steel',48,.003)
    from retainers import DESIGN
    centre = DESIGN['mask_spine']['axle_yz']
    cyl((-.191,*centre),(.191,*centre),.131,'gunmetal')
    cyl((-.21,*centre),(.21,*centre),.065,'steel')

def bottom(y):
    return spline([(-1.54,.095),(-1.15,.072),(-.48,.096),(.064,.112),(.45,.19),(1.028,.163),(1.398,.199)],y)[0]

def top(y):
    # Angled split line between the side armour and the upper rear band.
    return min(sample(y)[1]-.018, spline([(-1.54,2.09),(-.55,2.08),(-.125,2.11),
        (.031,1.937),(.31,1.828),(.89,1.81),(1.29,1.72),(1.398,1.602)],y)[0])

def flange(s,y,z,d=0):
    w=sample(y)[0]
    bow=.098*sin(pi*min(1,max(0,z/2.13)))
    taper=.032*(1-z/2.1)
    return Vector((s*(w+bow-taper+d),y,z))

def shell(refined):
    for s,l in ((1,'L'),(-1,'R')):
        part(1,'Side_Armor',l)
        # Rolled cheek armour wraps around the dark exhaust duct and meets the hatch.
        def wall(y,t):
            return flange(s,y,bottom(y)*(1-t)+top(y)*t)
        def inset(y,t,p):
            return (-s*.094,-.096*max(0,y-.12),0)
        side=lambda y,z,d=0:flange(s,y,z,d)
        ys=span(-.632,-.117,14)[:-1]+span(-.117,.316,14)[:-1]+span(.316,1.398,32)
        sheet(wall,ys,span(0,1,20),'white',inset,.014)
        # Dark gasket under the upper chamfer and at the stepped panel joint.
        trim([side(y,top(y),.002) for y in span(-.632,1.378,59)],.009,'dark')
        sheet(wall,span(-1.376,-1.13,10),span(0,1,18),'white',inset,.01)
        helmet_links.sleeve(s,side)
        # Cheek lip climbs up in two steps to meet the eye aperture.
        lip=[(.082,-1.535,.926),(.6,-1.558,.91),(1.207,-1.567,.889),
             (1.262,-1.533,.90),(1.406,-1.315,.96),(1.897,-1.305,.994),(1.961,-1.298,1.033)]
        def front(z,t):
            y,x=spline(lip,z)
            return Vector((s*(x+(1.273-x)*t+.021*sin(pi*t)),y+(-1.117-y)*t**1.31,z))
        zs=[]
        for a,b in zip(lip,lip[1:]):
            zs+=span(a[0],b[0],max(3,round((b[0]-a[0])/.055)))[:-1]
        sheet(front,zs+[lip[-1][0]],span(0,1,13),'white',lambda z,t,p:(-s*.085,.077,0),.002)
        def lip_face(z,t):
            y,x=spline(lip,z)
            return (s*(x-.035+.135*t),y-.038+.059*t,z)
        sheet(lip_face,span(.088,1.228,14),span(0,1,4),'pearl',(-s*.044,.147,0),.014)
        for z in (.446,1.081):
            p=front(z,.522)
            cyl(p+Vector((-.03*s,.03,0)),p+Vector((.012*s,-.014,0)),.024,'dark',14,.002)
        # Six tapered landing lips frame five actual exhaust slots. The blades
        # wrap the same convex hull as the two adjacent painted panels.
        sheet(lambda y,t:wall(y,t)-Vector((s*.095,0,0)),
              span(-1.145,-.609,18),span(0,1,15),'black',inset,.008)
        for i in range(6):
            mid=.226+i*.321
            half=.047 if i in (1,2,4) else .055
            def rib(u,v):
                y=-1.259+.65*u
                z=mid+v*half+.013*sin(pi*u)
                d=.014+.063*sin(pi*u)**.65+.041*(1-u)
                if i==2:d+=.073*(1-u)
                return side(y,z,d)
            sheet(rib,span(0,1,18),[-1,1],'white',(-s*.169,.001,0),.014)
            if i<5:
                for k in range(3):
                    y=-.87+.047*k
                    rod(side(y,mid+.045,-.083),side(y,mid+.254,-.082),.031,'gunmetal',.004)
        for i in (0,1):
            def lip_cap(y,t):
                lower=bottom(y) if i==0 else 1.821
                upper=.24 if i==0 else top(y)
                return side(y,lower+(upper-lower)*t)
            sheet(lip_cap,span(-1.143,-.615,16),[0,.33,.67,1],'white',(-s*.142,0,0),.012)
        # Flexible seal under the edge of the detachable side panel.
        for z in (.381,.723):
            badge(side,-.602,z,.038,.15,'gray',.005,.009)
        # Satin panel with fasteners and the L-shaped notch on its rear edge.
        def cover(t,v):
            y0=-.663
            y1=spline([(.19,-.28),(.386,-.157),(.897,-.126),(.995,.096),(1.735,.102),
                      (1.863,-.009),(1.985,-.182)],v)[0]
            return side(y0+(y1-y0)*t,v,.027)
        sheet(cover,span(0,1,15),span(.19,.91,18)[:-1]+span(.91,.966,6)[:-1]+span(.966,1.985,23), 'pearl',(-s*.089,0,0),.012)
        for z,y in [(.565,-.454),(1.566,-.346)]:
            badge(side,y,z,.232,.109,'gunmetal',.033,.045)
            screw(side(y-.058,z,.034),(s,-.16,.01),.051)
            if refined:
                for k,w in enumerate([.137,.112,.082,.042]):
                    badge(side,y+.018,z-.114-.021*k,w,.012,'dark',.032,.003)
        trim([side(spline([(.19,-.28),(.386,-.157),(.897,-.126),(.995,.096),(1.735,.102),
                       (1.863,-.009),(1.985,-.182)],z)[0],z,.027)
              for z in span(.19,.91,18)[:-1]+span(.91,.966,6)[:-1]+span(.966,1.985,23)],.006,'dark')
        badge(side,-.025,.94,.262,.074,'gunmetal',.003,.006)
        badge(side,.098,1.375,.022,.828,'gunmetal',.002,.002)
        if refined:
            for k in range(3):
                badge(side,.421,1.548-.02*k,.201-.024*k,.011,'gunmetal',.003,.003)
            badge(side,.251,1.54,.103,.103,'red',.004,.049)
            badge(side,.251,1.54,.061,.061,'white',.009,.029)
            badge(side,.996,.226,.031,.099,'black',.004,.006)
            for k in range(3):
                badge(side,.008+.057*k,.238,.043,.188-k*.054,'gunmetal',.006,.003,angle=.257)
    part(1,'Rear_Coronet','C')
    for s in (-1,1):
        def band(y,t):
            b=sample(y)[1]-.018
            a=top(y)+.012 if y<=1.398 else 1.609
            z=a+(b-a)*t
            return flange(s,y,z,.009)
        sheet(band,span(-.032,1.57,61),span(0,1,9),'white',(-s*.092,-.057,0),.009)
        if refined:
            # The marking follows the shell without a separate floating nameplate.
            def place(p):
                y=.539+p.x*s
                return flange(s,y,1.974+p.y,.014+p.z)
            label('RX-78-2',(0,0,0),.145,'dark',(0,0,0),.002,warp=place)
        box((s*.393,1.555,1.84),(.56,.15,.394),'white',.027)
    box((0,1.575,1.86),(.819,.169,.427),'white',.023)
    box((0,1.557,2.161),(.825,.128,.179),'dark',.018)
    for s in (-1,1):
        for i in range(3):
            w=.207-.066*i
            box((s*(.058+w*.5),1.661,1.956-.049*i),(w,.009,.031),'gunmetal',.003)
        box((s*.066,1.663,1.859),(.04,.01,.216),'gray',.003,(0,s*.22,0))
    part(1,'Rear_Hatch','D')
    # One wrap-around hatch with separate painted inserts and a central spine.
    def back(x,z,d=0):
        return Vector((x,1.652-.264*x*x+.048*sin(pi*(z-.174)/1.461)+d,z))
    sheet(lambda x,t:back(x,.178+(1.49-.045*abs(x))*t),
          span(-.952,.952,44),span(0,1,18),'white',(0,-.155,0),.017)
    # Central crosshead and hatch have different axes in the instructions.
    # The upper arms reach the crown. The lower boss receives the red ram.
    for s in (-1,1):
        rod((s*.54,1.37,.231),(s*.54,1.526,.394),.133,'dark',.01)
    for s in (-1,1):
        for yoff,mat,expand in [(.007,'gunmetal',.013),(.024,'pearl',0)]:
            def inset_panel(t,z):
                xmin=spline([(.284,.185),(.74,.184),(.775,.139),(1.178,.132),
                     (1.203,.189),(1.567,.194)],z)[0]
                chamfer=max(0,.368-z,z-1.467)
                xlo=xmin+.85*chamfer-expand
                xhi=.866-.77*chamfer+expand
                return back(s*(xlo+(xhi-xlo)*t),z,yoff)
            sheet(inset_panel,span(0,1,13),span(.284-expand,1.567+expand,58),
                  mat,(0,-.047,0),.007)
        for z in (.419,1.436):
            screw(back(.751*s,z,.023),(.42*s,1,0),.028)
        screw(back(.27*s,.438,.023),(.141*s,1,0),.024)
        if refined:
            def legend(p):
                return back(.451*s-p.x,1.368+p.y,.027+p.z)
            label('CAUTION',(0,0,0),.068,'dark',(0,0,0),.002,warp=legend)
            for i in range(6):
                badge(back,.452*s,1.302-i*.026,.280-.013*i,.012,'gray',.028,.003)
            for i in range(3):
                badge(back,.477*s,.394-.023*i,.217+.028*i,.013,'red',.029,.002)
            badge(back,.358*s,1.082,.015,.124,'dark',.028,.002)
            badge(back,.358*s,1.01,.047,.027,'dark',.028,.004)
        cyl((s*.541-.117,*NAPE[1:]),(s*.541+.117,*NAPE[1:]),.116,'dark',48,.009)
    badge(back,0,.916,.016,1.459,'gray',.004,.005)


    rear_carrier()
    for s,side in ((1,'L'),(-1,'R')):
        helmet_links.draw_arm(s,side)


def rear_carrier(fixture=False):
    part(1,'Rear_Carrier','Gauge' if fixture else 'Frame')
    box((0,1.454,1.386),(.77,.166,.672),'dark',.029)
    box((0,1.396,1.812),(.493,.156,.462),'gunmetal',.018)
    rod((0,1.487,1.286),(0,.186,1.244),.304,'gunmetal',.037)
    cyl((0,.186,.995),(0,.186,1.379),.257,'dark',32,.017)
    torus((0,.186,1.026),(0,0,1),.215,.04,'gunmetal')
    for s in (-1,1):
        box((s*.393,1.426,1.458),(.355,.182,.272),'gunmetal',.024)
        # The lateral journals were superseded by the centre spine. Only
        # the machining fixture keeps their envelope for earlier mates.
        if fixture:
            box((s*.306,1.44,.676),(.092,.15,1.027),'dark',.022)
            cyl((s*.258,*NAPE[1:]),(s*.423,*NAPE[1:]),.131,'dark',48,.009)
            cyl((s*.379,*NAPE[1:]),(s*.672,*NAPE[1:]),.069,'steel',48,.003)
            box((s*.315,1.39,.268),(.14,.128,.205),'dark',.012)
        helmet_links.carrier(s)


def yoke(fixture=False):
    part(21,'Mandible_Yoke','Gauge' if fixture else '')
    for s in (-1,1):
        # Recessed yoke avoids the visible heat exchangers on the inner jaw.
        x,y,z=CHEEK
        rod((0,-1.223,.57),(.522*s,-.722,.615),.115,'dark')
        if fixture:
            rod((.522*s,-.722,.615),(x*s,y,.771),.119,'dark')
        else:
            # Hook the thin bridge up, then out to the vertical journal.
            # The return passes between the F14 cheek and the side casing.
            profile=[(.477,.584),(.52,.553),(.573,.58),(.626,.69),
                     (.691,.705),(.771,.724),(.815,.733),(.812,.778),
                     (.746,.77),(.677,.765),(.601,.771),(.563,.741),(.508,.667)]
            poly([(s*u,-.734+.323*(u-.477),h) for u,h in profile],
                 (0,.083,0),'dark',.009)
        cyl((s*x,y,.713),(s*x,y,.829),.108,'gunmetal',44,.007)
        cyl((s*x,y,.771),(s*x,y,1.029),.060,'steel',44,.004)
    if not fixture:
        # This high register stands proud behind the A26 keyway.
        box((0,-1.114,.624),(.11,.103,.146),'dark',.009)


def face(fixture=False):
    if not fixture:
        yoke()
    sections=[(.248,.348,-1.732),(.455,.50,-1.864),(.865,.682,-2.094),
              (1.049,.735,-2.108),(1.244,.74,-2.079),(1.401,.704,-2.04)]
    def chin(u,z,d=0):
        w,y=spline(sections,z)
        x=w*u
        return Vector((x,y+w*(.43*abs(u)+.224*u*u)-d,z-.178*abs(x)-.029*max(0.,(z-1.21)/.191)))
    for s,num in [(-1,19),(1,20)]:
        part(num,'Cheek_Plate','Gauge' if fixture else '')
        def cheek(u,z):
            # Match the perimeter of the respirator before rolling into the side lip.
            x,y,h=chin(s,z)
            t=(z-.248)/1.153
            locations=[(0,x*s+.003,y+.037,h),(.43,.904-.052*t,y*.3-.983,h+.068*t-.018),
                       (1,.894+.086*t,-.845,.25+1.09*t)]
            x,y,h=spline(locations,u)
            if not fixture:
                # Carry the original double curvature into the lower arc,
                # stopping short of the landing of the forward helmet lip.
                a=max(0.,1.-t/.117)**2
                lip=spline([(0,0.),(1,.055),(2,.091),(4,.124),(5,.115),
                            (6,.075),(7,0.),(7.3,0.),(23,0.)],u*23)[0]
                # Ease into a rolled high shoulder, keep the rear section below the brow.
                crest=spline([(14,.896,-1.327,1.312),(15,.906,-1.279,1.315),
                              (16,.935,-1.196,1.546),(17,.994,-1.171,1.624),
                              (18,1.064,-1.142,1.641),(19,1.057,-1.110,1.590),
                              (20,1.017,-1.051,1.513),(21,.995,-1.001,1.483),
                              (22,.985,-.947,1.452),(23,.975,-.884,1.408)],u*23)
                h-=lip*a
                y+=.065*lip*a+.006*a*max(0.,1.-abs(u*23-7.75)/1.6)
                if u*23>15:
                    b=max(0.,1.-(1.-t)/.129)**1.50
                    x+=b*(crest[0]-x)
                    y+=b*(crest[1]-y)
                    h+=b*(crest[2]-h-(1.-t)*1.04)
            return (s*x,y,h)
        def backing(u,z,p):
            taper=max(0.,min(1.,(p[2]-1.314)/.148))
            end=max(0.,min(1.,(u-.87)/.11))*max(0.,1.-abs(p[2]-1.21)/.19)
            return (s*(-.072+.020*taper),.078-.064*taper-.018*end,0)
        columns=span(0,1,23) if fixture else span(0,15/23,15)[:-1]+span(15/23,1,24)
        sheet(cheek,columns,span(.248,1.401,26),'pearl',
              (-.072*s,.078,0) if fixture else backing,.009)
        if not fixture:
            box((s*.604,-1.408,.043),(.112,.066,.078),'pearl',.015)
        x,y,z=CHEEK
        cyl((x*s,y,.8304),(x*s,y,1.004),.102,'gray',48,.007)
        rod((s*.850,-.961,.91),(x*s,y,.91),.093,'gray',.013)
        rod((s*.76,-1.503,.268),(s*.839,-1.437,1.251),.048,'gray')
        for z in (.482,1.048):
            # Two locating tabs seated on the lip of the cheek plate.
            pt=Vector(cheek(.365,z))
            box(pt,(.045,.059,.035),'dark',.006)
    if fixture:
        return
    part(18,'Respirator')
    # A drawn mask with two through slots, an inset dark liner and brass vanes.
    zs=span(.248,.846,18)[:-1]+span(.846,1.004,6)[:-1]+span(1.004,1.183,6)[:-1]+span(1.183,1.401,7)
    openings=[(12,36,18,24,0,.922,.348,.041,6,0),(12,36,24,30,0,1.095,.348,.041,6,0)]
    def mask_wall(u,z,p):
        # A bevel on the inside clears the two cheeks through the closing arc.
        t=max(0.,min(1.,(abs(u)-.73)/.27))
        return (-.018*u*t,.085-.055*t,0)
    sheet(chin,span(-1,1,48),zs,'white',mask_wall,.002,openings)
    sheet(lambda x,z:chin(x,z,-.074),span(-.377,.377,18),span(.853,1.171,7),'black',(0,.061,0),.006)
    for s in (-1,1):
        trim([chin(s,z,.002) for z in span(.251,1.394,32)],.012,'dark')
    for i in range(-4,5):
        for z in (.922,1.095):
            x=i*.069
            rod(chin(x,z-.049,-.062),chin(x,z+.049,-.062),.017,'brass',.003)
    def jaw(z,w,y,rear):
        return [(-w*.78,y,z),(w*.78,y,z),(w,y+.088,z),(w*.84,rear,z),
                (-w*.84,rear,z),(-w,y+.088,z)]
    loft([jaw(.019,.125,-1.972,-1.528),jaw(.207,.225,-2.211,-1.513),
          jaw(.251,.224,-2.216,-1.52),jaw(.559,.156,-2.079,-1.729)],'red',.021)
    for s in [-1,1]:
        _,y,z=JAW
        rod((s*.157,-1.698,.216),(s*.157,y,z),.099,'crimson',.012)
        cyl((s*.1064,y,z),(s*.216,y,z),.094,'crimson',48,.007)
    part(17,'Optical_Visor')
    # The rear pin locks the mask onto #26 before the chin closes.
    box((0,-1.797,1.554),(.202,.25,.206),'visor_black',.022)
    cyl((0,-1.74,1.554),(0,-1.656,1.554),.080,'gunmetal',40,.005)
    def visor(x,z,d=0):
        return (x,-2.017+.619*abs(x)+d,z)
    for s in [-1,1]:
        skin([[visor(0,1.371),visor(.56*s,1.264),visor(s*1.06,1.44)],
              [visor(0,1.604),visor(.56*s,1.507),visor(s*1.06,1.711)]],'visor_red',(0,.148,0),.013)
        skin([[visor(0,1.576),visor(.501*s,1.485),visor(s*1.057,1.651)],
              [visor(0,1.849),visor(.501*s,1.934),visor(s*1.057,2.026)]],'visor_black',(0,.19,0),.017)
        for x in (.364,.718):
            rod(visor(s*x,1.384-min(.097,x*.182),-.006),visor(s*x,1.513,-.005),.013,'crimson',.001)
        outline=[(.152,1.727),(.566,1.656),(.819,1.728),(.835,1.887),(.158,1.792)]
        poly([visor(x*s,z,-.023) for x,z in outline],(0,.073,0),'black',.013)
        poly([visor((.5+(x-.5)*.962)*s,z,-.039) for x,z in outline],(0,.057,0),'amber',.013)
    for s,l in [(-1,'R'),(1,'L')]:
        part(6,'Reflector_Foil',l)
        poly([visor(x*s,z,.186) for x,z in outline],(0,.010,0),'silver',.001)
    part(22,'Brow_Bridge')
    box((0,-1.594,2.26),(1.17,.381,.296),'dark',.033)
    for s in (-1,1):
        # The legs pass astride the visor when the bridge enters from the front.
        rod((s*.457,-1.688,2.256),(s*1.128,-1.094,2.243),.244,'gunmetal')
        rod((s*1.128,-1.094,2.239),(s*1.142,-1.136,1.681),.132,'dark')
        cyl((s*1.145,-1.136,1.773),(s*1.236,-1.136,1.773),.053,'gunmetal',28,.006)
        rod((s*.672,-.932,2.314),(s*.89,-1.347,2.217),.147,'dark')
        head_joints.port(s)

def crest(refined):
    part(12,'Antenna_Key')
    # The fork enters from above, then slides under the double hinge with the crest.
    box((0,-1.743,2.195),(.468,.154,.153),'gunmetal',.016)
    box((0,-1.727,2.257),(.131,.182,.094),'dark',.009)
    for s in (-1,1):
        box((s*.189,-1.659,2.191),(.108,.324,.105),'dark',.009)
    part(13,'Visor_Brim')
    for s in (-1,1):
        # Soft brow crown with a sharp central ridge and raised trailing edge.
        profiles=[
            [(0,-2.274,1.754),(.33,-2.164,1.819),(.742,-1.843,1.906),(1.088,-1.356,1.948)],
            [(0,-2.222,2.108),(.33,-2.076,2.122),(.742,-1.796,2.087),(1.088,-1.341,2.018)],
            [(0,-1.996,2.408),(.33,-1.928,2.335),(.742,-1.682,2.223),(1.088,-1.323,2.11)]]
        def arch(t,v):
            pts=[]
            for i,r in enumerate(profiles):
                x=t*r[-1][0]
                pts.append((i,x*s,*spline(r,x)))
            return Vector(spline(pts,v))
        sheet(arch,span(0,1,32),span(0,2,12),'white',lambda t,v,p:(0,.181-.060*t*t,.002),.006)
        # The trim follows the arch until the side cowl crosses it.
        edge=[]
        for t in span(.27,.995,48):
            low,high=0,2
            for _ in range(13):
                x,y,z=arch(t,(low+high)*.5)
                w,b,h=sample(y)
                inside=(max(0,abs(x)-.255)/(w-.255))**2+((z-b)/(h-b))**2<=1
                if inside and z>=b and y>=stations[0][0]:
                    high=(low+high)*.5
                else:
                    low=(low+high)*.5
            edge.append(arch(t,low))
        trim(edge,.009,'dark')
    # Receiver runs behind the brow. Two cheeks rise either side of the key.
    box((0,-1.816,2.153),(.642,.451,.233),'white',.023)
    part(14,'Crest_Keystone')
    front=[(0,1.988),(.346,2.31),(.243,2.742),(-.243,2.742),(-.346,2.31)]
    poly([(x,-2.457+.247*(z-2),z) for x,z in front],(0,.415,0),'red',.026)
    if refined:
        label('E.F.S.F.',(0,-2.359,2.428),.124,'pearl',(pi/2-.24,0,0))
        label('SPACE FORCE',(0,-2.373,2.357),.051,'pearl',(pi/2-.24,0,0))
        cyl((0,-2.442,2.181),(0,-2.395,2.181),.026,'crimson')
    for s,num in [(-1,15),(1,16)]:
        part(num,'V_Fin')
        def blade(x,y,z,w,d):
            p=Vector((s*x,y,z))
            u=Vector((-.571*s,0,.821))*w
            v=Vector((0,d,0))
            return [p-u*.93+v*.68,p-u-v*.53,p-v,p+u-v*.54,p+u*.97+v*.73,p+v]
        loft([blade(.187,-2.074,2.366,.143,.145),blade(.644,-2.049,2.697,.155,.12),
              blade(.662,-2.049,2.703,.15,.115)],'white',.009)
        loft([blade(.646,-2.049,2.697,.135,.102),blade(.704,-2.046,2.737,.131,.1),
             blade(2.264,-1.979,4.036,.012,.011)],'white',.004)
        rod((.293*s,-2.156,2.571),(.571*s,-2.119,2.771),.035,'steel',.005)

def build(refined=True):
    shell(refined)
    crown(refined)
    face()
    helmet(refined)
    crest(refined)
