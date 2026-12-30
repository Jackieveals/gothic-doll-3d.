import bpy, math, os
PROJECT=r"C:\Users\Nikita\Desktop\игры 2\Персонаж_12.blend"
OUT=r"C:\Users\Nikita\Desktop\игры 2"
bpy.ops.wm.open_mainfile(filepath=PROJECT)
scene=bpy.context.scene

# Continue neck under the dress neckline, avoiding a visible flat cut at its bottom.
neck=bpy.data.objects.get("Continuous anatomically blended neck")
if neck and neck.type=='MESH':
    for v in neck.data.vertices:
        v.co.z=5.45+(v.co.z-5.45)*0.96

# Reduce the puff sleeves slightly and form scalloped lace edges around cuffs.
for prefix in ("Left short black puff sleeve","Right short black puff sleeve"):
    for o in bpy.data.objects:
        if o.name==prefix or o.name.startswith(prefix+"."):
            o.scale.x*=0.93
            o.scale.y*=0.93
            o.scale.z*=0.88

white=bpy.data.materials.get("Ivory collar and lace")
def make_poly_curve(name, points, radius, mat):
    cu=bpy.data.curves.new(name+" curve",'CURVE')
    cu.dimensions='3D'
    cu.bevel_depth=radius
    cu.bevel_resolution=3
    sp=cu.splines.new('POLY')
    sp.points.add(len(points)-1)
    for bp,p in zip(sp.points,points):
        bp.co=(*p,1)
    sp.use_cyclic_u=True
    ob=bpy.data.objects.new(name,cu)
    scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob

for side in (-1,1):
    label="Left" if side<0 else "Right"
    pts=[]
    for i in range(72):
        a=2*math.pi*i/72
        ruffle=0.012*math.cos(10*a)
        pts.append((side*0.545+0.192*math.cos(a),
                    -0.005+0.178*math.sin(a),
                    4.925+ruffle))
    make_poly_curve(label+" scalloped sleeve lace",pts,0.008,white)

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
print("MULTIVIEW_CHECKED_AND_SAVED:",PROJECT)
