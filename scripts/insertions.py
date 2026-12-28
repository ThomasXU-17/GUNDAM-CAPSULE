"""Assembly and removal strokes for the cross-checked socket guide cuts."""
import numpy as np
import placements


def straight_samples(mode,g):
    """Linear withdrawals, specified with the already present subassemblies."""
    from assembly_review import Hinge
    def parts(s):
        return {dict(A='Armor_',C='Cockpit_',F='Frame_')[k[0]]+k[1:] for k in s.split()}
    Z=(0,0,1)
    fwd=(0,-1,0); down=(0,0,-1)
    h=placements.head(mode)[:3,:3] if mode!='Cockpit' else np.eye(3)
    front=-h[:,1]
    back=h[:,1]
    if mode=='Cockpit':
        op=Hinge((0,-.246,3.981),sign=-1)
        yield 'C02','console out',parts('C02_B C02_G C09'),g['C01'],fwd,1.25,(('Cockpit_02_E',),op,90.)
        yield 'C06','belly plate',g['C06']-g['C05'],g['C05'],down,1.,None
        brace=parts('C08 C26 C28')
        yield 'C05','rear bulkhead',parts('C10'),parts('C14'),(0,2**-.5,2**-.5),1.,None
        yield 'C05','capture pipe',parts('C10 C14'),brace|g['C03'],(-1,0,0),.99,None
        for s,am,side in ((1,'C07','L'),(-1,'C08','R')):
            yield 'C09','intake '+side,g[am],g['C06'],(s,0,0),1.,None
        for k in ['C11','C12','C13_L','C13_R','C19']:
            yield 'C10','plinth '+k,parts(k),g['C10']-parts(k),Z,.55,None
    if mode=='Armor':
        yield 'A02','rear band',parts('A01_C'),g['A02']-parts('A01_C A01_D'),back,1.1,None
        for k in ['A15','A16']:
            yield 'A08','fin '+k,parts(k),g['A08']-parts(k),back,.48,None
        yield 'A13','grill',parts('A28 A34'),g['A12'],Z,.50,None
    if mode=='Combined':
        yield 'M24','top sensor',parts('F13'),parts('A02_A A26'),(-1,0,0),.96,None
        yield 'M07','console out',parts('C02_B C02_G C09'),parts('C02_A C02_H C02_F'),fwd,1.25,None
        for k in ['C13_L','C13_R','C19']:
            yield 'M05','plinth '+k,parts(k),g['M05']-parts(k),Z,.55,None
        yield 'M12','deck out',parts('A23'),g['M11'],(0,-1,.15),2.30,None
        for s,ids in [(1,'C26 C28 C30'),(-1,'C25 C27 C29')]:
            yield 'M11','lattice '+str(s),parts(ids),g['M09'],(s,0,0),1.,None
        for k in ['A15','A16']:
            yield 'M34','fin '+k,parts(k),parts('A14 A15 A16')-parts(k),back,.48,None
    if mode in ('Frame','Combined'):
        solo=mode=='Frame'
        if solo:
            yield 'F08','top sensor',parts('F13'),parts('F07 F07_Rim F14'),(1,0,0),1.21,None
            yield 'F08','face seat',parts('F14'),parts('F07 F07_Rim'),(1,0,0),1.21,None
        cell=parts('F13 F14') if solo else g['M27']
        crest=g['F07' if solo else 'M28']
        yield 'F08' if solo else 'M29','inner crest',crest,cell|parts('F07 F07_Rim' if solo else 'F08 F08_Rim'),front,1.25,None
        for k in ('F10','F11'):
            step='F07' if solo else 'M28'
            yield step,k+' blade',parts(k),g[step]-parts(k),-placements.frame(mode)['Frame_09'][:3,1],.48,None
        step='F09' if solo else 'M29'
        yield step,'visor',parts('F12'),g[step]-parts('F12'),front,1.22,None
        step='F10' if solo else 'M31'
        for k in ['F04','F05']:
            yield step,'rear '+k,parts(k),g[step]-parts(k+' A01_C'),back,.8,None
        if solo:yield 'F11','rear lid',parts('F02'),g['F10'],back,.85,None
    if mode in ('Armor','Combined'):
        solo=mode=='Armor'
        yield 'A04' if solo else 'M27','eye foils',parts('A06_L A06_R'),parts('A17'),back,.45,None
        for s,side,bar in [(1,'L','A25'),(-1,'R','A24')]:
            st='A12' if solo else 'M04'
            k='A08_'+side
            yield st,'ear '+k,parts(k),g[st]-parts(k),(s,0,0),.8,None
            yield st,'bar '+bar,parts(bar),g[st]-parts(k+' '+bar),(s,0,0),.8,None


