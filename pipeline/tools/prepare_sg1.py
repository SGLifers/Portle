"""Build SG1 portal clues from verified installed-map exports, without launching it."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct

try:from .prepare_community import matrix
except ImportError:from prepare_community import matrix

ROOT=Path(__file__).resolve().parents[2]
EXECUTABLE_SHA256='2f41c2a30ba4dec8b287949852782dfb1595fb72c0a7b165162d6ff18b03cd60'


def multiply(a,b):return [[sum(a[i][k]*b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def mesh_faces(content,kind,normal_content):
    nv,ni=struct.unpack_from('<II',content)
    if not nv or not ni or ni%3 or len(content)!=8+nv*12+ni*4:raise ValueError('Invalid SG1 mesh data')
    vertices=list(struct.iter_unpack('<fff',content[8:8+nv*12]));indices=struct.unpack_from('<'+str(ni)+'I',content,8+nv*12)
    if len(normal_content)!=nv*12:raise ValueError('Invalid SG1 mesh normals')
    normals=list(struct.iter_unpack('<fff',normal_content))
    if any(i>=nv for i in indices) or any(not math.isfinite(v) for p in vertices for v in p):raise ValueError('Invalid SG1 mesh coordinates')
    planes={}
    for offset in range(0,ni,3):
        a,b,c=[vertices[i] for i in indices[offset:offset+3]]
        u=[b[i]-a[i] for i in range(3)];v=[c[i]-a[i] for i in range(3)]
        normal=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
        length=math.hypot(*normal)
        if length<1e-6:continue
        axis=max(range(3),key=lambda i:abs(normal[i]))
        if abs(normal[axis])/length<.9999:continue
        # Unreal's triangle winding differs from the conventional cross product.
        # Use the authored tangent-Z normals to identify the physical face.
        authored=[sum(normals[index][i] for index in indices[offset:offset+3])/3 for i in range(3)]
        if any(not math.isfinite(v) for v in authored) or abs(authored[axis])<.99:continue
        sign=1 if authored[axis]>0 else -1;key=(axis,sign,round(a[axis],2))
        plane=planes.setdefault(key,{'area':0,'points':[]});plane['area']+=length/2;plane['points'].extend([a,b,c])
    wanted=[(axis,sign) for axis in range(3) for sign in [-1,1]] if kind=='cube' else [(0,1)]
    if kind not in ('rectangle','circle','cube'):raise ValueError('Unsupported SG1 portal shape')
    faces=[]
    for axis,sign in wanted:
        options=[(key,p) for key,p in planes.items() if key[:2]==(axis,sign)]
        if not options:raise ValueError('Missing authored SG1 portal face')
        key,plane=max(options,key=lambda entry:entry[1]['area'])
        lo=[min(p[i] for p in plane['points'])/100 for i in range(3)];hi=[max(p[i] for p in plane['points'])/100 for i in range(3)]
        right,up=([1,2] if axis==0 else [0,2] if axis==1 else [0,1])
        width=hi[right]-lo[right];height=hi[up]-lo[up]
        coverage=plane['area']/10000/(width*height) if width*height>0 else 0
        if not .65<=coverage<=1.05:raise ValueError('Unsupported irregular SG1 portal face')
        faces.append({'axis':axis,'sign':sign,'rightAxis':right,'upAxis':up,'center':[(lo[i]+hi[i])/2 for i in range(3)],'width':width,'height':height})
    return faces


def build_scene(item,report,meshes,report_sha):
    if report.get('executableSha256')!=EXECUTABLE_SHA256 or report.get('engine')!='GAME_UE4_27':raise ValueError('SG1 export does not match the pinned reader')
    source=next((r for r in report['roster'] if r['id']==item['id']),None)
    if source is None or item['name']!=source['name']+' (SG1)':raise ValueError('SG1 roster identity mismatch')
    packages={p['world']:p for p in report['packages']};todo=[(source['root'],matrix(None))];active={};nodes=[]
    while todo:
        world,transform=todo.pop()
        if world in active:
            if active[world]!=transform:raise ValueError('SG1 level instanced at multiple transforms')
            continue
        if world not in packages:raise ValueError('Missing active SG1 package')
        active[world]=transform
        for child in packages[world]['streaming']:todo.append((child['world'],multiply(transform,matrix(child.get('transform')))))
    for world,level_transform in sorted(active.items()):
        for wall in packages[world]['walls']:
            ancestry=wall['ancestry'];kind=wall['kind']
            expected={'rectangle':'PortalWall','circle':'PortalWall_Circular','cube':'PortalWall_Cube'}.get(kind)
            if expected not in ancestry:raise ValueError('Unverified native SG1 portal ancestry')
            transform=multiply(level_transform,matrix(wall['transform']))
            axes=[[transform[i][j] for i in range(3)] for j in range(3)];lengths=[math.hypot(*axis) for axis in axes]
            if min(lengths)<=1e-9 or any(not math.isfinite(v) for row in transform for v in row):raise ValueError('Invalid SG1 transform')
            for face in meshes[(wall['mesh'],kind)]:
                center=[sum(transform[i][j]*([*face['center'],1][j]) for j in range(4)) for i in range(3)]
                a,r,u=face['axis'],face['rightAxis'],face['upAxis']
                nodes.append({'id':hashlib.sha256((item['id']+':'+wall['name']+':'+str(a)+':'+str(face['sign'])).encode()).hexdigest()[:20],
                              'position':center,'normal':[v/lengths[a]*face['sign'] for v in axes[a]],'right':[v/lengths[r] for v in axes[r]],'up':[v/lengths[u] for v in axes[u]],
                              'width':face['width']*lengths[r],'height':face['height']*lengths[u],'shape':'circle' if kind=='circle' else 'rectangle'})
    if len(nodes)<9 or len({n['id'] for n in nodes})!=len(nodes):raise ValueError('Insufficient or duplicate SG1 portal surfaces')
    return {'format':'portle-render-scene','version':1,'mapId':item['id'],'nodes':nodes,
            'source':{'kind':'sg1-installed-map','root':source['root'],'executableSha256':EXECUTABLE_SHA256,'exportSha256':report_sha},
            'routes':{'version':1,'validation':'withheld-incomplete-collision','edges':[],
                      'reason':'SG1 portal geometry is verified, but its environment collision and travel connections have not been validated.'}}


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--exports',type=Path,default=ROOT/'.local/pipeline/sg1');parser.add_argument('--scenes',type=Path,default=ROOT/'.local/pipeline/scenes-routes');args=parser.parse_args()
    raw=(args.exports/'maps.json').read_bytes();report=json.loads(raw)
    roster=[m for m in json.loads((ROOT/'portle/map_names.json').read_text())['maps'] if m.get('category')=='SG1']
    if {m['id'] for m in roster}!={r['id'] for r in report['roster']}:raise ValueError('SG1 answers must match installed playable roster')
    meshes={}
    mesh_hashes={}
    for package in report['packages']:
        for wall in package['walls']:
            key=(wall['mesh'],wall['kind'])
            if key not in meshes:
                content=(args.exports/'meshes'/(wall['mesh']+'.bin')).read_bytes();normals=(args.exports/'meshes'/(wall['mesh']+'.normals.bin')).read_bytes()
                meshes[key]=mesh_faces(content,wall['kind'],normals);mesh_hashes[wall['mesh']]=hashlib.sha256(content+normals).hexdigest()
    digest=hashlib.sha256(raw+json.dumps(mesh_hashes,sort_keys=True).encode()).hexdigest()
    index=json.loads((args.scenes/'index.json').read_text());result=[m for m in index['maps'] if not m['mapId'].startswith('MAP_SG1_')]
    for item in roster:
        scene=build_scene(item,report,meshes,digest);payload=json.dumps(scene,separators=(',',':'),allow_nan=False).encode();sha=hashlib.sha256(payload).hexdigest();file=sha+'.json';(args.scenes/file).write_bytes(payload)
        result.append({'mapId':item['id'],'name':item['name'],'sha256':sha,'file':file,'walls':len(scene['nodes']),'routes':0,'routeValidation':scene['routes']['validation']})
        print(json.dumps({'map':item['name'],'portals':len(scene['nodes']),'routes':'withheld pending SG1 collision verification'}),flush=True)
    tmp=args.scenes/'index.json.tmp';tmp.write_text(json.dumps({'version':1,'maps':result},indent=2));tmp.replace(args.scenes/'index.json')


if __name__=='__main__':main()
