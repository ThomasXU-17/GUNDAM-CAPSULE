"""Shot order, bilingual captions and inspection cues for the four manuals.

Names in play() are registry keys from assembly_review.routes. A positive
displacement means away from the stored pose. 'out' reverses a stroke.
A cut denotes a new grip or a separate group on the bench.
"""

# Direction from the target to the eye, in the same Z-up frame as the parts.
# Share these with the native player and the web guide. The cheek yoke
# needs a low, side-on view. Look under the raised door to see the pilot.
VIEWS = dict(front=(.41,-2,.64), rear=(-.45,2,.58), topFront=(.6,-1.65,1.65),
             left=(1.7,-1.17,.66), right=(-1.7,-1.17,.66),
             backLeft=(1.5,1.45,.81), backRight=(-1.5,1.45,.81), under=(.64,-1.3,-1.75),
             jaw=(2,.2,-.91), lower=(.03,-1.85,-1.8), over=(-.5,1.3,2),
             leftPin=(1.93,-.72,1.48), rightPin=(-1.93,-.72,1.48),
             leftBeam=(1.9,.57,.7), rightBeam=(-1.9,.57,.7),
             cradle=(.78,-2,.06), slide=(-.5,-2,-.37), shoulders=(.37,2,-.46),
             sensorWell=(0,-1.6,2))

from head_display import play as fitted_helmet

SIDES = (('L','左','left'),('R','右','right'))


def sensor_demo(g,combined):
    focus='F13 A02_A A02_A_R' if combined else 'F13 F07 F08'
    g.play('sensor rise',
           '扶稳两半顶架，将 13 提到止肩，手扶高位' if combined else '捏住护罩，沿头架导槽提起 13，高位需手扶',
           'Hold the two webs together. Lift 13 to the shoulder and support it by hand.' if combined
           else 'Grip the shield and lift 13 along the guides. Hold it up by hand.',
           out=True,game=True,focus=focus,view='left')
    g.play('sensor rise','沿原槽压回，检查后镜一端落座',
           'Slide back down and check that the rear optic is seated.',
           game=True,focus=focus,view='left')


def crown(g, combined):
    play = g.play
    g.begin('M24' if combined else 'A01', 'Open the crown and capture the face post',
            '面柱开口朝前。'+('传感器红窗朝前，先装到左半架。后端落进槽底再合盖。若顶盖翘起，退回检查，勿强压。' if combined else '两半骨架夹住面柱，顶盖应能绕横轴转动。'),
            'Face the post slot forward. '+('Fit the sensor to the left half with its red window forward. Seat its rear in the groove before closing. If the roof lifts, reseat the sensor.'
            if combined else 'Trap the post between both halves and check that the lid turns on its axle.'),
            'A02_C A02_B A02_A A02_A_R','topFront')
    play('camera cap','向前拔出摄像头盖','Remove the front camera cap',out=True,drop=True)
    play('crown hinge','向后掀开顶盖','Swing the roof back',out=True,view='left')
    play('lift crown','对正轴扁面，向上提盖','Align the flats and lift off the lid',out=True,drop=True,view='left')
    play('crown bearing R','向右抽开骨架','Separate the right half',out=True,drop=True)
    play('crown bearing L','将 26 上端接到左半架','Fit the post to the left half',base='A26',cut=True,view='under')
    if combined:
        play('top sensor','侧插 F13 顶部传感器','Insert the top sensor from the side',view='right')
    play('crown bearing R','合拢右半架，夹住面柱','Close the right half around the post')
    if combined:
        sensor_demo(g,True)
    play('lift crown','顶盖竖起，滑入两侧轴座','Lower the upright roof onto both bearings',view='rear')
    play('crown hinge','放平顶盖','Lower the roof',view='left')
    play('camera cap','插回前盖','Refit the camera cap')


def cheeks(g, combined):
    play = g.play
    if combined:
        g.begin('M26','Fit the cheek yoke and inner face','颊架中央凸部朝上。红下巴垂下，左右颊板向外张开。把 F14 下端小销对准 A26 最下孔。',
                'Keep the yoke boss up, the chin down and both cheeks open. Aim the lower pin of F14 at the bottom hole in A26.','A21')
    else:
        g.begin('A03','Fit the cheek yoke and chin','颊架凸部朝上。机体右侧用 19，左侧用 20。下巴垂下以便装眼罩。',
                'Keep the yoke boss up. Use 19 on the right and 20 on the left. Leave the chin down.','A21')
    for side,cn,en in SIDES:
        play('fit cheek '+side,'装入'+cn+'颊板的立轴','Fit the '+en+' cheek pin',view=en,carry='A20' if side=='R' else '')
    play('cheek yoke','从下方托起颊架，对准面柱后槽推入','Lift the yoke from below and slide it into the rear slot',view='jaw',cut=True)
    if not combined:
        play('jaw clip','竖放红下巴，套上扁轴','Slide the lowered chin onto the flats',view='under')
    for side,cn,en in SIDES:
        play('cheek '+side,cn+'颊板向外转开','Swing the '+en+' cheek out',out=True,view='lower')
    if combined:
        play('inner face','将 F14 的定位销插进面柱最下孔','Slide the peg of F14 into the lowest hole in the post',view='right')
        play('cheek L|cheek R','双颊向前转过侧凸起，留出眼罩入口',
             'Bring both cheeks forward past the side tabs, leaving room for the visor',
             bounds=(70.,35.),view='lower')


def eyes(g, combined):
    g.begin('M27' if combined else 'A04','Fit the reflectors and latch the visor',
            '两片 06 贴在黄色眼窗背后。先让中央舌片越过锁肩，再合两颊，最后收下巴。',
            'Put 06 behind the yellow lenses. Seat the centre latch before closing the cheeks and chin.')
    play = g.play
    play('eye foils','将两片反光箔贴到 17 背面','Place both reflectors behind the visor',
         base='A17',view='rear')
    play('optics','沿 26 推入眼罩，让开槽插舌回弹','Slide the visor into 26 until the split tab springs back',view='left',cut=True)
    for side,cn,en in SIDES:
        play('cheek '+side,'合拢'+cn+'颊板','Close the '+en+' cheek',
             bounds=(35.,0.) if combined else None)
    play('chin hinge','向上翻起红下巴','Swing the chin up',view='right')


