import bpy, os
PROJECT=r"C:\Users\Nikita\Desktop\игры 2\Персонаж_12.blend"
OUT=r"C:\Users\Nikita\Desktop\игры 2"
bpy.ops.wm.open_mainfile(filepath=PROJECT)
scene=bpy.context.scene

# Move the rear hair curtain fully behind the skull/torso so it does not show
# through the front neckline gap.
curtain=bpy.data.objects.get("Curved rear hair curtain")
if curtain:
    curtain.location.y += 0.34
for ob in bpy.data.objects:
    if ob.name.startswith("Rear hair engraved strand") or ob.name=="Rear hair center part":
        if ob.type=='CURVE':
            for sp in ob.data.splines:
                if sp.type=='BEZIER':
                    for bp in sp.bezier_points:
                        bp.co.y += 0.34

front=bpy.data.objects.get("Front reference camera")
if front: scene.camera=front
scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=1100
scene.render.resolution_y=1600
scene.render.resolution_percentage=100
scene.eevee.taa_render_samples=96
scene.render.filepath=os.path.join(OUT,"Персонаж_12.png")

bpy.ops.wm.save_as_mainfile(filepath=PROJECT)
bpy.ops.render.render(write_still=True)
print("FINAL_FRONT_NECKLINE_CLEANUP:",PROJECT)
