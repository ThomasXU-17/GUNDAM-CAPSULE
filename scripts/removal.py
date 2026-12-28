"""Reverse-shot captions for the manual. Reverse means reverse the current
operation, including the initial unpacking and the optional function tests.
"""

# An unsigned key describes the reverse of an ordinary insertion (back out).
# A leading '+' describes the reverse of an outward demonstration (return).
CAPTIONS = {
    '+sensor rise': ('沿导槽压回顶置监视器','Lower the sensor along its guides'),
    'sensor rise': ('沿导槽提起顶置监视器，遇限位即停','Lift the sensor to its stop'),
    '+pilot tilt': ('向后靠稳，背孔套住方舌','Ease the pilot back onto the tab'),
    'pilot tilt': ('扶稳座椅，驾驶员前倾 29°，背孔脱离方舌','Steady the seat and tilt the pilot forward 29° to release the tab'),
    '+pilot lift': ('保持前倾，双脚先下，放回驾驶员','Lower the tilted pilot feet first'),
    'pilot lift': ('保持前倾，向上提出驾驶员','Hold the pilot tilted and lift vertically'),
    '+camera cap': ('扣回摄像头前盖','Refit the camera cap'),
    'camera cap': ('向前取下摄像头盖','Remove the front camera cap'),
    '+crown hinge': ('向前合上顶盖','Fold the roof forward'),
    'crown hinge': ('掀起顶盖到拆卸角度','Raise the roof to its removal angle'),
    '+lift crown': ('沿扁轴装回顶盖','Refit the roof over the flats'),
    'lift crown': ('沿扁轴提起顶盖','Lift the roof off the flats'),
    '+crown bearing R': ('装回右半架','Refit the right half'),
    'carrier': ('将头顶从后架提起','Lift the crown clear of the carrier'),
    '+rear panel': ('绕横轴合上后盖','Swing the hatch shut'),
    '+rear pivot': ('后盖对齐扁轴插回','Refit the lowered hatch to the flats'),
    '+rear band': ('将带字后箍推回原位','Refit the marked rear band'),
    'rear band': ('从后方拔出带字后箍','Withdraw the marked rear band'),
    'rear pivot': ('保持后盖放低，从扁轴退出','Slide the lowered hatch off the axle'),
    'rear panel': ('向下翻开后盖','Lower the rear hatch'),
    'cheek yoke': ('向后抽开颊架，再向下移出','Slide the yoke back, then lower it out'),
    'jaw clip': ('把垂下的下巴向下取出','Slide the lowered chin off the axle'),
    'eye foils': ('分离眼窗背面的两片反光箔','Separate the two reflectors from the visor'),
    'optics': ('释放中间卡舌，向前拔出眼罩','Release the centre tab and withdraw the visor'),
    'chin hinge': ('向下翻开红下巴','Swing the chin down'),
    'brow local -Y': ('向前抽出 22 额架','Withdraw bridge 22'),
    'outer crest': ('分离双天线和眉檐','Separate the V-fin and brow'),
    'key local +Z': ('向上取出定位键 12','Lift out key 12'),
    'crest local -Y': ('向前拔出整组外天线','Withdraw the outer crest as a unit'),
    'lift folded ram': ('保持折叠角度，取出横轴','Lift the folded strut off the axle'),
    'fold ram': ('把红支柱转到折叠位置','Fold the red strut down'),
    'brace up': ('释放底销，提起支架','Release the base pin and lift the support'),
    'feed deck tab': ('保持前缘抬起，抽出后舌','Keep the nose raised and withdraw the rear tab'),
    'level deck': ('后舌留在槽口，略抬托板前缘','Leave the tab at the entrance and raise the front of the deck'),
    'cradle': ('沿斜槽稍向前拉，让后舌离开槽底','Pull the deck forward a little to free the rear tab'),
    'spoiler': ('沿中央销向前退出蓝色前缘','Ease the trim forward along the centre pin'),
    'grill': ('从托板提起格栅组件','Lift the grille off the deck'),
    '+rear rail R': ('扶住后梁，将两侧领甲一同推回','Hold the rear bridge and slide both rails back in'),
    'lower collar': ('保持导销浅插，向上提起整副领框','Lift the whole collar with both pilots engaged'),
    'seat left collar': ('解开左轴套，稍向外滑，勿脱开后梁','Release the left socket and slide it out slightly, keeping the pilot engaged'),
    'lower half frame': ('保持侧向间隔，向上取框','Keep the side offset and lift the half frame'),
    'seat right frame': ('释放右轴套，平移让开右销','Unlatch the right socket and slide clear'),
    'close left frame': ('释放左销，向外抽开左侧领甲','Release the left pin and remove the left rail'),
    'front bridge -Y': ('沿双销将前梁 31 平直向前拔出','Draw bridge 31 forwards along both snap pins'),
    'front rail R': ('将右侧横槽从前梁侧面滑出','Slide the right slot sideways off the front bridge'),
    'head +Z': ('释放颈部卡销，沿导向提起头部','Release the neck latch and lift the head along the guide'),
    'centre pivot': ('绕横轴折回中座','Fold the cradle back around the cross shaft'),
    '+unpack neck': ('沿原插孔推回蓝灰球座','Return the blue housing to its original sockets'),
    '+remove folded arm L': ('将左右臂重新套上折叠中座','Return both arms to the folded cradle'),
    '+blue neck': ('将蓝灰球座推回中座','Fit the blue housing back on the cradle'),
    'blue neck': ('从中座提起蓝灰转座','Lift the blue socket from the cradle'),
    'yellow fork': ('垂直提起 06，直到两柱退出','Lift 06 straight up until both pegs are clear'),
    'seat saddle': ('张开中央球窝，向上取下颈座','Open the central cup and lift the saddle'),
    'face seat': ('侧向取下面部内构','Remove the inner face sideways'),
    'top sensor': ('从侧面抽出顶部传感器','Withdraw the top sensor sideways'),
    'inner crest': ('向前取下内天线','Pull the inner antenna forward'),
    'visor': ('从正面取下眉框','Remove the brow frame from the front'),
    'rear lid': ('向后取下 02 后盖','Withdraw rear lid 02'),
    '+uncover sight': ('将舱盖合回预装位置','Return the canopy to its packed position'),
    '+remove sight': ('从前方送入瞄准镜，再向下放回头侧','Approach from the front and lower the sight beside the helmet'),
    '+console out': ('将控制台推回驾驶舱','Return the console to the cockpit'),
    '+instrument panel': ('装回仪表透明片','Refit the clear instrument lens'),
    'apply display': ('从透明片分离仪表贴','Separate the decal from the lens'),
    'instrument panel': ('从控制台取出透明片和仪表贴','Remove the lens and decal together'),
    'console out': ('沿驾驶员两侧向前抽出控制台','Withdraw the console arms past the pilot'),
    'test cover': ('向后掀起舱盖','Swing the canopy back'),
    '+test cover': ('放下舱盖','Lower the canopy'),
    'split prow': ('水平分开机首两半','Separate the two nose halves'),
    'nose cover': ('提起机首外罩 18','Lift off nose cover 18'),
    'clear hooks': ('保持抬高，抽离两只挂钩','Hold the cockpit high and slide both hooks clear'),
    'lift hooks': ('保持机首不动，垂直拔起两侧卡销','Hold the nose and lift both studs straight out'),
    'seat hook L': ('保持右钩入位，先抬左侧','Keep the right hook engaged and lift the left'),
    'seat hook R': ('抬起右钩，保持两钩高于窗口','Lift the right hook clear of its opening'),
    'close canopy': ('释放机首卡舌并开盖','Release the nose latch and open the canopy'),
    'rear bulkhead': ('斜向抽开后框与弯管','Slide the bulkhead off the elbow diagonally'),
    'capture pipe': ('从侧槽退出后框与弯管','Withdraw the bulkhead and elbow from the slots'),
    'belly plate': ('将底板从机腹向下取出','Lower the belly plate off the fuselage'),
    '+canopy -RX': ('合盖并扣住机首','Close and latch the canopy'),
    'canopy -RX': ('解开舱盖前缘并上掀','Unlatch and raise the canopy'),
    'upright +Z': ('保持竖直向上取出轮架','Lift out the upright landing gear'),
    'tilt +RX': ('将支柱绕轮轴转回竖直','Pivot the strut back to vertical'),
    '+wheel L rotation': ('反向转动双轮','Spin both wheels in reverse'),
    'airframe +Z': ('将机身从起落架上提起','Lift the fuselage off its strut'),
    'nose and neck': ('从中座取下机首斜架','Lift the nose assembly off the cradle'),
    'trunk pin': ('保持两臂张开，斜向退出红柱','Keep the arms apart and withdraw the inclined post'),
    'torso up': ('释放中间锁销，向上取下躯干','Release the centre catch and lift the torso'),
    'sight': ('提起瞄准镜，再向前取出留存','Lift the sight, move it forward and set it aside'),
    '+unclip for transfer': ('保持竖直，将舱盖套回扁轴','Refit the upright canopy onto the flats'),
    'rear pipe': ('保持两侧矩形耳平齐，向后退出弯管 14','Pull elbow 14 straight back with both keys level'),
    '+seat -Y': ('向后推回座舱并锁定','Slide the seat home and latch it'),
    'seat -Y': ('解除滑轨锁止，向前拉到止挡','Release the detents and pull the seat to the stop'),
    'first bearing': ('完全取下 C08','Remove C08 completely'),
    'approach': ('低位平移，移开驾驶舱','Move the lowered cockpit away'),
    'raise cabin': ('托住座舱斜向下移','Support the cockpit and lower it diagonally'),
    'longeron L': ('将 C08 退出到浅插位置','Withdraw C08 to partial engagement'),
    'longeron R': ('从右侧抽出纵梁 C07','Remove the right longeron C07'),
    'lattice 1': ('向外取下左侧框','Remove the left truss'),
    'lattice -1': ('向外取下右侧框','Remove the right truss'),
    'deck out': ('将 A23 向前斜拉出','Withdraw A23 along the incline'),
    'chest hinge forward': ('将抬起的胸门从轴座向前移出','Withdraw the raised door from its bearing'),
    'chest down': ('保持三面打开，提起胸甲','Lift off the chest with all three panels open'),
    'door -RX': ('向上掀开胸门','Raise the chest hatch'),
    '+door -RX': ('将胸门向下合拢','Lower the chest hatch'),
    '+rotor L rotation': ('反向转动两肩圆盘','Turn both shoulder disks in reverse'),
    'inner face': ('保持下巴与两颊打开，抽出 F14','Withdraw F14 with chin and cheeks open'),
}