def unpack_helmet(g,combined):
    """Start from the preassembled A01 shown on the kit inventory sheet."""
    kit='A01_Frame A01_L A01_R A01_Arm_L A01_Arm_R A01_C A01_D'
    crown=g.groups['M24' if combined else 'A01']
    g.play('side swing L|side swing R','向外展开两侧头甲，露出中架',
           'Swing both shells out to expose the carrier',out=True,base=kit,hide=crown,
           carry=kit,view='topFront',cut=True)
    g.play('rear panel','扶住中架，向下翻开后盖','Support the carrier and lower the hatch',
           out=True,hide=crown,carry=kit,view='backLeft')
    g.play('rear band','向后抽出带字的后箍，留待复装','Withdraw the marked band for refitting later',
           out=True,drop=True,hide=crown,carry=kit,view='rear')
    held='A01_Frame A01_Arm_L A01_Arm_R'
    if combined:
        for side,cn,en in SIDES:
            g.play('side panel '+side+' release','按住'+cn+'臂，沿开槽销方向取下侧甲',
                   'Hold the '+en+' link and slide the shell off its stud',
                   out=True,drop=True,hide=crown,view='topFront',
                   carry=held+' A01_D'+(' A01_R' if side=='L' else ''))
        # A service cycle for building the preassembled kit from loose parts.
        # Both ends of this optional pair have the same down, attached pose.
        g.play('rear pivot','试拆检查（可跳过）· 后盖放低后对齐扁轴退出',
               'Optional service check · slide the lowered hatch off the flats',
               out=True,drop=True,hide=crown,carry=held,view='backLeft',game=True)
        g.play('rear pivot','试拆复位（可跳过）· 后盖推回轴上，保持下垂',
               'Optional service check · refit the hatch and leave it hanging',
               hide=crown,carry=held,view='backLeft',game=True)
        held+=' A01_D'
        for side,cn,en in SIDES:
            service_link(g,side,cn,en,held)
    else:
        held+=' A01_D A01_L A01_R'
    g.play('carrier','从上方将头顶接入后架','Lower the crown into the carrier',
           view='backLeft',carry=held)
    if not combined:
        g.play('rear band','从后方复位带字后箍','Refit the marked band from behind',view='rear',carry='A01_D')
        g.play('rear panel','绕横轴向上合盖','Swing the hatch up',view='backLeft')


def service_link(g,side,cn,en,carry):
    group='A01_Frame A01_Arm_'+side
    g.play('link pivot '+side,'保持展开，沿扁轴缺口取下'+cn+'活动臂',
           'Keep the '+en+' link open and slide it off the flats',view=en+'Pin',
           out=True,game=True,carry=carry,focus=group)
    g.play('link pivot '+side,'对准扁面，装回'+cn+'活动臂',
           'Align the flats and refit the '+en+' link',view=en+'Pin',
           game=True,carry=carry,focus=group)


def rear(g):
    g.play('rear panel','绕横轴向上合盖','Swing the hatch up',view='backLeft')


def side_shells(g):
    for side,cn,en in SIDES:
        focus='A01_Arm_'+side+' A01_Frame A01_'+side
        if g.mode=='Armor':
            g.play('side panel '+side+' release','试拆，握住'+cn+'臂，向外抽出侧甲',
                   'Trial removal. Hold the '+en+' link and pull the shell out',out=True,
                   drop=True,view=en+'Pin',focus=focus,game=True)
            service_link(g,side,cn,en,g.groups['A05']-{'Armor_01_'+side})
        g.play('side panel '+side+' release','将'+cn+'侧甲套入方肩，压到开槽销回弹',
               'Slide the '+en+' shell over the key until the split stud engages',
               view=en+'Pin',focus=focus,carry='A01_L' if side=='R' and g.mode=='Combined' else '')
        g.play('side swing '+side,'绕后轴合拢'+cn+'侧甲，让前端对位',
               'Swing the '+en+' shell closed and seat its front edge',view=en+'Pin',carry='A01_L' if side=='R' and g.mode=='Combined' else '')


def gun_covers(g, combined):
    g.begin('M33' if combined else 'A07','Install the cannon covers',
            '先装 04，再装 03。让两只炮口穿过罩上的长孔，银色嵌片朝外。',
            'Fit 04 before 03. Leave both muzzles exposed through the long openings and face the silver inserts out.')
    for side,cn,en in SIDES:
        g.play('gun cover '+side,'装'+cn+'炮罩，露出炮口','Fit the '+en+' cover around the muzzle',view=en)


def crest(g, combined):
    g.begin('M34' if combined else 'A08','Assemble the white V-fin'+(' and brow' if combined else ''),
            '14 正面文字朝外。15 在机体右侧，16 在左，筋条朝后。'+('定位键台阶朝上。' if combined else ''),
            'Keep the lettering out and the ribs to the rear. Use 15 on the right and 16 on the left.'
            +(' Keep the step on the key facing up.' if combined else ''),'A14','rear')
    for k in ('A15','A16'):
        g.play('fin '+k,'从背面插入 '+k+' 根部','Fit '+k+' from behind')
    if not combined:
        g.begin('A09','Key the brow and attach the crest',
                '12 的台阶朝上，平面朝下。整组插入后，眉檐盖住眼窗上缘，两翼等高。',
                'Face the step on 12 up. The brow sits above the eyes and both fin tips should be level.')
    g.play('outer crest','将双天线接到白色眉檐','Join the V-fin to the brow',base='A13',view='front',cut=True)
    g.play('key local +Z','从上方插入定位键 12','Insert key 12 from above',view='over')
    if combined:
        g.begin('M35','Nest the two crests','将白翼叠在同侧黑翼前，整组推入，直到 A12 定位键插入深处的孔。正面应只看到一对翼尖。',
                'Align each white fin over the dark fin behind it. Slide the unit in until key A12 seats in the rear hole. Check for a single V from the front.')
    g.play('crest local -Y','沿额架定位孔推入整组','Slide the crest into the forehead mount',view='left',cut=True)


def ram(g, combined):
    g.begin('M02' if combined else 'A10','Unfold the red strut and lock the base',
            '折叠到止点时才可装卸横轴。红柱粗端在上。对齐支架底部开口，卡舌落入环槽后松开。',
            'The axle lifts out only when folded. Point the thick end up and let the split pin seat in the base groove.',
            'A11','backLeft')
    g.play('lift folded ram','在折叠角度套入横轴','Fit the axle in the folded position')
    g.play('fold ram','向上旋出红柱','Swing the red strut up')
    g.play('brace up','把支架底销压入 05','Latch the support into 05',base='A05',view='front',cut=True)


def bars(g, combined):
    g.begin('M04' if combined else 'A12','Attach both arms and clevises',
            '对正上下两孔，双耳向外。将轴推到环槽，等开槽端回弹。'+('耳孔留给 M16 的活动杆。' if combined else '下销插在蓝色托板下方的灰色底脚侧孔。'),
            'Align both holes, forks facing out. Seat the split shaft in its groove. '+('Keep them clear for M16.' if combined else 'Seat each lower pin in the grey foot beneath the blue deck.'))
    for side,cn,en in SIDES:
        k = 'A25' if side=='L' else 'A24'
        g.play('bar '+k,'让'+cn+'支臂上下两端同时入位','Seat both ends of the '+en+' arm',view=en)
    for side,cn,en in SIDES:
        g.play('ear A08_'+side,'从外侧扣入'+cn+'双耳接头','Snap in the '+en+' clevis from outside',view=en)


