import bpy, os
def setup(scene,size,samples,ratio=1):
    scene.render.engine='CYCLES'
    scene.render.resolution_x=int(size*ratio)
    scene.render.resolution_y=size
    scene.render.resolution_percentage=100
    scene.cycles.samples=samples
    scene.cycles.max_bounces=6
    scene.cycles.use_denoising=True
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    try:
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type='OPTIX'
        prefs.refresh_devices()
        if any(d.type=='OPTIX' for d in prefs.devices):
            for d in prefs.devices:d.use=d.type=='OPTIX'
            scene.cycles.device='GPU'
    except Exception as error:print(error)
def still(scene,path):
    scene.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)
