"""Portable, optional assembly helpers and a clean initial viewport."""
import bpy
from pathlib import Path
def prepare():
    src=Path(__file__).with_name('assembly.py').read_text(encoding='utf-8-sig')
    text=bpy.data.texts.get('assembly.py') or bpy.data.texts.new('assembly.py')
    text.clear()
    text.write(src)
    text.use_module=False
    text.cursor_set(0)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='TEXT_EDITOR':
                area.spaces.active.text=text
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.overlay.show_overlays=True
                space.overlay.show_floor=False
                space.overlay.show_axis_x=False
                space.overlay.show_axis_y=False
                space.overlay.show_axis_z=False
                space.overlay.show_cursor=False
                space.overlay.show_outline_selected=True
                space.overlay.show_relationship_lines=False
