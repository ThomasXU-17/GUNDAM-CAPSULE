"""Second-pass exterior work, in the native coordinate system of each tool.

 Features use the fitted master as the datum. Never use a
 neighbour as a cutter. Coordinates of relief drawings are measured in BU.
 f/b project X,Z; s/l project Y,Z; t/u project X,Y. The selected surface
 supplies the contact plane. Sketch dimensions are tangent-plane distances.
"""
import hashlib
import json
import math

from solid_mesh import Manifold, OpType, arrays, solid, np, ROOT
from manifold3d import CrossSection
from solid_check import check_mesh


def unit(v):
    return v/np.linalg.norm(v)


def circle(r):
    return CrossSection.circle(r,48)


def rounded(w,h,r):
    if r<=0:
        return CrossSection.square((w,h),True)
    r=min(r,min(w,h)*.499)
    return CrossSection.square((w-2*r,h-2*r),True).offset(r,quality=32)


def stamped(b,tag):
    v,f,_=arrays(b)
    return solid(v,f,tag)


def field(base,view,u,v):
    """Tangent frame at a drawing coordinate, oriented consistently on both sides."""
    i,j,k,sign=dict(f=(0,2,1,-1),b=(0,2,1,1),s=(1,2,0,1),l=(1,2,0,-1),
                    t=(0,1,2,1),u=(0,1,2,-1))[view]
    start=np.zeros(3)
    start[i],start[j],start[k]=u,v,sign*25.
    end=start.copy()
    end[k]*=-1
    hits=base.ray_cast(start,end)
    if len(hits)<2:
        raise ValueError(('outside outline',view,u,v))
    a,b=hits[:2]
    n=unit(np.asarray(a.normal))
    if sign*n[k]<.20:
        raise ValueError(('grazing datum',view,u,v,n))
    x=unit(np.eye(3)[i]-n*n[i])
    y=np.cross(n,x)
    if y[j]<0:
        y=-y
    frame=np.column_stack((x,y,n,a.position))
    depth=abs(a.position[k]-b.position[k])*abs(n[k])
    return frame,depth,a.face_id


def relief(base,op,palette):
    kind,view,u,v,w,h,depth,angle,paint,*arg=op
    mat,wall,material=field(base,view,u,v)
    if depth>wall*.42:
        raise ValueError(('thin section',op,wall))
    tag=palette.index(paint)+1 if paint else material
    # The bevel follows the actual pocket perimeter, including the four
    # corner arcs. A two-level section leaves a narrow, light-catching lip.
    height=depth+max(w,h)*.18
    bevel=min(.85*depth,min(w,h)*.135)
    if kind in ('dial','ring','port'):
        outer=circle(w/2)
        if kind=='ring':
            outer-=circle(h/2)
            bevel=min(bevel,(w-h)*.15)
    elif kind in ('panel','slot','frame','louver'):
        if kind=='slot':
            r=min(w,h)/2
        else:
            r=arg[0] if arg else min(w,h)*.19
        outer=rounded(w,h,r)
        if kind=='frame':
            stroke=arg[1] if len(arg)>1 else min(w,h)*.10
            outer-=rounded(w-2*stroke,h-2*stroke,max(.0004,r-stroke))
            bevel=min(bevel,stroke*.32)
    elif kind=='outline':
        # Non-rectangular opening on the local tangent plane, e.g. the
        # angular five-sided eye. Sketch offsets are read counterclockwise.
        xy=np.asarray(arg[0])
        if np.cross(np.r_[xy[1]-xy[0],0.],np.r_[xy[2]-xy[1],0.])[2]<0.:
            xy=xy[::-1].copy()
        outer=CrossSection([xy])
        if len(arg)>1:
            outer=outer.offset(arg[1],quality=32)
    elif kind=='facet':
        slope=arg[0] if arg else .20
        outer=CrossSection([[(-w/2,-h*.50),(w/2,-h*.50),
                             (w*(.5-slope),h*.50),(-w*(.5-slope),h*.50)]])
    else:
        raise KeyError(kind)
    if bevel<.00025:
        raise ValueError(('too small',op))
    # Mill from the lower floor upwards, keeping the driver in open air.
    inner=outer.offset(-bevel,quality=24)
    if inner.is_empty():
        raise ValueError(('empty floor',op))
    tool=Manifold.extrude(inner,height).translate((0,0,-depth))
    if kind in ('dial','port'):
        tool=Manifold.cylinder(height,w/2-bevel,w/2-bevel+height*.68,48).translate((0,0,-depth))
    else:
        tool+=Manifold.extrude(outer,height).translate((0,0,-depth*.46))
    if kind=='dial':
        tool-=Manifold.cylinder(height+.002,w*.26,w*.26,40).translate((0,0,-depth*1.4))
    tool=tool.rotate((0,0,angle)).transform(mat)
    return stamped(tool,tag)


