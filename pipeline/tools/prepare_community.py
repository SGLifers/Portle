"""Read cached Community saves and real portal mesh bounds without changing the game."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sys
import subprocess
import zipfile

ROOT=Path(__file__).resolve().parents[2]


def normalized(text):return re.sub('[^a-z0-9]','',text.casefold())


def saved_transform(value):
    return {target:{k.upper():v for k,v in value.get(source,{}).items()} for source,target in [('translation','Translation'),('rotation','Rotation'),('scale3D','Scale3D')]}


def matrix(value):
    value=value or {};q=value.get('Rotation',{});x,y,z,w=[q.get(k,1 if k=='W' else 0) for k in 'XYZW']
    length=math.sqrt(x*x+y*y+z*z+w*w)
    if not math.isfinite(length) or length<1e-9:raise ValueError('Invalid saved quaternion')
    x,y,z,w=[v/length for v in (x,y,z,w)]
    rows=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
          [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
          [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]
    return [[rows[i][j]*value.get('Scale3D',{}).get('XYZ'[j],1) for j in range(3)]+[value.get('Translation',{}).get('XYZ'[i],0)/100] for i in range(3)]+[[0,0,0,1]]


def build_scene(item,info,world,prototypes,mesh_bounds,archive_sha,prototype_sha):
    if normalized(info.get('author',''))!=normalized(item['creator']):raise ValueError('Community map creator mismatch')
    if normalized(info.get('name','')) not in {normalized(n) for n in [item['name'],*item.get('aliases',[])]}:raise ValueError('Community map name mismatch')
    nodes=[]
    for i,actor in enumerate(world['contents']['customActors']):
        prototype=prototypes.get(actor['descriptorAssetId'])
        if prototype is None or 'error' in prototype:raise ValueError('Unresolved Community actor descriptor')
        ancestry=prototype.get('ancestry',[])
        if not any(name.startswith('GF1047PortalWall') for name in ancestry):continue
        if not prototype.get('mesh'):raise ValueError('Portal has no resolved mesh')
        props=actor.get('properties',{})
        if props.get('bValidForPlayer',True) is False:continue
        if any(k in props for k in ('WallScale','WallOrigin')):raise ValueError('Unsupported explicit portal construction override')
        a=matrix(saved_transform(actor['transform']));b=matrix(prototype.get('transform'))
        transform=[[sum(a[i][k]*b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
        lo,hi=mesh_bounds[prototype['mesh']]
        local=[float(hi[0]),float((lo[1]+hi[1])/2),float((lo[2]+hi[2])/2),1]
        center=[sum(row[k]*local[k] for k in range(4)) for row in transform]
        axes=[[transform[i][k] for i in range(3)] for k in range(3)];lengths=[math.sqrt(sum(v*v for v in axis)) for axis in axes]
        width=float((hi[1]-lo[1])*lengths[1]);height=float((hi[2]-lo[2])*lengths[2])
        if min(lengths)<=0 or width<=0 or height<=0 or not all(math.isfinite(v) for row in transform for v in row):raise ValueError('Invalid Community portal transform')
        node={'id':hashlib.sha256((item['id']+':'+str(i)).encode()).hexdigest()[:20],
              'position':center[:3],'normal':[v/lengths[0] for v in axes[0]],'right':[v/lengths[1] for v in axes[1]],'up':[v/lengths[2] for v in axes[2]],
              'width':width,'height':height,'shape':'circle' if any('PortalWall_Circular' in n for n in ancestry) else 'rectangle'}
        nodes.append(node)
    if len(nodes)<6:raise ValueError('Community map needs at least six resolved portal walls')
    return {'format':'portle-render-scene','version':1,'mapId':item['id'],'nodes':nodes,
            'source':{'kind':'community-map-save','root':item['id'],'creator':info['author'],'saveSha256':archive_sha,'prototypeSha256':prototype_sha,
                      'worldSha256':hashlib.sha256(json.dumps(world,sort_keys=True).encode()).hexdigest()},
            'routes':{'version':1,'validation':'withheld-incomplete-collision','edges':[],
                      'reason':'Saved Lab actors use runtime construction and collision overrides; a complete checked collision graph is not available.'}}


def export_prototypes(args,roster):
    if args.paks is None:raise ValueError('Provide --paks to extract Community portal prototypes')
    atlas=args.atlas.resolve();paks=args.paks.resolve();versions=json.loads((atlas/'tools/versions.json').read_text())
    executables=list((paks.parent.parent/'Binaries/Win64').glob('*Shipping.exe'))
    if len(executables)!=1:raise ValueError('Cannot identify installed game executable')
    with executables[0].open('rb') as stream:digest=hashlib.file_digest(stream,'sha256').hexdigest()
    if digest!=versions['game_executable_sha256']:raise ValueError('Game build does not match the pinned reader')
    args.prototypes.mkdir(parents=True,exist_ok=True)
    dotnet=atlas/'.tools/dotnet/dotnet.exe';project=ROOT/'pipeline/tools/RouteExport/RouteExport.csproj';dll=project.parent/'bin/Release/net10.0/RouteExport.dll'
    env=dict(os.environ,DOTNET_PROCESSOR_COUNT='2',CUE4PARSE_SKIP_NATIVE='1')
    with (args.prototypes/'export.log').open('w',encoding='utf-8') as log:
        subprocess.run([str(dotnet),'build',str(project),'-c','Release','-m:2'],cwd=ROOT,env=env,check=True,stdout=log,stderr=log)
        subprocess.run([str(dotnet),str(dll),str(paks),'--descriptors',str(args.prototypes),str(atlas)],cwd=ROOT,env=env,check=True,stdout=log,stderr=log)
        ids=set()
        for item in roster:
            if item.get('category')!='Community' or not item.get('automatedClues',True):continue
            matches=list(args.maps.glob(item['shareCode'].lower()+'_*.bin'))
            if len(matches)!=1:raise ValueError('Unique cached Community save required')
            with zipfile.ZipFile(matches[0]) as archive:
                if archive.getinfo('World.cf1047').file_size>64*1024*1024:raise ValueError('Oversized Community save')
                ids.update(a['descriptorAssetId'] for a in json.loads(archive.read('World.cf1047'))['contents']['customActors'])
        paths=[p for p in json.loads((args.prototypes/'descriptors.json').read_text()) if Path(p).stem in ids]
        if {Path(p).stem for p in paths}!=ids:raise ValueError('Some saved actor descriptors cannot be resolved')
        selected=args.prototypes/'selected-descriptors.json';selected.write_text(json.dumps(paths))
        subprocess.run([str(dotnet),str(dll),str(paks),'--community-prototypes='+str(selected),str(args.prototypes),str(atlas)],cwd=ROOT,env=env,check=True,stdout=log,stderr=log)


def main():
    p=argparse.ArgumentParser();p.add_argument('--maps',type=Path,default=Path(os.getenv('LOCALAPPDATA',str(Path.home()/'AppData/Local')))/'PortalWars2/Saved/Cloud/CloudSave/MapCreator')
    p.add_argument('--prototypes',type=Path,default=ROOT/'.local/pipeline/community/prototypes');p.add_argument('--scenes',type=Path,default=ROOT/'.local/pipeline/scenes-routes');p.add_argument('--atlas',type=Path,default=ROOT.parent/'PortalAtlas')
    p.add_argument('--paks',type=Path);p.add_argument('--refresh-prototypes',action='store_true');a=p.parse_args()
    roster=json.loads((ROOT/'portle/map_names.json').read_text())['maps']
    if a.refresh_prototypes or not (a.prototypes/'prototypes.json').exists():export_prototypes(a,roster)
    sys.path.insert(0,str(a.atlas.resolve()))
    from tools.compile_scene import load_mesh
    prototype_bytes=(a.prototypes/'prototypes.json').read_bytes();data=json.loads(prototype_bytes);prototypes={r['id']:r for r in data['rows']}
    bounds={}
    for row in prototypes.values():
        mid=row.get('mesh')
        if mid and any(n.startswith('GF1047PortalWall') for n in row.get('ancestry',[])) and mid not in bounds:
            vertices,_=load_mesh(a.prototypes/'meshes'/(mid+'.bin'));bounds[mid]=(vertices.min(axis=0),vertices.max(axis=0))
    index=json.loads((a.scenes/'index.json').read_text())
    community_ids={m['id'] for m in roster if m.get('category')=='Community'};result=[m for m in index['maps'] if m['mapId'] not in community_ids]
    for item in roster:
        if item.get('category')!='Community' or not item.get('automatedClues',True):continue
        matches=list(a.maps.glob(item['shareCode'].lower()+'_*.bin'))
        if len(matches)!=1:raise ValueError('A unique cached save is required for '+item['name'])
        path=matches[0];raw=path.read_bytes()
        with zipfile.ZipFile(path) as archive:
            if any(archive.getinfo(k).file_size>64*1024*1024 for k in ('info.json','World.cf1047')):raise ValueError('Oversized Community save')
            info=json.loads(archive.read('info.json'));world=json.loads(archive.read('World.cf1047'))
        scene=build_scene(item,info,world,prototypes,bounds,hashlib.sha256(raw).hexdigest(),hashlib.sha256(prototype_bytes).hexdigest())
        payload=json.dumps(scene,separators=(',',':'),allow_nan=False).encode();digest=hashlib.sha256(payload).hexdigest();file=digest+'.json';(a.scenes/file).write_bytes(payload)
        result.append({'mapId':item['id'],'name':item['name'],'sha256':digest,'file':file,'walls':len(scene['nodes']),'routes':0,'routeValidation':scene['routes']['validation']})
        print(json.dumps({'map':item['name'],'portals':len(scene['nodes']),'routes':'withheld pending collision verification'}),flush=True)
    temporary=a.scenes/'index.json.tmp';temporary.write_text(json.dumps({'version':1,'maps':result},indent=2));temporary.replace(a.scenes/'index.json')
    print('Complete render source maps:',len(result))


if __name__=='__main__':main()