def collar(g, combined):
    g.begin('M20' if combined else 'A15','Build the open collar',
            '29 配 32，30 配 33，轴套向内。'+('前后梁只接在右侧，左侧先放一旁。' if combined else '后梁接上两侧，前缘暂时敞开。'),
            'Pair 29 with 32 and 30 with 33. Keep the sockets in. '+(
            'Attach both bridges to the right. Set the left rail aside.' if combined else 'Connect both sides at the back only.'),
            'A32 A33','topFront')
    for side,cn,en in SIDES:
        g.play('rail seam '+side,'对准内衬卡销，扣上'+cn+'侧领甲','Snap the '+en+' rail onto its liner pin')
    g.play('rear rail R','把右侧组件接到后梁 27','Attach the right rail to bridge 27',base='A27',view='rear',cut=True)
    if combined:
        g.play('front rail R','让右侧横槽从侧面套住前梁 31','Slide the right slot over front bridge 31',base='A31',cut=True)
    else:
        g.play('rear rail L','把左侧接到后梁，核对 U 形','Check the U shape with both sides fitted',carry='A29 A32')
    if combined:
        g.begin('M21','Seat the collar one side at a time',
                '先装机体右侧，轴肩进入环槽后再合左侧。前后横梁都要入孔。',
                'Seat the right socket first. Slide the left rail over its pin and both bridges.',view='topFront')
        g.play('lower half frame','避开右销，放下开口半框','Lower the open frame clear of the right pin',cut=True)
        g.play('seat right frame','向内平移，锁住右轴套','Slide in to latch the right socket',view='right')
        g.play('close left frame','从左侧套销并接横梁','Fit the left socket and bridge ends',view='left')
    else:
        from collar_register import SPREAD
        g.begin('A16','Seat both sides of the U-shaped collar',
                '扶住后梁，留住两侧导销。先接一边，再接另一边，最后接前梁 31。导销的浅插行程是模型推定。',
                'Hold bridge 27 with both pilots engaged. Seat one side, then the other. Fit 31 last. The pilot travel is inferred.',view='topFront')
        g.play('rear rail R|rear rail L','向外滑开两侧，导销仍留在后梁内',
               'Spread both rails slightly, keeping both pilots in bridge 27',bounds=(0.,SPREAD),view='rear')
        g.play('lower collar','避开两枚肩销，整组放下 U 形领框',
               'Lower the U-shaped collar clear of both shoulder pins',cut=True)
        g.play('seat right frame','向内平移右侧，锁住右轴套','Slide in the right rail to latch its socket',view='right')
        g.play('seat left collar','向内平移左侧，锁住左轴套','Slide in the left rail to latch its socket',view='left')
        g.play('front bridge -Y','字面朝前，同时按入前梁 31 双销','Seat both pins of bridge 31, lettering forward',view='front')


def armor(g):
    crown(g, False)
    g.begin('A02','Attach the rear carrier and hatch',
            '展开两侧头甲，翻下后盖，先取下带字后箍。面柱从上方装入，合盖后应露出红色后窗。',
            'Open both sides, lower the hatch and remove the marked band. Lower the post from above. Keep the red window visible.')
    unpack_helmet(g,False)
    cheeks(g, False)
    eyes(g, False)
    g.begin('A05','Seat the brow bridge and cannons',
            '外甲单独展示时用 22。09 在机体右侧，10 在左，炮口朝前，异形截面与座孔一致。',
            'Use 22 for the separate helmet. Match the keys with 09 on the right and 10 on the left, muzzles forward.')
    g.play('brow local -Y','从正面插入 22 额架','Slide bridge 22 in above the eyes')
    for side,cn,en in SIDES:
        g.play('barrel '+side+' outward','沿异形孔插入'+cn+'炮管','Fit the '+en+' barrel in its keyed opening',view=en)
    g.begin('A06','Close the helmet sides',
            '预装件完好可直接合拢。若侧甲松脱，按试拆演示复位。22 两侧凸点入孔，排气栅在颊板外侧。',
            'Close the sides directly if still fitted. The trial shows how to refit a loose shell. Align the pegs on 22 with the holes.')
    side_shells(g)
    gun_covers(g, False)
    crest(g, False)
    ram(g, False)
    g.begin('A11','Feed the support deck at an angle',
            '先抬前缘让后舌浅入，压平后沿斜槽推到底。演示抬角约 8°，为手持让位的推定值。','Start the rear tab with the nose raised. Lower it, then slide home. The 8° tilt is an estimate for hand clearance.')
    g.play('feed deck tab','略抬 23 前缘，后舌浅入槽口','Raise the front of 23 and start the rear tab in its slot',view='left')
    g.play('level deck','扶住后舌，放低前缘','Hold the rear tab and lower the front edge',view='left')
    g.play('cradle','沿斜槽推入至贴平','Slide 23 home along the guide until flush',view='left')
    bars(g, False)
    g.begin('A13','Build and seat the grille',
            '蓝条在前，格栅下方定位销应进入 23。','The blue strip goes in front. Check both pegs under the grille engage 23.','A28')
    g.play('spoiler','从正面扣入蓝色前缘 34 的中央销','Snap in blue trim 34 on the centre pin')
    g.play('grill','将格栅组件放到托板','Lower the grille onto the deck',view='topFront',cut=True)
    g.begin('A14','Latch the long ends of the shoulder pins',
            '长端朝内进入 11，短端朝外，供两侧领甲套入。','Long ends go into 11. Leave the short ends exposed for the collar.')
    for side,cn,en in SIDES:
        g.play('pin '+side+' outward','按入'+cn+'肩销的长端','Press in the long end of the '+en+' pin',view=en,carry='A07_L' if side=='R' else '')
    collar(g, False)
    g.begin('A17','Mount the helmet',
            '让颈孔套上红柱，检查下巴对准前格栅。拆卸时先释放柱顶的开槽卡销。',
            'Align chin and grille. To remove the head, release the split pin at the top of the red strut.')
    g.play('head +Z','头部沿红柱落下并锁定','Lower the head onto the red post until it locks')
    fitted_helmet(g)

def hub(g, combined):
    from cradle import SPREAD,folded_link
    from actuators import LINK_ANGLE
    initial='F03_A F03_B F03_C F03_Link_L F03_Link_R F03_Neck'
    if combined:
        g.begin('M01','Reconfigure the central cradle',
                '保持中座折叠，先取下蓝灰球座。转动中座，机首两片夹好球座后再接回。两臂只拉开到轴上留有支撑。',
                'Pull out the blue housing while the cradle is folded. Turn the centre. Trap the housing between the nose halves before refitting it. Keep both arms on the shaft.',
                initial,'left')
        g.play('unpack neck','从折叠中座沿插孔抽下蓝灰球座','Pull the blue housing out of the folded cradle',
               out=True,drop=True,view='cradle')
        g.play('centre pivot','扶住两臂，绕大轴转动黑色中座','Hold both arms and pivot the centre on the shaft',view='cradle')
        for side,cn,en in SIDES:
            g.play('park link '+side,'让'+cn+'小连杆转开，留出横销空间',
                   'Park the '+en+' link to clear the cross pin',bounds=(folded_link(),LINK_ANGLE),view=en,carry='F03_B F03_Link_R' if side=='L' else 'F03_C F03_Link_L')
        for side,cn,en in SIDES:
            g.play('nose clamp '+side,'用'+cn+'机首夹住蓝灰球座','Fit the '+en+' nose half around the housing',
                   view=en,base='F03_Neck' if side=='L' else '',cut=side=='L')
        g.play('nose and neck','将斜架接回两臂之间的中座','Fit the nose assembly to the cradle between the arms',cut=True)
        for side,cn,en in SIDES:
            g.play('park arm '+side,'收拢'+cn+'臂，小连杆保持让开','Seat the '+en+' arm with the link parked',
                   bounds=(SPREAD,0.),view=en)
    else:
        g.begin('F01','Raise the centre and refit the arms',
                '抽开预装摆臂，保留蓝灰球座，绕中轴立起中座。装回两臂时，大轴和小销都要对孔。试拆动作可跳过。',
                'Pull the arms off the folded cradle and raise the centre with the blue housing attached. Match both journals. The removal trials are optional.',
                initial,'left')
        g.play('remove folded arm L|remove folded arm R','沿大轴分别向外抽开两侧摆臂',
               'Slide both arms out along the cross shaft',out=True,view='topFront')
        g.play('centre pivot','保留蓝灰球座，把中座向上转至直立','Raise the cradle with the blue housing still in place',view='cradle')
        g.play('blue neck','试拆，向上取出蓝灰球座','Trial removal. Lift out the blue housing',
               view='topFront',out=True,game=True)
        g.play('blue neck','球头朝上，压回蓝灰球座','Seat the blue housing with the ball up',view='topFront',game=True)
        for side,cn,en in SIDES:
            name='lower linkage '+side
            g.play(name,'试拆，从下轴取出'+cn+'连杆','Trial removal. Take the '+en+' link off the lower axle',
                   base=('F03_C' if side=='L' else 'F03_B')+' F03_Link_'+side,view=en,cut=True,out=True,game=True)
            g.play(name,'装回'+cn+'连杆','Refit the '+en+' link',view=en,game=True)
            g.play('arm '+side,'大轴和小销同时接入'+cn+'臂','Fit both journals on the '+en+' arm',view=en,cut=True)


