import bpy, math
from math import sin,cos,pi
from mathutils import Vector as V, Quaternion
sc=bpy.context.scene
sc.render.fps=30
sc.frame_end=37
def paint(name,rgb,m=.48,r=.32):
    a=bpy.data.materials.new(name)
    a.diffuse_color=(*rgb,1)
    a.metallic=m
    a.roughness=r
    n=a.node_tree.nodes.get('Principled BSDF')
    n.inputs['Base Color'].default_value=(*rgb,1)
    n.inputs['Metallic'].default_value=m
    n.inputs['Roughness'].default_value=r
    return a
blue=paint('Cobalt Blue',(.025,.18,.42))
light=paint('Edge Trim',(.068,.33,.62))
navy=paint('Armor',(.013,.055,.135))
iron=paint('Titanium',(.31,.34,.37),.78)
black=paint('Graphite',(.025,.033,.048),.55)
hole=paint('Interior',(.003,.005,.011),.05)
glass=paint('Amber',(1,.29,.016),.25,.18)
g=glass.node_tree.nodes.get('Principled BSDF')
g.inputs['Emission Color'].default_value=(1,.165,.004,1)
g.inputs['Emission Strength'].default_value=.55
parts={}
def pivot(name,parent=None):
    o=bpy.data.objects.new(name,None)
    bpy.context.collection.objects.link(o)
    o.parent=parent
    parts[o]=[]
    return o
def make(verts,faces,mat,b=.02):
    mesh=bpy.data.meshes.new('Panel')
    mesh.from_pydata(verts,[],faces)
    obj=bpy.data.objects.new('Panel',mesh)
    bpy.context.collection.objects.link(obj)
    mesh.materials.append(mat)
    if b:
        bevel=obj.modifiers.new('Bevel','BEVEL')
        bevel.width=b
        bevel.segments=2
        obj.modifiers.new('Weighted Normals','WEIGHTED_NORMAL')
    parts[p].append(obj)
    return obj
def hull(rows,mat,b=.025):
    # Cross sections from front to back
    v=[]; f=[]
    for y,w,l,h,d in rows:
        for x,z in [(-w+d,l),(w-d,l),(w,l+d),(w,h-d),(w-d,h),(-w+d,h),(-w,h-d),(-w,l+d)]:
            v.append((x,y,z))
    f.append(tuple(range(8)))
    for i in range(8,len(v)):
        j=i+1 if i%8!=7 else i-7
        f.append((i-8,i,j,j-8))
    f.append(tuple(reversed(range(len(v)-8,len(v)))))
    return make(v,f,mat,b)
def box(x,y,z,w,d,h,mat,b=.025,cut=None,ry=0):
    t=cut or min(w,h)*.13
    o=hull([(-d/2,w/2,-h/2,h/2,t),(d/2,w/2,-h/2,h/2,t)],mat,b)
    o.location=(x,y,z);o.rotation_euler.y=ry
def rod(a,b,r,mat,n=16,bev=.012):
    a,b=V(a),V(b)
    q=(b-a).to_track_quat('Z','Y')
    v=[c+q@V((r*cos(i*2*pi/n),r*sin(i*2*pi/n),0)) for c in (a,b) for i in range(n)]
    f=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    for i in range(n):
        j=(i+1)%n
        f.append((i,j,j+n,i+n))
    return make(v,f,mat,bev)
def barrel(x,z,y1,y2,r,m):
    rod((x,y1,z),(x,y2,z),r,m)
root=pivot('MotionRoot')
p=body=pivot('Turret',root)
hull([(-1.66,.46,.04,.86,.16),(-1.22,.69,0,1.27,.22),(-.32,.82,.1,2.03,.27),(.65,.78,.18,2.02,.25),(1.04,.63,.36,1.68,.2)],blue,.055)
hull([(-1.71,.44,.13,.86,.13),(-1.66,.46,.1,.89,.13)],navy,.018)
box(0,-1.73,.5,.8,.08,.66,blue,.02,.12)
for s in [-1,1]:
    box(0,-1.778,.5,.06,.024,.55,black,.006,ry=s*.76)
