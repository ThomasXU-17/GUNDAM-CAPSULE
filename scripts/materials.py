"""Paint, anodized alloys, elastomers and transparent optics."""
COLORS = {
    "white":  ("E8EBEF",.17,.32), "pearl": ("BEC9D3",.25,.33),
    "gray":   ("687683",.42,.35), "steel": ("86919A",.77,.29),
    "silver": ("D3DADE",.83,.22), "gunmetal": ("58595D",.59,.35),
    "dark":   ("373A42",.46,.39), "black": ("111622",.18,.42),
    "visor_red": ("BC0D24",.14,.48), "visor_black": ("10121C",.07,.52),
    "rubber": ("1F2228",.04,.61), "red": ("CE1729",.28,.27),
    "crimson": ("841224",.33,.29), "yellow": ("FFBB0B",.21,.31),
    "gold": ("E6A44E",.76,.25), "brass": ("B67E45",.79,.28),
    "blue": ("214790",.34,.29),"navy": ("46617C",.36,.38),
    "glass": ("B3D5DE",.05,.09), "lens": ("EB1737",.30,.16),
    "harness": ("638984",.03,.59), "pilot_glass": ("28504F",.30,.16),
    "brow": ("65527F",.15,.34),
    "amber": ("EDAA09",.52,.27), "ruby": ("A41024",.46,.19), "cyan": ("71D5F9",.30,.19)
}
def rgb(h):
    return tuple((int(h[i:i+2],16)/255)**2.2 for i in [0,2,4])

def finish_palette(stock, plan):
    """Keep every stock material index stable, including cached baseline hashes."""
    extra = plan.get("extra_palette", [])
    if not isinstance(extra, list):
        raise ValueError("extra_palette must be a list of material names")
    palette = list(stock)
    for name in extra:
        if not isinstance(name, str) or name not in COLORS or name in palette:
            raise ValueError(f"Unknown or duplicate extra_palette material {name!r}")
        palette.append(name)
    return palette

def get(name):
    import bpy
    if name in bpy.data.materials: return bpy.data.materials[name]
    h,met,rough=COLORS[name]
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    s=mat.node_tree.nodes.get('Principled BSDF').inputs
    col=(*rgb(h),1)
    mat.diffuse_color=col
    mat.metallic=met
    mat.roughness=rough
    s['Base Color'].default_value=col
    s['Metallic'].default_value=met
    s['Roughness'].default_value=rough
    if name in ('lens','cyan','amber'):
        s['Emission Color'].default_value=col
        s['Emission Strength'].default_value=.6 if name!='amber' else .36
    if name=='glass':
        s['Transmission Weight'].default_value=.94
        s['IOR'].default_value=1.44
        s['Alpha'].default_value=.37
        mat.diffuse_color=(*col[:3],.35)
    return mat