def balls(g, combined):
    g.begin('M17' if combined else 'F04','Snap four ball rods into the saddle',
            '从底面操作，让分瓣球窝张开。四根 17 向外呈 X 形，中间的大窝留给主球头。',
            'Work from below. Let the split cups open around the four balls. Fan the rods out and keep the central socket free.',
            'F15','under')
    for side,cn,en in SIDES:
        for end,where,term in (('Front','前','front'),('Rear','后','rear')):
            g.play('ball coupling Frame_17_'+end+'_'+side,'压入'+cn+where+'球头杆',
                   'Snap in the '+en+' '+term+' ball rod')


def heel(g, side, cn, en):
    g.play('heel slot '+side,'对正'+cn+'底脚的扁轴','Align the '+en+' foot with the flats',
           base='F21_'+side,view=en,carry='F16_'+side if g.mode=='Combined' else '')
    g.play('heel tilt '+side,'转回'+cn+'底脚，锁住转轴','Turn back the '+en+' foot to capture the axle',view=en,carry='F16_'+side if g.mode=='Combined' else '')


def saddle(g, combined):
    if combined:
        g.begin('M18','Snap the saddle over the neck ball',
                '中央碗窝朝下，两侧凸缘内的短卡销朝上。四根杆的下端仍可向外摆，留给下一步套缸。',
                'Face the central cup down and both recessed side catches up. Leave the four rod ends free to swing out.')
    else:
        g.begin('F06','Latch the neck ball and engage the front cylinders',
                '两支前缸先外摆，再扣中央大球头。下端销向内摆入摆臂。两只圆盘在后方。',
                'Swing both front pairs out first. Latch the main ball, then swing the lower pins into the arms. Both disks go at the rear.')
        for side,cn,en in SIDES:
            g.play('swing pair '+side,'向外摆开'+cn+'前杆缸','Swing the '+en+' front pair out',out=True,hide=g.groups['F03'])
    g.play('seat saddle','主球窝垂直压向蓝灰球头','Seat the main socket over the blue ball',cut=True,view='backLeft')
    if not combined:
        for side,cn,en in SIDES:
            g.play('swing pair '+side,'向内摆入'+cn+'前缸的端销','Swing the '+en+' lower pin into the arm',view=en)


def inner_crest(g, combined):
    g.begin('M28' if combined else 'F07','Build the inner antenna',
            '09 双开口和四方孔朝前。10 在机体右侧，11 在左侧。梳齿朝 V 形内侧，平推两只底托入槽。',
            'Face the twin slots and four square holes forward. Fit 10 on the right and 11 on the left, teeth facing into the V. Slide both feet into the slots.','F09')
    for k in ('F10','F11'):
        g.play(k+' blade','插入 '+k+' 天线根部','Insert the root of '+k)


def head_frame(g, combined):
    if combined:
        g.begin('M29','Fit both head frames, antenna and visor',
                '先确认左右炮座薄框在位。左架先套住面部，摆臂穿孔，后中架贴合无缝。内天线靠面柱定位，再合右架。12 的中央键接到面柱。',
                'Start with both surrounds on. Pass the link through the left half and seat the rear carrier flush. Locate the antenna at the face post, fit the right half, then seat the centre key of 12.')
        g.play('head frame L','套入机体左半头架 F08，接头穿过开孔','Fit left frame F08 over the projecting joint',view='left',hide=g.groups['M28'])
    else:
        g.begin('F08','Trap the face, sensor and antenna',
                '双窗炮座框如已拆下，先把小定位销朝上，从外侧对准两孔压入。以右架 07 作支撑，面栅和红窗朝前，左架合拢时检查定位耳。',
                'Fit each two-window surround from the side, with the smaller peg at the top. Support on 07, grille and red window forward. Check each tab as the left half closes.',
                'F07 F07_Rim')
        g.play('face seat','接入 14 面部内构','Fit the inner face 14',view='left')
        g.play('top sensor','将 13 插到顶部槽位','Slide 13 into the upper seat',view='left')
    g.play('inner crest','从额前接入内天线','Insert the inner antenna above the eyes',view='topFront')
    if combined:
        g.play('head frame R','合拢机体右半头架 F07','Close the right frame F07',view='right')
    else:
        g.play('head frame L','合拢 F08，让横销穿入天线根部',
               'Close F08 and engage the pin in the antenna root',view='left')
    if not combined:
        g.begin('F09','Install the brow frame',
                '弧边贴合眼窗下缘，两端进入头架前缘座孔。','Follow the lower edges of the eyes. Seat both ends in the frame.')
    g.play('visor','从正面推入 12 眉框','Insert brow frame 12 from the front')


def head_lock(g, combined):
    g.begin('M36' if combined else 'F12','Lock the head'+(' and operate the cockpit' if combined else ' on the saddle'),
            '回正颈座，对齐头架缺口和 15 两侧凸缘内的短销。扣紧后可在交互模型试俯仰，拆卸前回到 0° 再同时释放双销。'+('打开胸门后再拉座舱，推回锁定才能关门。' if combined else '检查后支脚和前端的支撑位置。'),
            'Centre the saddle. Match both head slots with the short pins in the side tabs of 15. Try neck pitch in the 3D view. Return to 0° before releasing both pins. '+(
            'Open the hatch before pulling out the seat. Relatch the seat before closing.' if combined else 'Check the support points at the front and rear.'))
    g.play('head +Z','沿双导槽下压，让两只卡销入槽','Lower the head along both guides and let both pins engage')


def rear_frames(g, combined):
    g.begin('M31' if combined else 'F10','Fit the rear frames'+(' and band' if combined else ''),
            '后框上边有缺口，两只凸耳朝外侧。从后方对正插入。'+('带字后箍装在外侧。' if combined else '中央位置留给 02。'),
            'Keep the notch up and both lugs outboard. Insert from behind. '+(
            'Fit the marked outer band last.' if combined else 'Leave the middle open for 02.'),view='rear')
    for k in ('F04','F05'):
        g.play('rear '+k,'从后方接入 '+k,'Insert '+k+' from the rear')
    if combined:
        g.play('rear band','复位带字的后箍','Refit the marked rear band')


