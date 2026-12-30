import bpy, os
PROJECT=r"C:\Users\Nikita\Desktop\игры 2\Персонаж_12.blend"
OUT=r"C:\Users\Nikita\Desktop\игры 2"
bpy.ops.wm.open_mainfile(filepath=PROJECT)
scene=bpy.context.scene

# Shorten the neck profile by compressing it toward the underside of the jaw.
neck=bpy.data.objects.get("Continuous anatomically blended neck")
if neck and neck.type=='MESH':
    anchor=5.72
    for v in neck.data.vertices:
        v.co.z=anchor+(v.co.z-anchor)*0.55
        v.co.x*=0.90
        v.co.y*=0.90

# Make sleeves slimmer and more integrated with the upper arms.
for prefix in ("Left short black puff sleeve","Right short black puff sleeve"):
    for o in bpy.data.objects:
        if o.name==prefix or o.name.startswith(prefix+"."):
            o.scale.x*=0.80
            o.scale.y*=0.88
            o.scale.z*=0.82

# Reduce cuff ring thickness so the lace is a narrow white trim.
for prefix in ("Left ivory sleeve cuff","Right ivory sleeve cuff"):
    for o in bpy.data.objects:
        if o.name==prefix or o.name.startswith(prefix+"."):
            o.scale.x*=0.94
            o.scale.y*=0.94
            o.scale.z*=0.72

# Slightly soften hair gloss: retain black sheen but avoid plastic-sphere look.
hair=bpy.data.materials.get("Midnight black hair")
if hair:
    bs=hair.node_tree.nodes.get("Principled BSDF")
    if bs:
        bs.inputs["Roughness"].default_value=0.34
hi=bpy.data.materials.get("Blue black hair sheen")
if hi:
    bs=hi.node_tree.nodes.get("Principled BSDF")
    if bs:
        bs.inputs["Roughness"].default_value=0.32

scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=1100
scene.render.resolution_y=1600
scene.render.resolution_percentage=100
scene.eevee.taa_render_samples=96
front=bpy.data.objects.get("Front reference camera")
if front: scene.camera=front
scene.render.filepath=os.path.join(OUT,"Персонаж_12.png")
bpy.ops.wm.save_as_mainfile(filepath=PROJECT)
bpy.ops.render.render(write_still=True)
print("FINAL_PROJECT_SAVED:",PROJECT)
print("FRONT_RENDER_SAVED:",scene.render.filepath)
