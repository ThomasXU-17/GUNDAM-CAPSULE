// Each signed number names a one-based shot in the guide for this step.
// Negative means traverse that exact shot backwards, including its latch law.
// A sequence stays on one bench with the same parts throughout.
import { invertAction } from './teardown.js';

const choices = [
  ['hatch','M36',[2,3,4,5],'开胸门，拉出座舱','Open the hatch and slide out the seat',
    '把门掀到直角，拉到导轨止挡，再把座舱推回卡点。确认锁止后合门。','Raise the hatch 90°, draw the seat to the stops and push it back to the detent. Close the hatch once seated.','slide'],
  ['helmet','M36',Array.from({length:18},(_,i)=>i+7),'合体头甲完整开合','Open the fitted helmet',
    '保留额角和炮罩。顶盖打开至少 16°，额窗绕销前倾。提起传感器，高位需手扶。翻下后盖。侧甲摆开至少 16° 再展颊板，最后下翻面罩。收回时先合颊板再合侧甲，压回传感器再合顶盖。',
    'Keep the crest and gun covers on. Raise the roof at least 16°, tilt the window and support the raised sensor. Lower the rear hatch. Open the shells at least 16° before the cheeks, then lower the chin. Reverse to close. Fold in the cheeks before the shells and seat the sensor before the roof. Angles are model trials.','byShot'],
  ['display','M36',[2,3,7,8,10,11,12,13,14,15,16,17,18,19,20,21,23,24,4,5],
    '打开胸门、滑舱和头甲','Open the hatch, cabin and helmet',
    '先开门并拉出座舱。传感器留在槽底，额角和炮罩留在头上。第 10 段结束时暂停可查看整机开位。复位时先收头甲和座舱，最后关门。',
    'Open the door and draw the seat forward. Leave the sensor down, with the crest and gun covers on. Pause after move 10 for the open assembly. Close the helmet, retract the seat and close the door last.','byShot'],
  ['shells','A17',Array.from({length:16},(_,i)=>i+2),'独立外甲完整开合','Open the standalone helmet',
    '红柱和眼罩留在原位。掀开顶盖，额窗绕销前倾，再翻下后盖。侧甲摆开至少 16° 再展颊板。收回时先抬面罩，合颊板、侧甲和后盖。角度为模型试位。',
    'Leave the red post and visor in place. Raise the roof, tilt the window on its pin and lower the rear hatch. Open the shells at least 16° before the cheeks. Close the chin guard, cheeks, shells and rear hatch in order. Angles are model trials.','byShot'],
  ['rail','M08',[9,10],'近看座舱止挡和回锁','Inspect the seat detent',
    '观察滑动壁的缺口。两侧锁舌沿斜面向内让位，座舱回到底时弹回槽内。','Watch the notches in the rails. The two tongues flex inwards on the ramps and recover in the recesses.'],
  ['rotor','M36',[6],'转动双肩圆盘','Spin both shoulder discs',
    '两只圆盘沿各自的轴转动一周。试着从背面观察内侧的轴端。','Turn each disc once around its own shaft. Orbit to the rear to see the inner ends of the shafts.','left'],
  ['brace','M16',[-12,12],'侧缸伸缩与底脚锁止','Cycle a telescopic brace',
    '上端保持在轴上。解开底脚后，杆件和缸套同时转动，缸套沿杆缩回。','Leave the top pin seated. Release the foot and watch the rod and barrel pivot together as the strut shortens.'],
  ['cheek','M32',[-4,-3,3,4],'侧甲展开与拆装','Open and refit a side panel',
    '先转开活动臂，再沿方肩退出侧甲。回装时压到分叉销回弹，最后合拢。','Swing out the link before pulling the panel off the square boss. Reseat it until the pin recovers, then swing shut.'],
  ['saddle','M36',[-1,1],'松开双销，取下头部','Release the head from its saddle',
    '扶住头盔，沿双导槽提起。对准导槽压回时，两支卡销同时让位并复位。','Hold the helmet and lift along the two guides. Line them up on refitting so both pins flex and seat together.'],
  ['post', 'M03',[-11,-10,-9,-8,-7,-6,-5,-4,-3,3,4,5,6,7,8,9,10,11],'松开摆臂，退出红柱','Free the central cross pin',
    '扶住红柱和中座。逐侧拉开摆臂，转开小连杆，再收回摆臂。两根连杆都让开后，拉开双臂，斜向退出红柱。',
    'Support the post and cradle. Pull one arm out, pivot its link clear and slide the arm back. Repeat on the other side. Then spread both arms and withdraw the post at an angle.','lower'],
  ['collar', 'M21',[-3,3],'从侧面装卸左领甲','Slide the left collar on and off','左领甲与内衬一起向外抽。观察内衬如何同时退出前梁横槽和侧销。',
    'Slide the left panel and liner out together. Watch the liner clear the front rail and side pin at the same time.','topFront'],
  ['wings','A02',[1,-1],'同时展开两侧头甲','Swing both side panels',
    '两侧活动臂绕各自后轴转动。把视角转到上方，可以比较两边的展开角度。','The two links pivot on separate rear posts. Look from above to compare their opening angles.'],
  ['crown','A01',[2,3,-3,-2],'翻起与取下顶盖','Lift off the crown',
    '顶盖转到竖直时，槽口才对正扁轴。沿槽向上拔出，复装后放平锁住。','Stand the cover upright to align the slots with the flats. Lift the cover off, refit, then lower to retain it.'],
  ['panel','A06',[-10,6,9,10],'侧甲卡销拆装','Refit a side-panel catch',
    '向外转开侧甲，扶住活动臂。沿方肩拔出、压回侧甲，再让前端对位。','Open the side panel and steady the link. Withdraw and reseat the panel along its boss, then align the front.'],
  ['stand','A10',[-2,2],'折叠红色支柱','Fold the red stand',
    '支柱绕横轴折叠。转回立起位置时，扁轴和开口错开，支柱留在支架上。','Fold the post around the cross shaft. Raising it takes the flats out of alignment and keeps the post on the bracket.'],
  ['head','A17',[-1,1],'外甲头部换装','Detach the armored head',
    '沿红柱轴线提起头部，再将柱端的卡销压回头部内孔。','Lift the head along the red column. Press the split tip back into the socket in the head.'],
  ['rear','A02',[-6,6],'翻开后盖检查后窗','Inspect the rear window',
    '从背面观察。后盖下翻时露出后箍，重新合上后，检查红色窗口。','Look from behind. Lower the panel to uncover the band. Close it again and inspect the red window.'],
  ['bridge', 'A16',[-5,5],'前横梁双销同步拆装','Release both front rail catches',
    '托住两侧领甲，从正面平直取下 31。装回时字面朝前，两销同时对准并按入。','Support the side panels and pull 31 straight forward. Face the lettering towards you and align both pins to refit it.','topFront'],
  ['clevis', 'A12',[-3,3],'拆装双耳接头','Refit a clevis pin','扶住左支臂，沿孔轴拔出双耳接头。按回时观察开槽端如何穿过支臂并回弹。',
    'Steady the left arm and withdraw the clevis along the bore. Watch the split end recover as it passes through the arm.','leftBeam'],
  ['cradle','F01',[1,2,7,10,-10,-7,-2,-1],'折叠中座与双臂','Fold the centre cradle',
    '抽开双臂，立起中座，依次接合大轴与连杆端销。反向操作可收回到包装姿态。','Spread the arms, raise the centre and align each arm and link with its pins. Reverse to restore the packed position.','topFront'],
  ['socket','F04',[-4,4],'拆装球头杆','Release a ball joint',
    '从下方观察 15 的分瓣杯口。球头通过最宽处时，杯口向外张开，随后收回。','Look under part 15. The socket fingers open to pass the widest part of the ball, then close around it.'],
  ['heel','F05',[-2,-1,1,2],'底脚铰链解锁','Unlock a foot hinge',
    '把底脚转到扁轴与缺口平行，再沿槽取下。装回后转离该角度。','Rotate the foot until its slot aligns with the flats. Withdraw along the slot, then reseat and pivot it back.'],
  ['front','F06',[-5,-4,-3,3,4,5],'前缸摆开与主球头','Open the front struts',
    '先让两根前缸下端退出，再沿中轴分离主球头。装回时先扣中央球窝。','Swing both lower pins clear before lifting the main socket off the ball. Engage the socket first when refitting.'],
  ['neck','F12',[-1,1],'双卡销拆下头部','Release the two neck pins',
    '颈部双卡销同时让位。沿两条导槽提起头部，再平行压回。','Both neck pins release together. Lift along the paired guides and keep them parallel on refitting.'],
  ['sleeve','F03',[-1,1],'拆装伸缩杆与缸套','Separate a rod and barrel',
    '使 16 与 18 保持同轴。观察活塞杆在缸套孔内的行程，检查插入方向。','Keep 16 and 18 coaxial. Watch the rod travel through the barrel and check the insertion direction.'],
  ['elbows', 'F03',[-2,2],'双销同时退出侧缸','Release the two strut pins','托住上下弯头，水平移出左缸。上销离开中座环槽时，下销也从摆臂退出。',
    'Hold both elbows and draw the left strut straight out. As the upper pin releases, the lower one leaves the arm.','leftBeam'],
  ['antenna', 'F08',[-4,4],'用半框横销锁住内天线','Capture the inner antenna',
    '向外移开左半框，露出内天线根部的小孔。装回半框时，横销从侧面进入这个孔。','Draw the left half out to reveal the small hole in the antenna root. The pin on the frame enters that hole on refitting.','backLeft'],
  ['sensor','F11',[2,3],'试提内构传感器','Check the frame sensor slide',
    '扶住两片头架，沿导槽试提 13，手扶高位再压回。这是模型试动，行程按导槽推定。','Brace both head halves and hold 13 as you lift it along the guides. Reseat it in the same slots. Travel is inferred from the model.'],
  ['optics','M24',[8,9],'合盖前检查传感器','Check the sensor before closing the roof',
    '在两片半顶架之间试提 13，手扶高位。后镜压回槽底，再按 M24 装顶盖。成品试动见「合体头甲完整开合」。','Support part 13 while lifting it between the roof webs. Reseat the rear optic before fitting the roof in M24. For the installed trial, select “Open the fitted helmet”.'],
  ['canopy','C13',[4,9],'透明舱盖开合','Cycle the clear canopy',
    '机首的卡销释放后，舱盖绕后轴翻起。沿原弧线放下，让前缘重新锁定。','Release the nose catch before pivoting the canopy around its rear hinge. Lower it along the same arc to latch the front edge.'],
  ['pilot','C13',[4,5,6,7,8,9],'取放驾驶员','Remove and refit the pilot',
    '瞄准镜已取下。打开舱盖后让驾驶员前倾，背孔脱开方舌，再竖直提起。复装时双脚先下。','With the sight off, open the canopy. Tip the pilot forward to clear the seat tab and lift vertically. Lower the feet first on refitting.','left'],
  ['lift', 'C13',[-3,3],'整架机身离架与落座','Lift the airframe off the stand',
    '双门保持打开。底板与机身一起竖直离开支柱，放下时让支柱重新穿过矩形口。','Keep both doors open. Lift the airframe and its belly plate straight up. Lower the rectangular opening over the support to reseat it.'],
  ['intake', 'C09',[-2,2],'进气模块锁住底板','Secure the belly plate',
    '托住 17，松开右进气模块。切换「对位」里的两对编号，分别看上方卡销和下方横销。','Support 17 and release the right intake. Switch between the two pairs in Align to inspect the upper catch and lower cross pin.'],
  ['hooks','C03',[-8,-7,-6,-5,-4,4,5,6,7,8],'机首双钩拆装','Refit both nose hooks',
    '开盖后先退双销，再抬左钩和右钩。装回时右钩先入，左钩后落，最后同时压入双销。','Open the canopy, release both pins and lift the hooks, left first. Refit with the right hook first and press both pins home.','topFront'],
  ['service','C06',[-2,-1,1,2],'底门在 110° 才能拆下','Lift off a door at 110°',
    '从正常打开的 90° 再转 20°，让槽口对准扁轴。装回后转回直角，就能防止小门向下滑脱。','Go 20° past the usual 90° opening to line up the flats. Refit at 110°, then pivot back to 90° to retain the door.'],
  ['doors','C13',[-2,-1,1,2],'底部双扉开合','Cycle the underside doors',
    '机身还没装上支柱时，观察两扇小门独立转动。恢复全开后才能放下机身。','Before mounting the airframe, watch the two doors pivot independently. Both must be open to mount the airframe.'],
  ['strut','C12',[-2,2],'起落架前后倾转','Tilt the landing gear',
    '绕机轮横轴立起支柱，再向后倾到工作角度。观察轴心和底板的相对位置。','Bring the strut upright on its wheel axle, then tilt it back to the working angle. Watch the axle relative to the base.'],
  ['wheels','C13',[10],'转动起落架双轮','Spin the landing wheels',
    '轮架保持就位，沿横轴转动两只轮子。切换透视可以看见内侧轮毂。','With the strut in place, turn both wheels on the axle. Use X-ray to see the inner hubs.']
];

