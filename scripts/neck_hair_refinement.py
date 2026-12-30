import bpy, math, os
from mathutils import Vector

PROJECT = r"C:\Users\Nikita\Desktop\игры 2\Персонаж_12.blend"
OUT = r"C:\Users\Nikita\Desktop\игры 2"
bpy.ops.wm.open_mainfile(filepath=PROJECT)
scene=bpy.context.scene

def remove(prefix):
    for o in list(bpy.data.objects):
        if o.name==prefix or o.name.startswith(prefix+"."):
            bpy.data.objects.remove(o,do_unlink=True)

def add_neck():
    mat=bpy.data.materials.get("Porcelain skin")
    rings=[
        (5.18,0.125,0.115,0,-0.005),
        (5.25,0.135,0.125,0,-0.005),
        (5.34,0.132,0.125,0,-0.008),
        (5.44,0.132,0.125,0,-0.012),
        (5.55,0.145,0.132,0,-0.015),
        (5.64,0.165,0.145,0,-0.018),
        (5.72,0.17,0.15,0,-0.02)
    ]
    seg=48
    verts=[]; faces=[]
    for z,rx,ry,cx,cy in rings:
        for j in range(seg):
            a=2*math.pi*j/seg
            verts.append((cx+rx*math.cos(a),cy+ry*math.sin(a),z))
    for i in range(len(rings)-1):
        for j in range(seg):
            a=i*seg+j
            b=i*seg+(j+1)%seg
            faces.append((a,b,b+seg,a+seg))
    faces.append(tuple(reversed(tuple(range(seg)))))
    faces.append(tuple((len(rings)-1)*seg+j for j in range(seg)))
    me=bpy.data.meshes.new("Continuous neck mesh")
    me.from_pydata(verts,[],faces)
    me.materials.append(mat)
    me.update()
    ob=bpy.data.objects.new("Continuous anatomically blended neck",me)
    scene.collection.objects.link(ob)
    for p in me.polygons: p.use_smooth=True
    su=ob.modifiers.new("Neck surface smoothing",'SUBSURF')
    su.levels=2
    su.render_levels=2
    return ob

# Remove the previous compressed neck and replace it with a continuous tapered one.
remove("Neck")
remove("Continuous anatomically blended neck")
add_neck()

# Central back-hair clump stays close to the back of the skull and does not hang
# into the front neckline. Long strands still extend down the back.
back=bpy.data.objects.get("Long back hair mass")
if back:
    back.scale.x *= 0.88
    back.scale.y *= 0.72
    back.scale.z *= 0.60
    back.location.y += 0.24
    back.location.z += 0.18

# Give the twin-tail bases a little more body after the previous thinning.
for o in bpy.data.objects:
    if o.name=="Thick twin ponytail" or o.name.startswith("Thick twin ponytail."):
        if o.type=='CURVE':
            o.data.bevel_depth *= 1.22

# Add two clean collar tips, small enough not to make a bib across the chest.
white=bpy.data.materials.get("Ivory collar and lace")
def collar_tip(name, verts):
    me=bpy.data.meshes.new(name+" mesh")
    me.from_pydata(verts,[],[(0,1,2)])
    me.materials.append(white)
    me.update()
    ob=bpy.data.objects.new(name,me)
    scene.collection.objects.link(ob)
    solid=ob.modifiers.new("Collar fabric thickness",'SOLIDIFY')
    solid.thickness=0.008
    bevel=ob.modifiers.new("Soft collar",'BEVEL')
    bevel.width=0.004
    bevel.segments=2
    return ob

remove("Neckline collar left")
remove("Neckline collar right")
collar_tip("Neckline collar left",[(-0.11,-0.225,5.31),(-0.015,-0.26,5.20),(-0.035,-0.245,5.33)])
collar_tip("Neckline collar right",[(0.11,-0.225,5.31),(0.015,-0.26,5.20),(0.035,-0.245,5.33)])

# Reduce the white studio brightness slightly while retaining a white backdrop.
scene.world.node_tree.nodes["Background"].inputs["Color"].default_value=(1,1,1,1)
scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value=0.72
scene.render.filepath=os.path.join(OUT,"Персонаж_12.png")
scene.render.resolution_x=1100
scene.render.resolution_y=1600
scene.render.resolution_percentage=100

# Use front reference camera for the saved opening view.
front=bpy.data.objects.get("Front reference camera")
if front: scene.camera=front

bpy.ops.wm.save_as_mainfile(filepath=PROJECT)
bpy.ops.render.render(write_still=True)
print("NECK_AND_HAIR_REFINEMENT_SAVED:",PROJECT)
print("RENDER:",scene.render.filepath)
