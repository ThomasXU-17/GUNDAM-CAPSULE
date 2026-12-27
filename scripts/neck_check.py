"""Verify assembled head pitch, telescopic capture and the two physical stops.

Use actual checkpoint vertices in the nominal rest pose. Fit and overtravel
are independent of the general installation motions, which end at zero pitch.
"""
from dataclasses import asdict
from functools import lru_cache
from itertools import combinations
from math import degrees, radians
import hashlib
import json
import numpy as np

from assembly_review import assemble, write_table
from guide_ranges import interval_check
from installation import read_table, OUT, ROOT
from motion_check import CACHE, checked_scan, RESERVE
from neck import LIMITS, mount
from saddle import CUPS
from solid_mesh import solid, Manifold
from support_check import balance, intersections, supports


def text_hash(path):
    return hashlib.sha256((ROOT/path).read_bytes().replace(b'\r\n',b'\n')).hexdigest()


def stamp():
    files=['manifests/assets.json','manifests/Parts.json','configs/mechanisms.json',
           'configs/dimensions.json','references/data/engineering/assembly/Steps.csv',
           'scripts/neck.py','scripts/neck_mill.py','scripts/neck_check.py','scripts/neck_rig.py',
           'scripts/actuators.py','scripts/saddle.py','scripts/placements.py',
           'scripts/guide_ranges.py','scripts/motion_check.py','scripts/support_check.py']
    return {f:text_hash(f) for f in files}


def geometry(mode):
    scan=checked_scan(mode)
    steps=[s for s in read_table('Steps') if s['mode']==mode]
    groups,problems=assemble(mode,steps,scan)
    key='F12' if mode=='Frame' else 'M36'
    head=groups['F11' if mode=='Frame' else 'M35']
    if problems or 'Frame_15' in head or len(head)!=(13 if mode=='Frame' else 40):
        raise ValueError('Check the head and saddle groups')
    geom={}
    for k in sorted(groups[key]):
        with np.load(CACHE/mode/(k+'.npz')) as z:
            geom[k]=z['xyz'],z['triangles']
    return key,head,geom,scan['mm_per_bu']


def speed(rig,head,geom,extent):
    """Pointwise speed bound per radian of pitch, applied to each rigid body.

    The ball at a moves no faster than its radius R. The sliding lower end
    and the change of the telescope vector are orthogonal projections of
    that motion. Each has speed <= R. The length cannot decrease by more
    than R*extent, giving an angular speed bound R/(L - R*extent).
    """
    def radius(xyz,origin,axis):
        return np.linalg.norm(np.cross(xyz-origin,axis),axis=1).max()
    bounds={k:float(radius(geom[k][0],rig.pivot,(1.,0.,0.))) for k in head|{'Frame_15'}}
    for joint in rig.links:
        r=np.linalg.norm(np.subtract(joint.top,rig.pivot)[1:])
        shortest=joint.length-r*extent
        if shortest<=0:
            raise ValueError('Singular telescope')
        for k,origin in ((joint.rod,joint.top),(joint.sleeve,joint.foot)):
            bounds[k]=float(r*(1+radius(geom[k][0],origin,joint.pin)/shortest))
    return {k:(bounds.get(k,0.)*1.0000001) for k in geom}


def challenge(rig,bodies,angle):
    # The lower rim of the socket bears on the blue housing when looking up
    # and the twin-pin bridge when looking down. Test the real swept faces.
    other='Frame_03_Neck' if angle<0. else 'Frame_06'
    saddle=bodies['Frame_15']
    def penetration(a):
        moved=saddle.transform(rig.tilt(a)[:3])
        return float((moved^bodies[other]).volume())
    stop=angle+(-.45 if angle<0 else .45)
    forced=penetration(stop)
    open_end=saddle.transform(rig.tilt(angle)[:3])
    gap=float(open_end.min_gap(bodies[other],.02))
    if not (1.e-9<forced<.01 and RESERVE<gap<.02 and penetration(angle)<1.e-12):
        raise ValueError((rig.mode,angle,'stop out of range',forced,gap))
    clear,blocked=angle,stop
    # Refine the first contact along this short overtravel probe. The
    # clearance certificate below uses only the rated arc, never this guess.
    for _ in range(14):
        mid=(clear+blocked)*.5
        if penetration(mid)>1.e-13:
            blocked=mid
        else:
            clear=mid
    return dict(mode=rig.mode,part='Frame_15',stop=other,nominal_deg=angle,overdrive_deg=stop,
                contact_probe_deg=fmt(blocked),
                gap_at_limit_BU=fmt(gap),forced_overlap_BU3=fmt(forced))


