"""RX-78-2 helmet. Longitudinal stations trace the shell and the face plates."""
from geometry import *
from math import sqrt,atan2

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
def yz(s,x,points,width,mat,bevel=.015):
    poly([(x*s,y,z) for y,z in points],(s*width,0,0),mat,bevel)
def frontal(points,y,d,mat,bevel=.01):
    poly([(x,y,z) for x,z in points],(0,d,0),mat,bevel)
def screw(pos,axis,r):
    p=Vector(pos);a=Vector(axis).normalized()
    cyl(p-a*.022,p+a*.009,r,'gunmetal',24,.005)
    cyl(p+a*.008,p+a*.015,r*.72,'silver',6,.003)
    cyl(p+a*.015,p+a*.017,r*.36,'black',6,0)
def little_mark(s,x,y,z,color='dark'):
    for k,w in enumerate([.145,.092,.118]):
        box((s*x,y+w/2,z-.026*k),(.007,w,.012),color,.001)

stations=[(-1.94,.37,2.09,2.32),(-1.77,.68,2.03,2.62),(-1.47,.99,1.99,2.87),
          (-1.27,1.16,1.98,3.0),(-1.03,1.32,2.0,3.13),(-.69,1.47,2.045,3.25),
          (-.35,1.55,2.08,3.32),(.0,1.58,2.11,3.35),(.4,1.54,2.14,3.32),
          (.78,1.42,2.15,3.22),(1.13,1.20,2.12,3.00),(1.37,.90,2.08,2.74),
          (1.52,.56,2.06,2.49),(1.57,.32,2.045,2.37)]
def sample(y):
    for a,b in zip(stations,stations[1:]):
        if a[0]<=y<=b[0]:
            f=(y-a[0])/(b[0]-a[0])
            return [(1-f)*aa+f*bb for aa,bb in zip(a[1:],b[1:])]
    return stations[-1][1:]
def hood(s,y,t):
    w,b,h=sample(y)
    return (s*(.255+(w-.255)*sin(t*pi/2)),y,b+(h-b)*cos(t*pi/2))

def helmet(refined):
    for s,idx in [(-1,3),(1,4)]:
        part(idx,'Vulcan_Cowling')
        skin([[hood(s,y,k/16) for k in range(17)] for y,*_ in stations],
             'white',lambda v:(-.076*s*(abs(v.x)-.24),0,-.078*max(.08,v.z-2)),.009,True)
        # Recess and heat shield for the barrel.
        base=Vector((s*.927,-1.318,2.476))
        axis=Vector((s*.602,-.673,.43)).normalized()
        def escutcheon(p,axis,rx,ry,d,mat):
            u=Vector((s*.76,.67,.0)).normalized()
            v=axis.cross(u).normalized()
            ring=[p+rx*cos(i*pi/20)*u+ry*sin(i*pi/20)*v for i in range(40)]
            poly(ring,-d*axis,mat,.01)
        escutcheon(base+axis*.066,axis,.433,.185,.125,'pearl')
        escutcheon(base+axis*.072,axis,.407,.155,.05,'black')
        # Twin flush service covers and louvers.
        for width,height,f,mat in [(.48,.286,.0,'gunmetal'),(.435,.25,.022,'pearl')]:
            box((s*(1.398+f),-.577,2.61+f*.66),(.08,width,height),mat,.028,(0,-s*.55,-s*.25))
        for k in range(3):
            box((s*(1.435+.025*k),-.731+.097*k,2.66),(.039,.042,.185),'black',.014,(0,-s*.55,-s*.25))
        for y in (-.82,.315):
            line([hood(s,y,t) for t in (.88,.94,1)],.013,'dark')
        if refined:
            screw(hood(s,.41,.69),(s,.05,.5),.054)
            little_mark(s,1.529,.13,2.39)
            for i in range(3):
                box((s*(1.438-i*.017),.66+i*.057,2.36),(.032,.027,.092),'dark',.001,(.4,-s*.22,s*.31))
        cyl((s*.284,-.18,3.28),(s*.485,-.18,3.28),.108,'gunmetal')
    for s,num in [(-1,9),(1,10)]:
        part(num,'Vulcan_Barrel')
        cyl((.36*s,-.952,2.493),(.946*s,-.952,2.493),.075,'gunmetal')
        cyl((.94*s,-.88,2.49),(.94*s,-1.684,2.49),.122,'brass',40,.012)
        cyl((.94*s,-1.55,2.49),(.94*s,-1.702,2.49),.114,'gold',40,.009)
        torus((s*.94,-1.702,2.49),(0,1,0),.092,.014,'gold')
        cyl((s*.94,-1.702,2.49),(s*.94,-1.705,2.49),.082,'black',32,0)
        for y in [-1.60,-1.63]:
            torus((s*.94,y,2.49),(0,1,0),.115,.004,'brass')

