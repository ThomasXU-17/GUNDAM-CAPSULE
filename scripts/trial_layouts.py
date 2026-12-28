"""Reconstruct and recheck every installed assembly from the actual trial STL bytes."""
import hashlib
import json
import math
import struct

from placements import MODEL, canonical, installed, layouts, point
from solid_check import MIN_GAP, check_mesh, clearance, required_interfaces
from solid_mesh import np, solid


def read_stl(key, data, count):
    if len(data)!=84+50*count or struct.unpack_from('<I',data,80)[0]!=count:
        raise ValueError(f'{key}: inconsistent STL record count')
    tris=np.ndarray((count,3,3),dtype='<f4',buffer=data,offset=96,strides=(50,12,4))
    xyz,idx=np.unique(tris.reshape(-1,3),axis=0,return_inverse=True)
    v,f=xyz.astype(float),idx.reshape(-1,3)
    return check_mesh(key,v,f,round_world=False),v,f


def ordered(faces):
    # Permit triangle reordering and cyclic shifts, preserve orientation.
    first=faces.argmin(axis=1)
    cyclic=(first[:,None]+np.arange(3))%3
    result=np.take_along_axis(faces,cyclic,axis=1)
    return result[np.lexsort(result.T[::-1])]


def correspondence(key, source, triangles, v, f, mm_per_bu):
    rounded=(source.astype(float)*mm_per_bu).astype('<f4')
    original,idx=np.unique(rounded,axis=0,return_inverse=True)
    idx=idx.ravel()
    if (len(original)!=len(source) or not np.array_equal(original,v) or
            not np.array_equal(ordered(idx[triangles]),ordered(f))):
        raise ValueError(f'{key}: triangles do not match the master at this size')
    return idx


def placed_matrix(pose, pivot, mm_per_bu):
    # Master STL vertices are millimetres relative to the exported file origin.
    # Only the translation is scaled, never the orientation or the local mesh.
    m=pose.copy()
    m[:3,3]=point(pose,pivot)*mm_per_bu
    r=m[:3,:3]
    if (not np.allclose(r.T @ r,np.eye(3),rtol=0.,atol=1.e-10)
            or not math.isclose(np.linalg.det(r),1.,rel_tol=1.e-10)
            or not np.array_equal(m[3],[0,0,0,1])):
        raise ValueError('Invalid rigid STL pose')
    return m


def reassemble(cache, folder, masters, mm_per_bu, local, library, origins):
    """Validate the saved matrices in mm, then use the same BU gates as Blender."""
    transforms=layouts({k:item['group'] for k,item in masters.items()})
    out=dict(units='mm', convention='Row-major 4x4. Multiply by [x, y, z, 1]^T. Z up, -Y front.',
             library_sha256=library, mm_per_bu=mm_per_bu, stl_origins_local_BU=origins, modes={})
    results={}
    for mode in MODEL['modes']:
        sheet=json.loads((cache/mode/'scan.json').read_text(encoding='utf-8-sig'))
        positions={}
        placed={}
        errors=[]
        for record in sheet['parts']:
            key=record['id']
            if record['installed']!=installed(key,mode):
                raise ValueError(f'{mode} {key}: inconsistent installed flag')
            if not record['installed']:
                continue
            master=canonical(key)
            pose=transforms[mode][key]
            v,f,idx=local[master]
            pivot=np.asarray(masters[master]['pivot'])+origins.get(master,(0.,0.,0.))
            matrix=placed_matrix(pose,pivot,mm_per_bu)
            xyz=v @ matrix[:3,:3].T + matrix[:3,3]
            dump=cache/mode/(key+'.npz')
            if hashlib.sha256(dump.read_bytes()).hexdigest()!=sheet['arrays_sha256'][key]:
                raise ValueError(f'{mode} {key}: stale surface data')
            with np.load(dump) as ar:
                target=ar['xyz']*mm_per_bu
            error=float(np.linalg.norm(xyz[idx]-target,axis=1).max())
            if not math.isfinite(error) or error>MIN_GAP*mm_per_bu*.05:
                raise ValueError(f'{mode} {key}: wrong pose or STL rounding displacement {error} mm')
            errors.append(error)
            positions[key]=dict(geometry_id=master, file=master+'.trial.stl', matrix_mm=matrix.tolist())
            points=xyz/mm_per_bu
            placed[key]=(solid(points,f),points,f)
        summary,neighbors=clearance(mode,placed)
        result=dict(installed=len(placed),pairs_checked=summary['pairs_checked'],
                    min_gap_mm=summary['min_gap_bu']*mm_per_bu,
                    max_vertex_error_mm=max(errors),volume_overlaps=summary['volume_overlaps'],
                    surface_crossings=summary['surface_crossings'],
                    attachment_groups=summary['attachment_groups'],
                    required_interfaces=len(required_interfaces(mode,neighbors)))
        results[mode]=result
        out['modes'][mode]=dict(checkpoint_sha256=sheet['sha256'],geometry=result,parts=positions)
    file=folder/'Assembly.json'
    file.write_text(json.dumps(out,indent=2,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
    if json.loads(file.read_text(encoding='utf-8'))!=out:
        raise ValueError('Placement record did not round trip')
    return results
