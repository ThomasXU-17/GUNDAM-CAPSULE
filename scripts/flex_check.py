"""Conservative self-contact check for the linear vertex motion of each latch.

One parameter goes from zero (relaxed) to one (the full design stroke).
Travel and GuideCheck cover moving parts against other bodies. This script
checks the skin of each flexing solid against itself, including triangles
sharing vertices or edges. It does not model stress or a material response.
"""
from collections import Counter
from functools import lru_cache
from solid_mesh import np, arrays, solid, self_hits
from scipy.spatial import cKDTree
from mechanism_check import CACHE, MODEL, assemble, checked_scan, flex_cases, read, routes, write_table

TOL = 1.e-12
MAX_DEPTH = 22


def dot(a,b):
    return np.einsum('...i,...i->...',a,b)


def unit(a):
    return a/np.maximum(np.sqrt(dot(a,a))[...,None],1.e-30)


def directions(rows):
    """Find one strictly positive projection per set of vectors, or reject.

    Feasibility in a hemisphere is a witness, never inferred from solver
    convergence. When the next direction excludes a previous witness, first
    find a feasible point on its equator and then step slightly towards it.
    Only a direct final check on all input vectors can accept a witness.
    """
    a=unit(rows)
    w=unit(a.sum(axis=1))
    pending=np.flatnonzero((dot(a,w[:,None])<=1.e-9).any(axis=1))
    p=a[pending]
    x=p[:,0].copy()
    for k in range(1,a.shape[1]):
        i=np.flatnonzero(dot(x,p[:,k])<=1.e-10)
        if not len(i):
            continue
        old=p[i,:k]
        z=p[i,k]
        ref=unit(old[:,0]-z*dot(old[:,0],z)[:,None])
        perp=np.cross(z,ref)
        angles=np.arctan2(dot(old,perp[:,None]),dot(old,ref[:,None]))
        angle=.5*(angles.min(axis=1)+angles.max(axis=1))
        axis=ref*np.cos(angle)[:,None]+perp*np.sin(angle)[:,None]
        margin=dot(old,axis[:,None]).min(axis=1)
        x[i]=unit(axis+z*(.5*margin)[:,None])
    w[pending]=x
    return (dot(rows,w[:,None])>TOL).all(axis=1)


def areas(lo,hi):
    """Quadratic Bernstein coefficients of the cross product about edge 01."""
    a,b=lo[:,1]-lo[:,0],lo[:,2]-lo[:,0]
    c,d=hi[:,1]-hi[:,0],hi[:,2]-hi[:,0]
    return np.stack((np.cross(a,b),.5*(np.cross(a,d)+np.cross(c,b)),np.cross(c,d)),axis=1)


def bounds(start,end,faces,active):
    """Swept boxes. Bin by box size to avoid a global longest-edge radius."""
    lo=np.minimum(start,end)[faces].min(axis=1)
    hi=np.maximum(start,end)[faces].max(axis=1)
    centre=(lo+hi)*.5
    radius=.5*(hi-lo).max(axis=1)
    order=np.frexp(radius)[1]
    moving=np.flatnonzero(active)
    out=[]
    for d in np.unique(order):
        keys=np.flatnonzero(order==d)
        tree=cKDTree(centre[keys])
        hits=tree.query_ball_point(centre[moving],radius[moving]+radius[keys].max()+2*TOL,p=np.inf)
        lengths=np.fromiter(map(len,hits),int,count=len(hits))
        if not lengths.sum():
            continue
        i=np.repeat(moving,lengths)
        j=keys[np.concatenate(hits).astype(int)]
        ok=((~active[j])|(i<j)) & (lo[i]<=hi[j]+TOL).all(axis=1) & (lo[j]<=hi[i]+TOL).all(axis=1)
        if ok.any():
            out.append(np.column_stack((i[ok],j[ok])))
    return np.concatenate(out) if out else np.empty((0,2),int)


def constraints(lo,hi,shared):
    if shared==3:
        # A face must retain nonzero area throughout the interval.
        return areas(lo,hi)
    if shared==2:
        # Adjacent faces may hinge but cannot fold through one another.
        # Require the two opposite vertices on different sides of some
        # plane through the common (moving) edge at every time.
        a=areas(lo,hi)
        b=areas(lo[:,[0,1,3]],hi[:,[0,1,3]])
        return np.concatenate((a,-b),axis=1)
    def vectors(x):
        if shared==1:
            # A plane through the common corner separates both open fans.
            return np.concatenate((x[:,1:3]-x[:,:1],x[:,:1]-x[:,3:]),axis=1)
        # All 9 vertex differences have the same strict sign along an axis.
        # The plane may translate as long as the direction stays fixed.
        return (x[:,:3,None]-x[:,None,3:]).reshape(-1,9,3)
    return np.concatenate((vectors(lo),vectors(hi)),axis=1)


