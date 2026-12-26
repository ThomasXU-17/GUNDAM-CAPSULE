import { language } from './i18n.js';

// Display names only. The original English names and IDs remain searchable.
const labels = {
  Rear_Carrier: '后脑承架', Swing_Ram: '支柱伸缩杆', Swivel_Housing: '颈部转座',
  Swing_Link: '摆臂连杆', Pivot_Foot: '枢轴底脚', Access_Door: '机腹舱门',
  Rear_Coronet: '头部后箍', Rear_Hatch: '头部后盖', Side_Armor: '侧面装甲', Swivel_Link: '侧甲活动臂',
  Sensor_Chassis: '传感器骨架', Crown_Shell: '头顶外壳', Forehead_Camera: '前额摄像头',
  Vulcan_Cowling: '火神炮护罩', Cannon_Surround: '炮座薄框', Pedestal_Foot: '支架底脚', Reflector_Foil: '反光贴',
  Shoulder_Pin: '肩部销轴', Double_Clevis: '双叉支架', Vulcan_Barrel: '火神炮炮管',
  Articulated_Spine: '关节支柱', Antenna_Key: '天线固定件', Visor_Brim: '目镜上沿',
  Crest_Keystone: '天线基座', V_Fin: 'V 字天线', Optical_Visor: '光学目镜',
  Respirator: '面罩', Cheek_Plate: '面颊护板', Mandible_Yoke: '下颌支架',
  Chest_Cradle: '胸部托架', Pivot_Truss: '转轴桁架', Mask_Spine: '面罩支柱',
  Collar_Back_Bridge: '领甲后横梁', Chest_Louvre: '胸部格栅', Collar_Rail: '领甲导轨',
  Collar_Front_Bridge: '领甲前横梁', Collar_Insert: '领甲嵌件', Chest_Blue_Spoiler: '胸部蓝色前缘',
  Display_Plinth: '展示底座', Pilot_Seat: '驾驶员与座椅', Console: '控制台',
  Sliding_Wall: '滑动舱壁', Gunsight: '瞄准镜', Marked_Cover: '标识盖板', Neck_Shield: '颈部护板',
  Main_Longeron: '机身主梁', Instrument_Decal: '仪表贴纸', Guard_Rail: '护栏',
  Deck_Stop: '平台限位件', Return_Elbow: '回弯件', Ventral_Hatch: '机腹舱盖',
  Stand_Receiver: '支架接口', Nose_Lattice: '机首框架', Trapezoid_Spar: '梯形梁',
  Vane_Extension: '延伸翼片', Actuator: '作动器', Shoulder_Rotor: '肩部转子',
  Articulated_Cradle: '活动托架', Swing_Arm: '摆臂', Occipital_Rail: '后脑导轨',
  Twin_Throttle: '双联节流阀', Cranial_Chassis: '头部骨架', Antenna_Hinge: '天线铰链',
  Antenna_Core: '天线内芯', Frontal_Visor: '前部目镜', Optical_Spine: '光学支柱',
  Face_Optics: '面部光学组件', Neck_Saddle: '颈部支座', Hinged_Rod: '铰接杆',
  Ball_Rod: '球头杆', Rear_Actuator: '后部作动器', Jaw_Actuator: '下颌作动器',
  Pivot_Actuator: '枢轴作动器', Brow_Bridge: '眉部横梁', Rear_Access_Hatch: '后检修盖',
  Instrument_Lens: '仪表透明片', Canopy: '驾驶舱盖', Aft_Bulkhead: '后舱壁', Intake: '进气口', Nose_Cowl: '机首外罩',
  Duct_Yoke: '风道支架', Landing_Strut: '起落架支柱', Landing_Wheel: '起落架机轮'
};

export function label(part, lang = language) {
  const where = lang === 'en'
    ? { Front: 'Front ', Rear: 'Rear ', L: 'Left ', R: 'Right ' }
    : { Front: '前', Rear: '后', L: '左', R: '右' };
  const rimSide = { Frame_07_Rim:'R', Frame_08_Rim:'L' }[part.id];
  const prefix = rimSide ? where[rimSide] : part.id.split('_').slice(2).map(s => where[s] || '').join('');
  if (lang === 'en') return prefix + (part.node.userData.item === 'V_Fin' ? 'V-Fin Antenna' : part.name);
  return prefix + (labels[part.node.userData.item] || part.name);
}