box(0,-1.61,.07,1.02,.21,.12,iron)
# Faceted cockpit and canopy struts
sections=[(-1.48,.38,.88,1.14,.065),(-1.13,.51,1.24,1.68,.105),(-.55,.49,1.63,2.07,.1),(-.24,.44,1.86,2.09,.08)]
hull(sections,glass,.018)
for a,b in zip(sections,sections[1:]):
    for s in [-1,0,1]:
        def edge(t): return (s*(t[1]-.04),t[0],t[3]-(.05 if s else 0))
        rod(edge(a),edge(b),.054 if s else .04,iron if s else blue,8)
for i in [0,1,3]:
    y,w,l,h,d=sections[i]
    rod((-w+.04,y,h-.01),(w-.04,y,h-.01),.048,blue,8)
rod((0,-1.48,.91),(0,-1.48,1.14),.042,blue)
box(0,.45,2,.78,.93,.19,navy)
for s in [-1,1]:
    x=s*.38
    rod((x,.56,2),(x,.56,2.22),.125,iron)
    rod((x,.56,2.16),(x,.71,2.6),.04,navy)
    rod((x,.66,2.46),(x,.73,2.64),.063,light)
    box(s*.68,.85,1.12,.46,.72,1.5,navy,.055)
    for i in range(6):box(s*.69,1.23,.65+i*.17,.34,.08,.08,iron,.01)
    for r,a,b,m in [(.26,.45,.8,navy),(.2,.8,.87,iron),(.155,.87,.92,blue)]:
        rod((s*a,-1.25,.35),(s*b,-1.25,.35),r,m)
    rod((s*.53,0,1.2),(s*1.46,0,1.2),.46,black)
    x=s*1.53
    box(x,.08,1.28,1.13,1.57,1.69,navy,.07,.21)
    box(x,.04,1.64,1.22,1.7,1.16,blue,.055,.22)
    box(x+s*.6,.08,1.55,.14,1.32,1.07,light,.04)
    box(x+s*.68,.08,1.55,.06,1.18,.94,blue,.018)
    for i in range(4):
        rod((x+s*.7,-.29+i*.2,1.54),(x+s*.721,-.29+i*.2,1.54),.069,hole,10,.003)
    box(x,-.83,1.77,.87,.16,.8,light,.035)
    box(x,-.927,1.77,.714,.06,.65,hole,.012)
    for i in [-1,0,1]:
        for j in [-1,0,1]:
            xx=x+i*.211;zz=1.77+j*.192
            barrel(xx,zz,-.95,-1.006,.089,iron)
            barrel(xx,zz,-1,-1.018,.065,black)
    box(x,-.89,1.22,.7,.3,.33,blue)
    for dx in [-.076,.076]:
        barrel(x+dx,1.23,-1,-1.39,.076,iron)
        barrel(x+dx,1.23,-1.39,-1.407,.049,hole)
    if globals().get('library'):
        p=pivot('Cannon.'+('L' if s<0 else 'R'),body)
    for y1,y2,r,m in [(-.54,-.84,.355,black),(-.84,-.96,.31,iron),(-.96,-1.26,.236,black),(-1.26,-1.89,.173,iron),(-1.34,-1.39,.207,navy),(-1.8,-1.87,.2,black),(-1.87,-2.17,.22,iron),(-2.17,-2.19,.158,hole)]:
        barrel(x,.77,y1,y2,r,m)
    for sign in [-1,1]:box(x,-2.23,.77+sign*.167,.316,.24,.082,iron,.015)
    p=body