def frame(g):
    hub(g, False)
    g.begin('F02','Fit the twin front rods','金色双筒在上，银色杆朝前下。圆柱和削边柱一同对孔，沿竖直方向装拆。','Gold barrels up, silver rods sloping forwards. Align the round and relieved pegs. Fit and remove vertically.')
    g.play('yellow fork','将 06 的两根定位柱放入中座前孔','Lower both locating pegs of 06 into the cradle',view='topFront')
    g.begin('F03','Build the two side cylinders',
            '16 套入 18，弯头按红圈摆正。上下销同时向内推，让 16 的开槽上销扣住中座。',
            'Slide 16 into 18. Line up both elbows as circled. Push both pins in together until the split end on 16 catches.')
    for side,cn,en in SIDES:
        g.play('tube 18_'+side+' off 16 '+side,cn+'侧把 18 套上 16','Slide 18 onto 16 on the '+en,
               base='F16_'+side,view=en)
        g.play('side pair '+side,'同时推入'+cn+'侧两销，扣住上销','Seat both '+en+' pins and latch the upper one',cut=True,view=en,carry='F16_L F18_L' if side=='R' else '')
    balls(g, False)
    g.begin('F05','Fit the aft feet and all four cylinders',
            '21 共两组，每组由大缸和活动脚组成。脚扣圆盘，空心缸口套后杆 17。前缸 19 在左，20 在右，灰色槽帽朝外。',
            'Each of the two 21 units has a barrel and a pivoting foot. Clip the feet to the disks and fit the barrels onto rear rods 17. At the front, fit 19 on the left and 20 on the right, slotted caps out.')
    for side,cn,en in SIDES:
        heel(g,side,cn,en)
        g.play('foot disk '+side+' -Z','将'+cn+'底脚卡入圆盘 01','Clip the '+en+' foot into disk 01',carry='F21_'+side)
        g.play('tube 21_'+side+' off 17_Rear '+side,'套入'+cn+'后球头杆','Slide onto the '+en+' rear rod',view='backLeft',cut=True)
    for side,cn,en in SIDES:
        k = '19' if side=='L' else '20'
        g.play('tube '+k+' off 17_Front '+side,'将 '+k+' 套入'+cn+'前杆','Fit '+k+' to the '+en+' front rod',view=en)
    saddle(g, False)
    inner_crest(g, False)
    head_frame(g, False)
    rear_frames(g, False)
    g.begin('F11','Close the rear opening',
            '中盖三列瓦片朝外。两榫对准左右槽，底脚落在后框肩上。','Face the three columns of tiles out. Align both keys with their slots and rest the feet on the rear frames.')
    g.play('rear lid','从后方装入 02','Fit rear lid 02',view='rear')
    sensor_demo(g,False)
    head_lock(g, False)

def pilot_demo(g,combined):
    # Only after opening the canopy and removing the sight. At M07
    # the walls and canopy are still in the horizontal flight fixture.
    carry='C02_C C02_D C02_E' if combined else ''
    for i,(path,out,zh,en) in enumerate((
        ('pilot tilt',True,'扶稳座椅，驾驶员前倾 29°，背孔脱离方舌',
         'Hold the seat and tip the pilot forward 29° to clear the back tab'),
        ('pilot lift',True,'保持前倾，向上提出驾驶员','Keep the pilot tipped forward and lift straight up'),
        ('pilot lift',False,'驾驶员前倾，双脚先下，放回座椅','Lower the tilted pilot feet first into the seat'),
        ('pilot tilt',False,'向后靠稳，背孔套住方舌','Ease the pilot back and seat the socket over the tab'))):
        g.play(path,zh,en,out=out,game=True,cut=combined and i==0,
               carry=carry,focus='C02_A C02_H',view='left')


def dashboard(g, combined):
    if combined:
        g.begin('M07','Refit the sight and dashboard',
                '若瞄准镜已在头侧，跳过复装。若在 C01 取下，先从前方送到头顶，再向下插。仪表贴可保留。',
                'If the sight is still in place, skip refitting it. Otherwise approach from the front above the helmet and lower it. Leave any applied decal in place.',
                'C02_A C02_H C02_B C02_C C02_D C02_E C02_G','left')
        g.play('C:uncover sight','打开预装舱的舱盖','Open the original canopy',out=True)
    else:
        g.begin('C02','Apply the instrument panel decal',
                '仪表图案在胶面，贴到透明片背面。完成后从驾驶员一侧能看到彩色仪表。',
                'Apply the printed adhesive face to the back of the clear lens. Check the colours from the pilot’s side.',view='left')
    slide = 'C:slide for transfer' if combined else 'console out'
    g.play(slide,'握住舱体，向前抽出控制台','Hold the cockpit and withdraw the console',
           out=True,omit='C09',drop=True)
    g.play('instrument panel','取下透明片 02_G','Lift the clear lens out of the console',out=True,
           base='C02_B',omit='C09',view='rear',cut=True)
    if combined:
        pilot_demo(g,True)
        g.play('sight','从前方送入瞄准镜，向下插回头侧','Bring the sight in from the front and lower it beside the helmet',
               view='topFront',carry='C02_C C02_D C02_E')
    g.play('apply display','将 09 贴在透明片背面','Apply 09 behind the clear lens',base='C02_G',cut=True,view='rear')
    g.play('instrument panel','将透明片装回控制台','Seat the lens in the console',view='rear',cut=True)
    g.play(slide,'从前方插回控制台双臂','Slide the console arms back around the pilot',cut=True)
    if not combined:
        g.play('test cover','试合舱盖','Test the closing arc')


def lattice(g, combined):
    if combined:
        g.begin('M10','Prepare the two side trusses',
                '一侧用 26、28、30，另一侧用 25、27、29。连杆圆端朝外，格栅朝下。',
                'Pair 26, 28 and 30 on one side, 25, 27 and 29 on the other. Keep disks out and vanes down.','C25 C26')
    else:
        g.begin('C04','Build both fuselage sides',
                '26、28 与 08 配对，25、27 与 07 配对。金色百叶在同一端，两侧先分开。',
                'Join 26 and 28 to 08, then 25 and 27 to 07. Keep the gold vanes together and leave the sides separate.','C25 C26')
    for side,cn,en in SIDES:
        g.play('vane extension '+side,'对正'+cn+'侧格架双齿，插入延伸段横翼','Slide the '+en+' vane wing over both keys',view=en)
        if combined:
            g.play('actuator '+side,'将'+cn+'侧连杆矩形卡块横向插入末端通窗','Push the '+en+' link tab sideways through the rectangular opening',view=en)
        else:
            g.play('inner lattice '+side,'将'+cn+'格架接到纵梁','Seat the '+en+' frame on its longeron',
                   base='C08' if side=='L' else 'C07',view=en,cut=True)


def base(g, combined):
    if combined:
        g.begin('M05','Prepare the display base',
                'C19 高圆销朝外，低方台朝内。装上两侧圆挡块 C13。后部三处凸起留给 A05，护栏留给胸甲。',
                'Point the tall round pins of C19 out and the low square pads in. Fit both C13 stops. Keep the rear posts for A05 and the guards for the chest.',
                'C01','topFront')
    else:
        g.begin('C10','Fit the stand details',
                '护栏的高鼓端朝向 13，弯肘在外。留出后方中槽给起落架，支座 19 四孔朝上。',
                'Face each tall drum toward stop 13 with the elbow out. Keep the centre slot clear for the strut and the four holes on 19 facing up.',
                'C01','topFront')
        g.play('plinth C11','装入护栏 11 的两端','Insert both ends of guard 11')
        g.play('plinth C12','装入另一侧护栏 12','Fit the opposite guard 12')
    for side,cn,en in SIDES:
        g.play('plinth C13_'+side,'插入'+cn+'圆挡块','Insert the '+en+' stop')
    g.play('plinth C19','对准双孔装入支座 19','Fit support 19 into the paired holes')


