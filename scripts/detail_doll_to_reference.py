import bpy, math, os
from mathutils import Vector

PROJECT = r"C:\Users\Nikita\Desktop\игры 2\Персонаж_12.blend"
OUT = r"C:\Users\Nikita\Desktop\игры 2"
FRONT_RENDER = os.path.join(OUT, "Персонаж_12.png")

bpy.ops.wm.open_mainfile(filepath=PROJECT)
scene = bpy.context.scene

def find_all(prefix):
    return [o for o in bpy.data.objects if o.name == prefix or o.name.startswith(prefix + ".")]

def remove_prefix(prefix):
    for o in find_all(prefix):
        bpy.data.objects.remove(o, do_unlink=True)

def get_mat(name):
    return bpy.data.materials.get(name)

# ------------------------------------------------------------
# Face: refine head proportions, smaller almond-like eyes.
# ------------------------------------------------------------
head = bpy.data.objects.get("Sculpted doll head")
if head:
    head.scale.x *= 0.94
    head.scale.y *= 0.96
    # A little more tapered jaw/chin, less spherical face.
    for v in head.data.vertices:
        z = v.co.z
        if z < -0.12:
            f = 0.90 + max(0.0, (z + 0.12) / 0.45) * 0.06
            v.co.x *= f

# Eye spheres are reduced into slimmer anime-doll almond shapes.
for prefix, factors in [
    ("Dark eye surround", (0.84, 0.92, 0.70)),
    ("Ruby iris", (0.78, 0.92, 0.76)),
    ("Dark pupil", (0.80, 0.88, 0.78)),
    ("Eye catchlight", (0.70, 0.85, 0.78)),
    ("Cheek blush", (0.62, 0.75, 0.62)),
]:
    for o in find_all(prefix):
        o.scale.x *= factors[0]
        o.scale.y *= factors[1]
        o.scale.z *= factors[2]

# Define the small nose bridge and tip more clearly.
for o in find_all("Small nose"):
    o.location.y -= 0.018
    o.scale.x *= 1.10
    o.scale.y *= 1.18
    o.scale.z *= 1.16

# Slightly reduce lash weight; keep the soft, dark eye outline.
for o in find_all("Upper eye lash"):
    if o.type == 'CURVE':
        o.data.bevel_depth *= 0.82
for o in find_all("Fine eyebrow"):
    if o.type == 'CURVE':
        o.data.bevel_depth *= 0.80

# ------------------------------------------------------------
# Neck and neckline: remove long visible neck column and bib-like collar.
# ------------------------------------------------------------
neck = bpy.data.objects.get("Neck")
if neck and neck.type == 'MESH':
    for v in neck.data.vertices:
        v.co.x *= 0.90
        v.co.y *= 0.90
        v.co.z = 5.51 + (v.co.z - 5.48) * 0.43

for prefix in ("Small left collar point", "Small right collar point",
               "Left collar flap", "Right collar flap",
               "Small front collar", "Front collar edge", "Back collar edge"):
    remove_prefix(prefix)

white = get_mat("Ivory collar and lace")
def make_collar_triangle(name, verts):
    me = bpy.data.meshes.new(name + " mesh")
    me.from_pydata(verts, [], [(0,1,2)])
    me.materials.append(white)
    me.update()
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    solid = ob.modifiers.new("Collar fabric", 'SOLIDIFY')
    solid.thickness = 0.012
    bevel = ob.modifiers.new("Soft collar edge", 'BEVEL')
    bevel.width = 0.006
    bevel.segments = 2
    return ob

# Small pointed collar points tucked under the red bow.
make_collar_triangle("Refined left collar point",
    [(-0.115,-0.226,5.285),(-0.012,-0.254,5.175),(-0.045,-0.245,5.315)])
make_collar_triangle("Refined right collar point",
    [(0.115,-0.226,5.285),(0.012,-0.254,5.175),(0.045,-0.245,5.315)])

def add_curve(name, points, radius, mat, radii=None):
    cu = bpy.data.curves.new(name + " curve", 'CURVE')
    cu.dimensions = '3D'
    cu.resolution_u = 16
    cu.bevel_depth = radius
    cu.bevel_resolution = 4
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(points)-1)
    for i,p in enumerate(points):
        bp = sp.bezier_points[i]
        bp.co = p
        bp.handle_left_type = 'AUTO'
        bp.handle_right_type = 'AUTO'
        if radii: bp.radius = radii[i]
    ob = bpy.data.objects.new(name, cu)
    scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob

# Narrow, white shirt collar seam: no broad white chest panel.
add_curve("Fine ivory neckline", [
    (-0.13,-0.207,5.30),(-0.07,-0.232,5.335),(0,-0.24,5.34),
    (0.07,-0.232,5.335),(0.13,-0.207,5.30)
], 0.012, white, [0.2,0.8,1,0.8,0.2])

