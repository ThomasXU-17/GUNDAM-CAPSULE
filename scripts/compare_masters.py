"""Build a local, offline two-library review in the drawing coordinate system.

Blender -b --factory-startup --python-exit-code 1 -P scripts/compare_masters.py -- \
    --baseline cache/review_v039/old --output cache/review_v039/Compare.html
The old root only needs its assets/Parts.blend and manifests/Parts.json.
The project viewer dependencies must be installed. No network calls.
"""
import argparse
import base64
import csv
import gzip
import hashlib
import os
from pathlib import Path
import sys
import tempfile

import bpy
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
sys.dont_write_bytecode=True
from appearance_browser import colors, load, pack_arrays, render, require
from part_library import mesh_digest

ENGINEERING=ROOT/'references/data/engineering'
SPLIT={'Cockpit_02_H':'Cockpit_02_A'}


def table(relative):
    with (ENGINEERING/relative).open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))


def opened(folder):
    book=load(folder/'manifests/Parts.json')
    path=(folder/book['library']).resolve()
    require(hashlib.sha256(path.read_bytes()).hexdigest()==book['sha256'],str(path))
    with bpy.data.libraries.load(str(path),link=True) as (src,dst):
        dst.meshes=src.meshes
    meshes={m.name:m for m in dst.meshes}
    require(set(meshes)==set(book['meshes']),str(path)+' library mismatch')
    return book,meshes


def read_part(opened_book, key):
    book,meshes=opened_book
    spec=book['meshes'][key]
    mesh=meshes[key]
    require(mesh_digest(mesh)==spec['sha256'],key+' changed master')
    pivot=np.array(spec['pivot'])
    xyz=np.empty((len(mesh.vertices),3),'<f4')
    tris=np.empty((len(mesh.polygons),3),'<i4')
    tags=np.empty(len(tris),'<i4')
    mesh.vertices.foreach_get('co',xyz.ravel())
    mesh.loops.foreach_get('vertex_index',tris.ravel())
    mesh.polygons.foreach_get('material_index',tags)
    palette=[m.name for m in mesh.materials]
    _,_,info,packet=pack_arrays(key,xyz,pivot,tris,tags,palette)
    require(info['sha']==spec['sha256'] and len(tris)==spec['faces'],key+' payload')
    return pivot,info,packet,palette,xyz


def focus(key, pivot, vertices):
    # Centres below are in the unplaced drawing. A camera cue is not a cut.
    gauges={
        'Armor_07_L':[((.89,.5,1.022),(0,-1,.12),.52)],
        'Armor_26':[((0,-1.35,1.245),(0,-1,.06),1.33)],
        'Armor_01_Frame':[((0,1.33,.34),(0,1,.2),1.57)],
        'Armor_05':[((0,-.71,.18),(.6,-1,.32),1.6)],
        'Frame_09':[((0,-1.48,1.935),(0,-1,.02),.42)],
        'Frame_13':[((0,-.05,2.79),(1,-1,.4),1.27),((0,0,2.19),(-1,1,.1),1.06)],
        'Frame_15':[((0.,-.02,2.42),(0,0,1),1.94),((0,.11,2.22),(0,1,-.25),1.81)],
        'Frame_19':[((0,0,-.08),(1,-.45,-.2),.61)],
        'Frame_20':[((0,0,-.08),(-1,-.45,-.2),.61)],
        'Cockpit_02_A':[((0,-1.33,3.12),(.6,-1,.48),1.38)],
        'Cockpit_02_H':[((0,-1.33,3.12),(-.6,1,.55),1.38)],
    }
    if key in ('Armor_02_A','Armor_02_A_R'):
        gauges[key]=[((pivot[0],-.97,3.18),(np.sign(pivot[0]),0,.04),.88)]
    if key not in gauges:
        # Centre on the largest change in silhouette, without relying on
        # correspondence of triangle indices across the drawing revision.
        a,b=vertices
        def tokens(v):
            return np.ascontiguousarray(np.round(v*1.e4).astype('<i4')).view('V12').ravel()
        ia,ib=tokens(a),tokens(b)
        delta=np.concatenate((a[~np.isin(ia,ib)],b[~np.isin(ib,ia)]))
        if not len(delta):return []
        lo,hi=np.percentile(delta,[3,97],axis=0)
        direction=(1. if pivot[0]>=0 else -1.,-1.,.45)
        gauges[key]=[((lo+hi)/2+pivot,direction,max(.15,1.12*np.linalg.norm(hi-lo)))]
    return [[list(direction),(np.array(point)-pivot).tolist(),float(span),False]
            for point,direction,span in gauges[key]]