def roll(base,op,palette):
    """Round a specified corner in a section drawing along X, Y or Z.

    The two vectors run from the intersection of the flats towards their
    tangent points. Only the sector outside the tangent arc is removed.
    """
    _,axis,lo,hi,p,a,b,r,paint,*options=op
    point=np.asarray(p)
    a,b=unit(np.array(a,float)),unit(np.array(b,float))
    half=math.acos(np.dot(a,b))/2
    d=r/math.tan(half)
    center=point+unit(a+b)*r/math.sin(half)
    contour=[point+q*d for q in (a,b)]
    across=unit(b-a)
    out=-unit(a+b)
    ext=options[0] if options else d*.6
    # Extension outside the material prevents a coincident tool face.
    path=[contour[0]-across*ext+out*ext,contour[1]+across*ext+out*ext]
    for angle in np.linspace(math.pi/2-half,-math.pi/2+half,19):
        path.append(center+r*(out*math.cos(angle)+across*math.sin(angle)))
    path=np.array(path)
    if np.dot(path[:,0],np.roll(path[:,1],-1))<np.dot(path[:,1],np.roll(path[:,0],-1)):
        path=path[::-1].copy()
    i,j,k=dict(x=(1,2,0),y=(0,2,1),z=(0,1,2))[axis]
    tool=Manifold.extrude(CrossSection([path]),hi-lo)
    basis=np.eye(3)
    m=np.column_stack((basis[i],basis[j],basis[k],basis[k]*lo))
    if len(options)>1:
        # Draw the arc on an oblique stamping. Move it across the sheet
        # with the original draft, not straight along the world axis.
        dk,dj,datum=options[1]
        m[i]+=dk*m[k]+dj*m[j]
        m[i,3]-=dk*datum+dj*p[1]
    return stamped(tool.transform(m),palette.index(paint)+1)


def scribe(base,op,palette):
    """Sweep a rounded cutter along a succession of measured surface normals."""
    _,view,path,width,depth,paint=op
    radius=width/2
    if not 0<depth<=radius:
        raise ValueError(('scribe depth',width,depth))
    sections=[]
    for u,v in path:
        mat,wall,_=field(base,view,u,v)
        if depth>.32*wall:
            raise ValueError(('thin scribe',view,u,v,wall))
        n=mat[:,2]
        sections.append((mat[:,3]+n*(radius-depth),n))
    pieces=[]
    for (a,_),(b,_) in zip(sections,sections[1:]):
        p=Manifold.sphere(radius,16)
        pieces.append(Manifold.batch_hull([p.translate(a),p.translate(b)]))
    return stamped(Manifold.batch_boolean(pieces,OpType.Add),palette.index(paint)+1)


def turning(base,op,palette):
    """Turn a radial section (radius, distance along an outward axis)."""
    _,center,axis,section,paint=op
    n=unit(np.array(axis,dtype=float))
    u=unit(np.cross(n,np.eye(3)[np.argmin(np.abs(n))]))
    mat=np.column_stack((u,np.cross(n,u),n,center))
    section=CrossSection([section])
    tool=Manifold.revolve(section,64).transform(mat)
    return stamped(tool,palette.index(paint)+1)


def digest(v,f,t,pivot,palette):
    h=hashlib.sha256()
    for a in [(v-pivot).astype('<f4'),f.astype('<i4'),np.maximum(0,t-1).astype('<i4')]:
        h.update(a.tobytes())
    h.update(json.dumps(palette).encode('utf8'))
    return h.hexdigest()


def recover(v,f,t,path):
    """Transfer only surviving original blank faces. New bore faces keep their material."""
    from igl import point_mesh_squared_distance
    with np.load(path) as d:
        centers=v[f].mean(axis=1)
        dist,index,_=point_mesh_squared_distance(centers,d['v'],d['f'])
        matched=dist < (2.e-5)**2
        tags=t.copy()
        tags[matched]=d['paint'][index[matched]]+1
    if len(np.unique(tags))<=len(np.unique(t)):
        raise ValueError('No original materials to recover')
    return tags


def shade(v,f,t,palette,ops):
    """Continue an existing finish across an intersected colour boundary.
    Limit the correction by both a bounded axial region and the source tag.
    The closed mesh and all normals are preserved.
    """
    centers=v[f].mean(axis=1)
    for _,origin,axis,lo,hi,r,original,paint in ops:
        n=unit(np.asarray(axis,float))
        q=centers-origin
        h=q@n
        region=(h>=lo)&(h<=hi)&(np.linalg.norm(q-h[:,None]*n,axis=1)<r)
        mask=region & (np.maximum(t,1)==palette.index(original)+1)
        if not np.any(mask):
            raise ValueError(('empty finish zone',origin,paint))
        t[mask]=palette.index(paint)+1