def certify(rig,bodies,head,geom,stops):
    union=head|{'Frame_15'}
    limits=[r['overdrive_deg'] for r in stops]
    angles=[radians(a) for a in limits]
    velocities=speed(rig,head,geom,max(abs(x) for x in angles))
    pairs={p for p in combinations(sorted(geom),2)
           if any(velocities[k]>0. for k in p) and not set(p)<=union}
    exceptions={p for p in pairs if 'Frame_15' in p and set(p)&{'Frame_03_Neck','Frame_06'}}
    if len(exceptions)!=2:
        raise ValueError('Missing stops')
    for span,lo,hi,selected in (('working stops',*LIMITS,exceptions),
                                 ('all other moving pairs',*limits,pairs-exceptions)):
        @lru_cache(120)
        def position(t):
            return rig.poses(lo+(hi-lo)*t,head)

        def make(k):
            obj=bodies[k]
            if velocities[k]==0:
                return lambda t:obj
            @lru_cache(16)
            def tilted(t):
                return obj.transform(position(t)[k][:3])
            return tilted
        curves={k:(velocities[k]*radians(hi-lo),make(k)) for k in geom}
        n=interval_check(rig.mode+' '+span,curves,selected)
        print(rig.mode,span,len(selected),n,flush=True)
        yield dict(mode=rig.mode,scope=span,start_deg=lo,end_deg=hi,changing_pairs=len(selected),
                   intervals=n['intervals'],queries=n['queries'],reserve_BU=RESERVE,covered=True)


def fmt(x):
    return format(float(x),'.10g')


def place(geometry,poses):
    return {k:((v@m[:3,:3].T+m[:3,3]) if (m:=poses.get(k)) is not None else v,f)
            for k,(v,f) in geometry.items()}


def support_at(rig,geom,poses,angle,scale):
    world=place(geom,poses)
    volumes,com,floor,feet,hull,margin=balance(world)
    hits=intersections({k:solid(*vf) for k,vf in world.items()})
    paths=supports({k:r['-Z'] for k,r in hits.items()},feet)
    if len(paths)!=len(geom):
        raise ValueError((rig.mode,angle,'loose',sorted(geom.keys()-paths.keys())))
    print(rig.mode,angle,len(paths),'supported, COM margin',margin*scale,'mm',flush=True)
    return dict(mode=rig.mode,angle_deg=angle,installed=len(geom),supported=len(paths),
                feet=' '.join(sorted(feet)),margin_mm=fmt(margin*scale),
                centroid_BU=' '.join(map(fmt,com)))

def lever_seat(rig,link):
    left=link.rod.endswith('_L')
    arm='Frame_03_C' if left else 'Frame_03_B'
    if 'Front' in link.rod:
        return arm if rig.mode=='Frame' else 'Cockpit_08' if left else 'Cockpit_07'
    return arm if rig.mode=='Combined' else 'Frame_21_Foot_'+link.rod[-1]


def chords(body,point,axis):
    # Segments of solid material along a gauge ray. All parts fit inside
    # the +/-10 BU gauge about the local seat. Avoid seam vertices.
    xs=[20.*(hit.distance-.5) for hit in body.ray_cast(point-10.*axis,point+10.*axis)]
    if len(xs)%2:
        raise ValueError('Unpaired ray intersections')
    return list(zip(xs[::2],xs[1::2]))