def manual_routes(mode,g,arc,samples):
    """Subassembly motions. Positive offsets always measure displacement from home."""
    import math
    from assembly_review import Hinge, Slide, Joint
    from hinges import JAW,CHEEK,CROWN,RAM,RAM_FOLD
    def parts(s):
        return {dict(A='Armor_',C='Cockpit_',F='Frame_')[k[0]]+k[1:] for k in s.split()}
    def line(step,name,moving,fixed,op,length):
        return step,name,'BU',moving,fixed,sorted(set(samples(length))|{length}),op
    def swivel(step,name,moving,fixed,op,angle):
        return step,name,'deg',moving,fixed,sorted({x for x in arc if x<=angle}|
                             set(range(91,int(angle)+1))|{angle}),op
    if mode=='Cockpit':
        return
    combined=mode=='Combined'
    head=placements.head(mode)
    def along(axis,sign=1,**kwargs):
        return Slide(tuple(sign*head[:3,axis]),**kwargs)
    def pivot(point,axis,sign):
        return Joint(tuple(placements.point(head,point)),tuple(sign*head[:3,axis]))
    if mode in ('Frame','Combined'):
        # In the helmet the vertical stroke is tested while the two
        # cheek webs are held together, before inserting the white roof.
        sensor=parts('F13')
        step='M24' if combined else 'F11'
        rest=g[step]-sensor-(parts('A02_B A02_C') if combined else set())
        yield line(step,'sensor rise',sensor,rest,along(2),
                   placements.MECHANISMS['sensor_slide'][mode]['lift'])
    if mode in ('Armor','Combined'):
        step='M02' if combined else 'A10'
        ram=parts('A11_Ram')
        lower=parts('A11')
        deployed=placements.armor('Armor_11_Ram','Support',mode)
        delta=math.degrees(math.atan2(deployed[2,1],deployed[1,1]))
        axle=tuple(placements.point(deployed,RAM))
        op=Hinge(axle,sign=-1)
        amount=RAM_FOLD+delta
        yield swivel(step,'fold ram',ram,lower,op,amount)
        yield line(step,'lift folded ram',ram,lower,Slide((0,0,1),(op,amount)),1.5)
        if not combined:
            # Freehand placement. The tab must remain shallow while the nose
            # descends. Turning in the bottom of the slot fouls the wedge.
            depth,tilt=.16,8.
            rail=Slide((0.,-1.,.13))
            staged=((('Armor_23',),rail,depth),)
            level=Joint((0.,-.055-depth,.436+.13*depth),(-1.,0.,0.),setup=staged)
            feed=Slide(rail.direction,initial=(level,tilt),setup=staged)
            yield line('A11','feed deck tab',parts('A23'),g['A10'],feed,.82-depth)
            yield swivel('A11','level deck',parts('A23'),g['A10'],level,tilt)
            yield line('A11','cradle',parts('A23'),g['A10'],rail,depth)
        else:
            # M03: the two cross pins are wider than the gap at rest.
            # Spread both sides before seating the ram on its slanted axis.
            from actuators import LINK_ANGLE,ARM_PULL
            setup=[]
            for s,side in placements.SIDES:
                arm=parts('F03_C' if s>0 else 'F03_B')
                link=parts('F03_Link_'+side)
                pair=arm|link
                side_motion=Slide((s,0,0))
                base=placements.frame(mode)[next(iter(arm))]
                foot=tuple(placements.point(base,(s*.56,-1.019,.549)))
                raised=((tuple(link),Hinge(foot,sign=-1),LINK_ANGLE),)
                assembly=(tuple(sorted(pair)),side_motion,ARM_PULL)
                setup.extend([*raised,assembly])
                yield line('M01','park arm '+side,pair,g['M01']-pair,
                           Slide(side_motion.direction,setup=raised),.52)
                yield line('M03','open arm '+side,pair,g['M01']-pair,
                           Slide(side_motion.direction,setup=raised),ARM_PULL)
                yield swivel('M03','swing link '+side,link,g['M03']-link,
                             Joint(foot,(-1,0,0),fixtures=((tuple(arm),side_motion,ARM_PULL),),
                                   setup=((tuple(link),side_motion,ARM_PULL),)),LINK_ANGLE)
                yield line('M03','spread '+side,pair,g['M03']-pair,side_motion,ARM_PULL)
            axis=np.array([0.,-.693,-1.443])
            yield line('M03','trunk pin',g['M02'],g['M01'],
                       Slide(tuple(axis/np.linalg.norm(axis)),fixtures=tuple(setup)),1.58)
        crown='M24' if combined else 'A01'
        shell=parts('A02_B')
        sight=parts('A02_C')
        arch=g[crown]-shell-sight
        axle=pivot(CROWN,0,-1)
        yield line(crown,'camera cap',sight,g[crown]-sight,along(1,-1),.6)
        yield swivel(crown,'crown hinge',shell,arch,axle,90.)
        # Leave enough space above the cam for the empty right bearing
        # to slide in while the detached roof waits on its insertion axis.
        yield line(crown,'lift crown',shell,arch,along(2,initial=(axle,90.)),1.05)
        for s,side in placements.SIDES:
            arm=parts('A02_A' if s>0 else 'A02_A_R')
            yield line(crown,'crown bearing '+side,arm,arch-arm,along(0,s),.48)
            cap=parts('A04' if s>0 else 'A03')
            shroud='M33' if combined else 'A07'
            yield line(shroud,'gun cover '+side,cap,g[shroud]-cap,along(0,s),1.15)
        yield line('M25' if combined else 'A02','carrier',g[crown],parts('A01_Frame'),along(2),1.)
        jaw='M26' if combined else 'A03'
        angled=[(('Armor_18',),pivot(JAW,0,1),90.)]
        yield line(jaw,'cheek yoke',parts('A19 A20 A21'),g['M25' if combined else 'A02'],
                   along(1,fixtures=tuple(angled) if combined else ()),.6)
        for s,k in ((1,'Armor_20'),(-1,'Armor_19')):
            angled.append(((k,),pivot((s*CHEEK[0],*CHEEK[1:]),2,s),70.))
        if combined:
            yield line('M26','inner face',parts('F14'),g[jaw]-parts('F14'),
                       along(1,-1,fixtures=tuple(angled)),1.52)
            yield line('M31','rear band',parts('A01_C'),g['M31']-parts('A01_C'),along(1),1.3)
        from retainers import CATCHES
        if combined:
            # After inserting F14, bring the cheeks forward to the intermediate
            # pose on p. 28. The half-stroke is an inferred staging angle.
            angled = [angled[0]] + [(keys, hinge, 35.) for keys,hinge,_ in angled[1:]]
        eyes='M27' if combined else 'A04'
        keeper=next(k for k in CATCHES if k.step==eyes)
        yield line(eyes,'optics',parts('A17 A06_L A06_R'),g[jaw],
                   along(1,-1,fixtures=tuple(angled),release=keeper),1.0)
        yield line('M34' if combined else 'A09','outer crest',parts('A14 A15 A16'),
                   parts('A13'),along(1,-1),.6)
    if mode in ('Frame','Combined'):
        step='M01' if combined else 'F01'
        fork='M12' if combined else 'F02'
        yield line(fork,'yellow fork',parts('F06'),g[fork]-parts('F06'),Slide((0,0,1)),1.1)
        from cradle import paths as folded_paths
        yield from folded_paths(mode,line,swivel)
        if not combined:
            yield line('F01','blue neck',parts('F03_Neck'),parts('F03_A'),Slide((0,0,1)),.7)
        for s,side in placements.SIDES:
            arm=parts('F03_C' if s>0 else 'F03_B')
            link=parts('F03_Link_'+side)
            tip=parts('F19' if s>0 else 'F20')
            tube=parts('F18_'+side)
            out=Slide((s,0,0))
            yield line(step,'lower linkage '+side,link,arm,Slide((-s,0,0)),.48)
            yield line(step,'arm '+side,arm|link,g[step]-arm-link,out,.52)
            if combined:
                nose=parts('C22_'+side)
                beam=parts('C08' if s>0 else 'C07')
                shield=parts('C06' if s>0 else 'C05')
                yield line(step,'nose clamp '+side,nose,parts('F03_Neck C22_L C22_R')-nose,out,.8)
                yield line('M09','longeron '+side,beam,g['M09']-beam,out,.8)
                yield line('M15','neck shield '+side,shield,g['M15']-shield,out,.8)
                yield line('M19','rear end '+side,tube,arm,out,.55)
                yield line('M19','front end '+side,tip,beam,out,.55)
            else:
                from retainers import latch
                yield line('F03','side pair '+side,parts('F16_'+side)|tube,g['F02'],
                           Slide((s,0,0),release=latch('F03',side)),.65)
                yield line('F06','front end '+side,tip,arm,out,.55)
            mount='M29' if combined else 'F08'
            base='F08' if s>0 else 'F07'
            rim=parts(base+'_Rim')
            frame=parts(base)|rim
            yield line(mount,'head frame '+side,frame,g[mount]-frame-parts('F12'),out,1.36)
            if combined:
                yield line('M30','take frame '+side,rim,g['M29']-rim,out,.72)
                yield line('M30','reseat barrel '+side,rim,g['M30']-rim,out,.72)


