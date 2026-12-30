import bpy, math, os
PROJECT=r"C:\Users\Nikita\Desktop\игры 2\Персонаж_12.blend"
OUT=r"C:\Users\Nikita\Desktop\игры 2"
bpy.ops.wm.open_mainfile(filepath=PROJECT)
scene=bpy.context.scene

# Shorten and taper the neck; keep its top tucked under the chin and its base inside the bodice.
neck=bpy.data.objects.get("Continuous anatomically blended neck")
if neck and neck.type=='MESH':
    for v in neck.data.vertices:
        v.co.z=5.60+(v.co.z-5.45)*0.48
        v.co.x*=0.90
        v.co.y*=0.90

# Expand the upper bodice slightly to cover the skin mesh seam at the neckline.
bodice=bpy.data.objects.get("Fitted black dress bodice")
if bodice:
    bodice.scale.x*=1.08
    bodice.scale.y*=1.08
    bodice.location.z+=0.012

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
    ob=bpy.data.objects.new(name,cu)
    scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob

hair=bpy.data.materials.get("Midnight black hair")
hair_hi=bpy.data.materials.get("Blue black hair sheen")
hair_red=bpy.data.materials.get("Crimson hair strands")

# Add long tapered locks beside the torso, ending around waist/upper skirt as in source views.
for side in (-1,1):
    label="Left" if side<0 else "Right"
    add_curve(label+" long ponytail main silhouette",[
        (side*0.43,0.10,6.70),
        (side*0.62,0.14,6.68),
        (side*0.79,0.15,6.40),
        (side*0.83,0.10,6.03),
        (side*0.78,0.02,5.62),
        (side*0.70,-0.02,5.22),
        (side*0.68,-0.01,4.86),
        (side*0.73,0.02,4.48)
    ],0.058,hair,[0.10,0.95,1.05,0.95,0.78,0.66,0.40,0.015])
    for k in range(2):
        d=(k-0.5)*0.055
        add_curve(label+" long fine ponytail strand",[
            (side*(0.47+d*0.15),0.065,6.62),
            (side*(0.65+d),0.075,6.38),
            (side*(0.77+d),0.04,6.03),
            (side*(0.76+d),-0.02,5.68),
            (side*(0.69+d),-0.08,5.25),
            (side*(0.66+d),-0.10,4.84),
            (side*(0.71+d),-0.07,4.55)
        ],0.016,hair_hi if k==0 else hair,[0.02,0.8,0.8,0.8,0.6,0.3,0.01])
    add_curve(label+" long red hair accent",[
        (side*0.50,0.02,6.52),
        (side*0.67,0.02,6.23),
        (side*0.74,-0.02,5.91),
        (side*0.73,-0.06,5.54),
        (side*0.67,-0.10,5.12),
        (side*0.69,-0.07,4.72)
    ],0.012,hair_red,[0.02,0.85,0.8,0.7,0.4,0.01])

# Keep the rear hair centered behind the head; long side locks define its length.
back=bpy.data.objects.get("Long back hair mass")
if back:
    back.scale.z*=0.85
    back.location.y+=0.10

scene.render.filepath=os.path.join(OUT,"Персонаж_12.png")
scene.render.resolution_x=1100
scene.render.resolution_y=1600
scene.render.resolution_percentage=100
scene.eevee.taa_render_samples=96
front=bpy.data.objects.get("Front reference camera")
if front: scene.camera=front
bpy.ops.wm.save_as_mainfile(filepath=PROJECT)
bpy.ops.render.render(write_still=True)
print("FINAL_SHAPE_REFINEMENT:",PROJECT)
print("RENDER:",scene.render.filepath)