def engagement(rig,link,bodies,scale):
    """Axial capture, including pivot float. Use the actual machined parts.

    A small minimum surface gap alone would also pass for two ends that
    nearly touch. Probe the shaft end, the bore mouth and bottom separately.
    At the lower joint look for a band of material on opposing sides of the
    cross pin. F21 has two short slotted cheeks and requires both of them.
    """
    sleeve=bodies[link.sleeve]
    host=lever_seat(rig,link)
    hinge=bodies[host]
    x,z,p,q=map(np.array,(link.pin,link.axis,link.top,link.foot))
    y=np.cross(z,x)
    # F17 has a recessed end. Probe the flat annulus outside its .041
    # mouth, independently of the sleeve-bottom probe. Using the central
    # chord would overstate the remaining stroke by the pocket depth.
    ring=[chords(bodies[link.rod],p+.051*(np.cos(a)*x+np.sin(a)*y),z)[-1][1]
          for a in np.arange(16)*np.pi/8+.087]
    if np.ptp(ring)>.00001:
        raise ValueError((rig.mode,link.rod,'non-planar shaft tip',ring))
    tip=max(ring)
    bottom=chords(sleeve,q+.021*x,z)[0][0]
    directions=[np.cos(a)*z+np.sin(a)*y for a in np.arange(32)*np.pi/16+.083]
    mouth=max(chords(sleeve,q+.08*(np.cos(a)*x+np.sin(a)*y),z)[0][0]
              for a in np.arange(16)*np.pi/8+.087)
    # At any angle the rate of change of length or pin position is at
    # most the orbital radius of the upper ball per radian. Enclose the
    # unsampled half-step as well as the values at the two end poses.
    angles=np.linspace(*LIMITS,129)
    pad=np.linalg.norm((p-rig.pivot)[1:])*radians(angles[1]-angles[0])/2.
    obs=np.array([link.solve(rig.tilt(a))[2:4] for a in angles])
    low,high=obs.min(axis=0)-pad,obs.max(axis=0)+pad
    inserted=tip-(link.length+high[0]+mouth)
    reserve=link.length+low[0]+bottom-tip
    toe=host.startswith('Frame_21_Foot')
    radius=.066 if toe else .077 if 'Front' in link.rod else .092
    # Gauge the pin ends inside the flats. Bound their common occupied
    # interval for every angular and axial position in the working range.
    pins=[next((a,b) for a,b in chords(sleeve,q+.014*d,x) if a<0.<b) for d in directions]
    lo=max(a for a,b in pins)+high[1]
    hi=min(b for a,b in pins)+low[1]
    walls=[chords(hinge,q+radius*d,x) for d in directions]
    seats=[(-.18,-.096),(.096,.18)] if toe else ([(-.34,-.10)] if lo<-.21 else [(.10,.34)])
    widths=[]
    for lower,upper in seats:
        opposed=[max([0.]+[min(b,v,hi,upper)-max(a,u,lo,lower)
                           for a,b in i for u,v in j])
                 for i,j in zip(walls[:16],walls[16:])]
        # Demand four different diameters in the same bearing, not
        # incidental contact at a single corner or on a lone hook.
        widths.append(sorted(opposed,reverse=True)[3])
    if inserted<=.14 or reserve<=.008 or min(widths)<=.018:
        raise ValueError((rig.mode,link.rod,'insufficient capture',inserted,reserve,widths,lo,hi))
    return dict(mode=rig.mode,rod=link.rod,cylinder=link.sleeve,bearing=host,
                min_insertion_mm=fmt(scale*inserted),min_bottom_clearance_mm=fmt(scale*reserve),
                min_pin_engagement_mm=fmt(scale*min(widths)),bearing_bands=len(widths),
                float_low_mm=fmt(scale*low[1]),float_high_mm=fmt(scale*high[1]))


def ball_surface(rig,body):
    """Measure the working hemisphere independently of capture and stop tests.

    The front has an existing flat and the lower pole blends into the stem.
    A probe through the rear sector must instead reach the original sphere.
    Compare against the actual tessellation, not an ideal smooth surface.
    """
    center=np.array(rig.pivot)
    radius=CUPS['central'].radius
    gauge=Manifold.sphere(radius,64).translate(center)
    for azimuth in np.linspace(-87.,87.,15)+.235:
        offsets=[]
        # Avoid the seams of the 64-segment ball.
        for elevation in np.linspace(-33.,76.,11)+.081:
            a,b=np.radians([azimuth,elevation])
            axis=np.array([np.cos(b)*np.sin(a),np.cos(b)*np.cos(a),np.sin(b)])
            def reach(part):
                return next(hi for lo,hi in chords(part,center,axis) if lo<0.<hi)
            delta=reach(body)-reach(gauge)
            if abs(delta)>2.e-6:
                raise ValueError((rig.mode,'Cut into the main ball',azimuth,elevation,delta))
            offsets.append(delta)
        yield dict(mode=rig.mode,azimuth_deg=fmt(azimuth),samples=len(offsets),
                   nominal_radius_BU=radius,max_error_BU=fmt(max(map(abs,offsets))))


