import bpy
from math import sin, cos, pi

def material(name, rgb, metallic):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    m.metallic = metallic
    m.roughness = .34
    m.use_nodes = True
    shader = next(node for node in m.node_tree.nodes if node.type == 'BSDF_PRINCIPLED')
    shader.inputs['Base Color'].default_value = (*rgb, 1)
    shader.inputs['Metallic'].default_value = metallic
    shader.inputs['Roughness'].default_value = .34
    return m

gold = material('Brass', (.88,.43,.078), .65)
blue = material('Enamel', (.012,.13,.24), .25)
dark = material('Steel', (.035,.055,.095), .55)
ivory = material('Ivory', (.98,.84,.53), .15)

def plate(name, points, y, depth, mat, bevel):
    n = len(points)
    verts = [(x,t,z) for t in (y,y+depth) for x,z in points]
    faces = [tuple(reversed(range(n))), tuple(range(n,2*n))]
    for i in range(n):
        j = (i+1)%n
        faces.append((i,j,j+n,i+n))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    mod = obj.modifiers.new('Bevel','BEVEL')
    mod.width, mod.segments = bevel, 3
    obj.modifiers.new('Weighted Normals','WEIGHTED_NORMAL')

shape = [(0,1.08),(.78,.82),(.74,.04),(.6,-.42),(.34,-.78),(0,-1.06),
         (-.34,-.78),(-.6,-.42),(-.74,.04),(-.78,.82)]
for name, scale, y, depth, mat in [('Base',1,0,.17,dark),('Frame',.99,-.065,.085,gold),
                                   ('Trim',.88,-.084,.05,dark),('Field',.84,-.11,.05,blue)]:
    plate(name, [(x*scale,z*scale) for x,z in shape], y, depth, mat, .018)
star = [(sin(i*pi/4)*r, .1+cos(i*pi/4)*r*1.46) for i,r in enumerate([.43,.145,.46,.145,.54,.145,.46,.145])]
plate('Star',star,-.17,.08,gold,.016)
plate('Core',[(0,.34),(.12,.1),(0,-.14),(-.12,.1)],-.205,.045,ivory,.012)
for x,z in shape:
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.033,location=(x*.927,-.066,z*.927))
    bpy.context.object.data.materials.append(gold)