def crown(refined):
    part(2,'Sensor_Chassis','A')
    outline=[(-1.51,2.53),(-1.34,3.43),(-.46,3.58),(.57,3.52),(1.41,2.99),(1.57,2.38),(1.39,2.15),(.41,2.84),(-.62,2.85)]
    yz(1,-.29,outline,.58,'gunmetal',.04)
    for s in (-1,1):
        cyl((0,-.457,3.317),(.38*s,-.457,3.317),.161,'dark')
        cyl((.375*s,-.457,3.317),(.407*s,-.457,3.317),.105,'gold')
        box((.41*s,-.457,3.317),(.009,.02,.154),'brass',.003,(-.52,0,0))
    box((0,1.3,2.11),(.5,.35,.34),'black')
    cyl((-.38,1.41,2.07),(.38,1.41,2.07),.086,'steel')
    part(2,'Crown_Shell','B')
    yz(1,-.355,[(-1.38,2.96),(-1.19,3.583),(-.46,3.695),(.20,3.695),(.72,3.592),
        (1.391,3.172),(1.68,2.815),(1.61,2.315),(1.326,2.315),(.71,2.936),
        (.09,3.13),(-.29,3.137),(-.312,3.35),(-.39,3.45),(-.51,3.45),(-.61,3.36),(-.62,3.11)],.71,'white',.032)
    box((0,1.655,2.604),(.569,.094,.346),'gunmetal',.039,(-.12,0,0))
    box((0,1.699,2.603),(.49,.055,.253),'crimson',.029,(-.12,0,0))
    for s in (-1,1):
        rot=(pi/2,0,s*pi/2)
        label('E.F.S.F.',(.358*s,.124,3.42),.20,'black',rot)
        label('SPACE FORCE',(.359*s,.12,3.276),.067,'dark',rot)
        little_mark(s,.357,-.926,3.46,'red')
        box((s*.149,-.682,3.678),(.105,.29,.035),'dark',.012,(.15,0,0))
        box((s*.149,1.37,3.19),(.076,.224,.038),'gunmetal',.01,(-.615,0,0))
    if refined:
        box((0,.393,3.666),(.42,.454,.027),'pearl',.01,(-.19,0,0))
        for k in range(4): box((-.127+.08*k,.362,3.686),(.041,.201,.009),'steel',.002,(-.19,0,0))
    part(2,'Forehead_Camera','C')
    yz(1,-.36,[(-1.642,2.769),(-1.512,3.496),(-1.219,3.58),(-1.078,2.94),(-1.28,2.70)],.72,'white',.036)
    box((0,-1.585,3.119),(.60,.098,.617),'dark',.043,(-.17,0,0))
    box((0,-1.635,3.118),(.495,.088,.487),'black',.028,(-.17,0,0))
    box((0,-1.68,3.12),(.393,.087,.403),'crimson',.022,(-.17,0,0))
    box((0,-1.72,3.12),(.33,.028,.349),'lens',.021,(-.17,0,0))
    for s in [-1,1]:
        little_mark(s,.364,-1.473,3.38)
    label('CAUTION',(0,-1.352,3.552),.069,'red',(.26,0,0))
    part(26,'Mask_Spine')
    box((0,-1.325,1.598),(.294,.31,2.242),'dark',.046)
    for i in range(6):
        box((0,-1.482,.765+.31*i),(.212,.032,.119),'black',.008)
    for z in (.478,2.613):
        cyl((-.191,-1.319,z),(.191,-1.319,z),.131,'gunmetal')
        cyl((-.21,-1.319,z),(.21,-1.319,z),.065,'steel')