def shield_lands(bodies,scale):
    """Sample remaining lateral stock near both machined edges, not bevels."""
    for key,s in (('Cockpit_05',-1.),('Cockpit_06',1.)):
        axis=np.array([s,0.,0.])
        widths=[]
        for h in np.arange(.19,.54,.005):
            for y in np.arange(-.68,.62,.005):
                center=np.array([s*.531,-.013+y,5.419+h])
                width=max([0.]+[min(.16,b)-max(-.16,a) for a,b in chords(bodies[key],center,axis)])
                if width>1.e-7:
                    widths.append((width,y,h))
        w,y,h=min(widths)
        if w<.020 or len(widths)<7500:
            raise ValueError((key,'review residual edge',w,y,h,len(widths)))
        yield dict(mode='Combined',shield=key,samples=len(widths),pitch_mm=fmt(.005*scale),
                   min_sampled_land_mm=fmt(w*scale),y_BU=fmt(y),height_BU=fmt(h))


def anchors(rig,bodies,poses,angle,scale):
    """Check that all four cylinders retain their actual working surfaces."""
    moved={k:(b.transform(poses[k][:3]) if k in poses else b) for k,b in bodies.items()}
    def distance(a,b):
        gap=moved[a].min_gap(moved[b],.05)
        if not RESERVE<gap<.003:
            raise ValueError((rig.mode,angle,'lost engagement',a,b,gap))
        return fmt(gap*scale)
    center=distance('Frame_03_Neck','Frame_15')
    for joint in rig.links:
        axle=lever_seat(rig,joint)
        p,q,stroke,drift,angle2=joint.solve(poses['Frame_15'])
        if abs(stroke)>.12 or abs(drift)>.024:
            raise ValueError('Excessive stroke '+joint.rod)
        yield dict(mode=rig.mode,angle_deg=angle,rod=joint.rod,cylinder=joint.sleeve,bearing=axle,
                   extension_mm=fmt(stroke*scale),axial_float_mm=fmt(drift*scale),
                   rotation_deg=fmt(degrees(angle2)),main_gap_mm=center,
                   ball_gap_mm=distance('Frame_15',joint.rod),shaft_gap_mm=distance(joint.rod,joint.sleeve),
                   lower_gap_mm=distance(joint.sleeve,axle))


def run():
    tables={name:[] for name in ('Pitch','PitchStops','PitchTravel','PitchSupport','PitchCapture','PitchBall','PitchShields')}
    info={}
    for mode in ('Frame','Combined'):
        step,head,geom,scale=geometry(mode)
        rig=mount(mode)
        bodies={k:solid(*vf) for k,vf in geom.items()}
        tables['PitchBall'].extend(ball_surface(rig,bodies['Frame_03_Neck']))
        stops=[challenge(rig,bodies,a) for a in LIMITS]
        tables['PitchStops'].extend(stops)
        tables['PitchCapture'].extend(engagement(rig,link,bodies,scale) for link in rig.links)
        if mode=='Combined':
            tables['PitchShields'].extend(shield_lands(bodies,scale))
        probes={}
        for angle in np.linspace(*LIMITS,13):
            angle=float(angle)
            poses=rig.poses(angle,head)
            tables['Pitch'].extend(anchors(rig,bodies,poses,angle,scale))
            if angle in LIMITS:
                tables['PitchSupport'].append(support_at(rig,geom,poses,angle,scale))
            probes[str(angle)]={k:m[:3].ravel().tolist() for k,m in poses.items() if k not in head}
        info[mode]=dict(step=step,head=sorted(head),shown=sorted(geom),pivot=rig.pivot,limits=LIMITS,
                        links=list(map(asdict,rig.links)),mm_per_bu=scale,probes=probes)
        tables['PitchTravel'].extend(certify(rig,bodies,head,geom,stops))
    inputs=stamp()
    for name,rows in tables.items():
        write_table(name+'.csv',rows)
        file='references/data/engineering/assembly/'+name+'.csv'
        inputs[file]=text_hash(file)
    packet=dict(inputs=inputs,modes=info)
    (OUT/'Pitch.json').write_text(json.dumps(packet,allow_nan=False,separators=(',',':'))+'\n',
                                  encoding='utf8',newline='\n')
    print('Pitch verified',sum(r['intervals'] for r in tables['PitchTravel']),'intervals,',
          len(tables['Pitch']),'measured telescopes')


if __name__=='__main__':
    run()