def cockpit(g):
    g.begin('C01','Remove and save the gunsight',
            '按清单核对四袋和预装件。只拿下瞄准镜 02_F 并单独保存，合体 M07 还要用。舱盖保持掀起。',
            'Check four bags and the preassembled parts. Keep sight 02_F for M07. Leave the canopy open.',
            'C02_A C02_H C02_B C02_C C02_D C02_E C02_F C02_G','left')
    g.play('uncover sight','向后掀起透明舱盖','Swing back the transparent canopy',out=True)
    g.play('remove sight','先抬起瞄准镜，再向前取出留存','Lift the sight clear, then bring it forward and set it aside',out=True,drop=True,view='topFront')
    dashboard(g, False)
    g.begin('C03','Engage the nose hooks, right first',
            '先让右钩越过窗口边，再将左钩压入凹位。合盖后检查前缘是否扣住 18。若留缝，重查两钩。',
            'Seat the right hook before pressing the left home. If the canopy does not latch to 18, recheck both nose hooks.',
            'C22_R','left')
    g.play('split prow','保持 22 两半合拢','Join the two halves of nose 22',view='topFront')
    g.play('nose cover','低尖端朝前，装 18','Fit 18 with its low tip pointing forward',view='topFront')
    g.play('test cover','重新掀起舱盖','Reopen the canopy',out=True)
    g.play('clear hooks','抬高驾驶舱，让挂钩对准机首窗口','Offer the raised cockpit to the nose openings',cut=True)
    g.play('seat hook R','先让机体右钩下落','Lower the right hook first',view='front')
    g.play('seat hook L','保持右钩对齐，再放低左钩','Keep the right aligned and lower the left',view='front')
    g.play('lift hooks','垂直按下两侧卡销，锁住机首','Press both studs straight down to secure the nose',
           view='front',focus='C02_C C02_D C22_L C22_R')
    g.play('close canopy','合上舱盖并扣住机首','Latch the canopy to the nose')
    lattice(g, False)
    g.begin('C05','Trap the bulkhead and return elbow',
            '先接一侧，再夹入后框与弯管，最后合另一边。检查上方斜槽和四个向下的管口。',
            'Attach one side, trap the bulkhead and elbow, then close the other. Check the upper slots and all four downward outlets.')
    g.play('side frame L','先将左框装到机身','Fit the left side to the cockpit',view='left',hide='C07 C25 C27')
    g.play('rear bulkhead','先接合后框 10 与弯管 14','Mate bulkhead 10 to elbow 14',base='C14',view='rear')
    g.play('capture pipe','后框入斜槽，弯管两侧矩形耳朝外','Slide in the bulkhead with the elbow keys facing out',view='rear',cut=True)
    g.play('side frame R','从右侧夹紧两件','Capture both parts with the right side',view='right')
    g.begin('C06','Fit the belly plate and its doors',
            '17 的黄框面朝外，小门靠机尾。托住底板，在 C09 用左右横销锁住。小门到 C13 再打开。',
            'Yellow frame out, doors aft. Support the plate until both C09 pins capture it. Reopen the doors at C13.',
            'C17','under')
    for side,cn,en in SIDES:
        g.play('fit leaf '+side,'把'+cn+'扇小门展到 110°，套入扁轴','Fit the '+en+' door over the flats at 110°',carry='C17_Door_L' if side=='R' else '')
        g.play('index leaf '+side,'把'+cn+'扇小门转回 90°，扣住转轴','Return the '+en+' door to 90° to retain the shaft',carry='C17_Door_L' if side=='R' else '')
    g.play('belly plate','从机腹向上装入底板','Seat the plate from below',cut=True)
    for side,cn,en in SIDES:
        g.play('access door '+side,'合上'+cn+'舱门','Close the '+en+' door',out=True)
    for side,cn,en in SIDES:
        left = side=='L'
        g.begin('C07' if left else 'C08','Assemble the '+en+' intake',
                ('用 16、21、04、30 和 06。' if left else '用 15、20、03、29 和 05。')+
                '百叶开口向前，连杆圆端露在后方，弯边绕开圆盘。',
                ('Use 16, 21, 04, 30 and 06. ' if left else 'Use 15, 20, 03, 29 and 05. ')+
                'Face the vanes forward. Keep the round link end exposed behind the shield.',
                'C16' if left else 'C15',en)
        g.play('yoke '+side,'对齐风道侧槽，平推支架两端到底','Line up the side slots and slide both ends of the yoke home')
        g.play('intake lid '+side,'从上方装进气盖','Fit the intake lid from above')
        g.play('actuator '+side,'让连杆凸块沿狭槽滑入','Slide the actuator lug into the slot',view='backLeft' if left else 'backRight')
        g.play('underside '+side,'从底部压入护片，让卡销扣入支架','Snap the lower shield into the yoke from below',view='under')
    g.begin('C09','Attach both intakes',
            '标记朝上，横销对准底板 17 的侧孔。平推两侧模块直到卡销回弹。开盖前先松开机首卡舌。',
            'Markings up. Line up the cross pins with plate 17. Push each side in until it latches. Release the nose catch to open the canopy.')
    for side,cn,en in SIDES:
        g.play('intake '+side,cn+'进气模块横推入扣，锁住 17','Slide in the '+en+' intake and capture 17',view=en,carry='C04 C06 C16 C21 C30' if side=='R' else '')
    g.play('canopy -RX','释放卡舌并开盖','Release the latch and open the canopy',view='left',out=True,game=True)
    g.play('canopy -RX','闭合舱盖，复核锁止','Close and relatch the canopy',view='left',game=True)
    base(g, False)
    g.begin('C11','Clip both wheels onto the strut',
            '轮毂朝外。沿分叉轴的斜面推入车轮，确认轮子能绕轴转动。支柱的插脚留在下方。',
            'Face the hubs out. Slide each wheel over the tapered axle and check it spins. Leave the lower tab exposed.','C23')
    for side,cn,en in SIDES:
        g.play('wheel '+side+' outward','装'+cn+'轮，轴端越过孔口后回弹','Fit the '+en+' wheel until the tip springs back',view=en)
    g.begin('C12','Insert the landing gear, then tilt',
            '支柱先竖直落座，再向后倾。上端靠近后方挡块，双轮仍落在底座上。',
            'Seat the upright strut before tilting it toward the back stops. Keep both wheels on the base.',view='left')
    g.play('upright +Z','竖直插到底','Insert the upright strut fully')
    g.play('tilt +RX','以轮轴为中心向后倾','Tilt back about the wheel axle')
    g.play('wheel L rotation|wheel R rotation','试转双轮','Spin both wheels',out=True,game=True)
    g.begin('C13','Mount the aircraft and test the canopy',
            '双扉完全打开后再放下机身，让底板矩形孔套上起落架顶部。机首朝向 19。',
            'Open both leaves fully before seating the belly socket over the strut. The nose faces support 19.')
    for side,cn,en in SIDES:
        g.play('access door '+side,'向外打开'+cn+'舱门','Open the '+en+' belly door',view='under')
    g.play('airframe +Z','对准支柱放下机身','Lower the fuselage onto the strut',view='left',cut=True)
    g.play('installed canopy -RX','解锁并掀开透明舱盖','Unlatch and open the canopy',view='left',out=True,game=True)
    pilot_demo(g,False)
    g.play('installed canopy -RX','关盖并锁定','Close and latch the canopy',view='left',game=True)
    g.play('installed wheel L rotation|installed wheel R rotation','转动两只机轮','Rotate both landing wheels',
           view='left',out=True,game=True,focus='C01 C23 C24_L C24_R')