def line_stock(op,palette):
    """Closed circular section swept along a spatial spline with parallel transport."""
    from scipy.interpolate import CubicSpline
    _,_,points,radius,paint,steps=op
    points=np.asarray(points,dtype=float)
    s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
    curve=CubicSpline(s,points,bc_type='natural')
    grid=np.linspace(0.,s[-1],steps+1)
    directions=curve(grid,1)
    axis=unit(directions[0])
    x=np.eye(3)[np.argmin(np.abs(axis))]
    count=20
    angles=np.arange(count)*(2*math.pi/count)
    rings=[]
    for origin,tangent in zip(curve(grid),directions):
        n=unit(tangent)
        x=unit(x-n*np.dot(n,x))
        y=np.cross(n,x)
        rings.append(origin+radius*(np.outer(np.cos(angles),x)+np.outer(np.sin(angles),y)))
    triangles=[]
    for i in range(count):
        j=(i+1)%count
        for a in range(0,count*steps,count):
            triangles.extend(((a+i,a+j,a+count+j),(a+i,a+count+j,a+count+i)))
    top=count*steps
    for i in range(1,count-1):
        triangles.extend(((0,i+1,i),(top,top+i,top+i+1)))
    return solid(np.vstack(rings),np.asarray(triangles,dtype=np.int32),palette.index(paint)+1)


def vane_field(base,op,palette):
    """Machine the raised insert only. Preserve the axle and the round index pad."""
    _,view,y,z,span,height,edge=op
    sign=1 if view=='s' else -1
    center=y+(span/2)
    skew=.645
    shape=CrossSection([[center+u-skew*v,z+v] for u,v in
                        [(-span/2-.017,-height/2),(span/2+.017,-height/2),
                         (span/2+.017,height/2),(-span/2-.017,height/2)]])
    # Preserve the small badge and the overlapping bearing flange.
    shape-=circle(.044).translate((y+.407,z-.048))
    shape-=circle(.146).translate((-.125,2.565))
    plane=np.array([[0.,0.,sign,edge*sign],[1.,0.,0.,0.],[0.,1.,0.,0.]])
    cutter=stamped(Manifold.extrude(shape,.024).transform(plane),palette.index('gold')+1)
    return cutter


def eye_sight(base,op,palette):
    """Replace the roof slab forward of the original two-post socket."""
    _,_,x,z,width,height,station=op
    # Build the arm in the C01 loose-part drawing. The old root is also
    # used for registration in M07. Do not move either round peg.
    def block(low,high,r,name):
        lo,hi=np.array(low),np.array(high)
        center=(lo+hi)*.5+[x,0,0]
        size=hi-lo-2*r
        if min(size)<=0:
            raise ValueError('undersized corner section')
        core=Manifold.cube(size,True)
        return stamped(core.minkowski_sum(Manifold.sphere(r,16)).translate(center),palette.index(name)+1)
    def rear(y):
        return Manifold.cube((2,2,2),True).translate((x,1+y,0))
    body=base^rear(station)
    pieces=[
        block((-.375,.690,.185),(-.114,.782,.230),.009,'navy'),
        block((-.375,.690,-.173),(-.320,.750,.230),.012,'navy'),
        block((-.375,.056,-.181),(-.320,.746,-.119),.013,'navy'),
        block((-.374,.051,-.189),(-.104,.112,-.125),.010,'navy'),
        block((-.117,.044,z-.032),(.117,.107,z+.032),.012,'dark')]
    for d in (-1,1):
        c=d*width*.25
        pieces.extend((
            block((c-width*.25+.003,.004,z-height/2),(c+width*.25-.003,.122,z+height/2),.022,'navy'),
            block((c-.043,-.007,z-.036),(c+.043,.015,z+.036),.009,'gunmetal'),
            block((c-.031,-.013,z-.022),(c+.031,.002,z+.022),.005,'dark')))
    for obj in pieces:
        if (body^obj).volume()<1.e-8:
            raise ValueError('floating sight detail')
        body+=obj
    # Confirm that the two round pegs and all of the rear plate are exactly
    # retained. The surface of the small overlap at the bridge can change.
    check=rear(.79)
    if abs((body^check).volume()-(base^check).volume())>1.e-10:
        raise ValueError('mount changed')
    return body


def cowl_crown(body,op):
    """Roll the access cover across the fuselage and sweep back the short nose.

    Cut the outline before curving it, so the recessed line follows the
    hatch. Both ramps end forward of the latch. The feet stay planar.
    """
    _,_,_,y0,width,length,drop,sweep=op
    def ramp(t):
        t=np.clip(t,0.,1.)
        return t*t*(3-2*t)
    def bend(v):
        out=v.copy()
        x,y,z=v.T
        d=np.abs(x)/(width/2)
        crown=(ramp((length/2+.125-np.abs(y-y0))/.093)*ramp((1.36-d)/.29)
               *ramp((z-3.045-.344*(y-y0))/.089)*ramp((z-2.978)/.073))
        out[:,2]-=drop*np.minimum(1.1,d*d)*crown
        out[:,1]+=sweep*np.minimum(1.,(x/.289)**2)*ramp((-3.646-y)/.13)
        return out
    return body.refine_to_length(.019).warp_batch(bend)


