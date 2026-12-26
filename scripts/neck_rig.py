"""Simple native Blender drivers for the F15 cradle and four sliding pivots.

Keep the installed transforms editable and untouched. All movement is applied
as rigid world-space deltas. No Python expression namespace, load handler,
script auto-execution, mesh modifier or additional meshed part is required.
"""
import bpy
import numpy as np

from neck import LIMITS, mount

CONTROL = 'Neck Pitch'
ANGLE = 'Pitch (deg)'


def head_parts(objects, masters):
    # These are the rigid groups that are lifted off at F12 and M36.
    # Check them independently against the actual F11/M35 packing lists.
    return {key for key, obj in objects.items()
            if (obj['capsule']=='Frame' and obj['manual_number'] in (2,4,5,7,8,9,10,11,12,13,14))
            or masters[obj['geometry_id']]['group']=='Helmet'}


def number(x):
    return format(float(x), '.13g') if abs(x)>1.e-14 else '0'


def drive(obj, field, index, expression, **sources):
    if len(expression) >= 255:
        raise ValueError('Blender driver truncated: '+expression)
    fc=obj.driver_add(field,index)
    # Blender's default identity key at 0 snaps small positive movements to
    # zero. A driver without mapping keys passes its expression through.
    fc.keyframe_points.clear()
    d=fc.driver
    d.type='SCRIPTED'
    for name,(source,path) in sources.items():
        var=d.variables.new()
        var.type='SINGLE_PROP'
        var.name=name
        var.targets[0].id=source
        var.targets[0].data_path=path
    d.expression=expression
    if not d.is_simple_expression:
        raise ValueError('Driver requires Python: '+expression)


def harmonic(co,si,name):
    return f'({number(co)}*(cos({name})-1)+{number(si)}*sin({name}))'


def coefficients(point,origin,axis):
    r=np.subtract(point,origin)
    return r-axis*(axis@r),np.cross(axis,r)


def install(scene, pieces, masters):
    mode=scene['AssemblyMode']
    if mode not in ('Frame','Combined'):
        return
    rig=mount(mode)
    parts={ob['part_id']:ob for ob in pieces}
    collection=bpy.data.collections.new('00  |  Neck linkage')
    scene.collection.children.link(collection)

    def axis_object(name,where):
        ob=bpy.data.objects.new(name,None)
        collection.objects.link(ob)
        ob.empty_display_size=.001
        ob.location=where
        ob.lock_location=ob.lock_rotation=ob.lock_scale=(True,True,True)
        return ob

    control=axis_object(CONTROL,rig.pivot)
    control[ANGLE]=0.
    control.id_properties_ui(ANGLE).update(min=LIMITS[0],max=LIMITS[1],default=0.,
        precision=2,description='Negative looks up, positive looks down. Centre at zero before releasing the head.')
    drive(control,'rotation_euler',0,
          f'radians(min(max(p,{number(LIMITS[0])}),{number(LIMITS[1])}))',
          p=(control,'["'+ANGLE+'"]'))
    a=(control,'rotation_euler[0]')
    x=np.array([1.,0.,0.])
    for key in sorted(head_parts(parts,masters)|{'Frame_15'}):
        obj=parts[key]
        co,si=coefficients(obj.location,rig.pivot,x)
        for i in (1,2):
            drive(obj,'delta_location',i,harmonic(co[i],si[i],'a'),a=a)
        drive(obj,'delta_rotation_euler',0,'a',a=a)

    for link in rig.links:
        e=np.array(link.pin)
        d=np.array(link.axis)
        # dp is the movement of the ball. Only its projection along e is
        # allowed at the lower pin. The perpendicular component tilts the pair.
        dp=coefficients(link.top,rig.pivot,x)
        along=harmonic(*[-d@v for v in dp],'a')
        across=harmonic(*[-np.cross(e,d)@v for v in dp],'a')
        axle=axis_object('Pin  |  '+link.rod,link.foot)
        axle.hide_select=True
        drive(axle,'rotation_euler',0,f'atan2({across},{number(link.length)}+{along})',a=a)
        b=(axle,'rotation_euler[0]')
        dq=[e*(v@e) for v in dp]
        # Rodrigues rotation around the original stationary pin axis.
        # Convert to Blender XYZ delta Euler. Travel stays far from gimbal lock.
        u,v,w=e
        angles=[
            'atan2('+harmonic(-w*v,u,'b')+',1+'+harmonic(1-v*v,0,'b')+')',
            'asin('+harmonic(w*u,v,'b')+')',
            'atan2('+harmonic(-v*u,w,'b')+',1+'+harmonic(1-u*u,0,'b')+')']
        for key,center,offset in ((link.rod,link.top,dp),(link.sleeve,link.foot,dq)):
            obj=parts[key]
            co,si=coefficients(obj.location,center,e)
            for i in range(3):
                drift=harmonic(offset[0][i],offset[1][i],'a')
                drive(obj,'delta_location',i,drift+'+'+harmonic(co[i],si[i],'b'),a=a,b=b)
                drive(obj,'delta_rotation_euler',i,angles[i],b=b)
    bpy.context.view_layer.update()
    bpy.context.view_layer.objects.active=control
    control.select_set(True)


def verify(scene, objects, masters):
    """Exercise the reopened file, including non-integer poses and hard limits."""
    mode=scene['AssemblyMode']
    ctrl=scene.objects.get(CONTROL)
    if mode not in ('Frame','Combined'):
        assert ctrl is None and all(not ob.animation_data for ob in objects.values())
        return
    assert ctrl is not None and ctrl[ANGLE]==0.
    rig=mount(mode)
    head=head_parts(objects,masters)
    assert len(head)==(40 if mode=='Combined' else 13) and {'Frame_07_Rim','Frame_08_Rim'}<=head
    base={k:np.array(o.matrix_world) for k,o in objects.items()}
    drivers=[fc for obj in scene.objects if obj.animation_data for fc in obj.animation_data.drivers]
    assert len(drivers)==3*(len(head)+1)+48+5,len(drivers)
    worst=0.
    for angle in (-12.,*np.linspace(*LIMITS,13),2.387,-4.721,15.,0.):
        ctrl[ANGLE]=float(angle)
        ctrl.update_tag()
        bpy.context.view_layer.update()
        expected=rig.poses(np.clip(angle,*LIMITS),head)
        assert all(fc.is_valid and fc.driver.is_simple_expression for fc in drivers)
        for key,obj in objects.items():
            actual=np.array(obj.matrix_world)
            goal=expected.get(key,np.eye(4))@base[key]
            error=float(np.abs(actual-goal).max())
            assert error<2.e-6,(mode,key,angle,error,actual,goal)
            worst=max(error,worst)
    print(mode,'native pitch verified',len(drivers),'simple drivers, max error',worst,flush=True)