def trunk(g):
    hub(g, True)
    ram(g, True)
    g.begin('M03','Spread both arms and engage the red strut',
            '先让开横销，插入红柱，合回两臂。扶住中座，逐侧略拉开臂与连杆，转入再推回。勿同时拔开两侧。',
            'Clear the pins, seat the post and close both arms. Support the cradle. Ease one side out at a time, swing its link in and reseat the arm.',
            view='backLeft')
    for side,cn,en in SIDES:
        g.play('open arm '+side,'暂时向外拉'+cn+'臂','Ease the '+en+' arm out',out=True,
               view='backLeft' if side=='L' else 'backRight')
    g.play('trunk pin','沿斜轴插入红色粗榫','Align and insert the sloped red post',view='left')
    for side,cn,en in SIDES:
        g.play('open arm '+side,'先合回'+cn+'臂，套住红柱横销',
               'Return the '+en+' arm over the cross pin',carry=g.groups['M02'],view='rear')
    for side,cn,en in SIDES:
        g.play('open arm '+side,'扶稳中座，略拉开'+cn+'臂和连杆',
               'Support the cradle, then ease out the '+en+' arm and link',
               carry=g.groups['M02'],out=True,view=en)
        g.play('swing link '+side,'转回'+cn+'侧小连杆','Return the '+en+' link to alignment',view=en)
        g.play('spread '+side,'收拢'+cn+'臂，同时套住横销','Slide the '+en+' arm back over the cross pin',view='rear')
    bars(g,True)
    base(g,True)
    g.begin('M06','Latch the torso to the stand',
            '底盘 C01 有三处凸起，中间为锁销，A05 底面有对应的孔。压到底后检查底脚贴平。',
            'Two locating pegs and a central catch on C01 enter A05. Check that the foot sits flat on the stand.')
    g.play('torso up','对正三孔，竖直落下躯干','Align all three holes and lower the torso',view='backLeft')


def transfer(g):
    dashboard(g,True)
    g.begin('M08','Remove the canopy and turn the side walls',
            '舱盖单独留存。两壁各转 90°，让导轨进入侧槽。前拉到止挡，再回推至卡舌锁住。',
            'Store the canopy separately. Turn the walls 90° and line up the rails. Pull to the stop, then push back to latch.')
    g.play('C:unclip for transfer','保持舱盖开启，从轴槽提起留存',
           'Lift the open canopy off its bearings and store it',out=True,drop=True,view='left')
    for side,cn,en in SIDES:
        other='C02_C' if side=='L' else 'C02_D'
        g.play('withdraw wall '+side,'水平抽出'+cn+'侧壁','Withdraw the '+en+' wall horizontally',view=en,out=True,carry=other)
        g.play('turn wall '+side,'将'+cn+'壁旋转四分之一圈','Turn the '+en+' wall a quarter turn',view=en,carry=other)
        g.play('pilot wall '+side,cn+'导轨滑入座板缺口','Engage the '+en+' rail in the seat slots',view=en)
    g.play('rear pipe','四口向下，从后方推入弯管 14','Insert elbow 14 from behind with all four ports down',view='rear')
    g.play('seat -Y','前拉座舱至限位，两侧弹片沿斜面脱扣','Pull to the stop as the rail ramps release both tongues',out=True,view='slide',game=True)
    g.play('seat -Y','回推并让弹片复位','Return the seat and let the tongues latch',view='slide',game=True)
    g.begin('M09','Connect the cockpit with the longerons',
            '先让 C08 前端浅入，再整舱靠近，抬升并对齐上下销。另一根纵梁从相反一侧插入。',
            'Start C08 partway. Present the cockpit low and raise it into line with both pins. Fit the second longeron from the other side.')
    g.play('first bearing','浅插第一根纵梁 C08','Start longeron C08 partway',view='left',bounds=(.8,.287))
    g.play('approach','低位托住驾驶舱，移向躯干','Bring the cockpit in low',view='left',cut=True)
    g.play('raise cabin','斜向上抬，对正两销','Lift diagonally to align both pins',view='left')
    g.play('longeron L','推到底，接好左侧纵梁','Finish seating the left longeron',view='left',bounds=(.287,0.))
    g.play('longeron R','从对侧装 C07','Seat C07 on the opposite side',view='right')
    lattice(g,True)
    g.begin('M11','Fit both side trusses',
            '金色格栅朝下，连杆圆端朝上。斜连杆、框边及上端销同时就位。','Keep the vanes low and disks up. Align the link, upper pin and frame edge together.')
    for side,cn,en in SIDES:
        g.play('lattice '+('1' if side=='L' else '-1'),'将'+cn+'侧框的大圆头背销对正纵梁孔，横推到底','Seat the '+en+' truss with the large hub pin in the longeron',view=en,carry='C26 C28 C30' if side=='R' else '')
    g.begin('M12','Seat the deck and twin front rods',
            '从前方斜插 A23。F06 下端入托板，上端接球座正面，颈球保持露出。',
            'Feed A23 from the front. Engage F06 with both the deck and the socket. Keep the main ball clear.')
    g.play('deck out','托板 A23 斜向插入','Feed deck A23 along the inclined slot',view='left')
    g.play('yellow fork','对准双孔，垂直装回 F06','Align the two holes and lower F06 straight down',view='topFront')


def chest(g):
    g.begin('M13','Build the chest hatch and side covers',
            'C17 改作胸门。先收好两扇小门，再把胸门和两侧盖板装到 A28。护栏跟随侧盖一起转动。',
            'C17 becomes the chest door. Fold in the small leaves before fitting the door and side panels to A28. The guards travel with the panels.',
            'A28 C17 C03 C04')
    for side,cn,en in SIDES:
        g.play('guard '+side,'将护栏插到'+cn+'侧盖','Fit the guard to the '+en+' cover',view=en)
    g.play('spoiler','让蓝色前缘 A34 的中央销卡进格栅','Snap trim A34 into the centre of the grille')
    for side,cn,en in SIDES:
        g.play('hinge leaf '+side,'把'+cn+'扇小门展到 110°，套入扁轴','Fit the '+en+' door over the flats at 110°',view=en,carry='C17_Door_L' if side=='R' else '')
        g.play('shut leaf '+side,'向内收好'+cn+'扇小门','Fold the '+en+' leaf in',view=en)
    g.play('chest hinge forward','将掀起的胸门接到横轴','Engage the raised hatch on the cross shaft',view='left',cut=True)
    for side,cn,en in SIDES:
        other='C03 C11' if side=='L' else ''
        g.play('fit flap '+side,'将展开的'+cn+'侧盖推入轴座','Slide in the open '+en+' panel',view='topFront',hide=other,cut=True)
    g.begin('M14','Mount the chest and fold it closed',
            '前门和两侧盖都掀起再安装。先落前门，再收侧盖。原图舱顶接点只作定位。',
            'Keep the door and flaps raised for installation. Close the door first. The contact at the top of the cockpit is a locator.')
    g.play('chest down','胸甲对准 A23 向下就位','Lower the open chest assembly onto A23',view='topFront')
    g.play('door -RX','先翻下前门 C17','Lower front hatch C17 first',view='left')
    for side,cn,en in SIDES:
        g.play('swing flap '+side,'收拢'+cn+'侧盖','Close the '+en+' panel')
    g.begin('M15','Fit the neck shields',
            '核对 C05、C06 的弧形缺口。让出球头与横轴，不压住胸甲。','Match the cut-outs in C05 and C06. Keep the ball and axle free of the chest.')
    for side,cn,en in SIDES:
        g.play('neck shield '+side,'装入'+cn+'颈甲','Fit the '+en+' neck shield',view=en)


