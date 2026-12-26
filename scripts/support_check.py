"""Six small translation probes and a uniform-density static balance check.

Start from the *reopened* production meshes. These are deliberately forced
translations with the springs at rest. Positive intersection after a probe
is evidence of restraint in that direction. A clear endpoint says nothing
about a longer travel, a curved path or friction. Consult Travel.csv and the
flexure and guide checks for the intended assembly sequence.
"""
from collections import deque
from itertools import combinations
import math

from motion_check import CACHE, checked_scan, gap_box
from assembly_review import write_table
from placements import MODEL
from solid_mesh import solid, np
from scipy.spatial import ConvexHull

# A local design displacement, not a selected printer tolerance.
STROKE = .012
FLOOR_BAND = .00005
MIN_WITNESS = 1.e-11
AXES = ('+X','-X','+Y','-Y','+Z','-Z')


def supports(links, base):
    """Find a shortest path to a foot that opposes common downwards drift.

    For any nonempty set of off-table parts moving together along -Z,
    its path to the table must leave that set at least once. That edge
    witnesses an obstruction against an unmoved part at the probe stroke.
    This alone does not constrain independent rotations or staggered drops.
    """
    reverse = {k:[] for k in links}
    for part,targets in links.items():
        for mate in targets:
            reverse[mate].append(part)
    paths = {k:(k,) for k in sorted(base)}
    todo = deque(paths)
    while todo:
        key = todo.popleft()
        for other in sorted(reverse[key]):
            if other not in paths:
                paths[other] = (other, *paths[key])
                todo.append(other)
    return paths


def balance(geometry):
    # Signed tetrahedra give each part's first moment, with shared density.
    # Do not average vertices or per-part centres: detail density varies.
    weight = 0.
    moment = np.zeros(3)
    z0 = min(v[:,2].min() for v,f in geometry.values())
    feet = {}
    volumes = {}
    for key,(xyz,faces) in geometry.items():
        a,b,c = xyz[faces].transpose(1,0,2)
        dv = np.einsum('ij,ij->i',a,np.cross(b,c))/6
        volume = float(dv.sum())
        if not math.isfinite(volume) or volume <= 0:
            raise ArithmeticError('Invalid mass '+key)
        volumes[key] = volume
        weight += volume
        moment += np.sum((a+b+c)*dv[:,None],axis=0)/4
        floor = xyz[xyz[:,2]<=z0+FLOOR_BAND,:2]
        if len(floor):
            feet[key] = floor
    centre = moment/weight
    table = np.vstack(list(feet.values()))
    hull = ConvexHull(table)
    # scipy normalizes the half-plane equations of the convex envelope.
    margin = -max(hull.equations[:,:2] @ centre[:2] + hull.equations[:,2])
    if not 0 < margin < math.inf:
        raise ValueError('Check support polygon: '+str((feet.keys(),centre,margin)))
    return volumes, centre, float(z0), feet, hull, float(margin)


def intersections(bodies):
    """Translate each unordered pair only once per signed direction."""
    boxes = {k:v.bounding_box() for k,v in bodies.items()}
    pairs = [(i,j) for i,j in combinations(sorted(bodies),2)
             if gap_box(boxes[i],boxes[j])<=STROKE and
             bodies[i].min_gap(bodies[j],STROKE+1.e-6)<=STROKE+1.e-7]
    results = {k:{a:{} for a in AXES} for k in bodies}
    for index,axis in enumerate(np.eye(3)):
        pos,neg = AXES[2*index:2*index+2]
        moved = {k:v.translate(axis*STROKE) for k,v in bodies.items()}
        for i,j in pairs:
            for first,second in ((i,j),(j,i)):
                a,b = moved[first],bodies[second]
                x,y = a.bounding_box(),boxes[second]
                if gap_box(x,y)>0:
                    continue
                nested = (all(x[d]>=y[d] and x[d+3]<=y[d+3] for d in range(3)) or
                          all(y[d]>=x[d] and y[d+3]<=x[d+3] for d in range(3)))
                if not nested and a.min_gap(b,1.e-5)>1.e-9:
                    continue
                v = (a^b).volume()
                if not math.isfinite(v):
                    raise ArithmeticError('Invalid probe '+first+' '+second)
                if v>MIN_WITNESS:
                    results[first][pos][second] = v
                    results[second][neg][first] = v
    return results


def f(value):
    return format(value,'.10g')


def audit(mode):
    scan = checked_scan(mode)
    scale = scan['mm_per_bu']
    geometry = {}
    for row in scan['parts']:
        if row['installed']:
            key = row['id']
            with np.load(CACHE/mode/(key+'.npz')) as archive:
                geometry[key] = archive['xyz'],archive['triangles']
    volumes,centre,z,feet,hull,margin = balance(geometry)
    hits = intersections({k:solid(*vf) for k,vf in geometry.items()})
    paths = supports({k:h['-Z'] for k,h in hits.items()},feet)
    if len(paths)!=len(hits):
        raise ValueError(f'{mode}: check downward support of {sorted(hits.keys()-paths.keys())}')
    rows = []
    for k,h in sorted(hits.items()):
        path = paths[k]
        stops = {('plus_' if a[0]=='+' else 'minus_')+a[1].lower():' '.join(sorted(h[a])) for a in AXES}
        rows.append(dict(mode=mode,part=k,volume_BU3=f(volumes[k]),stroke_BU=f(STROKE),
                         stroke_mm=f(scale*STROKE),ground=k in feet,
                         open_probes=' '.join(a for a in AXES if not h[a]),
                         **stops,down_to_base=' '.join(path),
                         down_block_BU3=f(h['-Z'][path[1]]) if len(path)>1 else ''))
    result = dict(mode=mode,installed=len(geometry),sha256=scan['sha256'],ground=' '.join(sorted(feet)),
                  plane_z_BU=f(z),plane_band_BU=f(FLOOR_BAND),volume_BU3=f(sum(volumes.values())),
                  centroid_BU=' '.join(map(f,centre)),height_mm=f((centre[2]-z)*scale),
                  polygon_mm2=f(hull.volume*scale**2),margin_mm=f(margin*scale),
                  max_links=max(map(len,paths.values()))-1)
    print(f'{mode}: {len(rows)} installed, {len(feet)} on the plane, '
          f'COM margin {margin*scale:.3f} mm, {len(paths)} supported',flush=True)
    return rows,result


def main():
    probes,stability = [],[]
    for mode in MODEL['modes']:
        rows,balance_row = audit(mode)
        probes.extend(rows)
        stability.append(balance_row)
    write_table('Supports.csv',probes)
    write_table('Balance.csv',stability)
    print(len(probes)*len(AXES),'rigid translation probes,',len(stability),'balance checks')


if __name__=='__main__':
    main()
