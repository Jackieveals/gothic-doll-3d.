import bpy, math, os
from mathutils import Vector

# ============================================================
# GOTHIC DOLL - MULTI VIEW REBUILD
# Source views: \папка игра\том\12.jpg, 2.jpg, 3.jpg, 4.jpg
# Blender 3.4.1 | Front faces -Y | Entire previous scene replaced
# ============================================================

OUT_DIR = r"C:\Users\Nikita\Desktop\игры 2"
BLEND_PATH = os.path.join(OUT_DIR, "Персонаж_12.blend")
RENDER_PATH = os.path.join(OUT_DIR, "Персонаж_12.png")

# Clear the previous model and all previous scene objects.
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.materials,
                   bpy.data.cameras, bpy.data.lights):
    for datablock in list(datablocks):
        if datablock.users == 0:
            datablocks.remove(datablock)

# Organize newly created geometry in one character collection.
scene = bpy.context.scene
char_col = bpy.data.collections.new("GOTHIC DOLL - rebuilt from four views")
scene.collection.children.link(char_col)
active_collection = char_col

def move_to_character(obj):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    active_collection.objects.link(obj)
    return obj

def material(name, color, roughness=0.5, metallic=0.0, emission=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = roughness
    bs.inputs["Metallic"].default_value = metallic
    if emission:
        bs.inputs["Emission"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = emission
    return m

SKIN = material("Porcelain skin", (0.78, 0.61, 0.57), 0.48)
SKIN_LIGHT = material("Skin soft highlights", (0.91, 0.76, 0.70), 0.5)
BLUSH = material("Soft cheek rose", (0.58, 0.25, 0.26), 0.65)
HAIR = material("Midnight black hair", (0.012, 0.017, 0.026), 0.24)
HAIR_HI = material("Blue black hair sheen", (0.065, 0.079, 0.105), 0.22, 0.18)
HAIR_DARK = material("Deep hair shadow", (0.006, 0.009, 0.016), 0.32)
HAIR_RED = material("Crimson hair strands", (0.36, 0.008, 0.028), 0.28)
DRESS = material("Black dress fabric", (0.022, 0.027, 0.037), 0.62)
DRESS_FOLD = material("Charcoal pleat shading", (0.055, 0.061, 0.073), 0.65)
DRESS_EDGE = material("Dark skirt underskirt", (0.009, 0.012, 0.021), 0.65)
RED = material("Wine red ribbon", (0.40, 0.006, 0.031), 0.38)
RED_HI = material("Ribbon satin highlights", (0.70, 0.025, 0.060), 0.28)
WHITE = material("Ivory collar and lace", (0.91, 0.86, 0.78), 0.6)
SHOE = material("Black polished leather", (0.012, 0.016, 0.024), 0.2, 0.12)
SOLE = material("Shoe sole", (0.006, 0.008, 0.013), 0.42)
GOLD = material("Antique brass", (0.56, 0.32, 0.10), 0.28, 0.65)
EYE_BLACK = material("Eye liner", (0.022, 0.006, 0.015), 0.22)
EYE_RED = material("Ruby red iris", (0.72, 0.006, 0.035), 0.17, 0.05, 0.30)
EYE_DARK = material("Dark red pupil", (0.07, 0.002, 0.012), 0.15)
EYE_WHITE = material("Eye catchlight", (1.0, 0.82, 0.76), 0.12, 0.0, 0.2)

def smooth(obj):
    if obj.type == 'MESH':
        for poly in obj.data.polygons:
            poly.use_smooth = True
    return obj

def uv(name, loc, scale, mat, seg=32, rings=20, rot=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=1, location=loc)
    ob = move_to_character(bpy.context.object)
    ob.name = name
    ob.scale = scale
    if rot:
        ob.rotation_euler = rot
    ob.data.materials.append(mat)
    smooth(ob)
    return ob

def cube(name, loc, scale, mat, bevel=0.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    ob = move_to_character(bpy.context.object)
    ob.name = name
    ob.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ob.data.materials.append(mat)
    if bevel:
        b = ob.modifiers.new("Rounded tailored edges", 'BEVEL')
        b.width = bevel
        b.segments = 3
        ob.modifiers.new("Weighted corner normals", 'WEIGHTED_NORMAL')
    return ob

def curve(name, points, radius, mat, radii=None, resolution=16, cyclic=False):
    cu = bpy.data.curves.new(name + " curve", 'CURVE')
    cu.dimensions = '3D'
    cu.resolution_u = resolution
    cu.bevel_depth = radius
    cu.bevel_resolution = 4
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(points)-1)
    for i, p in enumerate(points):
        bp = sp.bezier_points[i]
        bp.co = p
        bp.handle_left_type = 'AUTO'
        bp.handle_right_type = 'AUTO'
        if radii:
            bp.radius = radii[i]
    sp.use_cyclic_u = cyclic
    ob = bpy.data.objects.new(name, cu)
    active_collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob

def loft_z(name, rings, mat, segments=48, subd=1):
    # rings: z, radius_x, radius_y, centre_x, centre_y
    verts, faces = [], []
    for z, rx, ry, cx, cy in rings:
        for j in range(segments):
            a = 2*math.pi*j/segments
            verts.append((cx + rx*math.cos(a), cy + ry*math.sin(a), z))
    for i in range(len(rings)-1):
        for j in range(segments):
            a = i*segments+j
            b = i*segments+(j+1)%segments
            faces.append((a,b,b+segments,a+segments))
    faces.append(tuple(reversed(tuple(range(segments)))))
    faces.append(tuple((len(rings)-1)*segments+j for j in range(segments)))
    me = bpy.data.meshes.new(name+" mesh")
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    me.update()
    ob = bpy.data.objects.new(name, me)
    active_collection.objects.link(ob)
    smooth(ob)
    if subd:
        mod = ob.modifiers.new("Silhouette smoothing", 'SUBSURF')
        mod.levels = subd
        mod.render_levels = subd
    return ob

def swept_limb(name, points, radii, mat, sides=24, subd=2):
    pts = [Vector(p) for p in points]
    verts, faces = [], []
    for i, p in enumerate(pts):
        tangent = (pts[min(i+1,len(pts)-1)] - pts[max(i-1,0)]).normalized()
        ref = Vector((0,1,0))
        if abs(tangent.dot(ref)) > 0.92:
            ref = Vector((1,0,0))
        u = tangent.cross(ref).normalized()
        v = tangent.cross(u).normalized()
        for j in range(sides):
            a = 2*math.pi*j/sides
            off = (u*math.cos(a) + v*math.sin(a))*radii[i]
            verts.append(tuple(p+off))
    for i in range(len(pts)-1):
        for j in range(sides):
            a=i*sides+j
            b=i*sides+(j+1)%sides
            faces.append((a,b,b+sides,a+sides))
    faces.append(tuple(reversed(tuple(range(sides)))))
    faces.append(tuple((len(pts)-1)*sides+j for j in range(sides)))
    me=bpy.data.meshes.new(name+" mesh")
    me.from_pydata(verts,[],faces)
    me.materials.append(mat)
    me.update()
    ob=bpy.data.objects.new(name,me)
    active_collection.objects.link(ob)
    smooth(ob)
    if subd:
        su=ob.modifiers.new("Smooth organic form",'SUBSURF')
        su.levels=subd
        su.render_levels=subd
    return ob

def radial_skirt():
    name = "Continuous flared pleated skirt"
    seg = 144
    rings = 24
    verts, faces = [], []
    for ri in range(rings):
        t = ri/(rings-1)
        zbase = 4.08 - 0.94*t
        rx = 0.315 + 0.565*(t**1.16)
        ry = 0.225 + 0.335*(t**1.12)
        for j in range(seg):
            a = 2*math.pi*j/seg
            fold = math.cos(18*a + 0.10*math.sin(3*a))
            amp = 0.008 + 0.032*(t**0.8)
            factor = 1.0 + amp*fold
            z = zbase
            if ri == rings-1:
                z += 0.025*math.cos(18*a)
            # Front of character is negative Y.
            verts.append((rx*math.cos(a)*factor, 0.012 + ry*math.sin(a)*factor, z))
    for i in range(rings-1):
        for j in range(seg):
            a=i*seg+j
            b=i*seg+(j+1)%seg
            faces.append((a,b,b+seg,a+seg))
    faces.append(tuple(reversed(tuple(range(seg)))))
    faces.append(tuple((rings-1)*seg+j for j in range(seg)))
    me=bpy.data.meshes.new(name+" mesh")
    me.from_pydata(verts,[],faces)
    me.materials.append(DRESS)
    me.materials.append(DRESS_FOLD)
    me.materials.append(DRESS_EDGE)
    me.update()
    ob=bpy.data.objects.new(name,me)
    active_collection.objects.link(ob)
    for i,p in enumerate(me.polygons):
        if i < (rings-1)*seg:
            a = (i % seg)/seg*2*math.pi
            p.material_index = 1 if math.cos(18*a) > 0.55 else 0
        else:
            p.material_index = 2
    smooth(ob)
    sol=ob.modifiers.new("Fabric thickness", 'SOLIDIFY')
    sol.thickness=0.025
    sol.offset=0
    su=ob.modifiers.new("Soft fabric surface", 'SUBSURF')
    su.levels=1
    su.render_levels=2
    return ob

def skirt_ring(name, rx, ry, z, radius, mat, phase=0.0):
    pts=[]
    for i in range(97):
        a=2*math.pi*i/96
        zz=z + phase*math.cos(18*a)
        pts.append((rx*math.cos(a), 0.012+ry*math.sin(a), zz))
    return curve(name,pts,radius,mat,cyclic=True)

# ------------------------------------------------------------
# LEGS - continuous tapered stocking shapes, matched to profiles
# ------------------------------------------------------------
for side in (-1,1):
    label = "Left" if side < 0 else "Right"
    x = side*0.215
    # Leg is visible from under the skirt. The knee and calf have a
    # gently curved profile rather than stacked primitive cylinders.
    leg_points = [
        (x*0.92, 0.035, 3.30),
        (x*1.03, 0.035, 3.05),
        (x*1.04, 0.025, 2.67),
        (x*1.02, 0.010, 2.20),
        (x*1.00,-0.005, 1.74),
        (x*1.01, 0.040, 1.43),
        (x*1.04, 0.075, 1.12),
        (x*1.07, 0.040, 0.76),
        (x*1.08,-0.005, 0.42)
    ]
    leg_radii=[0.185,0.198,0.190,0.155,0.128,0.150,0.145,0.112,0.085]
    swept_limb(label+" continuous burgundy stocking",leg_points,leg_radii,RED,32,2)
    # Foot: low round toe, slim heel and a Mary Jane strap.
    uv(label+" shoe sole",(x,-0.135,0.105),(0.178,0.355,0.065),SOLE,32,20)
    uv(label+" black Mary Jane shoe",(x,-0.145,0.235),(0.175,0.345,0.135),SHOE,36,24)
    cube(label+" shoe heel",(x,0.115,0.205),(0.16,0.18,0.22),SHOE,0.045)
    curve(label+" instep strap",[(x-0.15,-0.16,0.335),(x,-0.215,0.37),(x+0.15,-0.16,0.335)],0.022,SHOE)
    uv(label+" brass shoe buckle",(x+side*0.115,-0.19,0.365),(0.027,0.018,0.027),GOLD,16,12)

# ------------------------------------------------------------
# BODY / NECK / DRESS BODICE
# ------------------------------------------------------------
loft_z("Underlying body silhouette",[
    (3.12,0.39,0.235,0,0.02),
    (3.45,0.38,0.225,0,0.02),
    (3.78,0.33,0.205,0,0.01),
    (4.05,0.29,0.19,0,0.005),
    (4.32,0.34,0.205,0,0.0),
    (4.62,0.405,0.235,0,0.0),
    (4.90,0.43,0.245,0,0.0),
    (5.12,0.46,0.225,0,0.0),
    (5.28,0.36,0.18,0,0.0)
],SKIN,48,2)

loft_z("Fitted black dress bodice",[
    (3.98,0.305,0.208,0,0.0),
    (4.10,0.30,0.21,0,0.0),
    (4.34,0.345,0.22,0,0.0),
    (4.62,0.405,0.24,0,0.0),
    (4.88,0.435,0.25,0,0.0),
    (5.08,0.455,0.235,0,0.0),
    (5.22,0.375,0.19,0,0.0)
],DRESS,56,2)

# Waist belt and seam
curve("Fine red waist belt",[(x,-0.211,4.12) for x in [-0.29,-0.20,-0.10,0,0.10,0.20,0.29]],0.018,RED)
cube("Small front belt clasp",(0,-0.236,4.12),(0.10,0.035,0.12),GOLD,0.018)

# Flared skirt and layered hem
radial_skirt()
skirt_ring("Crimson satin hem piping",0.882,0.558,3.14,0.022,RED,0.025)
skirt_ring("Inner skirt seam",0.858,0.545,3.18,0.009,DRESS_EDGE)
# Visible vertical pleat highlight seams on the front and back.
for k in range(18):
    a=2*math.pi*k/18
    pts=[]
    for t in (0.08,0.35,0.66,0.98):
        rx=0.315+0.565*(t**1.16)
        ry=0.225+0.335*(t**1.12)
        fold=math.cos(18*a)
        fac=1+(0.008+0.032*(t**0.8))*fold
        pts.append((rx*math.cos(a)*fac,0.012+ry*math.sin(a)*fac,4.08-0.94*t+0.006))
    curve("Narrow skirt pleat stitch",pts,0.006,HAIR_HI,[0.25,0.8,0.9,0.25])
# Fine black underskirt showing beneath the hem
loft_z("Layered underskirt edge",[
    (3.075,0.84,0.54,0,0.025),
    (3.13,0.865,0.552,0,0.025)
],DRESS_EDGE,72,1)

# ------------------------------------------------------------
# ARMS AND HANDS - clean continuous silhouette and fingers
# ------------------------------------------------------------
for side in (-1,1):
    label="Left" if side<0 else "Right"
    # Compact puff sleeve, ending in a little white lace cuff.
    uv(label+" short black puff sleeve",(side*0.445,0.005,5.055),(0.235,0.225,0.235),DRESS,36,24)
    uv(label+" ivory sleeve cuff",(side*0.545,-0.005,4.925),(0.205,0.205,0.075),WHITE,32,18)
    # Upper arm flows into elbow and forearm; hand hangs beside skirt.
    swept_limb(label+" arm",[
        (side*0.55,0.0,4.94),
        (side*0.64,-0.005,4.70),
        (side*0.72,-0.015,4.43),
        (side*0.82,-0.035,4.17),
        (side*0.91,-0.055,3.91),
        (side*0.98,-0.075,3.68),
        (side*1.00,-0.09,3.54)
    ],[0.128,0.122,0.112,0.103,0.087,0.067,0.078],SKIN,24,2)
    uv(label+" palm",(side*1.005,-0.105,3.49),(0.092,0.065,0.14),SKIN,28,18)
    # Four slender fingers, gently splayed.
    for f in range(4):
        spread=f-1.5
        x0=side*(0.96+spread*0.040)
        x1=side*(0.965+spread*0.052)
        x2=side*(0.97+spread*0.058)
        z0=3.43+(0.015 if f in (0,3) else 0)
        swept_limb(label+" finger "+str(f+1),[
            (x0,-0.135,z0),
            (x1,-0.145,z0-0.075),
            (x2,-0.142,z0-0.135)
        ],[0.026,0.020,0.012],SKIN,12,1)
    swept_limb(label+" thumb",[
        (side*0.94,-0.13,3.52),
        (side*0.885,-0.15,3.46),
        (side*0.86,-0.145,3.40)
    ],[0.034,0.025,0.013],SKIN,12,1)

# ------------------------------------------------------------
# COLLAR AND SMALLER RED BOW
# ------------------------------------------------------------
def triangle(name, verts, mat, thickness=0.018):
    me=bpy.data.meshes.new(name+" mesh")
    me.from_pydata(verts,[],[(0,1,2)])
    me.materials.append(mat)
    me.update()
    ob=bpy.data.objects.new(name,me)
    active_collection.objects.link(ob)
    so=ob.modifiers.new("Fabric thickness",'SOLIDIFY')
    so.thickness=thickness
    be=ob.modifiers.new("Soft fabric edge",'BEVEL')
    be.width=0.008
    be.segments=2
    return ob

# Small white collar peeking from neckline - visible front and back.
triangle("Left collar flap",[(-0.19,-0.205,5.28),(0,-0.25,5.105),(-0.025,-0.245,5.34)],WHITE)
triangle("Right collar flap",[(0.19,-0.205,5.28),(0,-0.25,5.105),(0.025,-0.245,5.34)],WHITE)
curve("Front collar edge",[(-0.18,-0.21,5.30),(0,-0.244,5.31),(0.18,-0.21,5.30)],0.021,WHITE)
curve("Back collar edge",[(-0.18,0.18,5.31),(0,0.23,5.32),(0.18,0.18,5.31)],0.022,WHITE)

uv("Red bow knot",(0,-0.30,5.18),(0.062,0.052,0.064),RED_HI,28,18)
uv("Red bow left loop",(-0.105,-0.285,5.20),(0.125,0.052,0.078),RED,32,18,rot=(0,math.radians(-18),0))
uv("Red bow right loop",(0.105,-0.285,5.20),(0.125,0.052,0.078),RED,32,18,rot=(0,math.radians(18),0))
triangle("Bow left pointed tail",[(-0.045,-0.302,5.15),(-0.14,-0.30,4.91),(-0.006,-0.31,4.95)],RED)
triangle("Bow right pointed tail",[(0.045,-0.302,5.15),(0.14,-0.30,4.91),(0.006,-0.31,4.95)],RED)
curve("Bow satin glint left",[(-0.19,-0.336,5.22),(-0.12,-0.34,5.245),(-0.07,-0.34,5.20)],0.006,RED_HI)
curve("Bow satin glint right",[(0.07,-0.34,5.20),(0.12,-0.34,5.245),(0.19,-0.336,5.22)],0.006,RED_HI)

# ------------------------------------------------------------
# NECK AND HEAD - shaped oval, with facial profile
# ------------------------------------------------------------
loft_z("Neck",[
    (5.22,0.115,0.13,0,0.012),
    (5.34,0.13,0.14,0,0.008),
    (5.48,0.145,0.145,0,0.0),
    (5.60,0.16,0.15,0,-0.005)
],SKIN,40,2)

# Custom head profile from jaw/chin to forehead and crown.
loft_z("Sculpted doll head",[
    (5.69,0.105,0.13,0,-0.005),
    (5.75,0.205,0.205,0,-0.008),
    (5.86,0.315,0.275,0,0.0),
    (6.02,0.405,0.345,0,0.008),
    (6.23,0.445,0.385,0,0.015),
    (6.43,0.438,0.375,0,0.020),
    (6.60,0.385,0.345,0,0.025),
    (6.72,0.275,0.265,0,0.025),
    (6.78,0.10,0.12,0,0.025)
],SKIN,64,2)

# Ears
for side in (-1,1):
    uv("Ear",(side*0.426,-0.005,6.17),(0.075,0.075,0.13),SKIN,28,18)
    uv("Ear inner",(side*0.455,-0.053,6.17),(0.027,0.025,0.065),BLUSH,20,12)

# Large red anime eyes, inset with black rim and highlights.
for side in (-1,1):
    x=side*0.177
    uv("Dark eye surround",(x,-0.337,6.245),(0.112,0.053,0.143),EYE_BLACK,32,20,
       rot=(0,math.radians(-side*9),0))
    uv("Ruby iris",(x,-0.382,6.247),(0.073,0.037,0.105),EYE_RED,32,20,
       rot=(0,math.radians(-side*8),0))
    uv("Dark pupil",(x,-0.414,6.247),(0.031,0.020,0.071),EYE_DARK,24,16)
    uv("Eye catchlight",(x-0.023,-0.431,6.286),(0.018,0.012,0.026),EYE_WHITE,16,12)
    curve("Upper eye lash",[
        (side*0.075,-0.365,6.29),
        (side*0.17,-0.392,6.365),
        (side*0.275,-0.354,6.32)
    ],0.016,EYE_BLACK,[0.35,1,0.15])
    curve("Fine eyebrow",[
        (side*0.09,-0.345,6.47),
        (side*0.18,-0.365,6.49),
        (side*0.285,-0.33,6.45)
    ],0.014,HAIR,[0.2,1,0.2])
    uv("Cheek blush",(side*0.29,-0.322,6.02),(0.065,0.018,0.028),BLUSH,24,12)

# Nose and tiny mouth, subtle from front and visible in profile.
uv("Small nose",(0,-0.383,6.105),(0.035,0.047,0.052),SKIN_LIGHT,24,16)
curve("Mouth", [(-0.057,-0.337,5.91),(0,-0.36,5.895),(0.057,-0.337,5.91)],0.010,BLUSH,[0.5,1,0.5])
curve("Lower lip", [(-0.026,-0.346,5.875),(0,-0.35,5.87),(0.026,-0.346,5.875)],0.005,RED_HI,[0.2,1,0.2])

# ------------------------------------------------------------
# HAIR - smooth cap, back curtain, twin tails, strands and fringe
# ------------------------------------------------------------
uv("Hair cap",(0,0.045,6.62),(0.49,0.425,0.47),HAIR,48,32)
# Back hair mass down the nape and upper back, visible in profile/rear.
uv("Long back hair mass",(0,0.245,5.88),(0.425,0.245,0.83),HAIR,48,32)
# Tapered lower ends of the central back hair.
for side in (-1,1):
    curve("Back hair long lock",[
        (side*0.16,0.35,6.42),
        (side*0.30,0.39,6.05),
        (side*0.33,0.38,5.65),
        (side*0.27,0.34,5.22),
        (side*0.20,0.29,4.80)
    ],0.075,HAIR,[1.15,1.05,0.85,0.55,0.03])
    curve("Back hair shine",[
        (side*0.12,0.445,6.36),
        (side*0.24,0.477,5.98),
        (side*0.25,0.455,5.58),
        (side*0.19,0.40,5.17)
    ],0.012,HAIR_HI,[0.2,1,0.8,0.05])

# Twin tails splay from the crown and taper to mid-back/waist level.
for side in (-1,1):
    base=[
        (side*0.395,0.115,6.74),
        (side*0.57,0.18,6.76),
        (side*0.72,0.22,6.53),
        (side*0.77,0.22,6.18),
        (side*0.76,0.20,5.78),
        (side*0.69,0.18,5.34),
        (side*0.61,0.15,4.93),
        (side*0.55,0.10,4.63)
    ]
    curve("Thick twin ponytail",base,0.12,HAIR,[0.45,1.15,1.08,0.98,0.83,0.65,0.38,0.02],20)
    # Separate strands create the layered pointed silhouette seen in the rear view.
    for strand in range(3):
        off=(strand-1)*0.065
        pts=[
            (side*(0.42+off*0.35),0.105+off*0.2,6.70),
            (side*(0.60+off),0.17+off*0.4,6.48),
            (side*(0.72+off),0.17+off*0.35,6.10),
            (side*(0.70+off*1.1),0.13+off*0.3,5.70),
            (side*(0.63+off*1.25),0.10+off*0.25,5.25),
            (side*(0.57+off*1.3),0.04+off*0.2,4.82)
        ]
        curve("Ponytail fine black strand",pts,0.027,HAIR_HI if strand==1 else HAIR_DARK,
              [0.2,0.8,0.8,0.65,0.35,0.02],16)
    # Red accent strand on the inner edge of each tail.
    curve("Crimson ponytail stripe",[
        (side*0.46,0.035,6.60),
        (side*0.62,0.045,6.34),
        (side*0.68,0.045,6.02),
        (side*0.66,0.035,5.66),
        (side*0.60,0.005,5.22),
        (side*0.54,-0.015,4.87)
    ],0.019,HAIR_RED,[0.25,1,0.9,0.8,0.5,0.02],16)
    # Hair ties and restrained small red loops.
    uv("Crimson hair tie",(side*0.47,0.10,6.70),(0.085,0.085,0.075),RED,24,16)
    uv("Ponytail bow loop",(side*0.55,0.075,6.76),(0.095,0.042,0.055),RED_HI,24,16)

# Long side locks frame cheeks, follow the front-to-profile silhouettes.
for side in (-1,1):
    curve("Face framing hair lock",[
        (side*0.36,-0.265,6.64),
        (side*0.435,-0.305,6.40),
        (side*0.44,-0.29,6.12),
        (side*0.48,-0.22,5.83),
        (side*0.56,-0.11,5.48),
        (side*0.58,0.015,5.14)
    ],0.065,HAIR,[0.55,1.1,0.95,0.7,0.35,0.015],16)
    curve("Red fine side lock accent",[
        (side*0.40,-0.32,6.37),
        (side*0.42,-0.33,6.12),
        (side*0.47,-0.26,5.83),
        (side*0.53,-0.17,5.52)
    ],0.012,HAIR_RED,[0.2,1,0.65,0.02],16)

# Multiple tapered bangs. The front-view fringe is uneven and swept.
bangs=[
    [(-0.39,-0.27,6.86),(-0.34,-0.36,6.63),(-0.30,-0.385,6.39),(-0.255,-0.37,6.23)],
    [(-0.27,-0.34,6.93),(-0.22,-0.40,6.68),(-0.17,-0.415,6.46),(-0.105,-0.39,6.32)],
    [(-0.14,-0.38,6.96),(-0.105,-0.42,6.72),(-0.055,-0.43,6.50),(0.005,-0.40,6.39)],
    [(0.01,-0.39,6.97),(0.055,-0.425,6.74),(0.11,-0.42,6.53),(0.16,-0.385,6.41)],
    [(0.17,-0.37,6.93),(0.23,-0.405,6.70),(0.29,-0.385,6.48),(0.345,-0.34,6.34)],
    [(0.32,-0.32,6.85),(0.39,-0.36,6.62),(0.405,-0.34,6.43),(0.425,-0.29,6.32)]
]
for i, pts in enumerate(bangs):
    curve("Tapered fringe lock %02d"%i,pts,0.066 if i in (1,2,3,4) else 0.058,
          HAIR,[0.18,1.0,0.78,0.015],18)
# Hair sheen highlights along the crown and fringe, understated.
for side in (-1,1):
    curve("Crown fine hair shine",[
        (side*0.07,-0.22,6.99),(side*0.17,-0.31,6.91),(side*0.25,-0.34,6.77)
    ],0.009,HAIR_HI,[0.1,1,0.05])
    curve("Fringe shine",[
        (side*0.14,-0.435,6.83),(side*0.19,-0.446,6.68),(side*0.24,-0.42,6.54)
    ],0.008,HAIR_HI,[0.1,1,0.02])

# ------------------------------------------------------------
# STUDIO CAMERA, LIGHTS AND VIEWPORT
# ------------------------------------------------------------
bpy.ops.object.camera_add(location=(0,-16,3.48))
cam=move_to_character(bpy.context.object)
cam.name="Front reference camera"
target=Vector((0,0,3.48))
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO'
cam.data.ortho_scale=7.55
cam.data.lens=55
scene.camera=cam

def area_light(name, loc, energy, size, target):
    bpy.ops.object.light_add(type='AREA',location=loc)
    ob=move_to_character(bpy.context.object)
    ob.name=name
    ob.data.energy=energy
    ob.data.shape='DISK'
    ob.data.size=size
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
    return ob

area_light("Large softbox",(-4.5,-6.5,8.5),950,5,(0,0,3.7))
area_light("Front fill",(4.0,-4.0,5.8),650,4,(0,0,3.8))
area_light("Hair rim",(0,3.0,7.4),1100,3,(0,0,4.5))

# A soft neutral studio world, no floor or extra scenery.
world=scene.world
world.use_nodes=True
world.node_tree.nodes["Background"].inputs["Color"].default_value=(0.80,0.80,0.80,1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value=0.8

scene.render.engine='BLENDER_EEVEE'
scene.eevee.use_gtao=True
scene.eevee.gtao_distance=3
scene.eevee.gtao_factor=1.25
scene.eevee.taa_render_samples=96
scene.render.resolution_x=1100
scene.render.resolution_y=1600
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.film_transparent=False
scene.render.filepath=RENDER_PATH
scene.view_settings.view_transform='Standard'
scene.view_settings.look='Medium High Contrast'

# Configure viewport to display full character from the front.
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.region_3d.view_distance=8.2
            space.region_3d.view_location=(0,0,3.5)
            space.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
            space.region_3d.view_perspective='PERSP'
            space.shading.type='MATERIAL'

# Save the rebuilt model over the old project, then render the front view.
os.makedirs(OUT_DIR,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
bpy.ops.render.render(write_still=True)
print("NEW_MODEL_SAVED:",BLEND_PATH)
print("FRONT_RENDER_SAVED:",RENDER_PATH)