def cabin_routes(mode,g,samples):
    """Multi-axis assembly of the two different flight decks."""
    from assembly_review import Hinge, Joint, Slide
    def parts(s):
        return {'Cockpit_'+k for k in s.split()}
    def line(step,name,moving,fixed,op,length):
        return step,name,'BU',moving,fixed,samples(length),op
    up=Slide((0,0,1))
    back=Slide((0,1,0))
    down=Slide((0,0,-1))
    flight=mode=='Cockpit'
    # The pilot clears the seat by tipping forward before lifting vertically.
    # The canopy is raised and the sight is off. M07 is the bench operation
    # before the two sidewalls turn. M36 only moves the entire cabin.
    pilot=placements.MECHANISMS['removable_pilot']
    center=np.add(pilot['seat_origin'],pilot['tilt_center_in_seat'])
    who=parts('02_H')
    if flight:
        page='C13'
        fixed=g[page]-who
        held=(('Cockpit_02_E',),Hinge((0,-.246,3.981),sign=-1),90.)
    else:
        page='M07'
        center=placements.point(placements.cockpit(mode)['Cockpit_02_A'],center)
        fixed=parts('02_A')
        held=()
    tilt=Joint(tuple(center),(1.,0.,0.),stationary=held)
    angle=pilot['tilt_deg']
    yield page,'pilot tilt','deg',who,fixed,range(angle+1),tilt
    lift=Slide((0,0,1),initial=(tilt,angle),fixtures=(held,) if held else ())
    yield line(page,'pilot lift',who,fixed,lift,pilot['lift'])
    step='C02' if flight else 'M07'
    yield line(step,'apply display',parts('09'),parts('02_G'),Slide((0,-1,0)),.42)
    yield line(step,'instrument panel',parts('09 02_G'),parts('02_B'),back,.5)
    sides=((1,'L','08','02_D','26','28','16','21','04','30','06'),
           (-1,'R','07','02_C','25','27','15','20','03','29','05'))
    if flight:
        cover=parts('18')
        nose=parts('22_L 22_R')
        roof=Hinge((0,-.246,3.981),sign=-1)
        angled=((('Cockpit_02_E',),roof,90.),)
        yield line('C03','split prow',parts('22_L'),parts('22_R'),Slide((1,0,0)),.85)
        yield line('C03','nose cover',cover,nose,up,.76)
        from retainers import DESIGN, CATCHES
        drop=DESIGN['nose']['drop']
        catches=tuple(j for j in CATCHES if j.pin.startswith('hook_'))
        yield line('C03','lift hooks',g['C02'],nose|cover,Slide((0,0,1),setup=angled,release=catches),drop)
        # A pair of opposite rolls sums to the exact vertical rise.
        # The right toe enters first and supports the left as it comes down.
        from math import degrees,atan
        half=.59
        height=2.737+drop
        rise=DESIGN['nose']['roll_lift']
        angle=degrees(2*atan(rise/(4*half)))
        turns=[i/10 for i in range(int(angle*10)+1)]+[angle]
        across=tuple(sorted(g['C02']))
        left=Joint((-half,0.,height),(0.,-1.,0.))
        right=Joint((half,0.,height+rise/2),(0.,1.,0.))
        level=angled+((across,up,drop),)
        for side,op,prior in (('L',left,level),('R',right,level+((across,left,angle),))):
            yield ('C03','seat hook '+side,'deg',g['C02'],nose|cover,turns,
                   Joint(op.center,op.direction,setup=prior))
        lifted=angled+((across,up,rise+drop),)
        yield line('C03','clear hooks',g['C02'],nose|cover,Slide((0,1,0),setup=lifted),1.3)
    else:
        yield line('M07','sight',parts('02_F'),parts('02_A 02_H'),up,.45)
        yield line('M08','rear pipe',parts('14'),g['M08']-parts('14'),back,.7)
        # A short initial engagement steadies the cabin. Leave the rest
        # of the first post projecting until both pin axes line up.
        leader=parts('08')
        assembly=g['M08']|leader
        projected=((tuple(leader),Slide((1,0,0)),.287),)
        v=np.array((0.,-1.15,-.5704))
        length=float(np.linalg.norm(v))
        slope=Slide(tuple(v/length))
        staged=projected+((tuple(sorted(assembly)),slope,length),)
        yield line('M09','first bearing',leader,g['M08'],Slide((1,0,0)),.8)
        yield line('M09','approach',assembly,g['M06'],Slide((0,-1,0),setup=staged),2.2)
        yield line('M09','raise cabin',assembly,g['M06'],Slide(slope.direction,setup=projected),length)
    for s,side,beam,wall,cage,leg,intake,yoke,cover,bar,shield in sides:
        out=Slide((s,0,0))
        lattice=parts(cage+' '+leg)
        yield line('C04' if flight else 'M10','vane extension '+side,
                   parts(leg),parts(cage),down if flight else back,1.25)
        if flight:
            yield line('C01','pilot wall '+side,parts(wall),parts('02_A 02_H'),out,.82)
            yield line('C04','inner lattice '+side,lattice,parts(beam),out,.76)
            module=lattice|parts(beam)
            yield line('C05','side frame '+side,module,g['C05']-module,out,1.06)
            step='C07' if s>0 else 'C08'
            duct=parts(intake+' '+yoke)
            yield line(step,'yoke '+side,parts(yoke),parts(intake),out,DESIGN['intake']['withdrawal'])
            yield line(step,'intake lid '+side,parts(cover),duct,up,1.)
            yield line(step,'actuator '+side,parts(bar),duct|parts(cover),back,1.22)
            from retainers import CATCHES
            catch=next(j for j in CATCHES if j.step==step)
            yield line(step,'underside '+side,parts(shield),g[step]-parts(shield),
                       Slide(down.direction,release=catch),1.)
        else:
            # Work from the horizontal wall on the original flight
            # deck. Slide off the pilot, turn 90 degrees in free space,
            # then fit the same pin in the vertical orientation.
            shell=parts(wall)
            datum=placements.cockpit('Combined')
            before=datum['Cockpit_02_A']@np.linalg.inv(datum['Cockpit_'+wall])
            x,y,z=before[:3,3]
            pivot=(0.,(y+z)*.5,(z-y)*.5)
            roll=Joint(pivot,(-1,0,0))
            if not np.allclose(placements.translate(x)@roll.matrix(90.),before):
                raise ValueError('C02 wall transfer no longer matches')
            alone=tuple(shell)
            pulled=((alone,out,.90),)
            start=((alone,roll,90.),(alone,Slide((x,0,0)),1.))
            yield line('M08','withdraw wall '+side,shell,g['M07'],
                       Slide(out.direction,setup=start),.90-s*x)
            yield ('M08','turn wall '+side,'deg',shell,g['M07'],range(91),
                   Joint(pivot,(-1,0,0),setup=pulled))
            yield line('M08','pilot wall '+side,shell,g['M08']-shell-parts('14'),out,.9)
            yield line('M10','actuator '+side,parts(bar),lattice,out,1.)
            yield line('M16','pivot pin '+side,{'Frame_16_'+side},
                       {'Armor_08_'+side,'Armor_25' if s>0 else 'Armor_24'},
                       Slide(tuple(placements.frame(mode)['Frame_16_'+side][:3,0])),.58)