// M36 display uses the parked chest pose and the sensor at its lower stop.
// See helmet_pose.py for the additional pairs against the open door and seat.
// The underlying installation guide keeps its original preconditions.
function withOpenChest(step,shot) {
  const seat=step.actions[2], run=seat.runs[0], sensor=step.actions[8].runs[0];
  if (run.path!=='installed seat -Y door open' || run.start || run.center ||
      sensor.path!=='installed sensor rise') throw new Error('Check M36 display fixtures');
  const pose={...shot.pose,...seat.pose};
  const [x,y,z]=run.axis.map(v=>v*run.stop);
  for (const k of run.moving) pose[k]=[1,0,0,x,0,1,0,y,0,0,1,z];
  for (const k of sensor.moving) delete pose[k];
  return {...shot,pose};
}

export function activities(steps) {
  const entries=[];
  for (const [id,key,sequence,zh,en,tipZh,tipEn,view] of choices) {
    const index=steps.findIndex(s=>s.id===key);
    if (index<0) continue;
    const step=steps[index];
    const actions=sequence.map(i=>{
      const a=step.actions[Math.abs(i)-1];
      if (id==='display' && i>=7) return withOpenChest(step,a);
      if (i>0) return a;
      return invertAction(a);
    });
    entries.push({ ...step, index, activity:id, sequence, actions,
      view:view||actions[0].view, title:[zh,en], tip:[tipZh,tipEn] });
  }
  return entries;
}

