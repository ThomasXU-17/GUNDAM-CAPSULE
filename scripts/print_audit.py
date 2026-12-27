"""Measure closed-shell overlap using the read-only dump produced by print_scan.py."""
from pathlib import Path
from itertools import combinations
from importlib.metadata import version
import csv
import hashlib
import json
import math
import sys

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / 'cache/print_audit'
OUT = ROOT / 'references/data/engineering/print'
VOLUME = 1.e-6  # BU^3. Numerical reporting threshold, not a fabrication clearance.
LENGTH = 1.e-6  # BU. Inflate the candidate set for the disconnected-group check.
sys.path.insert(0, str(CACHE / 'lib'))
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import ConvexHull
from manifold3d import Manifold, Mesh64, OpType, ManifoldError


def groups(n, a, b):
    graph = coo_matrix((np.ones(len(a), dtype=bool), (a, b)), shape=(n, n)).tocsr()
    return connected_components(graph, directed=False)


def inspect_arrays(xyz, tris, hits):
    # Group indexed triangles through shared vertices. Disconnected index sets
    # can still be geometrically touching, intersecting or completely nested.
    a, b, c = tris.T
    count, labels = groups(len(xyz), np.r_[a, b], np.r_[b, c])
    lo = np.full((count, 3), np.inf)
    hi = -lo.copy()
    np.minimum.at(lo, labels, xyz)
    np.maximum.at(hi, labels, xyz)
    distance = np.maximum(0, np.maximum(lo[:, None]-hi[None, :], lo[None, :]-hi[:, None]))
    near = np.linalg.norm(distance, axis=2) <= LENGTH
    nboxes, _ = groups(count, *np.nonzero(near))
    by_tri = labels[a]
    pairs = by_tri[hits]
    internal = pairs[:, 0] == pairs[:, 1]
    suspect = set(map(int, pairs[internal, 0]))
    rows = np.argsort(by_tri, kind='stable')
    sets = np.split(rows, np.cumsum(np.bincount(by_tri, minlength=count))[:-1])
    closed = []
    rejected = 0
    inverted = 0
    for i, indices in enumerate(sets):
        if not len(indices) or i in suspect:
            rejected += 1
            continue
        ids, inverse = np.unique(tris[indices], return_inverse=True)
        points = xyz[ids]
        triangles = inverse.reshape(-1, 3).astype(np.uint64)
        try:
            # Preserve a face tag through the mesh round trip used by
            # flexure probes. A tag-less Manifold returns a zero-length array.
            tags = indices.astype(np.uint64)
            body = Manifold(Mesh64(points, triangles, face_id=tags))
            vol = body.volume()
            if not math.isfinite(vol) or abs(vol) < 1.e-13:
                rejected += 1
                continue
            if vol < 0:
                inverted += 1
                body = Manifold(Mesh64(points, triangles[:, ::-1].copy(), face_id=tags))
            closed.append(body)
        except ManifoldError:
            rejected += 1
    surface_hits = len(hits) - int(internal.sum())
    info = dict(islands=count, separate_groups=int(nboxes),
                self_hits=int(internal.sum()), inter_island_hits=surface_hits,
                excluded_islands=rejected, reversed_islands=inverted,
                hull=float(ConvexHull(xyz).volume))
    return info, closed


def union(components):
    if not components:
        return None
    body = Manifold.batch_boolean(components, OpType.Add)
    v = body.volume()
    total = sum(m.volume() for m in components)
    if not math.isfinite(v) or v <= 0 or v > total + VOLUME:
        raise ArithmeticError(('Unexpected union volume', v, total))
    return body


def collision(a, b):
    shared = (a ^ b).volume()
    if not math.isfinite(shared) or shared < -VOLUME or shared > min(a.volume(), b.volume()) + VOLUME:
        raise ArithmeticError(('Unexpected intersection volume', shared))
    return max(0., shared)


