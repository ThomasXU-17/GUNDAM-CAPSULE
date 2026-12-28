"""Validate a trial STL for every master, with an instance/quantity list.

The files use independent, unscaled master coordinates. No supports, slicer
settings, compensation or material allowances are implied by this export.
"""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import tempfile

from dimensions import resolve
from print_build import trial_stl
from trial_layouts import read_stl, correspondence, reassemble
from placements import MODEL, canonical
from solid_mesh import ROOT, np, solid, self_hits
from solid_check import check_mesh


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inputs(root,cache):
    masters=read(root/'manifests/Parts.json')
    library=digest(root/'assets/Parts.blend')
    if library!=masters['sha256']:
        raise ValueError('Part library differs from Parts.json')
    verified={r['scene']:r for r in read(root/'manifests/assets.json')}
    reports=read(cache/'solids.json')
    definitions=defaultdict(list)
    use={mode:Counter() for mode in MODEL['modes']}
    for mode in MODEL['modes']:
        item=verified[mode]
        sheet=read(cache/mode/'scan.json')
        scene=digest(root/'checkpoints'/(mode+'.blend'))
        if (reports[mode]['scan_sha256']!=digest(cache/mode/'scan.json') or
                reports[mode]['summary']!=item['geometry'] or
                item['sha256']!=scene or item['parts_sha256']!=library or
                sheet['sha256']!=scene or sheet['parts_sha256']!=library):
            raise ValueError(f'{mode}: rerun verify.py before exporting')
        geometry=item['geometry']
        if (geometry['closed_single_solids']!=len(sheet['parts']) or
                geometry['volume_overlaps'] or geometry['surface_crossings'] or
                geometry['attachment_groups']!=1):
            raise ValueError(f'{mode}: failed geometry gate')
        for record in sheet['parts']:
            key=record['geometry_id']
            if key!=canonical(record['id']):
                raise ValueError(f'Unknown geometry for {record["id"]}')
            if record['installed']:
                use[mode][key]+=1
            if mode!='Combined':
                if key==record['id'] and digest(cache/mode/(key+'.npz'))!=sheet['arrays_sha256'][key]:
                    raise ValueError(f'{key}: rebuild scan before exporting')
                definitions[key].append(record['id'])
    if set(definitions)!=set(masters['meshes']):
        raise ValueError('The physical inventory differs from the mesh library')
    for mode, amounts in use.items():
        if any(count>len(definitions[key]) for key,count in amounts.items()):
            raise ValueError(f'{mode}: more instances than physical pieces')
    return library,definitions,masters['meshes'],use


def nominal_stl(key,source,triangles,scale):
    """Use one rigid file frame per master. Never heal rounded STL triangles."""
    vertices=source.astype(float)
    body=solid(vertices,triangles)
    origin=np.zeros(3)
    try:
        data,bounds=trial_stl(body,scale)
    except ValueError:
        # A thin landing can cross its neighbour only after float32 mm
        # quantization (e.g. Cockpit_26 at original scale). Check the source
        # first. Retry once in a corner frame, with every STL gate intact.
        rounded=(vertices*scale).astype('<f4').astype(float)
        if not len(self_hits(rounded,triangles)):
            raise
        check_mesh(key,vertices,triangles,round_world=False)
        origin=vertices.min(axis=0)
        data,bounds=trial_stl(body.translate(-origin),scale)
    return data,bounds,origin,body.volume()


def trial(root,cache,folder,spec):
    library,instances,masters,use=inputs(root,cache)
    rows=[]
    local={}
    origins={}
    for key in sorted(instances):
        mode=key.split('_')[0]
        with np.load(cache/mode/(key+'.npz')) as ar:
            source,triangles=ar['local_xyz'],ar['triangles']
        data,bounds,origin,volume=nominal_stl(key,source,triangles,spec.mm_per_bu)
        if np.any(origin):
            origins[key]=origin.tolist()
            print(key,'STL origin in master BU',origins[key],flush=True)
        path=folder/(key+'.trial.stl')
        path.write_bytes(data)
        body,v,f=read_stl(key,path.read_bytes(),masters[key]['faces'])
        local[key]=(v,f,correspondence(key,source-origin,triangles,v,f,spec.mm_per_bu))
        if abs(body.volume()/(volume*spec.mm_per_bu**3)-1.)>1.e-4:
            raise ValueError(f'{key}: volume changed during STL serialization')
        rows.append(dict(geometry_id=key,quantity=len(instances[key]),
                         **{mode:amounts[key] for mode,amounts in use.items()},
                         instances=' '.join(sorted(instances[key])),file=path.name,
                         triangles=body.num_tri(),x_mm=bounds[0],y_mm=bounds[1],z_mm=bounds[2],
                         volume_mm3=body.volume(),sha256=digest(path)))
    with (folder/'Inventory.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    checks=reassemble(cache,folder,masters,spec.mm_per_bu,local,library,origins)
    if any(checks[m]['installed']!=sum(use[m].values()) for m in MODEL['modes']):
        raise ValueError('Inconsistent assembly counts')
    summary=dict(assembly_sha256=digest(folder/'Assembly.json'),assemblies=checks,
                 library_sha256=library,stl_origins_local_BU=origins,size=spec.size,process=spec.process,mm_per_bu=spec.mm_per_bu,
                 files=len(rows),quantity=sum(r['quantity'] for r in rows),
                 installed={mode:sum(usage.values()) for mode,usage in use.items()},
                 distinct_files={mode:len(usage) for mode,usage in use.items()},
                 triangles=sum(r['triangles'] for r in rows),inventory_sha256=digest(folder/'Inventory.csv'),
                 all_reopened=True,single_closed_solids=len(rows),compensation_applied=False,
                 use='Geometry and trial slicing only. Local part axes. Millimetres.',
                 physical_verification='untested')
    (folder/'Report.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    tested=sum(v['pairs_checked'] for v in checks.values())
    gap=min(v['min_gap_mm'] for v in checks.values())
    print(f'{tested} reassembled pairs, minimum nominal gap {gap:.7f} mm',flush=True)
    print(f'{spec.size}: {len(rows)} checked masters, {summary["quantity"]} numbered objects',flush=True)
    return summary


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--size',default='original')
    ap.add_argument('--process',default='design')
    ap.add_argument('--check-only',action='store_true',help='Do not keep the trial STL files')
    args=ap.parse_args()
    spec=resolve(args.size,args.process)
    base=ROOT/'build/print'
    base.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=base) as tmp:
        folder=Path(tmp)/'Parts'
        folder.mkdir()
        summary=trial(ROOT,ROOT/'cache/print_audit',folder,spec)
        if not args.check_only:
            target=base/spec.size/spec.process/'Parts'
            if target.exists():
                if (not (target/'Report.json').is_file() or
                        read(target/'Report.json')!=summary or
                        not all((target/p.name).is_file() and digest(target/p.name)==digest(p)
                                for p in folder.iterdir())):
                    raise FileExistsError(f'Existing trial differs. Preserve it before replacing {target}.')
            else:
                target.parent.mkdir(parents=True,exist_ok=True)
                folder.rename(target)
            print('Trial folder',target)


if __name__=='__main__':
    main()
