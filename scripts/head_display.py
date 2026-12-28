# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise the fitted helmet without removing the crest, covers or face.

All motions refer to the pitched, installed head. The demonstration follows
the end of the manual and is reversible. It does not change the intervening
assembly and release angles. Keep previous motions as actual fixtures, never
as hidden obstacles. See revision0310/Review.md for the source views.
"""
from dataclasses import replace

from helmet_links import ANGLE, mount
from hinges import CHEEK, CROWN, FOREHEAD, JAW, HINGE_ANGLES
from nape_register import NAPE_FINAL
import placements


def operations(mode):
    """Two independent groups, starting with the roof for the guide."""
    from assembly_review import Joint, Slide
    m=placements.head(mode)
    limits=placements.MECHANISMS['head_display']
    def pivot(at,axis,sign=1):
        return Joint(tuple(placements.point(m,at)),tuple(sign*m[:3,axis]))

    yield 'crown hinge', {'Armor_02_B'}, pivot(CROWN,0,-1), limits['crown_deg']
    yield 'forehead tilt', {'Armor_02_C'}, pivot(FOREHEAD,0), limits['forehead_deg']
    if mode=='Combined':
        yield ('sensor rise', {'Frame_13'}, Slide(tuple(m[:3,2])),
               placements.MECHANISMS['sensor_slide'][mode]['lift'])
    yield 'rear panel', {'Armor_01_D'}, pivot(NAPE_FINAL,0,-1), HINGE_ANGLES['nape']
    for sign,side in placements.SIDES:
        yield ('side swing '+side, {'Armor_01_'+side,'Armor_01_Arm_'+side},
               pivot(mount(sign),2,sign), ANGLE)
    for sign,side in placements.SIDES:
        cheek='Armor_20' if sign>0 else 'Armor_19'
        yield ('cheek '+side, {cheek}, pivot((sign*CHEEK[0],*CHEEK[1:]),2,sign),
               limits['cheek_deg'])
    yield 'chin hinge', {'Armor_18'}, pivot(JAW,0), HINGE_ANGLES['jaw']


def paths(mode,groups,angles,samples,face_first=False):
    step='M36' if mode=='Combined' else 'A17'
    assembly=groups[step]
    series=list(operations(mode))
    if face_first:
        i=next(i for i,item in enumerate(series) if item[0]=='rear panel')
        series=series[i:]+series[:i]
    fixtures=[]
    for name,parts,op,stop in series:
        angular=hasattr(op,'center')
        offsets=sorted({x for x in angles if x<=stop}|{stop}) if angular else samples(stop)
        yield (step,'installed '+name,'deg' if angular else 'BU',
               parts,assembly-parts,offsets,replace(op,fixtures=tuple(fixtures)))
        fixtures.append((tuple(sorted(parts)),op,stop))


# Each shot has an opening cue and a closing cue. Demonstrations are skipped
# in the automatic disassembly, but can also be played backwards on their own.
CUES={
    'crown hinge': ('left','A02_B A02_A A02_A_R A03 A04',
        ('模型试位。扶住后轴，掀起顶盖，保留两侧炮罩','Model trial. Support the rear hinge. Leave both gun covers on and lift the roof.'),
        ('检查后耳仍在轴上，向前合盖','Check both ears are seated and lower the roof.')),
    'forehead tilt': ('right','A02_C A02_A A02_A_R A14 A03 A04',
        ('扶住半架，绕横销前翻白色额窗，勿向前拔','Support the frame. Tip the white window on its pin without pulling it out.'),
        ('抬回额窗，检查两侧轴瓦','Return the window and check both hinge cups.')),
    'sensor rise': ('sensorWell','F13 A02_A A02_A_R A02_C',
        ('顶盖至少开 16°。沿槽提起传感器，到止肩即停，高位需手扶','Open the roof at least 16°. Lift the sensor to its stops and support it by hand.'),
        ('先将传感器压到底，确认后镜落槽','Lower the sensor fully. Check that the rear optic sits in its groove.')),
    'rear panel': ('backLeft','A01_D A01_C A01_Frame',
        ('扶住后架，向下翻开后盖','Hold the frame and fold the rear hatch down.'),
        ('两侧收齐后再向上翻合后盖','Close the rear hatch after seating both shells.')),
    'chin hinge': ('front','A18 A26 A17 A19 A20',
        ('扶住面柱，向下翻开面罩','Support the post and tip the chin guard down.'),
        ('抬回面罩，检查红叉仍抱住横销','Raise the chin guard. Check both red forks are on the pin.'))
}
for side,zh,en,cheek in (('L','左','left','A20'),('R','右','right','A19')):
    CUES['side swing '+side]=(en,'A01_'+side+' A01_Arm_'+side+' A13 A01_D',
        ('托住'+zh+'侧甲，连同摆臂一起向外转','Support the '+en+' shell and swing it out with its arm.'),
        ('收回'+zh+'侧甲，前唇落在额架外侧','Close the '+en+' shell with its front lip outside the brow.'))
    CUES['cheek '+side]=(en,cheek+' A17 A18 A21',
        ('先将'+zh+'侧甲摆开至少 16°。保留眼罩，绕立轴展开'+zh+'颊板','Swing the '+en+' shell out at least 16°. Keep the visor on and open the '+en+' cheek.'),
        ('先合'+zh+'颊板，侧甲保持展开','Return the '+en+' cheek while the shell is still open.'))


def play(guide):
    series=list(operations(guide.mode))
    for out in (True,False):
        for name,_,_,_ in series if out else reversed(series):
            view,focus,opening,closing=CUES[name]
            guide.play('installed '+name,*(opening if out else closing),
                       view=view,out=out,game=True,focus=focus)
