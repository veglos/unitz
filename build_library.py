"""Build the library edition without modifying earlier exports."""
import bpy, runpy, json, struct, sys
from math import sin, cos, pi, sqrt, exp
from mathutils import Vector as V, Euler, Quaternion
from pathlib import Path
from datetime import datetime

base=Path(__file__).resolve().parent
out=base/'exports'/('library-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
out.mkdir(parents=True)
print('OUTPUT',out,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
m=runpy.run_path(str(base/'models/goliath.py'),init_globals={'library':True})
sc=bpy.context.scene
root,body,hip,legs=m['root'],m['body'],m['hip'],m['legs']
guns=[bpy.data.objects['Cannon.'+side] for side in 'LR']
objects=list(m['parts'])
# Reuse the original walk cycle without root translation.
walk=[]
for frame in range(1,38):
    sc.frame_set(frame)
    walk.append({o:(o.location.copy(),o.rotation_euler.to_quaternion() if o.rotation_mode!='QUATERNION' else o.rotation_quaternion.copy()) for o in objects if o!=root})
for o in objects:
    o.animation_data_clear()
    o.rotation_mode='QUATERNION'
root.location=(0,0,0)
for action in list(bpy.data.actions):
    if not action.users:bpy.data.actions.remove(action)
fps=30
specs={'Idle':90,'Walk':36,'Run':24,'Turn':48,'Attack':36,'Hit':21,'Death':60}
meta=dict(id='goliath',name='Goliath',version=1,model='goliath.glb',source='goliath.blend',
          preview='preview.png',video='animations.mp4',fps=fps,forward='+Z',up='+Y',animations={})

def smooth(t):
    t=min(1,max(0,t))
    return t*t*(3-2*t)

def pulse(k):
    return 0 if k<0 else smooth(k/2)*(1-smooth((k-2)/7))

def solve(joint,foot,s):
    v=foot-joint
    d=v.length
    A,B=1.14,1.62
    assert abs(A-B)<d<A+B,d
    axis=v.normalized()
    h=(A*A-B*B+d*d)/(2*d)
    bend=V((s*.095,1,0))
    return joint+h*axis+sqrt(A*A-h*h)*(bend-axis*axis.dot(bend)).normalized()

def poses(name,k,n):
    if name=='Walk':return walk[k]
    t=k/n
    a=t*2*pi
    x=y=pitch=roll=yaw=twist=kick=drop=0
    z=2.79
    recoil=[0,0]
    if name=='Idle':
        z+=.026*sin(a)
        yaw=.145*sin(a)
        pitch=.022*sin(2*a)
        x=.042*(1-cos(a))
    elif name=='Run':
        x=.18*sin(a-.15)
        z=2.68-.115*cos(2*a-.6)
        pitch=.14+.041*sin(2*a)
        yaw=.085*cos(a)
        roll=.05*sin(a)
        twist=-.115*cos(a)
    elif name=='Turn':
        x=-.145*sin(2*a)
        z-=.075*sin(2*a)**2
        yaw=.18*sin(pi*t)
        twist=.075*sin(2*a)
    elif name=='Attack':
        recoil=[sum(pulse(k-i) for i in starts) for starts in ((3,17),(10,24))]
        kick=sum(recoil)
        z-=.115*smooth(k/4)*(1-smooth((k-27)/9))
        pitch=-.066*kick
        yaw=.051*(recoil[0]-recoil[1])
    elif name=='Hit':
        j=smooth(k/2)*(1-t)**2
        x=-.28*j
        y=.23*j
        z-=.27*sin(pi*t)**2
        pitch=-.29*j*cos(2*pi*t)
        roll=-.21*j
        yaw=.21*j
    elif name=='Death':
        drop=smooth((k-9)/29)
        bounce=0 if k<38 else .135*abs(sin((k-38)*pi/11))*exp(-(k-38)/9)
        z+=-.24*pulse(k)-1.69*drop+bounce
        pitch=-.18*pulse(k)+.64*smooth((k-16)/22)-bounce
        roll=-.12*drop
        yaw=-.19*drop
        y=-.25*drop
        recoil=[drop*.8,drop*.45]
    pose={}
    def put(o,l,r=(0,0,0)):
        pose[o]=(V(l),r if isinstance(r,Quaternion) else Euler(r).to_quaternion())
    put(hip,(x,y,z),(0,roll*.4,twist))
    put(body,(x*.83,y+.12*kick,z+.265),(pitch,roll,yaw))
    for gun,r in zip(guns,recoil):put(gun,(0,.29*r,0))
    for s,(th,sh,foot) in legs.items():
        ankle=V((s*1.53,0,.48))
        angle=toe=0
        if name=='Run':
            u=(t+(.5 if s<0 else 0))%1
            v=max(0,(u-.45)/.55)
            lift=sin(pi*v)**2
            ankle.y=3.4*(u-.225-v+sin(2*pi*v)/(2*pi))
            ankle.z+=.57*lift
            toe=.29*sin(2*pi*v)*lift
        elif name=='Turn':
            # Alternate four foot plants while the root turns at a constant speed.
            for i in ([0,2] if s>0 else [1,3]):
                v=min(1,max(0,4*t-i))
                angle+=pi/4*smooth(v)
                ankle.z+=.3*sin(pi*v)**2
            angle-=pi/2*t
            ankle=Quaternion((0,0,1),angle)@ankle
        joint=V((s*1.04+x,y+s*twist,z-s*roll*.4))
        knee=solve(joint,ankle,s)
        put(th,joint,V((0,0,-1)).rotation_difference(knee-joint))
        put(sh,knee,V((0,0,-1)).rotation_difference(ankle-knee))
        put(foot,ankle,(toe,0,s*.08+angle))
    return pose

start=1
samples={}
for name,n in specs.items():
    data=dict(clip=name,duration=n/fps,loop=name in ('Idle','Walk','Run'),frames=[start,start+n])
    if name in ('Walk','Run'):
        stride=2.55 if name=='Walk' else 3.4
        data.update(stride=stride,speed=round(stride*fps/n,4))
    if name=='Turn':data.update(yawDegrees=90,direction='right',rootMotion=True)
    if name=='Attack':data['events']=[dict(time=i/fps,barrel=b) for i,b in [(3,'Cannon.L'),(10,'Cannon.R'),(17,'Cannon.L'),(24,'Cannon.R')]]
    if name=='Death':data['holdLastFrame']=True
    meta['animations'][name.lower()]=data
    sc.timeline_markers.new(name,frame=start)
    samples[name]=[]
    for k in range(n+1):
        pose=poses(name,k,n)
        pose[root]=(V((0,0,0)),Quaternion((0,0,1),pi/2*k/n if name=='Turn' else 0))
        samples[name].append(pose)
        for o,(l,r) in pose.items():
            o.location=l
            o.rotation_quaternion=r
            for prop in ('location','rotation_quaternion'):o.keyframe_insert(prop,frame=start+k)
    start+=n+1
sc.frame_end=start-1
sc.frame_set(1)
bpy.context.view_layer.update()
path=out/'goliath.glb'
bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',export_animations=False)
# Share geometry across clips and group the channels for each animation.
buf=path.read_bytes()
size=struct.unpack_from('<I',buf,12)[0]
doc=json.loads(buf[20:20+size])
binary=bytearray(buf[28+size:])
nodes={node['name']:i for i,node in enumerate(doc['nodes'])}
def accessor(values,kind):
    offset=len(binary)
    for v in values:binary.extend(struct.pack('<'+'f'*len(v),*v))
    a=dict(bufferView=len(doc['bufferViews']),componentType=5126,count=len(values),type=kind)
    if kind=='SCALAR':a.update(min=[0],max=[struct.unpack_from('<f',binary,len(binary)-4)[0]])
    doc['bufferViews'].append(dict(buffer=0,byteOffset=offset,byteLength=len(binary)-offset))
    doc['accessors'].append(a)
    return len(doc['accessors'])-1
doc['animations']=[]
for name,frames in samples.items():
    time=accessor([(k/fps,) for k in range(len(frames))],'SCALAR')
    channels=[];samplers=[]
    for o in objects:
        coords=[];rots=[]
        for pose in frames:
            l,r=pose[o]
            coords.append((l.x,l.z,-l.y))
            rots.append((r.x,r.z,-r.y,r.w))
        for prop,values,kind in [('translation',coords,'VEC3'),('rotation',rots,'VEC4')]:
            channels.append(dict(sampler=len(samplers),target=dict(node=nodes[o.name],path=prop)))
            samplers.append(dict(input=time,output=accessor(values,kind),interpolation='LINEAR'))
    doc['animations'].append(dict(name=name,channels=channels,samplers=samplers))
doc['buffers'][0]['byteLength']=len(binary)
header=json.dumps(doc,separators=(',',':')).encode()
header+=b' '*(-len(header)%4)
path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(binary),len(header),b'JSON')+header+struct.pack('<I4s',len(binary),b'BIN\0')+binary)
(out/'unit.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False),encoding='utf8')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'goliath.blend'))
