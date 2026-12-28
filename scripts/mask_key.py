"""Gauge the directional crown seat on reopened meshes in both helmet poses."""
import math

from mask_spine import POST, CHEEKS, Q
from placements import head, at, turn
from retainers import FIT, PINS
from solid_mesh import Manifold, solid, np
from motion_check import CACHE, checked_scan, RESERVE


def require(ok, cause):
    if not ok:
        raise ValueError(cause)


def measure(mode):
    """Positive fit, local slope and blocked misassembly, independent of the tool."""
    checked_scan(mode)
    transform=head(mode)

    def read(key):
        with np.load(CACHE/mode/(key+'.npz')) as scan:
            local=(scan['xyz']-transform[:3,3]) @ transform[:3,:3]
            return solid(local,scan['triangles'])

    post=read(POST)
    y,z=Q['axle_yz']
    origin=(0.,y,z)
    result={}

    def vertical(obj,x,offset):
        hits=obj.ray_cast((x,y+offset,z-.13),(x,y+offset,z+.12))
        return [r.position[2] for r in hits]

    for sign,key in zip((1,-1),CHEEKS):
        jaw=read(key)
        # The planned motion script also covers the complete lateral stroke.
        # Probe the last few millimetres at the receiver lip independently.
        gaps=[]
        for delta in (0.,.01,.025,.05,.1):
            shifted=jaw.translate((sign*delta,0.,0.))
            gap=post.min_gap(shifted,.2)
            require(gap>RESERVE and (post ^ shifted).is_empty(),f'{key} jams at {delta}')
            gaps.append(gap)
        readings=[]
        for x in (.159,.173,.184):
            for off in (-.070,-.050,0.,.050,.070):
                male=vertical(post,sign*x,off)
                socket=vertical(jaw,sign*x,off)
                require(male and len(socket)>=2,f'{key} missing key section at {x}, {off}')
                measured=male[0]-socket[1]
                target=Q['key_clearance']*math.hypot(1,Q['ramp_slope'])
                require(abs(measured-target)<.00005,f'{key} shelf gap {measured} at {x}, {off}')
                readings.append(measured)
        # Only count intersection inside the new key itself. A collision
        # with a distant component cannot serve as anti-reversal evidence.
        zone=Manifold.cube((.033,.162,.115),True).translate((sign*.170,y,z-.010))
        contacts={}
        for name,axis,angle in [('reversed',2,180),('rock_forward',0,3),('rock_back',0,-3)]:
            wrong=post.transform(at(origin,origin,turn(axis,math.radians(angle)))[:3])
            volume=((wrong ^ jaw) ^ zone).volume()
            require(volume>1.e-7,f'{key} lost directional restraint {name}')
            contacts[name]=volume
        result[key]=dict(seated_gap_BU=gaps[0],entry_samples=len(gaps),
                         shelf_rays=len(readings),vertical_clearance_BU=[min(readings),max(readings)],
                         blocked_in_key_zone_BU3=contacts)
    # In head coordinates these probes start in free air in front of each
    # opening. The two hits must bound a real web, not a dark painted plate.
    webs=[]
    for h in (.792,1.075,1.554,1.937,2.315):
        hits=post.ray_cast((0.,-1.65,h),(0.,-1.05,h))
        require(len(hits)==2,f'Unexpected walls at z={h}')
        face,back=[p.position[1] for p in hits]
        require(face> -1.40 and back-face>.03,f'Inspect pocket or web at z={h}')
        webs.append(dict(z=h,front_y=face,rear_y=back,wall_BU=back-face))
    # K11 / V2 11340 shows two mouths below the visor. Sample their clear
    # widths and heights from the air side. Neither old extra slit may remain.
    for h in (1.385,1.695):
        hits=post.ray_cast((0.,-1.65,h),(0.,-1.05,h))
        require(len(hits)==2 and hits[0].position[1]<-1.47, f'Unexpected recess at {h}')
    z, radius, _ = Q['optics_bore']
    bore = 2*(radius+FIT['bearing'])+.00016
    neck = 2*(PINS['visor'].radius+FIT['bearing'])+.00016
    openings = {}
    for name, cy, cz, width, height in (
            ('visor_neck', -1.450, 1.554, neck, .151),
            ('upper', -1.460, 1.075, .166, .081),
            ('lower_lip', -1.465, z-.007, .217, .194),
            ('lower_step', -1.434, z, .181, .152),
            ('lower_pilot', -1.370, z, bore, bore)):
        centre = np.array((0., cy, cz))
        spans = []
        for axis, target in [(0, width), (2, height)]:
            ends = []
            for sign in (-1, 1):
                end = centre.copy()
                end[axis] += sign*.20
                hits = post.ray_cast(centre, end)
                require(hits, f'{mode} missing {name} rim')
                ends.append(hits[0].position[axis])
            span = ends[1]-ends[0]
            require(abs(span-target)<.00005, f'{mode} {name} span {span} at axis {axis}')
            spans.append(span)
        if name in ('lower_pilot','visor_neck'):
            # Four diagonals distinguish rectangles from the previous circles.
            for sx in (-1,1):
                for sz in (-1,1):
                    end=centre+np.array((sx*.41*width,0.,sz*.41*height))
                    require(not post.ray_cast(centre,end),f'{mode} round corner in {name}')
        openings[name] = dict(y=cy,z=cz,width_BU=spans[0],height_BU=spans[1])
    return dict(seats=result,central_samples=webs,openings=openings)


if __name__=='__main__':
    import json
    print(json.dumps({mode:measure(mode) for mode in ('Armor','Combined')},indent=2))
