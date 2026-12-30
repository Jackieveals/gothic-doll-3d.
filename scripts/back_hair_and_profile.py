import bpy, math, os
from mathutils import Vector

PROJECT=r"C:\Users\Nikita\Desktop\игры 2\Персонаж_12.blend"
OUT=r"C:\Users\Nikita\Desktop\игры 2"
bpy.ops.wm.open_mainfile(filepath=PROJECT)
scene=bpy.context.scene

# Remove detached spherical back-hair mass; replace it with a curved hair curtain.
back=bpy.data.objects.get("Long back hair mass")
if back:
    bpy.data.objects.remove(back,do_unlink=True)

hair=bpy.data.materials.get("Midnight black hair")
hair_hi=bpy.data.materials.get("Blue black hair sheen")
hair_red=bpy.data.materials.get("Crimson hair strands")

# A thin curved shell wrapping the rear of the skull and tapering down the upper back.
z_profiles=[
    (6.70,0.10,0.18),
    (6.56,0.34,0.30),
    (6.34,0.42,0.34),
    (6.08,0.40,0.34),
    (5.82,0.34,0.31),
    (5.55,0.29,0.28),
    (5.28,0.25,0.24),
    (5.00,0.18,0.19),
    (4.78,0.10,0.16)
]
nx=21
verts=[]; faces=[]
for z,width,cy in z_profiles:
    for j in range(nx):
        u=(j/(nx-1))*2-1
        x=width*u
        # Slight convex dome across the rear of the head and a flatter curtain down the back.
        y=cy+0.09*(1-u*u)
        verts.append((x,y,z))
for i in range(len(z_profiles)-1):
    for j in range(nx-1):
        a=i*nx+j
        faces.append((a,a+1,a+1+nx,a+nx))
me=bpy.data.meshes.new("Curved rear hair curtain mesh")
me.from_pydata(verts,[],faces)
me.materials.append(hair)
me.update()
ob=bpy.data.objects.new("Curved rear hair curtain",me)
scene.collection.objects.link(ob)
for p in me.polygons: p.use_smooth=True
sol=ob.modifiers.new("Hair curtain thickness",'SOLIDIFY')
sol.thickness=0.055
sol.offset=0.0
be=ob.modifiers.new("Soft hair edges",'BEVEL')
be.width=0.018
be.segments=3
su=ob.modifiers.new("Hair curtain smoothing",'SUBSURF')
su.levels=2
su.render_levels=2

# Fine rear strands following the taper of the curtain.
def add_curve(name,points,radius,mat,radii):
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
        bp.radius=radii[i]
    o=bpy.data.objects.new(name,cu)
    scene.collection.objects.link(o)
    o.data.materials.append(mat)
    return o

for side in (-1,1):
    for k in range(3):
        offset=(k-1)*0.075
        add_curve("Rear hair engraved strand",[
            (side*0.06,0.47,6.61),
            (side*(0.16+offset),0.48,6.34),
            (side*(0.21+offset),0.47,6.02),
            (side*(0.19+offset),0.43,5.72),
            (side*(0.16+offset),0.39,5.37),
            (side*(0.12+offset),0.34,5.03),
            (side*(0.08+offset),0.30,4.78)
        ],0.012,hair_hi if k==1 else hair,[0.05,0.7,0.85,0.75,0.55,0.28,0.01])
# A subtle center part on the back of the hair.
add_curve("Rear hair center part",[(0,0.49,6.62),(0,0.50,6.40),(0,0.47,6.18)],0.009,hair_hi,[0.1,1,0.05])

# Increase the dress/body depth gently over the bust, preserving the narrow waist.
for name in ("Underlying body silhouette","Fitted black dress bodice"):
    obj=bpy.data.objects.get(name)
    if obj and obj.type=='MESH':
        for v in obj.data.vertices:
            z=v.co.z
            if 4.48 <= z <= 5.04:
                # Smooth ramp in and out so the profile gains a soft chest curve.
                t=(z-4.48)/0.56
                factor=1.0+0.12*(math.sin(math.pi*t)**0.7)
                v.co.y*=factor

# Side and back cameras remain available for checking.
front=bpy.data.objects.get("Front reference camera")
sidecam=bpy.data.objects.get("Side right camera")
backcam=bpy.data.objects.get("Back camera")
scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=900
scene.render.resolution_y=1300
scene.render.resolution_percentage=100
scene.eevee.taa_render_samples=80
scene.render.image_settings.file_format='PNG'

if front:
    scene.camera=front
    scene.render.filepath=os.path.join(OUT,"Персонаж_12.png")
    bpy.ops.render.render(write_still=True)
if sidecam:
    scene.camera=sidecam
    scene.render.filepath=os.path.join(OUT,"Персонаж_12_бок.png")
    bpy.ops.render.render(write_still=True)
if backcam:
    scene.camera=backcam
    scene.render.filepath=os.path.join(OUT,"Персонаж_12_сзади.png")
    bpy.ops.render.render(write_still=True)
if front:
    scene.camera=front
    scene.render.filepath=os.path.join(OUT,"Персонаж_12.png")
bpy.ops.wm.save_as_mainfile(filepath=PROJECT)
print("BACK_HAIR_AND_PROFILE_REBUILD_SAVED:",PROJECT)