def sample_paths(mode, solids):
    # Screening probes on paired interfaces, not a motion planner.
    paths = []
    if mode == 'Cockpit':
        # Hinge axis from canopy(p). In flightdeck the offset is (0, -1.089, 2.17).
        center = (0., -1.089+.843, 2.17+1.811)
        def opened(m, angle):
            return m.translate(tuple(-v for v in center)).rotate((-angle, 0., 0.)).translate(center)
        paths = [
            ('Cockpit_01', 'Cockpit_23', '+Z', [.10,.04,.03,.02,.01,0.], lambda m,t:m.translate((0,0,t))),
            ('Cockpit_23', 'Cockpit_24_L', '+X', [.18,.15,.14,.10,.05,0.], lambda m,t:m.translate((t,0,0))),
            ('Cockpit_02_D', 'Cockpit_02_E', '-RX', range(0,91,5), opened),
        ]
    if mode == 'Combined':
        paths = [('Armor_07_L', 'Frame_01_L', '+X', [.36,.30,.25,.20,.15,.10,.05,0.],
                  lambda m,t:m.translate((t,0,0)))]
    from retainers import CATCHES, squeezed
    latches={(p.male,p.female):p for p in CATCHES if p.mode==mode}
    rows=[]
    for a,b,axis,samples,move in paths:
        if a not in solids or b not in solids:
            continue
        joint=latches.get((a,b))
        fixed=squeezed(solids[a],joint) if joint else solids[a]
        for t in samples:
            rows.append(dict(mode=mode, fixed=a, moving=b, motion=axis, offset=t,
                             squeeze=joint.pin if joint else '',
                             intersection=collision(fixed, move(solids[b],t))))
    return rows


def audit(mode, standalone, *, checkpoints=ROOT / 'checkpoints', cache=CACHE):
    folder = cache / mode
    doc = json.loads((folder / 'scan.json').read_text(encoding='utf-8'))
    path = checkpoints / f'{mode}.blend'
    if hashlib.sha256(path.read_bytes()).hexdigest() != doc['sha256']:
        raise RuntimeError(f'Rerun print_scan.py for {mode}')
    if doc.get('parts_sha256'):
        library=checkpoints.parent/'assets/Parts.blend'
        if hashlib.sha256(library.read_bytes()).hexdigest()!=doc['parts_sha256']:
            raise RuntimeError(f'Rerun print_scan.py for {mode}: library changed')
    # A trial may deliberately inspect a broken model. Only display the
    # stricter assembly data if the entire verified scan is still current.
    attestation = cache / 'solids.json'
    if attestation.is_file():
        proof = json.loads(attestation.read_text(encoding='utf-8')).get(mode, {})
        if (proof.get('sha256') == doc['sha256']
                and proof.get('parts_sha256') == doc.get('parts_sha256')
                and proof.get('scan_sha256') == hashlib.sha256((folder / 'scan.json').read_bytes()).hexdigest()):
            doc['geometry'] = proof['summary']
            doc['contacts'] = proof['contacts']
    solids, bounds, records = {}, {}, {}
    print('Auditing', mode, flush=True)
    for row in doc['parts']:
        key = row['id']
        dump = folder / (key + '.npz')
        if 'arrays_sha256' in doc and hashlib.sha256(dump.read_bytes()).hexdigest() != doc['arrays_sha256'][key]:
            raise RuntimeError(f'Rerun print_scan.py for {mode}: stale arrays for {key}')
        with np.load(dump) as z:
            info, components = inspect_arrays(z['xyz'], z['triangles'], z['crossings'])
            bounds[key] = (z['xyz'].min(axis=0), z['xyz'].max(axis=0))
        row.update(info)
        if mode == 'Combined':
            row['hull_change_pct'] = 100 * (info['hull']/standalone[key] - 1)
        else:
            standalone[key] = info['hull']
        body = union(components)
        row['solid_volume'] = body.volume() if body is not None else 0.
        row['internal_excess'] = max(0., sum(x.volume() for x in components)-row['solid_volume'])
        row['interferences'] = 0
        records[key] = row
        if row['installed'] and body is not None:
            solids[key] = body
        if body is None:
            print('No valid shell', key, flush=True)
    contacts = []
    for a, b in combinations(solids, 2):
        lo = np.maximum(bounds[a][0], bounds[b][0])
        hi = np.minimum(bounds[a][1], bounds[b][1])
        if np.any(hi <= lo):
            continue
        v = collision(solids[a], solids[b])
        if v <= VOLUME:
            continue
        smaller = min(records[k]['solid_volume'] for k in (a, b))
        contacts.append(dict(mode=mode, a=a, b=b, intersection=v, pct_smaller=100*v/smaller))
        for key in (a, b):
            records[key]['interferences'] += 1
    contacts.sort(key=lambda p: -p['intersection'])
    doc['pairs'] = contacts
    proven = {(p['a'],p['b']) for p in contacts}
    doc['surface_only'] = [pair for pair in doc['surfaces'] if tuple(pair) not in proven]
    doc['paths'] = sample_paths(mode, solids)
    doc['threshold'] = VOLUME
    doc['manifold'] = version('manifold3d')
    print(mode, len(contacts), 'pairs,', sum(r['interferences'] > 0 for r in records.values()),
          'parts,', sum(r['excluded_islands'] for r in records.values()), 'excluded islands', flush=True)
    (cache / f'{mode}.json').write_text(json.dumps(doc, indent=2), encoding='utf-8')
    return doc


