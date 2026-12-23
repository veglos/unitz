import bpy,sys
from mathutils import Vector
from pathlib import Path
s=bpy.context.scene
out=Path(bpy.data.filepath).parent
cam=s.camera
root=bpy.data.objects['MotionRoot']
s.render.engine='BLENDER_WORKBENCH'
sh=s.display.shading
sh.light='STUDIO'
sh.studio_light='paint.sl'
sh.color_type='MATERIAL'
sh.show_shadows=True
sh.show_cavity=True
sh.cavity_type='WORLD'
sh.show_specular_highlight=True
s.display.render_aa='8'
s.render.resolution_x=864
s.render.resolution_y=720
s.render.image_settings.media_type='VIDEO'
s.render.image_settings.file_format='FFMPEG'
s.render.ffmpeg.format='MPEG4'
s.render.ffmpeg.codec='H264'
s.render.ffmpeg.constant_rate_factor='HIGH'
s.render.filepath=str(out/'walk.mp4')
s.frame_end=144
for i in range(-12,6):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,i*1.275,.001))
    o=bpy.context.object
    o.dimensions=(80,.019,.002)
    m=bpy.data.materials.new('Seam')
    m.diffuse_color=(.012,.018,.025,1)
    o.data.materials.append(m)
for obj in list(s.objects):
    if obj.animation_data and obj.animation_data.action:
        ac=obj.animation_data.action
        for layer in ac.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        mod=fc.modifiers.new('CYCLES')
                        if obj==root:
                            mod.mode_after='REPEAT_OFFSET'
for i,offset in [(1,(6,-13,3.1)),(72,(9,-11,3.3)),(73,(15,-.7,1.5)),(108,(15,-.7,1.5)),(109,(9,-10,12)),(144,(7,-12,12))]:
    c=Vector((0,-.21,2.85))
    cam.location=c+Vector(offset)
    cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.keyframe_insert('location',frame=i)
    cam.keyframe_insert('rotation_euler',frame=i)
cam.data.ortho_scale=8.48
for layer in cam.animation_data.action.layers:
    for strip in layer.strips:
        for bag in strip.channelbags:
            for fc in bag.fcurves:
                for k in fc.keyframe_points:k.interpolation='LINEAR'
bpy.ops.render.render(animation=True)