def classify(faces,pairs):
    a,b=faces[pairs[:,0]],faces[pairs[:,1]]
    same=a[:,:,None]==b[:,None,:]
    na,nb=same.any(axis=2),same.any(axis=1)
    shared=na.sum(axis=1)
    if np.any(shared==3):
        raise ValueError('Duplicate face')
    for common in range(3):
        mask=shared==common
        if mask.any():
            n=mask.sum()
            x=a[mask][na[mask]].reshape(n,common)
            y=a[mask][~na[mask]].reshape(n,3-common)
            z=b[mask][~nb[mask]].reshape(n,3-common)
            yield common,np.column_stack((x,y,z))


def certify(start,end,faces):
    if not np.isfinite(start).all() or not np.isfinite(end).all():
        raise ValueError('Nonfinite vertex')
    active=(start!=end).any(axis=1)[faces].any(axis=1)
    pairs=bounds(start,end,faces,active)
    stats=Counter(moving_faces=int(active.sum()),swept_pairs=len(pairs))
    def prove(lo,hi,indices,kind,depth=0,a=0.,b=1.):
        ok=directions(constraints(lo,hi,kind))
        stats['intervals']+=int(ok.sum())
        stats['depth']=max(stats['depth'],depth)
        if ok.all():
            return
        if depth>=MAX_DEPTH:
            raise ValueError(('Unresolved flexure',kind,a,b,indices[~ok][0].tolist()))
        i=indices[~ok]
        u,v=lo[~ok],hi[~ok]
        mid=(u+v)*.5
        m=(a+b)*.5
        prove(u,mid,i,kind,depth+1,a,m)
        prove(mid,v,i,kind,depth+1,m,b)
    for kind,idx in [(3,faces[active]),*classify(faces,pairs)]:
        stats[('disjoint','corner','edge','face')[kind]]=len(idx)
        for i in range(0,len(idx),8192):
            keys=idx[i:i+8192]
            prove(start[keys],end[keys],keys,kind)
    return stats


def check_part(start,faces,items):
    def pose(fraction):
        result=start.copy()
        assigned=np.zeros(len(start),bool)
        for j in items:
            r,o=j.world[:3,:3],j.world[:3,3]
            local=(start-o)@r
            delta=(j.shape.deflect(local,fraction)-local)@r.T
            changed=(delta!=0.).any(axis=1)
            if (changed & assigned).any() or not changed.any():
                raise ValueError('Overlapping displacement masks or empty lock')
            assigned|=changed
            result+=delta
        return result
    end=pose(1.)
    for f in (.25,.5,.75):
        if not np.allclose(pose(f),start+(end-start)*f,atol=1.e-13,rtol=0):
            raise ValueError('Only linear displacements with fixed masks are supported')
    return certify(start,end,faces)


def mode_records(mode,steps):
    groups,_=assemble(mode,[r for r in steps if r['mode']==mode],checked_scan(mode))

    @lru_cache(None)
    def mesh(key):
        with np.load(CACHE/mode/(key+'.npz')) as z:
            v,f,_=arrays(solid(z['xyz'],z['triangles']))
        if len(self_hits(v,f)):
            raise ValueError('Invalid initial state for '+key)
        return v,f

    for step,name,key,items,_ in flex_cases(routes(mode,groups)):
        try:
            stats=check_part(*mesh(key),items)
        except ValueError as exc:
            raise ValueError((mode,step,name,key)) from exc
        print(mode,step,name,key,stats['swept_pairs'],'pairs,',stats['intervals'],
              'intervals, depth',stats['depth'],flush=True)
        yield dict(mode=mode,step=step,path=name,part=key,locks=len(items),
                   **{k:stats[k] for k in ('moving_faces','swept_pairs','disjoint','corner',
                                            'edge','intervals','depth')},covered=True)


def main():
    rows=[]
    steps=read('Steps')
    for mode in MODEL['modes']:
        rows.extend(mode_records(mode,steps))
    write_table('FlexTravel.csv',rows)
    print(len(rows),'deformations,',sum(r['swept_pairs'] for r in rows),'pairs,',
          sum(r['intervals'] for r in rows),'intervals')


if __name__=='__main__':
    main()