# ------------------------------------------------------------
# Sleeves and cuffs: short, fitted caps as in the source.
# ------------------------------------------------------------
for prefix in ("Left short black puff sleeve", "Right short black puff sleeve"):
    for o in find_all(prefix):
        o.scale.x *= 0.88
        o.scale.y *= 0.90
        o.scale.z *= 0.76
for prefix in ("Left ivory sleeve cuff", "Right ivory sleeve cuff"):
    for o in find_all(prefix):
        o.scale.x *= 0.88
        o.scale.y *= 0.90
        o.scale.z *= 0.72

# ------------------------------------------------------------
# Hair: slimmer ponytails, thinner fringe, more loose tapered strands.
# ------------------------------------------------------------
for prefix, factor in [
    ("Thick twin ponytail", 0.78),
    ("Ponytail fine black strand", 0.76),
    ("Crimson ponytail stripe", 0.80),
    ("Face framing hair lock", 0.78),
    ("Red fine side lock accent", 0.78),
    ("Tapered fringe lock", 0.68),
    ("Back hair long lock", 0.80),
    ("Back hair shine", 0.90),
    ("Crown fine hair shine", 0.90),
    ("Fringe shine", 0.82)
]:
    for o in find_all(prefix):
        if o.type == 'CURVE':
            o.data.bevel_depth *= factor

# Move the central back-hair mass closer to the back and slim it.
back = bpy.data.objects.get("Long back hair mass")
if back:
    back.location.y += 0.07
    back.scale.x *= 0.82
    back.scale.y *= 0.80
    back.scale.z *= 0.95

# Ponytails lie closer to the back, rather than forming two thick loops.
for prefix in ("Thick twin ponytail", "Ponytail fine black strand", "Crimson ponytail stripe"):
    for o in find_all(prefix):
        if o.type == 'CURVE':
            for sp in o.data.splines:
                if sp.type == 'BEZIER':
                    for bp in sp.bezier_points:
                        bp.co.y += 0.035

# Add a few thin, curved tapered strands to create the separated locks from rear views.
hair_hi = get_mat("Blue black hair sheen")
hair = get_mat("Midnight black hair")
hair_red = get_mat("Crimson hair strands")
for side in (-1, 1):
    for j in range(2):
        off = (j - 0.5) * 0.045
        add_curve("Extra fine outer ponytail strand", [
            (side*(0.47+off),0.17,6.65),
            (side*(0.64+off),0.20,6.37),
            (side*(0.70+off),0.18,6.02),
            (side*(0.68+off),0.14,5.67),
            (side*(0.61+off),0.11,5.30),
            (side*(0.54+off),0.06,4.96)
        ], 0.014, hair_hi if j == 0 else hair,
        [0.1,0.65,0.8,0.65,0.35,0.01])
    add_curve("Fine crimson ponytail thread", [
        (side*0.52,0.11,6.55),
        (side*0.66,0.13,6.25),
        (side*0.69,0.12,5.95),
        (side*0.63,0.08,5.58),
        (side*0.58,0.04,5.22)
    ], 0.010, hair_red, [0.05,0.8,0.9,0.5,0.01])

# ------------------------------------------------------------
# Skirt: soften fold contrast and flatten hem line to match reference.
# ------------------------------------------------------------
fold = get_mat("Charcoal pleat shading")
if fold:
    fold.diffuse_color = (0.030,0.034,0.043,1)
    fold.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.030,0.034,0.043,1)

skirt = bpy.data.objects.get("Continuous flared pleated skirt")
if skirt and skirt.type == 'MESH':
    seg, rings = 144, 24
    # Restore a quiet, regular 14-pleat fabric profile.
    for ri in range(rings):
        t = ri/(rings-1)
        zbase = 4.08 - 0.94*t
        rx = 0.315 + 0.565*(t**1.16)
        ry = 0.225 + 0.335*(t**1.12)
        for j in range(seg):
            a=2*math.pi*j/seg
            foldwave=math.cos(14*a)
            amp=0.004+0.013*(t**0.8)
            f=1+amp*foldwave
            z=zbase
            skirt.data.vertices[ri*seg+j].co=(rx*math.cos(a)*f,0.012+ry*math.sin(a)*f,z)

# Replace the scalloped red trim with a smooth circular hem.
remove_prefix("Crimson satin hem piping")
red = get_mat("Wine red ribbon")
def add_ring(name, rx, ry, z, radius, mat):
    pts=[]
    for i in range(97):
        a=2*math.pi*i/96
        pts.append((rx*math.cos(a),0.012+ry*math.sin(a),z))
    cu=bpy.data.curves.new(name+" curve",'CURVE')
    cu.dimensions='3D'
    cu.bevel_depth=radius
    cu.bevel_resolution=4
    sp=cu.splines.new('POLY')
    sp.points.add(len(pts)-1)
    for bp,p in zip(sp.points,pts):
        bp.co=(*p,1)
    sp.use_cyclic_u=True
    ob=bpy.data.objects.new(name,cu)
    scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob
add_ring("Smooth narrow crimson skirt hem",0.872,0.551,3.14,0.010,red)

# ------------------------------------------------------------
# Legs: smoother profile, less straight, stockings meet shoes.
# Rebuild existing stocking meshes using adjusted vertex positions.
# ------------------------------------------------------------
for prefix in ("Left continuous burgundy stocking", "Right continuous burgundy stocking"):
    ob = bpy.data.objects.get(prefix)
    if ob and ob.type == 'MESH':
        side = -1 if prefix.startswith("Left") else 1
        # The mesh is a swept ring surface; reshape the vertex positions
        # with small organic bends around knee and calf while retaining topology.
        for v in ob.data.vertices:
            z=v.co.z
            # Mild knee bend and calf contour in frontal view.
            knee_bend = 0.018 * math.exp(-((z-1.72)/0.28)**2)
            calf_bulge = 0.020 * math.exp(-((z-1.10)/0.38)**2)
            v.co.x += side*(knee_bend + calf_bulge)
            # Extend ankle visually into the shoe opening.
            if z < 0.55:
                v.co.z -= 0.055*(0.55-z)/0.13 if z > 0.42 else 0.055

# Make shoes a little narrower and more elongated towards the toe.
for prefix in ("Left black Mary Jane shoe", "Right black Mary Jane shoe"):
    for o in find_all(prefix):
        o.scale.x *= 0.92
        o.scale.y *= 1.08
for prefix in ("Left shoe sole", "Right shoe sole"):
    for o in find_all(prefix):
        o.scale.y *= 1.05
# Keep heel modest and slightly raised.
for prefix in ("Left shoe heel", "Right shoe heel"):
    for o in find_all(prefix):
        o.scale.z *= 0.92
        o.location.z += 0.015

# ------------------------------------------------------------
# Light and background: photographic white studio, no blown skin.
# ------------------------------------------------------------
skin = get_mat("Porcelain skin")
if skin:
    skin.diffuse_color=(0.68,0.49,0.46,1)
    skin.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(0.68,0.49,0.46,1)
skin_hi = get_mat("Skin soft highlights")
if skin_hi:
    skin_hi.diffuse_color=(0.80,0.64,0.59,1)
    skin_hi.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(0.80,0.64,0.59,1)

for ob in bpy.data.objects:
    if ob.type == 'LIGHT' and ob.data.type == 'AREA':
        ob.data.energy *= 0.78

scene.world.use_nodes=True
scene.world.node_tree.nodes["Background"].inputs["Color"].default_value=(0.92,0.92,0.92,1)
scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value=0.72
scene.render.engine='BLENDER_EEVEE'
scene.eevee.use_gtao=True
scene.eevee.gtao_distance=2.2
scene.eevee.gtao_factor=1.15
scene.eevee.taa_render_samples=96
scene.render.resolution_x=1100
scene.render.resolution_y=1600
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.film_transparent=False
scene.render.filepath=FRONT_RENDER
scene.view_settings.view_transform='Standard'
scene.view_settings.look='Medium High Contrast'

# Set front presentation camera active and fit whole character.
front = bpy.data.objects.get("Front reference camera")
if front:
    scene.camera=front
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            space=area.spaces.active
            space.region_3d.view_distance=8.0
            space.region_3d.view_location=(0,0,3.45)
            if front:
                space.region_3d.view_rotation=front.rotation_euler.to_quaternion()
            space.shading.type='MATERIAL'

# Add useful orthographic cameras for checking the other source views.
def create_ortho_camera(name, location, look_at):
    bpy.ops.object.camera_add(location=location)
    cam=bpy.context.object
    cam.name=name
    for c in list(cam.users_collection):
        c.objects.unlink(cam)
    scene.collection.objects.link(cam)
    cam.rotation_euler=(Vector(look_at)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO'
    cam.data.ortho_scale=7.55
    return cam

for name in ("Side right camera", "Side left camera", "Back camera"):
    old=bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old,do_unlink=True)
create_ortho_camera("Side right camera",(16,0,3.45),(0,0,3.45))
create_ortho_camera("Side left camera",(-16,0,3.45),(0,0,3.45))
create_ortho_camera("Back camera",(0,16,3.45),(0,0,3.45))
scene.camera=front

bpy.ops.wm.save_as_mainfile(filepath=PROJECT)
bpy.ops.render.render(write_still=True)
print("REFINED_EXISTING_PROJECT:",PROJECT)
print("FRONT_RENDER:",FRONT_RENDER)
