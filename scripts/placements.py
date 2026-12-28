"""Rigid placement of the same physical components in the four manual layouts.

All coordinates are in the design datum, in Blender units. A matrix maps a
point in a component's original drawing to the installed, untilted world or
to the head after pitch. No negative scales, mirroring or pose-specific meshes.
"""
import json
from math import atan2, cos, pi, radians, sin, sqrt
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
MODEL = json.loads((ROOT/'configs/model.json').read_text(encoding='utf-8-sig'))
SIDES = ((1, 'L'), (-1, 'R'))
MECHANISMS = json.loads((ROOT/'configs/mechanisms.json').read_text(encoding='utf-8-sig'))
TRUSS = MECHANISMS['support_truss']
SIDE_LINK = MECHANISMS['side_link']

# Instances made from the very same tool, including all four #17 rods.
REPEATS = {
    'Armor_07_R': 'Armor_07_L', 'Armor_08_R': 'Armor_08_L',
    'Frame_01_R': 'Frame_01_L', 'Frame_16_R': 'Frame_16_L',
    'Frame_17_Front_R': 'Frame_17_Front_L', 'Frame_17_Rear_L': 'Frame_17_Front_L',
    'Frame_17_Rear_R': 'Frame_17_Front_L', 'Frame_18_R': 'Frame_18_L',
    'Frame_21_R': 'Frame_21_L', 'Frame_21_Foot_R': 'Frame_21_Foot_L',
    'Cockpit_13_R': 'Cockpit_13_L', 'Cockpit_24_R': 'Cockpit_24_L'
}
# Extra physical components within the numbered sets. IDs of the original
# parts are retained, so assembly annotations remain valid.
SUBPARTS = {
    'Frame_07_Rim':'Frame_07','Frame_08_Rim':'Frame_08',
    'Armor_01_Arm_L':'Armor_01_L', 'Armor_01_Arm_R':'Armor_01_R',
    'Armor_01_Frame': 'Armor_01_D', 'Armor_02_A_R': 'Armor_02_A',
    'Armor_11_Ram': 'Armor_11', 'Frame_03_Neck': 'Frame_03_A',
    'Frame_03_Link_R': 'Frame_03_B', 'Frame_03_Link_L': 'Frame_03_C',
    'Frame_21_Foot_L': 'Frame_21_L', 'Frame_21_Foot_R': 'Frame_21_R',
    'Cockpit_02_G': 'Cockpit_02_B','Cockpit_02_H': 'Cockpit_02_A',
    'Cockpit_17_Door_L': 'Cockpit_17', 'Cockpit_17_Door_R': 'Cockpit_17'
}


def canonical(part_id):
    return REPEATS.get(part_id, part_id)


def translate(x=0., y=0., z=0.):
    t = np.eye(4)
    t[:3,3] = (x, y, z)
    return t


def turn(axis, angle):
    t = np.eye(4)
    i, j = (axis + 1) % 3, (axis + 2) % 3
    t[i,i] = t[j,j] = cos(angle)
    t[j,i], t[i,j] = sin(angle), -sin(angle)
    return t


def at(p, q, r=None):
    """Map pivot p to q, then rotate about q."""
    r = np.eye(4) if r is None else r
    return translate(*q) @ r @ translate(*(-np.array(p)))


def point(t, p):
    return t[:3,:3] @ p + t[:3,3]


def swing(p, a, q, b):
    """Pivot on an X axle with p-a pointing toward q-b, keeping length."""
    def angle(o, e):
        return atan2(e[2]-o[2], e[1]-o[1])
    return at(p, q, turn(0, angle(q,b) - angle(p,a)))


def head(mode):
    z = MODEL['head_bottom'][mode]
    pitch = radians(MODEL['head_pitch_deg'][mode])
    return at((0,.04,.49), (0,.04,z+.49), turn(0, pitch))


def crest_mount():
    """F09, F10 and F11 as one assembly in the unpitched Combined head."""
    return at((0,-1.45,1.93),(0,-1.878,2.376),turn(0,.061))


