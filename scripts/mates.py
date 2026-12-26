"""Locate matching surface points for the guide on the unrounded solids.

A marker follows a vertex on one part and a point inside a triangle on
its mate. Store both in the checkpoint datum so the viewer can apply
the same travel, pose and tip deflection as the surrounding mesh.
"""
import argparse
from functools import lru_cache
import hashlib
import json
from pathlib import Path

from assembly_review import OUT, ROOT, assemble, releases, routes
from handoffs import snapshot
from guide_check import EYE, unpack
from installation import fingerprint, read_table
from motion_check import CACHE, checked_scan, gap_box
from solid_check import PROXIMITY, MIN_GAP
from solid_mesh import np, solid
from igl import point_mesh_squared_distance

ENDS=('start','stop')


def point(t,q):
    return t[:3,:3]@q+t[:3,3]


def order(a,b):
    return tuple(sorted((a,b)))


def ranked_pairs(shot,chapter,mesh,design):
    """Prefer compliant joints, new contacts and named interfaces."""
    owner={k:i for i,r in enumerate(shot['runs']) for k in r['moving']}
    springs={order(j['id'],j['mate']):j for j in
             (chapter['springs'][k] for k in shot.get('locks',[]))}
    matches={}
    poses={e:snapshot(shot,e) for e in ENDS}
    for e,pos in poses.items():
        objects={k:mesh(k)[0].transform(x[:3]) for k,x in pos.items()}
        boxes={k:t.bounding_box() for k,t in objects.items()}
        for a,r in owner.items():
            for b in pos:
                if r>=owner.get(b,len(shot['runs'])):
                    continue
                if gap_box(boxes[a],boxes[b])>PROXIMITY:
                    continue
                distance=objects[a].min_gap(objects[b],PROXIMITY*1.01)
                if distance<=PROXIMITY:
                    if not MIN_GAP*0.01<distance:
                        raise ValueError(('unsafe mate',a,b,distance))
                    matches.setdefault((a,b),{})[e]=distance

    result=[]
    for (a,b),gaps in matches.items():
        run=shot['runs'][owner[a]]
        which=min(gaps,key=lambda e:abs(run[e]))
        j=springs.get(order(a,b))
        name=design.get(order(a,b),'')
        pivot=('center' in run and name in ('crown_bearings','helmet_pivot','helmet_carrier',
               'canopy_hinge','mandible','chest_hinge','pivot_foot'))
        rank=(j is None,not name,not pivot,len(gaps)>1,
              b in owner,owner[a],a,b)
        result.append((rank,a,b,which,poses[which],run,j,name,gaps[which]))
    return sorted(result)


def project(a,b):
    """Sample only vertices that fall inside the expanded partner box."""
    x,y=a[0],b[0]
    pad=PROXIMITY+.000001
    index=np.flatnonzero(np.all((x>=y.min(0)-pad)&(x<=y.max(0)+pad),axis=1))
    if not len(index):
        return
    dist,faces,nearest=point_mesh_squared_distance(x[index],y,b[1])
    use=dist<=pad**2
    if not np.any(use):
        return
    return index[use],faces[use],nearest[use],np.sqrt(dist[use])


def barycentric(q,vertices):
    a,b,c=vertices
    uv=np.linalg.lstsq(np.stack([b-a,c-a],axis=1),q-a,rcond=None)[0]
    weights=np.array([1.-uv.sum(),*uv])
    if np.min(weights)<-1.e-6 or np.linalg.norm(weights@vertices-q)>1.e-7:
        raise ArithmeticError('Point lies outside mate face')
    return weights


def metric(centers,run,joint,pos):
    if joint and joint['type'] in ('pin','cup'):
        tip=np.array([0.,0.,joint.get('crest',0.)])
        aim=point(pos[joint['id']]@unpack(joint['frame']),tip)
        return np.linalg.norm(centers-aim,axis=1)
    if 'center' in run:
        # Select a bearing surface close to the instantaneous axis.
        delta=centers-np.array(run['center'])
        return np.linalg.norm(np.cross(delta,run['axis']),axis=1)+.005*np.linalg.norm(delta,axis=1)
    # Pick an actual point in the patch. The centroid alone can be in air.
    return np.linalg.norm(centers-np.median(centers,axis=0),axis=1)