def struts(g):
    g.begin('M16','Attach the large telescoping braces',
            '两组 F21 都保留缸底的活动脚，缸口改套 F16。缩短侧缸接上轴，让缸身随底脚下落伸长，脚扣入 C01。',
            'Keep the pivoting foot at the bottom of each F21. Fit the open end over F16. Shorten the brace to engage the upper pin, then extend it as the foot locks into C01.')
    for side,cn,en in SIDES:
        g.play('tube 21_'+side+' off 16 '+side,'将'+cn+'侧大缸 F21 套上 F16',
               'Slide the '+en+' F21 barrel onto F16',base='F16_'+side,view=en)
        heel(g,side,cn,en)
        g.play('|'.join('brace '+part+' '+side for part in ('rod','case','foot')),
               '缩短'+cn+'侧缸，让底脚随动并保持水平',
               'Shorten the '+en+' strut, keeping the foot level',view=en,out=True,free_linkage=True)
        g.play('top coupling '+side,'接入'+cn+'上轴，底脚暂时抬起','Fit the '+en+' top pin with the foot raised',view=en,cut=True)
        g.play('|'.join('brace '+part+' '+side for part in ('rod','case','foot')),
               cn+'缸同步伸长、转动，底脚落锁','Extend and pivot the '+en+' brace to latch the foot',view=en)
    balls(g,True)
    saddle(g,True)
    g.begin('M19','Fit the four neck cylinders',
            '后杆配 18，左前配 19、右前配 20。先抬侧盖，灰色槽帽朝外，套到底后将舌端销向内摆入纵梁。',
            'Use 18 at the back, 19 at front left and 20 at front right. Raise the side panels. Fit each sleeve with the slotted cap out, then swing its pin into the longeron.')
    for side,cn,en in SIDES:
        for end,where,word in (('rear','后','rear'),('front','前','front')):
            tag=end+' '+side
            if end=='front':
                g.play('access flap '+side,'暂时抬起'+cn+'侧盖','Raise the '+en+' panel for clearance',view=en,out=True)
            v=('backLeft' if side=='L' else 'backRight') if end=='rear' else en+'Beam'
            g.play('align rod '+tag,'向外摆开'+cn+where+'球头杆','Swing out the '+en+' '+word+' rod',view=v,out=True)
            g.play('feed sleeve '+tag,'沿杆轴套上'+where+'缸','Slide on the '+word+' cylinder',view=v)
            g.play('swing pair '+tag,cn+where+'缸下销摆入侧孔','Seat the '+en+' '+word+' lower pin',view=v)
            if end=='front':
                g.play('access flap '+side,'复位'+cn+'侧盖','Close the '+en+' panel',view=en)


def rotors(g):
    g.begin('M22','Clip the disks onto the short pins',
            'A07 的短端插入 F01。两只圆盘来自独立内构的底脚，销的长端朝向躯干。',
            'Fit the short end of A07 into F01. These disks were feet in Frame. Point the long ends toward the torso.',
            'A07_L A07_R')
    for side,cn,en in SIDES:
        g.play('rotor '+side+' outward','把'+cn+'盘装到短端','Clip the '+en+' disk onto the short end',view=en)
    g.begin('M23','Fit the shoulder rotors',
            '长端插进领甲下方的纵梁。两侧同高，圆盘可绕肩轴转动。','Seat the long ends in the longerons under the collar. Check height and spin both disks.')
    for side,cn,en in SIDES:
        g.play('shoulder '+side+' outward','把'+cn+'肩销长端压入躯干','Latch the '+en+' shoulder to the torso',view=en,carry='A07_L F01_L' if side=='R' else '')
    g.play('rotor L rotation|rotor R rotation','试转左右肩盘','Spin the shoulder disks',view='shoulders',out=True,game=True)


def combined(g):
    trunk(g)
    transfer(g)
    chest(g)
    struts(g)
    collar(g,True)
    rotors(g)
    crown(g,True)
    g.begin('M25','Attach the rear carrier and lowered chin',
            '取下后箍和两侧头甲。后盖保持下垂，直至第 32 步才合盖。已预装可跳过扁轴和摆臂的试拆。',
            'Remove the band and both shells. Keep the hatch hanging through M31. Skip the service checks on a preassembled kit.')
    unpack_helmet(g,True)
    g.play('jaw clip','竖放 A18，夹住面柱下轴','Fit A18 over the lower axle with the chin down',view='under')
    cheeks(g,True)
    eyes(g,True)
    inner_crest(g,True)
    head_frame(g,True)
    g.begin('M30','Remove the surrounds, fit the barrels and refit the surrounds',
            '耳部和头架不动。把双窗框向外直拔。A10 对 F08，A09 对 F07，弯臂止转舌平面朝下。',
            'Hold the head frames still. Pull both two-window surrounds out to the sides. Seat A10 on F08 and A09 on F07, flat down.')
    for side,cn,en in SIDES:
        g.play('take frame '+side,'取下'+cn+'炮座薄框，头架留在原位',
               'Remove the '+en+' surround only',out=True,drop=True,view=en,carry='A10' if side=='R' else '')
        g.play('barrel '+side+' outward','炮口朝前，沿异形孔插入'+cn+'炮管',
               'Point the muzzle forward and seat the '+en+' keyed barrel',view=en)
        g.play('reseat barrel '+side,'小销在上，从外侧装回'+cn+'双窗框',
               'Refit the '+en+' surround, small peg up',view=en)
    rear_frames(g,True)
    g.begin('M32','Refit both side panels and shut the rear hatch',
            '两片侧甲套回头架露出的接头。检查排气栅方向，后盖上翻后与后箍齐平。',
            'Seat the side panels on the exposed journals. Check the vent openings and close the rear hatch flush with the band.')
    side_shells(g)
    rear(g)
    gun_covers(g,True)
    crest(g,True)
    head_lock(g,True)
    g.play('installed door -RX','掀开胸前舱门','Raise the chest door',view='left',out=True,game=True,
           focus='C17 C02_A C02_H C04 C03 A28')
    for out,zh,en in ((True,'沿导轨前拉座舱，越过卡点到止挡','Pull the cockpit past the detents to the stop'),
                      (False,'推回座舱，检查后端锁止','Push the cockpit back until it latches')):
        g.play('installed seat -Y door open',zh,en,view='slide',out=out,game=True,focus='C17 C02_A C02_H C02_B C02_C C02_D')
    g.play('installed door -RX','座舱到位后再关门','Close the door once the seat is home',view='left',game=True,
           focus='C17 C02_A C02_H C04 C03 A28')
    g.play('installed rotor L rotation|installed rotor R rotation','转动双肩圆盘并复核整机','Turn both shoulder disks and inspect the build',
           view='shoulders',out=True,game=True)

    fitted_helmet(g)


chapters = dict(Armor=armor, Frame=frame, Cockpit=cockpit, Combined=combined)
