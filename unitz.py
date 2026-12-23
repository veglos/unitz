import bpy
import runpy
import sys
from pathlib import Path
from datetime import datetime
from mathutils import Vector

args = sys.argv[sys.argv.index("--")+1:]
script = Path(args[0])
out = script.parent.parent / "exports" / (script.stem + "-" + datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
out.mkdir(parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
reference = bpy.data.images.load(args[1]) if len(args) > 1 else None
if reference:
    reference.use_fake_user = True
    reference.pack()
runpy.run_path(str(script), init_globals={"reference": reference})
scene.frame_set(scene.frame_start)
bpy.context.view_layer.update()
meshes = [o for o in scene.objects if o.type == "MESH"]
if not meshes:
    raise ValueError("The model has no meshes")
points = [o.matrix_world @ Vector(p) for o in meshes for p in o.bound_box]
lo, hi = [Vector([f(axis) for axis in zip(*points)]) for f in (min, max)]
center = (lo + hi) / 2
size = (hi - lo).length

def position(obj, offset):
    obj.location = center + Vector(offset) * size
    obj.rotation_euler = (center - obj.location).to_track_quat('-Z', 'Y').to_euler()

bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
position(cam, (.65,-2,.45))
cam.data.type = 'ORTHO'
cam.data.ortho_scale = size * .96
cam.data.clip_end = max(100, size*5)
for name, offset, power, color in [
    ('Key',(-1,-1,1.6),90,(1,.88,.7)),
    ('Fill',(1,-1,.1),35,(.65,.8,1)),
    ('Rim',(.5,.5,1),110,(1,.78,.46))]:
    bpy.ops.object.light_add(type='AREA')
    light = bpy.context.object
    light.name = name
    position(light, offset)
    light.data.energy = power * size**2
    light.data.size = size
    light.data.color = color
scene.world = bpy.data.worlds.new('Studio')
scene.world.color = (.024,.035,.065)
scene.world.use_nodes = True
background = next(node for node in scene.world.node_tree.nodes if node.type == 'BACKGROUND')
background.inputs['Color'].default_value = (.024,.035,.065,1)
scene.render.engine = 'CYCLES'
scene.cycles.samples = 12
scene.cycles.use_denoising = True
scene.render.resolution_x = scene.render.resolution_y = 640
scene.render.resolution_percentage = 100
scene.render.filepath = str(out / 'preview.png')
if script.stem == 'goliath':
    scene.render.resolution_x = scene.render.resolution_y = 960
    cam.data.ortho_scale = 7.2
    center = Vector((0,-.25,2.88))
    position(cam, (1.04,-2,.49))
    scene.render.film_transparent = False
    bpy.ops.export_scene.gltf(filepath=str(out / 'model.glb'),export_format='GLB',
        export_animation_mode='SCENE',export_frame_range=True, export_force_sampling=True)
    runpy.run_path(str(Path(__file__).with_name('clips.py')))['clips'](out)
    bpy.ops.mesh.primitive_plane_add(size=200)
    ground=bpy.context.object
    floor=bpy.data.materials.new('Ground')
    floor.diffuse_color=(.042,.061,.093,1)
    floor.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = floor.diffuse_color
    ground.data.materials.append(floor)
    cam.parent=bpy.data.objects['MotionRoot']
    bpy.ops.wm.save_as_mainfile(filepath=str(out / 'model.blend'))
    bpy.ops.render.render(write_still=True)
    print("UNITZ",out)
    sys.exit(0)
bpy.ops.wm.save_as_mainfile(filepath=str(out / 'model.blend'))
bpy.ops.export_scene.gltf(filepath=str(out / 'model.glb'), export_format='GLB', export_cameras=False, export_lights=False)
bpy.ops.render.render(write_still=True)
print("UNITZ", out)