def machine(key,source,palette,ops,raw=None):
    from solid_build import clean
    v0,f0,t0,pivot=(source[n] for n in ('v','f','t','pivot'))
    base=solid(v0,f0,t0)
    tools=[]
    coatings=[]
    lines=[]
    precision=0.
    redraw=None
    crown=None
    for op in ops:
        if op[0]=='crown':
            if key!='Cockpit_18' or crown is not None:
                raise ValueError('crown needs C18')
            crown=op
            continue
        if op[0]=='sight':
            if key!='Cockpit_02_F' or redraw or op is not ops[0]:
                raise ValueError('sight operation needs the original C02F')
            redraw=eye_sight(base,op,palette)
            continue
        if op[0]=='line':
            lines.append(line_stock(op,palette))
            continue
        if op[0]=='shade':
            coatings.append(op)
            continue
        if op[0]=='restore':
            t0=recover(v0,f0,t0,raw/(key+'.npz'))
            base=solid(v0,f0,t0)
            continue
        if op[0]=='polish':
            precision=op[1]
            continue
        cutter={'roll':roll,'turn':turning,'scribe':scribe,'vane':vane_field}.get(op[0],relief)(base,op,palette)
        removed=(base^cutter).volume()
        if removed<1.e-10:
            raise ValueError(('outside surface',key,op,removed))
        tools.append(cutter)
    if not tools and not lines and redraw is None and crown is None:
        t0=t0.copy()
        if coatings:shade(v0,f0,t0,palette,coatings)
        return dict(v=v0,f=f0,t=t0,pivot=pivot)
    # bridge_loops deliberately subdivides the two straight spring pins.
    # Keep every triangle boundary while machining the unrelated front lip.
    # Adjacent coplanar triangles with identical face IDs would be merged.
    locked=key=='Armor_31'
    if locked:
        offset=len(palette)+1
        base=solid(v0,f0,np.arange(len(f0))+offset)
    result=base if redraw is None else redraw
    if tools:
        result-=Manifold.batch_boolean(tools,OpType.Add)
    for line in lines:
        inside=(result^line).volume()
        if not 1.e-9 < inside < line.volume()-1.e-9:
            raise ValueError((key,'line must be anchored and exposed',inside))
        result=result+line
    if crown is not None:
        result=cowl_crown(result,crown)
    if len(result.decompose())!=1:
        raise ValueError((key,'would split skin or leave enclosed air'))
    for tol in (precision,.00001,.000025,.00005):
        mesh=result if tol==0 else clean(result,tol,tol*.28)
        v,f,t=arrays(mesh)
        if locked:
            selected=t>=offset
            t[selected]=t0[t[selected]-offset]
        # Preserve the previous drawing origin and all seat transforms.
        local=(v-pivot).astype(np.float32).astype(float)
        try:
            finished=check_mesh(key,local,f,round_world=False)
        except ValueError:
            continue
        amount=1.-finished.volume()/base.volume()
        # A redrawn optic removes the old overhead slab while keeping the
        # rear mount. It has a separate, measured material budget.
        lo,hi=(.52,.54) if redraw is not None else (-.02 if lines else 0.,.05)
        if not lo<amount<hi:
            raise ValueError((key,'review removed volume',amount))
        if coatings:shade(local+pivot,f,t,palette,coatings)
        return dict(v=local+pivot,f=f,t=t,pivot=pivot)
    raise ValueError((key,'invalid after storage quantization'))


def apply_all(directory,raw,records):
    from materials import finish_palette
    from solid_build import save
    plans=json.loads((ROOT/'configs/appearance.json').read_text('utf8'))
    if set(plans)!=set(records):
        raise ValueError('Check exterior coverage against the complete library')
    for key,item in plans.items():
        path=directory/(key+'.npz')
        with np.load(raw/(key+'.npz')) as d:
            palette=finish_palette(d['palette'].tolist(),item)
        with np.load(path) as shape:
            out=machine(key,shape,palette,item['ops'],raw)
            previous=solid(shape['v'],shape['f']).volume()
        removed=100*(1-solid(out['v'],out['f']).volume()/previous)
        records[key]['exterior_removed_pct']=removed
        records[key]['removed_pct']+=removed*(1.-records[key]['removed_pct']/100.)
        if item['ops']:
            save(path,**out)
        print(key,'exterior',len(item['ops']),round(removed,5),'%',flush=True)
