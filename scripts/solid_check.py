"""End-to-end geometry tests on the Blender-reopened, indexed triangles.

Run after print_scan.py or from verify.py. No welding, remeshing, discarding
triangles, correcting orientation, or unions are allowed at acceptance time.
"""
import argparse
from itertools import combinations
from pathlib import Path
import json
import hashlib
import math

from solid_mesh import ROOT, solid, np, self_hits, exposed, patches
from placements import MODEL, installed

# Separation in BU. A reciprocal interface must lie inside PROXIMITY.
# These are numerical model checks, not a specification for printed fits.
PROXIMITY = .002
MIN_GAP = .0001
BAD = ('open_edges','wire_edges','overused_edges','nonmanifold_vertices',
       'flipped_edges','welded_open','welded_overused','welded_flipped')


def check_mesh(key, points, tris, *, round_world=True):
    if not len(points) or not len(tris) or not np.isfinite(points).all():
        raise ValueError(f'{key}: empty or nonfinite mesh')
    a,b,c=points[tris].transpose(1,0,2)
    twice_area=np.linalg.norm(np.cross(b-a,c-a),axis=1)
    if twice_area.min()<=1.e-14:
        raise ValueError(f'{key}: zero area triangle')
    if len(np.unique(points,axis=0))!=len(points):
        raise ValueError(f'{key}: duplicate coordinates')
    if len(np.unique(tris))!=len(points):
        raise ValueError(f'{key}: loose points')
    edges=tris[:,[0,1,1,2,2,0]].reshape(-1,2)
    starts,ends=edges.T.astype(np.int64)
    directed=starts*len(points)+ends
    if len(np.unique(directed))!=len(directed) or not np.array_equal(
            np.sort(directed),np.sort(ends*len(points)+starts)):
        raise ValueError(f'{key}: edge not paired with exactly one opposite half-edge')
    # One material volume can hide enclosed negative shells. Require one
    # connected indexed skin as well, both for reopened scenes and trial STL.
    if sum(1 for _ in patches(points,tris))!=1:
        raise ValueError(f'{key}: detached surface or enclosed internal shell')
    if len(self_hits(points,tris)):
        raise ValueError(f'{key}: self-intersection')
    if round_world and len(self_hits(points.astype(np.float32).astype(float),tris)):
        raise ValueError(f'{key}: self-intersection after float32 world transform')
    body=solid(points,tris)
    if (not math.isfinite(body.volume()) or body.volume()<=0 or body.num_tri()!=len(tris)
            or body.num_vert()!=len(points) or len(body.decompose())!=1):
        raise ValueError(f'{key}: expected one complete, outward solid')
    return body


def clusters(graph):
    todo=set(graph)
    sets=[]
    while todo:
        stack=[todo.pop()]
        seen=set(stack)
        while stack:
            for nb in graph[stack.pop()]:
                if nb not in seen:
                    seen.add(nb)
                    todo.discard(nb)
                    stack.append(nb)
        sets.append(sorted(seen))
    return sorted(sets)


def clearance(mode, meshes):
    graph={i:set() for i in meshes}
    neighbors=[]
    bounds={k:body.bounding_box() for k,(body,_,_) in meshes.items()}
    tested=0
    candidates=0
    for i,j in combinations(sorted(graph),2):
        tested+=1
        a,b=bounds[i],bounds[j]
        if any(a[q]>b[q+3]+PROXIMITY or b[q]>a[q+3]+PROXIMITY for q in range(3)):
            continue
        candidates+=1
        left,x,f=meshes[i]
        right,y,g=meshes[j]
        gap=left.min_gap(right,PROXIMITY*1.01)
        if not math.isfinite(gap) or gap<MIN_GAP:
            raise ValueError(f'{mode}: {i} <> {j} gap {gap:g} BU, '
                             f'intersection {(left^right).volume():g} BU^3')
        if not any(a[q]>b[q+3] or b[q]>a[q+3] for q in range(3)):
            if exposed((x,f),(y,g)):
                raise ValueError(f'{mode}: {i} <> {j} triangle intersection')
            if not (left ^ right).is_empty():
                raise ValueError(f'{mode}: {i} <> {j} solid intersection')
        if gap<=PROXIMITY:
            graph[i].add(j)
            graph[j].add(i)
            neighbors.append([i,j,gap])
    groups=clusters(graph)
    if len(groups)!=1:
        raise ValueError(f'{mode} detached assemblies: {groups}')
    report={'pairs_checked':tested,'near_boxes':candidates,'contact_pairs':len(neighbors),
            'min_gap_bu':min(x[2] for x in neighbors),'attachment_groups':len(groups),
            'volume_overlaps':0,'surface_crossings':0}
    return report,neighbors


