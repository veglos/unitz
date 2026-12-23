"""Verify the exported GLB and render its catalog video."""
import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[-1]).resolve()
data=json.loads((out/'unit.json').read_text(encoding='utf8'))
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.fps=30
bpy.ops.import_scene.gltf(filepath=str(out/data['model']))
obs=[o for o in s.objects if o.animation_data]
assert len(obs)==11
clips={}
for info in data['animations'].values():
    name=info['clip']
    n=round(info['duration']*30)
    frames=[]
    for o in obs:
        ad=o.animation_data
        strip=ad.nla_tracks[name].strips[0]
        ad.action=strip.action
        ad.action_slot=strip.action_slot
        assert abs(strip.frame_end-strip.frame_start-n)<.01
    bpy.context.view_layer.update()
    for k in range(n+1):
        s.frame_set(k)
        frames.append({o.name:(o.location.copy(),o.rotation_quaternion.copy(),o.matrix_world.translation.copy()) for o in obs})
    if info['loop']:
        for o in obs:
            a,b=frames[0][o.name],frames[-1][o.name]
            assert (a[0]-b[0]).length<.001 and abs(a[1].dot(b[1]))>.9999,(name,o.name,a,b)
    if name in ['Walk','Run']:
        for side,start in [('R',0),('L',n//2)]:
            for k in range(start,start+int(n*.45)):
                delta=frames[k]['Foot.'+side][0]-frames[start]['Foot.'+side][0]
                assert abs(delta.y-info['speed']*(k-start)/30)<.001 and abs(delta.z)<.001
    if name=='Turn':
        assert abs(frames[-1]['MotionRoot'][1].angle-math.pi/2)<.001
        for i in range(4):
            foot='Foot.L' if i%2==0 else 'Foot.R'
            for k in range(i*12,i*12+13):
                assert (frames[k][foot][2]-frames[i*12][foot][2]).length<.001
    if name=='Attack':
        for ev in info['events']:
            assert frames[round(ev['time']*30)+2][ev['barrel']][0].y>.28
    if name=='Hit':assert min(f['Pelvis'][0].z for f in frames)<2.55
    if name=='Death':assert frames[-1]['Turret'][0].z<1.5
    print('CHECK',name,n,flush=True)
    clips[name]=frames
for o in obs:o.animation_data_clear()

def material(rgb):
    m=bpy.data.materials.new('Studio')
    m.diffuse_color=(*rgb,1)
    m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=m.diffuse_color
    return m
bpy.ops.mesh.primitive_plane_add(size=150)
floor=bpy.context.object
floor.data.materials.append(material((.05,.074,.105)))
s.world=bpy.data.worlds.new('Studio')
s.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.035,.06,.1,1)
bpy.ops.object.camera_add()
cam=s.camera=bpy.context.object
cam.data.type='ORTHO'
cam.data.ortho_scale=7.1
def aim(o,loc):
    o.location=loc
    o.rotation_euler=(Vector((0,-.27,2.84))-o.location).to_track_quat('-Z','Y').to_euler()
aim(cam,(8,-15,6.9))
for pos,power,color in [((-7,-10,14),2600,(1,.88,.74)),((7,-5,6),1150,(.63,.8,1)),((2,5,11),3100,(.85,.91,1))]:
    bpy.ops.object.light_add(type='AREA')
    light=bpy.context.object
    aim(light,pos)
    light.data.energy=power
    light.data.size=6
    light.data.color=color
s.render.resolution_percentage=100
s.render.resolution_x=s.render.resolution_y=900
s.render.engine='CYCLES'
s.cycles.samples=12
s.cycles.use_denoising=True
s.render.filepath=str(out/'preview.png')
s.frame_set(1)
for o in obs:o.location,o.rotation_quaternion,_=clips['Idle'][0][o.name]
bpy.ops.render.render(write_still=True)
s.render.engine='BLENDER_WORKBENCH'
sh=s.display.shading
sh.light='STUDIO'
sh.studio_light='paint.sl'
sh.color_type='MATERIAL'
sh.show_shadows=True
sh.show_cavity=True
sh.cavity_type='WORLD'
s.display.render_aa='8'
s.render.resolution_x=960
s.render.resolution_y=720
cam.data.ortho_scale=10.6
aim(cam,(9,-15,7.25))
line=material((.012,.023,.037))
for i in range(-9,10):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,i*1.275,.001))
    o=bpy.context.object
    o.dimensions=(60,.021,.002)
    o.data.materials.append(line)
    o.parent=floor
def title(txt,x,y,size,col):
    bpy.ops.object.text_add()
    o=bpy.context.object
    o.parent=cam
    o.location=(x,y,-2)
    o.data.body=txt
    o.data.size=size
    o.data.materials.append(material(col))
    return o
title('U N I T Z    /    G O L I A T H',-4.9,3.39,.225,(.28,.74,1))
f=1
for idx,(name,reps,label) in enumerate(zip(clips,[1,2,3,1,2,2,1],['Standby','Walking gait','Running gait','Right pivot','Cannon burst','Impact response','Shutdown'])):
    first=f
    info=data['animations'][name.lower()]
    frames=clips[name]
    sequence=frames[:-1]*reps+[frames[-1]]
    if name in ['Hit','Turn','Death']:sequence+=[frames[-1]]*(24 if name=='Death' else 8)
    txt=title('0%d    %s   /   %s'%(idx+1,name,label),-4.9,-3.55,.31,(.92,.96,1))
    for k,frame in enumerate(sequence):
        for o in obs:
            o.location,o.rotation_quaternion,_=frame[o.name]
            o.keyframe_insert('location',frame=f)
            o.keyframe_insert('rotation_quaternion',frame=f)
        floor.location.y=k*info.get('speed',0)/30
        floor.keyframe_insert('location',frame=f)
        f+=1
    for j,hidden in [(first-1,True),(first,False),(f-1,False),(f,True)]:
        txt.hide_render=hidden
        txt.keyframe_insert('hide_render',frame=j)
    if name in ['Turn','Death','Attack']:
        s.frame_set(f-3 if name!='Attack' else first+5)
        s.render.filepath=str(out/(name+'.png'))
        bpy.ops.render.render(write_still=True)
s.frame_end=f-1
s.render.image_settings.media_type='VIDEO'
s.render.image_settings.file_format='FFMPEG'
s.render.ffmpeg.format='MPEG4'
s.render.ffmpeg.codec='H264'
s.render.ffmpeg.constant_rate_factor='HIGH'
s.render.filepath=str(out/'animations.mp4')
bpy.ops.render.render(animation=True)
video=bpy.data.movieclips.load(s.render.filepath)
assert video.frame_duration==s.frame_end
print('RESULT',video.frame_duration)
