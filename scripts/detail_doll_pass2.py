import bpy, math, os
from mathutils import Vector

PROJECT = r"C:\Users\Nikita\Desktop\игры 2\Персонаж_12.blend"
OUT = r"C:\Users\Nikita\Desktop\игры 2"
bpy.ops.wm.open_mainfile(filepath=PROJECT)
scene = bpy.context.scene

def objs(prefix):
    return [o for o in bpy.data.objects if o.name == prefix or o.name.startswith(prefix + ".")]

def remove(prefix):
    for o in objs(prefix):
        bpy.data.objects.remove(o, do_unlink=True)

def add_curve(name, points, radius, mat, radii=None):
    cu=bpy.data.curves.new(name+" curve",'CURVE')
    cu.dimensions='3D'
    cu.resolution_u=18
    cu.bevel_depth=radius
    cu.bevel_resolution=4
    sp=cu.splines.new('BEZIER')
    sp.bezier_points.add(len(points)-1)
    for i,p in enumerate(points):
        bp=sp.bezier_points[i]
        bp.co=p
        bp.handle_left_type='AUTO'
        bp.handle_right_type='AUTO'
        if radii: bp.radius=radii[i]
    ob=bpy.data.objects.new(name,cu)
    scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob

# 1) Central back hair must stay behind the head and stop above the shoulders.
back=bpy.data.objects.get("Long back hair mass")
if back:
    back.scale.x *= 0.82
    back.scale.y *= 0.68
    back.scale.z *= 0.58
    back.location.y += 0.22
    back.location.z += 0.13

# Slim the large ponytail tubes substantially; leave the separate strands visible.
for prefix, factor in [
    ("Thick twin ponytail",0.58),
    ("Ponytail fine black strand",0.75),
    ("Crimson ponytail stripe",0.78),
    ("Extra fine outer ponytail strand",0.80),
    ("Fine crimson ponytail thread",0.85),
    ("Face framing hair lock",0.78),
    ("Tapered fringe lock",0.82)
]:
    for o in objs(prefix):
        if o.type=='CURVE':
            o.data.bevel_depth *= factor

# Add additional layered locks so the tails read as separated ribbons of hair.
hair=bpy.data.materials.get("Midnight black hair")
hair_hi=bpy.data.materials.get("Blue black hair sheen")
hair_red=bpy.data.materials.get("Crimson hair strands")
for side in (-1,1):
    for k in range(3):
        spread=(k-1)*0.042
        add_curve("Fine flowing ponytail lock",[
            (side*(0.47+spread*0.25),0.14,6.65),
            (side*(0.60+spread),0.19,6.42),
            (side*(0.68+spread*1.1),0.19,6.10),
            (side*(0.70+spread*1.2),0.17,5.78),
            (side*(0.65+spread*1.3),0.11,5.42),
            (side*(0.56+spread*1.35),0.04,5.03)
        ],0.016,hair_hi if k==1 else hair,[0.05,0.65,0.9,0.75,0.4,0.01])
    add_curve("Subtle inner red hair glint",[
        (side*0.50,-0.01,6.50),
        (side*0.62,-0.015,6.22),
        (side*0.66,-0.02,5.92),
        (side*0.61,-0.04,5.58),
        (side*0.54,-0.08,5.20)
    ],0.010,hair_red,[0.05,0.8,0.8,0.45,0.01])

# 2) Extend bodice over the body mesh to remove skin showing through the chest seam.
bodice=bpy.data.objects.get("Fitted black dress bodice")
if bodice:
    bodice.scale.x *= 1.055
    bodice.scale.y *= 1.055
    bodice.location.z += 0.015

# Use a fitted black neckline, leaving only two tiny white points under the bow.
for prefix in ("Fine ivory neckline","Refined left collar point","Refined right collar point"):
    remove(prefix)