def required_interfaces(mode, neighbors, interfaces=None):
    """Direct witnesses guard against assemblies connected only through unrelated neighbors."""
    if interfaces is None:
        profiles=json.loads((ROOT/'configs/manufacturing.json').read_text(encoding='utf-8-sig'))
        interfaces=profiles['interfaces']
    lookup={frozenset((a,b)):gap for a,b,gap in neighbors}
    seen=set()
    checked=[]
    for name, spec in interfaces.items():
        modes=spec['modes']
        if not modes or not set(modes)<=set(MODEL['modes']) or not spec['pairs']:
            raise ValueError(f'{name}: invalid assembly modes or empty registry')
        if mode not in modes:
            continue
        for a,b in spec['pairs']:
            key=frozenset((a,b))
            if len(key)!=2 or key in seen:
                raise ValueError(f'{mode}: duplicate or invalid interface {a} / {b}')
            seen.add(key)
            if key not in lookup or not MIN_GAP<=lookup[key]<=PROXIMITY:
                raise ValueError(f'{mode}: missing direct interface {name} {a} / {b}')
            checked.append((name,a,b,lookup[key]))
    return checked


def audit_mode(mode, folder):
    scan=json.loads((folder/'scan.json').read_text(encoding='utf-8'))
    if scan['mode']!=mode or len(scan['parts'])!=MODEL['part_counts'][mode]:
        raise ValueError(f'{mode} wrong scan input')
    if scan.get('surfaces'):
        raise ValueError(f'{mode} Blender surface hits: {scan["surfaces"]}')
    meshes={}
    for row in scan['parts']:
        key=row['id']
        failures={k:row[k] for k in BAD if row[k]}
        if failures or row['installed']!=installed(key,mode):
            raise ValueError(f'{mode} {key}: {failures} or wrong installed flag')
        dump=folder/(key+'.npz')
        if hashlib.sha256(dump.read_bytes()).hexdigest()!=scan['arrays_sha256'][key]:
            raise ValueError(f'{mode} {key}: stale mesh arrays')
        with np.load(dump) as ar:
            xyz,faces=ar['xyz'],ar['triangles']
            if len(ar['crossings']):
                raise ValueError(f'{mode} {key}: Blender self-intersections')
        body=check_mesh(key,xyz,faces)
        if row['installed']:
            meshes[key]=(body,xyz,faces)
    result,neighbors=clearance(mode,meshes)
    result.update({'required_interfaces':len(required_interfaces(mode,neighbors)),
                   'closed_single_solids':len(scan['parts']),'self_intersections':0,
                   'open_edges':0,'nonmanifold_edges':0,'nonmanifold_vertices':0})
    print(mode, result, flush=True)
    return result,neighbors


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--cache',type=Path,default=ROOT/'cache/print_audit')
    ap.add_argument('--checkpoints',type=Path,default=ROOT/'checkpoints')
    args=ap.parse_args()
    lib=args.checkpoints.parent/'assets/Parts.blend'
    library_hash=hashlib.sha256(lib.read_bytes()).hexdigest()
    results={}
    for mode in MODEL['modes']:
        path=args.checkpoints/(mode+'.blend')
        folder=args.cache/mode
        doc=json.loads((folder/'scan.json').read_text(encoding='utf-8'))
        if (doc['sha256']!=hashlib.sha256(path.read_bytes()).hexdigest()
                or doc.get('parts_sha256')!=library_hash):
            raise ValueError(f'Stale scan for {mode}. Run print_scan.py again.')
        summary,neighbors=audit_mode(mode,folder)
        results[mode]=dict(sha256=doc['sha256'],parts_sha256=library_hash,
                           scan_sha256=hashlib.sha256((folder/'scan.json').read_bytes()).hexdigest(),
                           summary=summary,contacts=neighbors)
    (args.cache/'solids.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