def shell(refined):
    # Hinged rear shell, visor walls, and inset exhaust banks.
    for s,l in ((1,'L'),(-1,'R')):
        part(1,'Side_Armor',l)
        rows=[]
        for y in [-1.32,-1.22,-1.03,-.86,-.69,-.35,0,.4,.78,1.13,1.37,1.52,1.57]:
            w,b,h=sample(y)
            lower=.076+max(0,y-.1)*.066
            top=b-.02-max(0,y-.08)*.34
            rows.append([(s*(w+.036*sin(pi*t)-.016*t),y,lower+(top-lower)*t) for t in (0,.2,.5,.8,1)])
        skin(rows,'white',lambda v:(-.121*s,-.088*max(0,v.y),0),.016,True)
        # Reinforcing rails inside both shell halves.
        for z in (.28,1.33):
            rod((s*1.2,-.61,z),(s*1.223,.69,z),.137,'dark')
            rod((s*1.223,.69,z),(s*.67,1.27,z),.137,'gunmetal')
            cyl((s*1.185,.68,z-.118),(s*1.185,.68,z+.118),.11,'steel')
        # Detached front return of each cheek guard.
        yz(s,.908,[(-1.485,.079),(-1.54,1.206),(-1.306,1.413),(-1.306,1.952),
                   (-.904,1.951),(-.89,.076)],.235,'white',.033)
        yz(s,1.1,[(-1.50,.074),(-1.558,1.23),(-1.413,1.265),(-1.377,.078)],.097,'pearl',.017)
        # Black recessed louvers with raised thermal fins.
        yz(s,1.336,[(-1.107,.233),(-1.109,1.827),(-.741,1.925),(-.556,1.77),(-.555,.284)],.167,'black',.024)
        yz(s,1.485,[(-.749,.292),(-.703,1.905),(-.483,1.859),(-.16,1.66),(-.124,.346)],.126,'pearl',.034)
        for i in range(6):
            z=.264+i*.305
            yy=-1.153+.034*abs(i-2)
            poly([(s*x,y,z) for x,y in [(1.205,yy+.084),(1.35,yy-.038),(1.586,yy+.028),(1.634,-.684),(1.55,-.632),(1.328,-.68)]],
                (0,.01,.077),'white',.018)
            if i<5:box((1.503*s,-.857,z+.18),(.021,.174,.046),'gunmetal',.003)
        for z in (.435,1.599):
            screw((s*1.608,-.446,z),(s,0,0),.061)
            if refined:little_mark(s,1.615,-.515,z-.108)
        for z in (.348,1.033):
            box((s*1.222,-1.261,z),(.039,.09,.024),'dark',.006,(0,0,-s*.549))
        if refined:
            box((s*1.583,.322,1.59),(.016,.328,.013),'gray',.004,(0,0,s*.134))
            little_mark(s,1.587,.168,1.532)
            cyl((s*1.557,.113,1.587),(s*1.619,.113,1.587),.049,'red')
            cyl((s*1.617,.113,1.587),(s*1.621,.113,1.587),.03,'white')
            line([(s*(sample(y)[0]+.013),y,z) for y,z in ((.595,.124),(.595,.26),(.695,.347),(.695,.667))],.012,'gray')
        # Removable gasket above the hatch.
    part(1,'Rear_Coronet','C')
    for s in (-1,1):
        rows=[]
        for y in [.058,.4,.78,1.13,1.37,1.52,1.57]:
            w,b,h=sample(y)
            rows.append([(s*(w-.002),y,b-.025),(s*(w+.029),y,b-.006-max(0,y-.08)*.34)])
        skin(rows,'white',(-s*.094,-.036,0),.012,True)
        if refined:
            box((s*1.485,.615,2.023),(.069,.512,.163),'white',.013,(0,0,s*.305))
            label('RX-78-2',(s*1.52,.626,2.023),.111,'dark',(pi/2,0,s*1.876))
        box((s*.378,1.563,1.874),(.49,.115,.46),'white',.028)
    box((0,1.581,1.896),(.752,.158,.463),'white',.022)
    box((0,1.576,2.157),(.766,.093,.174),'dark',.015)
    label('E.F.S.F.',(0,1.663,1.904),.107,'dark',(pi/2,0,pi))
    part(1,'Rear_Hatch','D')
    box((0,1.478,.949),(1.747,.264,1.51),'white',.085)
    box((0,1.277,1.268),(1.624,.225,.909),'dark',.035)
    for s in (-1,1):
        box((s*.504,1.594,.93),(.738,.135,1.355),'pearl',.049,(0,0,-.089*s))
        box((s*.504,1.588,.933),(.76,.115,1.385),'gunmetal',.033,(0,0,-.089*s))
        for z in (.388,1.475):
            screw((s*.744,1.642,z),(0,1,0),.036)
        if refined:
            label('CAUTION',(s*.414,1.671,1.392),.073,'dark',(pi/2,0,pi-.089*s))
            for i in range(5): box((s*.396,1.672,1.318-i*.028),(.29-i*.024,.007,.011),'gray',.001,(0,0,-.089*s))
            label('KEEP CLEAR',(s*.462,1.668,.411),.067,'red',(pi/2,0,pi-.089*s))
    box((0,1.625,.932),(.227,.107,1.431),'white',.02)
    for x in (-.54,.54):cyl((x-.126,1.33,.223),(x+.126,1.33,.223),.116,'dark')