white=bpy.data.materials.get("Ivory collar and lace")
add_curve("Narrow white shirt collar edge",[
    (-0.10,-0.232,5.30),(-0.05,-0.245,5.33),(0,-0.25,5.335),
    (0.05,-0.245,5.33),(0.10,-0.232,5.30)
],0.009,white,[0.05,0.7,1,0.7,0.05])
def triangle(name,verts,mat):
    me=bpy.data.meshes.new(name+" mesh")
    me.from_pydata(verts,[],[(0,1,2)])
    me.materials.append(mat)
    me.update()
    ob=bpy.data.objects.new(name,me)
    scene.collection.objects.link(ob)
    so=ob.modifiers.new("Collar thickness",'SOLIDIFY')
    so.thickness=0.01
    be=ob.modifiers.new("Soft collar edge",'BEVEL')
    be.width=0.004
    be.segments=2
    return ob
triangle("Tiny left collar tip",[(-0.09,-0.235,5.30),(-0.015,-0.258,5.20),(-0.025,-0.25,5.32)],white)
triangle("Tiny right collar tip",[(0.09,-0.235,5.30),(0.015,-0.258,5.20),(0.025,-0.25,5.32)],white)

# Shorten the neck skin a little further so it tucks into the collar.
neck=bpy.data.objects.get("Neck")
if neck and neck.type=='MESH':
    for v in neck.data.vertices:
        v.co.z = 5.54 + (v.co.z-5.51)*0.66
        v.co.x *= 0.92
        v.co.y *= 0.92

# 3) Make the Mary Jane straps visible on the front surface of both shoes.
for prefix in ("Left instep strap","Right instep strap"):
    remove(prefix)
shoe_mat=bpy.data.materials.get("Black polished leather")
gold=bpy.data.materials.get("Antique brass")
for side in (-1,1):
    label="Left" if side<0 else "Right"
    x=side*0.215
    add_curve(label+" visible Mary Jane strap",[
        (x-0.125,-0.345,0.345),
        (x,-0.385,0.382),
        (x+0.125,-0.345,0.345)
    ],0.021,shoe_mat,[0.9,1,0.9])
    # Small buckle on the outer side of the strap.
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x+side*0.105,-0.365,0.356))
    b=bpy.context.object
    b.name=label+" visible shoe buckle"
    b.dimensions=(0.045,0.018,0.040)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    b.data.materials.append(gold)
    bevel=b.modifiers.new("Buckle rounded edges",'BEVEL')
    bevel.width=0.008
    bevel.segments=3

# Slightly curve the stocking outline and join its lower taper to the shoe opening.
for prefix in ("Left continuous burgundy stocking","Right continuous burgundy stocking"):
    ob=bpy.data.objects.get(prefix)
    if ob and ob.type=='MESH':
        side=-1 if prefix.startswith("Left") else 1
        for v in ob.data.vertices:
            z=v.co.z
            if z<0.7:
                v.co.z -= 0.018
            v.co.x += side*(0.012*math.exp(-((z-1.30)/0.42)**2))
# Softer skin color closer to the warm reference.
skin=bpy.data.materials.get("Porcelain skin")
if skin:
    color=(0.64,0.43,0.41,1)
    skin.diffuse_color=color
    skin.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=color
skin_hi=bpy.data.materials.get("Skin soft highlights")
if skin_hi:
    color=(0.77,0.60,0.56,1)
    skin_hi.diffuse_color=color
    skin_hi.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=color

# White studio backdrop.
scene.world.node_tree.nodes["Background"].inputs["Color"].default_value=(1,1,1,1)
scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value=0.8
scene.render.filepath=os.path.join(OUT,"Персонаж_12.png")
scene.render.resolution_x=1100
scene.render.resolution_y=1600
scene.render.resolution_percentage=100
scene.eevee.taa_render_samples=96

bpy.ops.wm.save_as_mainfile(filepath=PROJECT)
bpy.ops.render.render(write_still=True)
print("UPDATED:",PROJECT)
print("RENDER:",scene.render.filepath)