def spreadsheet(name, rows, out=OUT):
    with (out / (name + '.csv')).open('w', encoding='utf-8-sig', newline='') as stream:
        columns = list(dict.fromkeys(k for row in rows for k in row))
        if name=='Pairs':
            columns=['status','mode','a','b','intersection','pct_smaller']
        writer = csv.DictWriter(stream, columns, lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k: format(v,'.10g') if isinstance(v, float) else v for k,v in row.items()})


def publish(docs, *, checkpoints=ROOT / 'checkpoints', out=OUT):
    out.mkdir(exist_ok=True, parents=True)
    parts, pairs, paths = [], [], []
    for doc in docs:
        mode = doc['mode']
        key = hashlib.sha256((checkpoints / (mode + '.blend')).read_bytes()).hexdigest()
        assert key == doc['sha256'], mode
        for row in doc['parts']:
            parts.append(dict(mode=mode, **row))
        for row in doc['pairs']:
            pairs.append(dict(status='volume', **row))
        for a,b in doc['surface_only']:
            pairs.append(dict(status='surface_review', mode=mode, a=a, b=b))
        paths.extend(doc['paths'])
    if all('contacts' in d for d in docs):
        spreadsheet('Contacts', [dict(mode=d['mode'], a=a, b=b, gap_BU=gap,
                                      nominal_gap_mm=gap*d['mm_per_bu'])
                                 for d in docs for a,b,gap in sorted(d['contacts'],key=lambda p:p[2])], out)
    spreadsheet('Parts', parts, out)
    spreadsheet('Pairs', pairs, out)
    spreadsheet('Motion', paths, out)
    template = Path(__file__).with_name('print_report.html').read_text(encoding='utf-8-sig')
    assert template.count('%%DATA%%') == 1
    # Escape markup even though our assembly names are normally alphanumeric.
    data = json.dumps(docs, separators=(',', ':'), allow_nan=False).replace('<', r'\u003c')
    (out / 'index.html').write_bytes(template.replace('%%DATA%%',data).encode('utf-8'))


def main():
    modes = json.loads((ROOT / 'configs/model.json').read_text(encoding='utf-8-sig'))['modes']
    standalone = {}
    docs = [audit(mode, standalone) for mode in modes]
    publish(docs)


if __name__ == '__main__':
    main()