for s,zh,en in [('L','左','left'),('R','右','right')]:
    def side(key,cn,english):
        CAPTIONS[key.replace('*',s)] = (cn.replace('*',zh),english.replace('*',en))
    side('crown bearing *','分离*半骨架','Remove the * crown half')
    side('fit cheek *','向上抽出*颊板','Lift out the * cheek')
    side('cheek *','向外打开*颊板','Open the * cheek')
    side('+cheek *','收回*颊板','Return the * cheek')
    side('barrel * outward','侧向抽出*炮管','Withdraw the * barrel sideways')
    side('side panel * release','压合开槽销，抽下*侧甲','Squeeze the stud and pull the * shell off')
    side('+side panel * release','把*侧甲套回活动臂','Refit the * shell over the swivel link')
    side('link pivot *','对准扁面取下*活动臂','Align the flats and slide off the * link')
    side('+link pivot *','让*活动臂的槽口套回扁轴','Slide the * link back over the axle flats')
    side('side swing *','绕后轴展开*侧甲','Swing the * shell out on its rear pivot')
    side('+side swing *','绕后轴收拢*侧甲','Swing the * shell closed')
    side('gun cover *','取下*炮罩','Remove the * cannon cover')
    side('bar '+('A25' if s=='L' else 'A24'),'同时拔出*支臂两端','Free both ends of the * arm')
    side('ear A08_*','托住支臂，沿轴拔出*双耳接头','Steady the arm and pull the * clevis straight out')
    side('pin * outward','解锁并拔出*肩销','Unlatch and remove the * shoulder pin')
    side('rail seam *','沿内衬卡销拉开*领甲','Pull the * rail off the liner pin')
    side('rear rail *','从后梁拆开*侧领甲','Remove the * rail from the rear bridge')
    side('+park link *','让*侧小连杆回到折叠位置','Return the * link to its folded angle')
    side('+lower linkage *','装回*侧连杆','Refit the * link')
    side('lower linkage *','从下轴取下*连杆','Remove the * link from its lower pivot')
    side('+arm *','从*侧套回大轴','Start the * arm back onto the axle')
    side('arm *','沿横轴向外退出*臂','Slide the * arm off the shaft')
    side('side pair *','让 16 上销收拢，两销同时向*侧拔出','Compress the upper pin on 16 and withdraw both pins on the *')
    side('ball coupling Frame_17_Front_*','张开*前球窝，退出球头杆','Open the * front cup and release the rod')
    side('ball coupling Frame_17_Rear_*','张开*后球窝，退出球头杆','Open the * rear cup and release the rod')
    side('heel slot *','沿扁面退出*底脚','Slide the * foot off the flats')
    side('heel tilt *','转动*底脚，对正扁轴','Turn the * foot to align the flats')
    side('foot disk * -Z','松开*底脚的盘心卡销','Release the centre latch on the * disk')
    side('+swing pair *','将*前缸转回原位','Return the * front cylinder')
    side('swing pair *','向外摆出*前缸下销','Swing the * front pin out of the arm')
    side('head frame *','向外取下*半头架','Remove the * head frame')
    side('vane extension *','抽离*侧格栅段','Remove the * vane extension')
    side('inner lattice *','分开*侧格架与纵梁','Separate the * truss and longeron')
    side('side frame *','向外取下*机身框架','Remove the * fuselage frame')
    side('index leaf *','把*扇小门再转 20°，对准扁面','Turn the * door 20° further to align the flats')
    side('fit leaf *','沿扁轴退出*舱门','Slide the * leaf off the flats')
    side('+access door *','向外打开*舱门','Open the * belly door')
    side('access door *','合上*舱门','Close the * belly door')
    side('yoke *','沿侧槽抽出*风道支架，直到内端完全离开','Slide the * duct yoke out until the inner end clears the vent')
    side('intake lid *','向上抬起*进气盖','Lift the * intake lid')
    side('actuator *','从狭槽抽出*连杆','Withdraw the * link from its slot')
    side('underside *','释放卡销，向下退出*护片','Release the catch and lower the * shield')
    side('intake *','托住底板，松开*进气模块并抽出横销','Support the plate. Unclip the * intake and withdraw its cross pin')
    side('wheel * outward','释放分叉轴，取下*轮','Release the split tip and remove the * wheel')
    side('nose clamp *','从球座取下*机首','Remove the * nose half from the socket')
    side('park arm *','连杆让开，退出*臂','Withdraw the * arm with its link parked')
    side('open arm *','向外拉开*摆臂，避开横销','Ease the * arm out to clear the cross pin')
    side('+open arm *','向内收回*摆臂','Bring the * arm back in')
    side('swing link *','向外转开*小连杆','Park the * link clear of its pin')
    side('spread *','拉开*臂，让横销脱开','Ease the * arm off the cross pin')
    side('+withdraw wall *','水平插回*侧壁','Reinsert the horizontal * wall')
    side('turn wall *','将*侧壁转回平放姿态','Turn the * wall back to horizontal')
    side('pilot wall *','让*侧壁脱开滑轨','Remove the * wall from the seat rail')
    side('guard *','取下*侧护栏','Remove the * guard')
    side('hinge leaf *','保持打开，沿轴取下*小门','Remove the open * leaf along its slot')
    side('shut leaf *','打开*小门到拆卸角度','Open the * leaf to its release angle')
    side('fit flap *','平移取下展开的*侧盖','Slide off the raised * flap')
    side('swing flap *','向上掀起*侧盖','Swing up the * flap')
    side('neck shield *','向外拉出*颈甲','Withdraw the * neck shield')
    side('+brace rod *','保持底脚水平，伸长*侧缸','Extend the * strut with the foot level')
    side('top coupling *','托起*底脚，退出上轴','Keep the * foot raised and free the upper pin')
    side('brace rod *','释放*底脚锁销，同步缩短支撑缸','Release the * foot latch and shorten the brace')
    side('access flap *','稍抬*侧盖，给前缸让位','Raise the * flap for access')
    side('+access flap *','将*侧盖放回原位','Return the * flap')
    for end,cn in [('rear','后'),('front','前')]:
        side('swing pair '+end+' *','向外转出*'+cn+'缸下销','Swing out the * '+end+' pin')
        side('feed sleeve '+end+' *','沿杆抽下*'+cn+'缸','Slide off the * '+end+' cylinder')
        side('+align rod '+end+' *','转回*'+cn+'球头杆','Return the * '+end+' rod')
    side('rotor * outward','释放短销，分离*盘','Release the short pin and remove the * disk')
    side('shoulder * outward','释放长销，抽出*肩组件','Release the long pin and remove the * shoulder')
    side('+take frame *','装回*炮座薄框','Refit the * cannon surround')
    side('reseat barrel *','取下*炮座薄框，炮管留在原位','Remove the * surround and leave the barrel in place')


def reverse_caption(run):
    name=run['path'].removeprefix('installed ')
    if name!=run['path']:
        from head_display import CUES
        if name in CUES:
            return CUES[name][3 if run['start']<run['stop'] else 2]
    if name=='cheek L' and run['stop']==35. and run['start']==70.:
        return '将两颊重新向外展开，给内脸让位','Swing both cheeks out again to clear the inner face'
    if name=='side swing L' and run['start']<run['stop']:
        return '绕后轴合拢两侧头甲','Swing both shells closed'
    if name=='seat -Y door open':
        name='seat -Y'
    if name=='slide for transfer':
        name='console out'
    if name.startswith('tube '):
        sleeve=name.split()[1]
        return '将缸套 F'+sleeve+' 沿杆轴退出','Slide sleeve F'+sleeve+' off the rod'
    if name.startswith(('plinth ','fin ','rear ')) and name.split()[1][0] in 'ACF':
        part=name.split()[1]
        return '取下 '+part,'Remove '+part
    if name.endswith(' blade'):
        return '从根座拔出 '+name[:3],'Remove blade '+name[:3]
    return CAPTIONS[('+' if run['start']<run['stop'] else '')+name]
