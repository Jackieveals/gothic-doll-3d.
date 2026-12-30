import bpy, math, os
from mathutils import Vector

path = r"C:\Users\Nikita\Desktop\игры 2\Персонаж_12.blend"
render_path = r"C:\Users\Nikita\Desktop\игры 2\Персонаж_12.png"
bpy.ops.wm.open_mainfile(filepath=path)

# Correct stocking hue: deep burgundy, not bright scarlet.
stocking = bpy.data.materials.new("Deep burgundy stockings - corrected")
stocking.diffuse_color = (0.13, 0.006, 0.027, 1)
stocking.use_nodes = True
bs = stocking.node_tree.nodes.get("Principled BSDF")
bs.inputs["Base Color"].default_value = (0.13, 0.006, 0.027, 1)
bs.inputs["Roughness"].default_value = 0.62
for ob in bpy.data.objects:
    if "continuous burgundy stocking" in ob.name:
        ob.data.materials.clear()
        ob.data.materials.append(stocking)

# Reduce contrast of the pleated cloth panels.
fold_mat = bpy.data.materials.get("Charcoal pleat shading")
if fold_mat:
    fold_mat.diffuse_color = (0.038, 0.043, 0.053, 1)
    fold_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.038, 0.043, 0.053, 1)

# Soften pleating on the original skirt mesh without replacing it.
skirt = bpy.data.objects.get("Continuous flared pleated skirt")
if skirt and skirt.type == 'MESH':
    seg = 144
    rings = 24
    for ri in range(rings):
        t = ri/(rings-1)
        zbase = 4.08 - 0.94*t
        rx = 0.315 + 0.565*(t**1.16)
        ry = 0.225 + 0.335*(t**1.12)
        for j in range(seg):
            a = 2*math.pi*j/seg
            fold = math.cos(18*a + 0.10*math.sin(3*a))
            amp = 0.006 + 0.015*(t**0.8)
            factor = 1.0 + amp*fold
            z = zbase + ((0.006*math.cos(18*a)) if ri == rings-1 else 0)
            skirt.data.vertices[ri*seg+j].co = (rx*math.cos(a)*factor, 0.012+ry*math.sin(a)*factor, z)

# Make the skirt hem piping subtle instead of a large scallop.
hem = bpy.data.objects.get("Crimson satin hem piping")
if hem and hem.type == 'CURVE':
    hem.data.bevel_depth = 0.012
    sp = hem.data.splines[0]
    for i, bp in enumerate(sp.bezier_points):
        a = 2*math.pi*i/max(1,len(sp.bezier_points)-1)
        bp.co.z = 3.14 + 0.006*math.cos(18*a)

# Reduce the visible white collar to the small pointed collar from the reference.
for name in ("Left collar flap", "Right collar flap", "Front collar edge", "Back collar edge"):
    ob = bpy.data.objects.get(name)
    if ob:
        bpy.data.objects.remove(ob, do_unlink=True)

def add_triangle(name, verts, mat):
    me = bpy.data.meshes.new(name+" mesh")
    me.from_pydata(verts, [], [(0,1,2)])
    me.materials.append(mat)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    so = ob.modifiers.new("Fabric thickness", 'SOLIDIFY')
    so.thickness = 0.012
    be = ob.modifiers.new("Soft collar edge", 'BEVEL')
    be.width = 0.006
    be.segments = 2
    return ob

white = bpy.data.materials.get("Ivory collar and lace")
add_triangle("Small left collar point", [(-0.14,-0.225,5.32),(0,-0.266,5.20),(-0.035,-0.25,5.35)], white)
add_triangle("Small right collar point", [(0.14,-0.225,5.32),(0,-0.266,5.20),(0.035,-0.25,5.35)], white)

# Shorter, slimmer neck so it blends into the collar.
neck = bpy.data.objects.get("Neck")
if neck and neck.type == 'MESH':
    for v in neck.data.vertices:
        v.co.x *= 0.88
        v.co.y *= 0.88
        v.co.z = 5.48 + (v.co.z-5.48)*0.74

# Narrower sleeve cuffs and softer arm silhouette.
for ob in bpy.data.objects:
    if ob.name.startswith("Left ivory sleeve cuff") or ob.name.startswith("Right ivory sleeve cuff"):
        ob.scale.x *= 0.82
        ob.scale.y *= 0.86
        ob.scale.z *= 0.72
    if ob.name in ("Left arm", "Right arm"):
        ob.scale.x *= 0.90
        ob.scale.y *= 0.90
        ob.scale.z *= 0.98
    if ob.name in ("Left palm", "Right palm"):
        ob.scale.x *= 0.90
        ob.scale.y *= 0.92
        ob.scale.z *= 0.90
    if ob.name.startswith("Crimson hair tie"):
        ob.scale *= 0.72
    if ob.name.startswith("Ponytail bow loop"):
        ob.scale *= 0.78

# Avoid overexposed porcelain and use softer light values.
scene = bpy.context.scene
scene.eevee.taa_render_samples = 96
scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.72,0.72,0.72,1)
scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.65
scene.render.filepath = render_path
scene.render.resolution_x = 1100
scene.render.resolution_y = 1600
scene.render.resolution_percentage = 100

bpy.ops.wm.save_as_mainfile(filepath=path)
bpy.ops.render.render(write_still=True)
print("REFINED_MODEL_SAVED:", path)
print("UPDATED_RENDER_SAVED:", render_path)