def collar_routes(mode,g,samples):
    """The right rail is offered first, the left rail closes the open frame."""
    from assembly_review import Slide
    from retainers import CATCHES
    solo=mode=='Armor'
    frame='A15' if solo else 'M20'
    step='A16' if solo else 'M21'
    core=g['A14' if solo else 'M19']
    front={'Armor_31'}
    rear={'Armor_27'}
    bridges=rear if solo else front|rear
    right={'Armor_29','Armor_32'}
    half=right|bridges
    for s,side in placements.SIDES:
        outside='Armor_30' if s>0 else 'Armor_29'
        insert='Armor_33' if s>0 else 'Armor_32'
        wing={outside,insert}
        out=Slide((s,0,0))
        tip=next(j for j in CATCHES if j.step==frame and j.male==insert and j.female==outside)
        yield frame,'rail seam '+side,'BU',{outside},{insert},samples(.54),Slide(out.direction,release=tip)
        if solo or s<0:
            yield frame,'rear rail '+side,'BU',wing,rear,samples(.72),out
        if not solo and s<0:
            yield frame,'front rail '+side,'BU',wing|rear,front,samples(.72),out
        joint=next(c for c in CATCHES if c.step==step and c.female==insert and not c.pin.startswith('bridge_'))
        if solo:
            from collar_register import SPREAD
            if s<0:
                left={'Armor_30','Armor_33'}
                held=((tuple(sorted(left)),Slide((1,0,0)),SPREAD),)
                spread=held+((tuple(sorted(right)),out,SPREAD),)
                yield (step,'lower collar','BU',half|left,core,samples(1.97),
                       Slide((0,0,1),setup=spread))
                yield (step,'seat right frame','BU',right,core|rear|left,samples(SPREAD),
                       Slide(out.direction,fixtures=held,release=joint))
            else:
                yield (step,'seat left collar','BU',wing,half|core,samples(SPREAD),
                       Slide(out.direction,release=joint))
        elif s<0:
            lateral=.257
            start=((tuple(sorted(half)),out,lateral),)
            yield step,'lower half frame','BU',half,core,samples(1.97),Slide((0,0,1),setup=start)
            yield step,'seat right frame','BU',half,core,samples(lateral),Slide(out.direction,release=joint)
        else:
            yield step,'close left frame','BU',wing,half|core,samples(.72),Slide(out.direction,release=joint)