def face(combined):
    part(21,'Mandible_Yoke')
    for s in (-1,1):
        rod((0,-1.247,.786),(.639*s,-.945,.885),.149,'dark')
        cyl((s*.639,-.945,.767),(s*.639,-.945,1.037),.105,'gunmetal')
    for s,num in [(-1,19),(1,20)]:
        part(num,'Cheek_Plate')
        skin([[(s*.36,-1.47,.23),(s*.638,-1.492,1.302)],
            [(s*.682,-1.288,.221),(s*.935,-1.249,1.398)],
            [(s*.885,-.85,.276),(s*.973,-.828,1.315)]],'pearl',(-.082*s,0,0),.012)
        cyl((.614*s,-.94,.89),(.863*s,-.94,.89),.102,'gray')
    part(18,'Respirator')
    # Two actual open notches in a creased, tapering respirator.
    def chin(x,z):
        return (x,-2.092+.629*abs(x)+.57*max(0,.972-z)+.11*max(0,z-1.11),z-.184*abs(x))
    for s in [-1,1]:
        for lo,hi in [(.266,.894),(.966,1.067),(1.14,1.389)]:
            skin([[chin(s*x,z) for x in (0,.254)] for z in (lo,hi)],'white',(0,.107,0),.012)
        for lo,hi in [(.894,.966),(1.067,1.14)]:
            skin([[Vector(chin(s*x,z))+Vector((0,.044,0)) for x in (0,.267)] for z in (lo-.02,hi+.02)],'black',(0,.102,0),.006)
            for k in range(3):
                x=s*(.103+k*.043)
                rod(Vector(chin(x,lo))+Vector((0,.042,0)),Vector(chin(x,hi))+Vector((0,.042,0)),.014,'brass',.001)
        skin([[chin(s*x,z) for x in (.254,w)] for z,w in [(.266,.382),(.497,.547),(.899,.71),(1.184,.747),(1.389,.712)]],
             'white',(0,.099,0),.011)
    loft([[(-w,y,z),(w,y,z),(w*.92,back,z),(-w*.92,back,z)] for w,y,z,back in [
        (.122,-1.962,.019,-1.547),(.233,-2.203,.226,-1.508),(.166,-2.059,.542,-1.717)]],'red',.027)
    for s in [-1,1]:
        rod((s*.14,-1.675,.249),(s*.14,-1.344,.502),.136,'crimson')
    part(17,'Optical_Visor')
    def visor(x,z,d=0):
        return (x,-2.017+.619*abs(x)+d,z)
    for s in [-1,1]:
        skin([[visor(0,1.371),visor(.56*s,1.264),visor(s*1.06,1.44)],
              [visor(0,1.604),visor(.56*s,1.507),visor(s*1.06,1.711)]],'visor_red',(0,.148,0),.013)
        skin([[visor(0,1.576),visor(.501*s,1.485),visor(s*1.057,1.651)],
              [visor(0,2.011),visor(.501*s,2.164),visor(s*1.057,2.136)]],'visor_black',(0,.19,0),.017)
        for x in (.364,.718):
            rod(visor(s*x,1.384-min(.097,x*.182),-.006),visor(s*x,1.513,-.005),.013,'crimson',.001)
        outline=[(.143,1.712),(.566,1.595),(.829,1.701),(.85,1.905),(.158,1.799)]
        poly([visor(x*s,z,-.05) for x,z in outline],(0,.073,0),'amber',.019)
    for s,l in [(-1,'R'),(1,'L')]:
        part(6,'Reflector_Foil',l)
        poly([visor(x*s,z,.021) for x,z in outline],(0,.008,0),'silver',.001)
    if not combined:
        part(22,'Brow_Bridge')
        box((0,-1.594,2.18),(1.17,.381,.454),'dark',.043)
        for s in (-1,1):
            rod((s*.457,-1.688,2.194),(s*1.035,-1.144,2.159),.276,'gunmetal')
            rod((s*1.035,-1.144,2.159),(s*1.061,-1.187,1.663),.148,'dark')
            cyl((s*.93,-1.171,2.433),(s*.93,-.782,2.433),.172,'dark')