def collect(baseline):
    old,new=opened(baseline),opened(ROOT)
    plans=load(ROOT/'configs/appearance.json')
    queue=sorted(table('logic/Order.csv'),key=lambda r:(int(r['batch']),int(r['order'])))
    scope={r['geometry_id']:r for r in table('revision039/Scope.csv')}
    previous={r['geometry_id']:r['new_sha256'] for r in table('appearance/Pass-v0.3.8.csv')}
    require(set(previous)==set(old[1]) and set(new[1])==set(previous)|set(SPLIT),'Wrong snapshot')
    require(set(new[1])==set(plans)=={r['geometry_id'] for r in queue},'Wrong inventory')
    materials=colors()
    catalog=dict(draft=False,versions=['v0.3.8','v0.3.9'],total=len(queue),
                 parts=[],models={},colors=materials)
    packets=[]
    for row in queue:
        pid,key=row['part_id'],row['geometry_id']
        require(new[0]['shared_instances'].get(pid,pid)==key,pid+' master mismatch')
        label=row['objective'].split('。')[0]
        if key in SPLIT:label='独立驾驶员'
        catalog['parts'].append(dict(id=pid,key=key,number=int(row['order']),name=label))
        if key in catalog['models']:continue
        prev=SPLIT.get(key,key)
        op,before,a,left,u=read_part(old,prev)
        npivot,after,b,right,v=read_part(new,key)
        require(previous[prev]==before['sha'],prev+' wrong baseline digest')
        same=before['sha']==after['sha']
        require(same==(key not in scope),key+' scope mismatch')
        if not same:
            require(scope[key]['new_sha256']==after['sha'] and
                    scope[key]['old_sha256']==previous.get(key,''),key+' unreviewed geometry')
        palette=list(dict.fromkeys(left+right))
        require(set(palette)<=materials.keys(),key+' unknown material')
        for info,slots in ((before,left),(after,right)):
            info['slots']=[palette.index(s) for s in slots]
        before['offset']=(op-npivot).tolist()
        kind='保留' if same else '新增' if key in SPLIT else '改形'
        cues=[] if same else focus(key,npivot,(u+op-npivot,v))
        item=plans[key]
        catalog['models'][key]=dict(before=before,after=after,palette=palette,focus=cues,
            feature=item['feature'],preserve=item['preserve'],kind=kind,baseline=key in SPLIT,
            operation=scope.get(key,{}).get('operation',''))
        raw=gzip.compress(a if same else a+b,compresslevel=4,mtime=0)
        encoded=base64.b64encode(raw).decode('ascii')
        packets.append(f'<script type="application/octet-stream" id="data-{key}">{encoded}</script>')
    return catalog,'\n'.join(packets)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    out=args.output.resolve()
    require(out.suffix=='.html' and out.is_relative_to((ROOT/'cache').resolve()),
            'Use a local HTML file inside cache/')
    catalog,packets=collect(args.baseline.resolve())
    catalog['assembly']=Path(os.path.relpath(ROOT/'release/index.html',out.parent)).as_posix()
    catalog['review']=Path(os.path.relpath(ROOT/'cache/review_v039/Review.html',out.parent)).as_posix()
    result=render(catalog,packets).encode('utf-8')
    if args.check:
        require(out.read_bytes()==result,'Stale comparison')
    else:
        out.parent.mkdir(exist_ok=True,parents=True)
        with tempfile.NamedTemporaryFile(dir=out.parent,delete=False) as temp:
            temp.write(result)
        os.replace(temp.name,out)
    print(len(catalog['parts']),'instances',len(catalog['models']),'masters',len(result),'bytes',out)


if __name__=='__main__':
    main()