p=hip=pivot('Pelvis',root)
rod((0,0,-.18),(0,0,.56),.43,black)
rod((0,0,.23),(0,0,.38),.53,iron)
rod((-1.1,0,0),(1.1,0,0),.154,iron)
box(0,0,0,.9,.86,.62,navy)
box(0,-.41,-.04,.62,.27,.44,blue)
barrel(0,0,-.5,-.68,.16,iron)
barrel(0,0,-.68,-.69,.09,hole)
legs={}
for s in [-1,1]:
    side='L' if s<0 else 'R'
    p=th=pivot('Thigh.'+side,root)
    box(0,0,-.51,.58,.66,.96,navy,.044)
    box(0,-.32,-.44,.51,.22,.83,blue,.03)
    box(s*.31,0,-.49,.15,.7,.81,blue,.04)
    for z in [-.23,-.69]:box(0,-.44,z,.42,.032,.052,light,.008)
    rod((-.36,0,0),(.36,0,0),.247,black)
    rod((s*.35,0,0),(s*.41,0,0),.198,iron)
    p=sh=pivot('Shin.'+side,root)
    rod((0,0,0),(0,0,-1.56),.23,black)
    box(0,0,-.8,.62,.48,1.32,navy,.04)
    for sign in [-1,1]:
        box(sign*.285,0,-.81,.13,.55,1.26,blue,.03)
    rod((0,-.26,-.1),(0,-.26,-1.42),.123,iron)
    rod((0,-.26,-.52),(0,-.26,-1.22),.178,blue)
    for z in [-.57,-1.12]:rod((0,-.26,z),(0,-.26,z-.071),.183,light)
    rod((-.4,0,0),(.4,0,0),.3,navy)
    rod((s*.4,0,0),(s*.44,0,0),.236,iron)
    rod((s*.44,0,0),(s*.465,0,0),.166,blue)
    box(0,-.16,-.06,.72,.51,.42,blue)
    p=foot=pivot('Foot.'+side,root)
    box(0,0,-.3,1.17,1.18,.26,black,.045)
    for dx in [-.31,.31]:
        box(dx,-.31,-.394,.565,1.33,.172,iron,.028)
        box(dx,-.31,-.26,.55,1.25,.254,blue,.04)
        box(dx,-.76,-.205,.49,.28,.18,light,.03)
    box(0,.07,.008,.86,.75,.46,navy,.048)
    box(0,-.265,.14,1.04,.64,.52,blue,.044,.13)
    box(0,-.588,.16,.59,.036,.108,hole,.01)
    for dx in [-.373,.373]:
        for z in [.01,.279]:barrel(dx,z,-.59,-.618,.034,iron)
    legs[s]=th,sh,foot
# One mesh per rigid assembly, each with its own pivot
bpy.context.view_layer.update()
for parent,objects in parts.items():
    if not objects:continue
    for obj in objects:obj.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    bpy.ops.object.convert(target='MESH')
    bpy.ops.object.join()
    obj=bpy.context.object
    obj.name='Plates '+parent.name
    obj.parent=parent
    obj.select_set(False)
def key(o,loc,rot=(0,0,0)):
    o.location=loc
    if isinstance(rot,Quaternion):
        o.rotation_mode='QUATERNION'
        o.rotation_quaternion=rot
        o.keyframe_insert('rotation_quaternion',frame=f)
    else:
        o.rotation_euler=rot
        o.keyframe_insert('rotation_euler',frame=f)
    o.keyframe_insert('location',frame=f)
stride=2.55
stance=20/36
for f in range(1,38):
    t=(f-1)/36
    a=t*2*pi
    key(root,(0,-stride*t,0))
    sway=.139*sin(a-.18)
    z=2.79-.068*cos(2*a-.69)
    key(hip,(sway,0,z),(0,.036*sin(a),-.065*cos(a)))
    key(body,(sway*.83,0,z+.265),(.021*sin(2*a-.9),.03*sin(a-.44),.046*cos(a-.4)))
    for s,(th,sh,foot) in legs.items():
        u=(t+(0 if s==1 else .5))%1
        v=max(0,(u-stance)/(1-stance))
        lift=sin(pi*v)**2
        y=stride*(u-stance/2-v+sin(2*pi*v)/(2*pi))
        ankle=V((s*(1.53+.048*lift),y,.48+.37*lift))
        joint=V((s*1.04+sway,-s*.067*cos(a),z-s*.037*sin(a)))
        vec=ankle-joint
        # Intersect two spheres to keep both leg segments at constant length
        A,B=1.14,1.62
        d=vec.length
        assert abs(A-B)<d<A+B
        axis=vec.normalized()
        h=(A*A-B*B+d*d)/(2*d)
        bend=V((s*.095,1,0))
        bend=(bend-axis*axis.dot(bend)).normalized()
        knee=joint+h*axis+math.sqrt(A*A-h*h)*bend
        key(th,joint,V((0,0,-1)).rotation_difference(knee-joint))
        key(sh,knee,V((0,0,-1)).rotation_difference(ankle-knee))
        key(foot,ankle,(.21*sin(2*pi*v)*lift,0,s*.08))