// View the checked free approach plus the original fit as a continuous path.
// The two legs deliberately refer to the same drawing and the same shot.
export function fullPath(page,number,scale) {
  const shot=page.actions[number-1];
  const path=shot?.access;
  if (!path) return;
  const taking=!!page.taking;
  const start=path.before!==taking;
  const leg=taking?invertAction(path.leg):path.leg;
  const fit={...shot};
  if (path.label) {
    fit.label=taking?path.reverse:path.label;
    fit.reverse=taking?path.label:path.reverse;
  }
  const source=taking?-(shot.origin+1):(shot.origin??number-1)+1;
  const actions=start?[leg,fit]:[fit,leg];
  const r=leg.runs[0];
  const mm=(Math.abs(r.stop-r.start)*scale).toFixed(2);
  const hint=start ? [
    '先从完全分离处移近约 '+mm+' mm，再按第 2 段对接。反向可检查如何退出。',
    'Approach from clear of the assembly for about '+mm+' mm. Follow the second arrow to fit. Reverse to withdraw.'
  ] : [
    '先完成第 1 段，再沿第 2 段移动约 '+mm+' mm，直到两组完全分开。反向可查看装回过程。',
    'Complete the first move, then travel about '+mm+' mm along the second arrow until clear. Reverse to refit.'
  ];
  return {...page,activity:'path',path:number,fit:start?1:0,sequence:[source,source],
    view:shot.view,actions,tip:hint,title:shot.label};
}