def locate(a,b,run,joint,pos,mesh,flex):
    def world(k):
        _,xyz,f=mesh(k)
        t=pos[k]
        return xyz@t[:3,:3].T+t[:3,3],f
    def patch(k,indices,weights):
        xyz=mesh(k)[1][indices]
        original=weights@xyz
        displacement=np.zeros(3)
        for release in flex.get(k,[]):
            t=release.world
            u=(xyz-t[:3,3])@t[:3,:3]
            displacement+=weights@((release.shape.deflect(u)-u)@t[:3,:3].T)
        return original,displacement

    p,q=world(a),world(b)
    best=None
    for first,second,x,y in ((a,b,p,q),(b,a,q,p)):
        samples=project(x,y)
        if not samples:
            continue
        idx,face,near,gaps=samples
        centers=.5*(x[0][idx]+near)
        scores=metric(centers,run,joint,pos)
        i=np.argmin(scores)
        if best and scores[i]>=best[0]:
            continue
        tri=y[1][face[i]]
        weights=barycentric(near[i],y[0][tri])
        left=patch(first,idx[i:i+1],np.ones(1))
        right=patch(second,tri,weights)
        if first!=a:
            left,right=right,left
        measured=float(np.linalg.norm(point(pos[a],left[0])-point(pos[b],right[0])))
        if not MIN_GAP*.01<measured<=PROXIMITY+.000001 or abs(measured-gaps[i])>1.e-7:
            raise ArithmeticError((a,b,measured,gaps[i]))
        best=float(scores[i]),left,right,measured
    return best


def produce(mode,chapter):
    scan=checked_scan(mode)
    steps=[s for s in read_table('Steps') if s['mode']==mode]
    groups,_=assemble(mode,steps,scan)
    joints={j.pin+' '+j.male+' '+j.female:j for e in routes(mode,groups) for j in releases(e[-1])}
    design={order(r['a'],r['b']):r['interface'] for r in read_table('Interfaces') if r['mode']==mode}

    @lru_cache(None)
    def mesh(k):
        m='Cockpit' if k=='Cockpit_02_E' else mode
        with np.load(CACHE/m/(k+'.npz')) as z:
            v,f=z['xyz'].astype('float64'),z['triangles'].astype('int64')
        return solid(v,f),v,f

    output={}
    def encode(item):
        p,delta=item
        vals=list(p)
        if np.linalg.norm(delta)>1.e-10:
            vals.extend(delta)
        return [float(x) for x in np.round(vals,10)]
    try:
        for step in chapter['steps']:
            rows=[]
            for i,a in enumerate(step['actions'],1):
                pairs=ranked_pairs(a,chapter,mesh,design)
                flex={}
                for key in a.get('locks',[]):
                    j=joints[key]
                    flex.setdefault(j.male,[]).append(j)
                marks=[]
                named=any(p[-2] for p in pairs)
                for _,x,y,which,pos,run,j,name,_nearest in pairs:
                    if named and not name and not j:
                        continue
                    if len(marks)>=5 and not j:
                        break
                    match=locate(x,y,run,j,pos,mesh,flex)
                    if match is None:
                        if j:
                            print('Missed spring',step['id'],i,x,y)
                        continue
                    _,left,right,d=match
                    marks.append(dict(a=x,b=y,at=which,first=encode(left),second=encode(right),
                                      gap=round(d,10),interface=name))
                present={order(row['a'],row['b']) for row in marks}
                required={order(chapter['springs'][k]['id'],chapter['springs'][k]['mate'])
                          for k in a.get('locks',[])}
                if not required<=present:
                    raise ValueError((step['id'],i,'Missing spring marks',required-present))
                if not marks:
                    print('No surface seats',step['id'],i,a['runs'][0]['path'],len(pairs))
                rows.append(marks)
            output[step['id']]=rows
    finally:
        mesh.cache_clear()
    print(mode,sum(len(r) for p in output.values() for r in p),'paired markers',flush=True)
    return output


def main(draft):
    path=ROOT/'cache/Guide.json' if draft else OUT/'Guide.json'
    book=json.loads(path.read_text(encoding='utf8'))
    if not draft and book['inputs']!=fingerprint():
        raise ValueError('Recompile guide before generating surface references')
    files=[path,Path(__file__),OUT/'Interfaces.csv',ROOT/'scripts/handoffs.py']
    result={'draft':draft,'inputs':{
        p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
        for p in files}}
    result['modes']={m:produce(m,b) for m,b in book['modes'].items()}
    out=path.with_name('Mates.json')
    out.write_text(json.dumps(result,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n',
                   encoding='utf8',newline='\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--draft',action='store_true')
    main(parser.parse_args().draft)