def crest(combined,refined):
    part(12,'Antenna_Key')
    box((0,-1.799,2.299),(.468,.187,.172),'gunmetal')
    for s in (-1,1):
        box((s*.189,-1.904,2.314),(.12,.623,.118),'dark')
    part(13,'Visor_Brim')
    for s in (-1,1):
        skin([[(s*x,y,z) for x,y,z in row] for row in [
           [(0,-2.274,1.766),(.33,-2.164,1.826),(.742,-1.843,1.917),(1.116,-1.356,1.966)],
           [(0,-2.222,2.108),(.33,-2.076,2.122),(.742,-1.796,2.087),(1.078,-1.341,2.018)],
           [(0,-1.996,2.408),(.33,-1.928,2.335),(.742,-1.682,2.223),(.972,-1.323,2.059)]]],
           'white',(0,.195,.018),.012)
        line([(s*.314,-1.953,2.346),(s*.601,-1.854,2.283),(s*.805,-1.676,2.191),(s*1.097,-1.369,1.983)],.01,'dark')
    box((0,-1.7,2.524),(.534,.475,.459),'white',.047)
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
        rod((.242*s,-2.154,2.463),(.602*s,-2.132,2.718),.041,'steel',.004)

def build(combined=False,refined=True):
    shell(refined)
    if not combined:
        rod((0,1.287,1.288),(0,.105,1.247),.374,'gunmetal',.044)
        cyl((0,.105,1.034),(0,.105,1.372),.269,'dark',24)
        torus((0,.105,1.014),(0,0,1),.203,.041,'gunmetal')
    crown(refined)
    face(combined)
    helmet(refined)
    crest(combined,refined)
