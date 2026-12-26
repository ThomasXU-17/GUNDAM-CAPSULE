"""Optional Blender sidebar. Run this text once per session from the Scripting workspace."""
import bpy
from mathutils import Vector
from bpy.props import EnumProperty

def pitch_control(scene):
    return scene.objects.get('Neck Pitch') if scene.get('AssemblyMode') in ('Frame','Combined') else None

def pieces(scene):
    return [o for o in scene.objects if 'part_id' in o and not o.hide_render]

def reset_piece(obj):
    obj.location=obj['assembly_xyz']
    obj.rotation_euler=obj['assembly_rot']
    obj.scale=obj['assembly_scale']

def spread(scene):
    """Separate parts in the viewport. Keep their mesh, size and orientation."""
    objects=pieces(scene)
    if not objects:return
    center=sum((Vector(o['assembly_xyz']) for o in objects),Vector())/len(objects)
    for o in objects:
        reset_piece(o)
        v=o.location-center
        # Double the lateral separation so the middle column stays readable.
        o.location=center+Vector((v.x*2.65,v.y*2.65,v.z*1.64))
        if abs(v.x)<.2:
            o.location.y-=.17*(o['manual_number']%4)

class RX78_OT_arrange(bpy.types.Operator):
    bl_idname="rx78.arrange_parts"
    bl_label="Arrange RX-78-2 parts"
    bl_options={'REGISTER','UNDO'}
    action:EnumProperty(items=[('EXPAND','Spread','Show parts away from their assembly origins'),
        ('SELECTED','Fit selected','Restore only selected objects to their assembly pose'),
        ('RESET','Fit all','Restore installed parts to the original pose')])
    @classmethod
    def poll(cls,context):
        return context.mode=='OBJECT' and 'AssemblyMode' in context.scene
    def execute(self,context):
        source=pieces(context.scene)
        control=pitch_control(context.scene)
        if control is not None:
            # The manual removal paths are defined in the neutral pose.
            control['Pitch (deg)']=0.
            control.update_tag()
            context.view_layer.update()
        if self.action=='EXPAND':spread(context.scene)
        else:
            for ob in source:
                if self.action=='RESET' or ob.select_get():reset_piece(ob)
        context.view_layer.update()
        return {'FINISHED'}

class RX78_PT_parts(bpy.types.Panel):
    bl_label="RX-78-2   /   Assembly"
    bl_idname="RX78_PT_parts"
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category='RX-78-2'
    @classmethod
    def poll(cls,context):return 'AssemblyMode' in context.scene
    def draw(self,context):
        l=self.layout
        o=context.active_object
        if o and 'part_id' in o:
            l.label(text=o['part_id'],icon='MESH_DATA')
            l.label(text=o['item'].replace('_',' '))
        control=pitch_control(context.scene)
        if control is not None:
            box=l.box()
            box.label(text='Neck pitch  /  F15 + 4 struts')
            box.prop(control,'["Pitch (deg)"]',text='Pitch (deg)',slider=True)
            box.label(text='Up (–)      Centre (0)      Down (+)')
            box.label(text='Centre before disassembly.')
        c=l.column(align=True)
        c.operator('rx78.arrange_parts',text='Spread parts',icon='PIVOT_INDIVIDUAL_ORIGINS').action='EXPAND'
        c.operator('rx78.arrange_parts',text='Fit selected',icon='RESTRICT_SELECT_OFF').action='SELECTED'
        c.operator('rx78.arrange_parts',text='Fit all',icon='FILE_REFRESH').action='RESET'
        l.label(text='Home • Frame all')

def register():
    for cls in (RX78_OT_arrange,RX78_PT_parts):
        old=getattr(bpy.types,cls.__name__,None)
        if old:bpy.utils.unregister_class(old)
        bpy.utils.register_class(cls)

if __name__=='__main__':register()