def armor(part, group, mode):
    combined = mode == 'Combined'
    if group == 'Helmet':
        return head(mode)
    base = .52 if combined else 0.
    n = int(part.split('_')[1])
    if n in (23,27,28,29,30,31,32,33,34):
        return translate(z=4.12 if combined else 0.)
    if n == 7:
        s = -1 if part.endswith('_R') else 1
        dest = (s*1.52,0,4.12) if combined else (s*1.133,.50,1.022)
        return at((1.133,.50,1.022), dest, turn(2, pi if s<0 else 0.))
    if part == 'Armor_08_R':
        return at((0,.14,1.67), (0,.14,1.67+base), turn(2, pi))
    if part == 'Armor_11_Ram' and combined:
        h = sqrt((.95-.396)**2 + (3.48-1.806-base)**2 - (.396-.103)**2)
        return swing((0,.396,1.806), (0,.103,1.806+h),
                     (0,.396,1.806+base), (0,.95,3.48))
    if n in (24,25) and combined:
        y,z = TRUSS['shoulder_yz']
        fy,fz = TRUSS['foot_yz']
        ty = TRUSS['tube_y']
        h = sqrt((y-fy)**2 + (z-fz)**2 - (y-ty)**2)
        return swing((0,y,z), (0,fy,fz),
                     (0,y,z+base), (0,ty,z+base+h))
    return translate(z=base)


def actuators(poses, s, side, combined, arm):
    def pair(shaft, casing, a, b, right):
        z = np.subtract(b,a)
        z /= np.linalg.norm(z)
        y = np.cross(z, (right,0,0))
        y /= np.linalg.norm(y)
        r = np.eye(4)
        r[:3,:3] = np.column_stack([np.cross(y,z), y, z])
        poses['Frame_'+shaft+'_'+side] = translate(*a) @ r
        poses['Frame_'+casing] = translate(*b) @ r
        if casing.startswith('21'):
            # Clock the hydraulic body independently about the round rod.
            # The trunnion stays horizontal even on a diagonally braced leg.
            axle=np.array([z[1],-z[0],0.])
            axle*=np.sign(axle[0]*s)/np.linalg.norm(axle)
            clocked=translate(*b)
            clocked[:3,:3]=np.column_stack([axle,np.cross(z,axle),z])
            poses['Frame_'+casing]=clocked
            if combined:
                # Keep both end axles parallel as the foot travels vertically
                # into its round plinth socket. The actuator telescopes between.
                poses['Frame_16_'+side]=clocked.copy()
                poses['Frame_16_'+side][:3,3]=a
            poses['Frame_21_Foot_'+side]=translate(*b) @ turn(2,atan2(axle[1],axle[0]))

    z = MODEL['head_bottom']['Combined' if combined else 'Frame']
    nose = point(arm, (s*.828,-1.339,.207))
    rear = point(arm, (s*.831,-.776,.423))
    stand = (s*1.02,1.263,.603)
    pair('17_Front', '19' if s>0 else '20', (s*.664,-.546,z-.206),
         (s*1.108,-.743,3.88) if combined else nose, 1)
    pair('17_Rear', ('18_' if combined else '21_')+side, (s*.664,.424,z-.206),
         (s*1.096,1.314,4.052) if combined else stand, s)
    pair('16', ('21_' if combined else '18_')+side,
         (s*1.026,.14,2.19) if combined else (s*.735,.02,z-.435),
         (s*1.635,-1.25,.777) if combined else rear, s)


def frame(mode):
    combined = mode == 'Combined'
    p, q = (0,.298,.515), (0,1.145,4.167)
    arm = at(p, q, turn(0, .849)) if combined else np.eye(4)
    neck = translate(z=3.60 if combined else 0.)
    poses = {'Frame_03_A': at(p, q, turn(0, 1.28)) if combined else np.eye(4),
             'Frame_03_Neck': neck, 'Frame_06': neck, 'Frame_15': neck}
    for s, side in SIDES:
        poses['Frame_03_'+('C' if s>0 else 'B')] = arm
        a, b = (s*.56,-1.019,.549), (s*.56,.233,1.179)
        link = swing(a,b,point(arm,a),(s*.56,.365,4.786)) if combined else np.eye(4)
        poses['Frame_03_Link_'+side] = link
        poses['Frame_01_'+side] = (translate(s*1.351,0,4.12) @ turn(1,s*pi/2)
                                  if combined else translate(s*1.02,1.263,0))
        actuators(poses, s, side, combined, arm)
    for n in (2,4,5,7,8,9,10,11,12,13,14):
        m = head(mode)
        if n in (9,10,11) and combined:
            m = m @ crest_mount()
        if n==12 and combined:
            # M29: the inner brow sits above the red optical visor, just
            # below the raised internal V, instead of behind the lenses.
            m = m @ translate(0,-.12,.598)
        poses[f'Frame_{n:02}'] = m
        if n in (7,8):
            poses[f'Frame_{n:02}_Rim'] = m
    return poses


