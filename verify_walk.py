import bpy,sys
from pathlib import Path
folder=Path(sys.argv[-1])
for name in ['model','cycle']:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(folder/(name+'.glb')))
    def pos(n,f):
        s.frame_set(f)
        return bpy.data.objects[n].matrix_world.translation.copy()
    print(name,pos('MotionRoot',0),pos('MotionRoot',36))
    for side,start in [('R',0),('L',18)]:
        n='Foot.'+side
        if name=='model':
            delta=max((pos(n,i)-pos(n,start)).length for i in range(start,start+18))
            print(n,'foot drift',delta)
            assert delta<.001
        else:
            assert (pos(n,0)-pos(n,36)).length<.001
        assert max(pos(n,i).z for i in range(36))>.8
s=bpy.context.scene
mov=bpy.data.movieclips.load(str(folder/'walk.mp4'))
print('video',mov.frame_duration,mov.size[:])
assert mov.frame_duration==144
s.sequence_editor_create().strips.new_movie('test',str(folder/'walk.mp4'),1,1)
s.render.resolution_x=864
s.render.resolution_y=720
s.render.resolution_percentage=50
for i in (11,83,131):
    s.frame_set(i)
    s.render.filepath=str(folder/('view%d.png'%i))
    bpy.ops.render.render(write_still=True)
