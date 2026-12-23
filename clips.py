"""Group rigid animation channels from Blender and start each clip at zero seconds."""
import struct, json, sys
from pathlib import Path

def clips(folder):
    path=folder/'model.glb'
    data=path.read_bytes()
    length=struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+length])
    binary=bytearray(data[20+length:])
    channels=[]
    samplers=[]
    for anim in doc['animations']:
        for channel in anim['channels']:
            sampler=anim['samplers'][channel['sampler']]
            channel['sampler']=len(samplers)
            samplers.append(sampler)
            channels.append(channel)
    for index in {s['input'] for s in samplers}:
        a=doc['accessors'][index]
        view=doc['bufferViews'][a['bufferView']]
        offset=8+view.get('byteOffset',0)+a.get('byteOffset',0)
        assert a['componentType']==5126 and a['count']==37
        for i in range(37):
            struct.pack_into('<f',binary,offset+4*i,i/30)
        a['min']=[0]
        a['max']=[struct.unpack_from('<f',binary,offset+144)[0]]
    for name,with_root in [('model',True),('cycle',False)]:
        group={'name':'Walk' if with_root else 'Walk In Place','channels':[],'samplers':[]}
        for c,s in zip(channels,samplers):
            if not with_root and doc['nodes'][c['target']['node']]['name']=='MotionRoot':continue
            group['channels'].append(dict(c,sampler=len(group['samplers'])))
            group['samplers'].append(s)
        doc['animations']=[group]
        header=json.dumps(doc,separators=(',',':')).encode()
        header+=b' '*(-len(header)%4)
        (folder/(name+'.glb')).write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(header)+len(binary),len(header),b'JSON')+header+binary)

if __name__=='__main__':
    clips(Path(sys.argv[-1]))