def cockpit(mode):
    combined = mode == 'Combined'
    bay = ((translate(0,-2.925,4.251) @ turn(0,-pi/2)) if combined else
           (translate(0,2.63,1.979) @ turn(2,pi)))
    stand = translate(y=.882)
    poses = {'Cockpit_17': bay, 'Cockpit_01': np.eye(4) if combined else stand,
             'Cockpit_19': translate(y=-.29) if combined else stand, 'Cockpit_23': stand}
    for s, side in SIDES:
        pivot = (s*.365,.755,-.267)
        leaf = at(pivot, pivot, turn(1,-s*pi/2))
        poses['Cockpit_17_Door_'+side] = bay if combined else bay @ leaf
        poses['Cockpit_13_'+side] = translate((s-1)*1.34,-2.36 if combined else .882)
        axle = (0,.48,.825)
        poses['Cockpit_24_'+side] = stand @ at(axle, axle, turn(2,pi if s<0 else 0.))
        # Paired, handed covers and pods are different manual numbers.
        def set_pair(first, p, q, r=None):
            k = first + int(s>0)
            poses[f'Cockpit_{k:02}'] = at(p,q,r) if combined else np.eye(4)
        for first in (25,27):
            set_pair(first,(s*.76,-.557,3.024),(s*.76,-1.538,1.627),turn(0,pi/2))
            if not combined:
                poses[f'Cockpit_{first+int(s>0):02}'] = translate(x=s*.151)
        set_pair(7,(s*.737,-.236,2.491),(s*.912,-1.789,4.013),turn(0,.172))
        set_pair(5,(s*1.741,2.334,2.288),(s*.531,-.013,5.419),turn(1,-s*pi/2))
        set_pair(29,(s*2.102,1.482,2.796),(s*1.009,-.868,2.476),turn(0,SIDE_LINK['rod_angle']))
        p = (s*1.264,-1.64,3.940)
        r = turn(0,.266) @ turn(2,s*.087) @ turn(1,s*1.39) @ turn(0,.134)
        set_pair(3,(s*1.635,2.198,3.339),p,r)
        set_pair(11,(s*1.776,-.714,.519),p + r[:3,:3] @ (s*.527,-.098,.058),r)
        if not combined:
            # C10, pp.13–14. Swap the two equal pin centres. The tall
            # drum borders the deck stop. The chest mounting stays handed.
            a, b = (s*1.776,-1.312,.519), (s*1.537,-.034,.519)
            poses['Cockpit_'+str(11+int(s>0))] = stand @ at(a,b,turn(2,pi))
        poses['Cockpit_22_'+side] = (at((0,-4.719,2.175), (0,-1.873,3.296), turn(0,.413))
                                     if combined else np.eye(4))
    if combined:
        p, q = (0,-1.089,2.17), (0,-1.24,1.775)
        for key in ('02_A','02_B','02_G','02_H','09'):
            poses['Cockpit_'+key] = at(p,q)
        for key in ('02_C','02_D'):
            poses['Cockpit_'+key] = at(p, (.04775 if key.endswith('D') else -.04775,q[1]+.455,q[2]+1.11), turn(0,pi/2))
        poses['Cockpit_02_F'] = at((3.68,.44,-1.604), q)
        poses['Cockpit_14'] = at((0,2.598,2.731),(0,-.85,3.660))
    return poses


def installed(part, mode):
    return part != 'Cockpit_02_F' or mode == 'Combined'


def layouts(groups):
    ids = dict(groups)
    ids.update({k: groups[v] for k,v in REPEATS.items()})
    result = {}
    for mode in MODEL['modes']:
        out = {}
        poses = frame(mode) if mode in ('Frame','Combined') else {}
        if mode in ('Cockpit','Combined'):
            poses.update(cockpit(mode))
        for key, group in sorted(ids.items()):
            capsule, number, *_ = key.split('_')
            if mode == 'Combined':
                if int(number) in MODEL['combined_omit'][capsule] or key == 'Cockpit_02_E':
                    continue
            elif capsule != mode:
                continue
            if capsule == 'Armor':
                m = armor(key, group, mode)
            elif capsule == 'Frame':
                m = poses[key]
            else:
                m = poses.get(key, np.eye(4))
            if not np.allclose(m[:3,:3].T @ m[:3,:3], np.eye(3)) or np.linalg.det(m)<.999999:
                raise ValueError(f'Non-rigid pose {mode} {key}')
            out[key] = m
        result[mode] = out
    return result
