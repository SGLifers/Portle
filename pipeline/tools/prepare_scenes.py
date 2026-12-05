"""Prepare portal-only inputs from real Atlas exports; never launch the game."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parents[2]

def matrix(t):
    import numpy as np
    t=t or {};q=t.get('Rotation',{});x,y,z,w=[q.get(k,1 if k=='W' else 0) for k in ('X','Y','Z','W')]
    norm=math.sqrt(x*x+y*y+z*z+w*w);x,y,z,w=[v/norm for v in (x,y,z,w)]
    r=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
    m=np.eye(4);m[:3,:3]=r@np.diag([t.get('Scale3D',{}).get(k,1) for k in ('X','Y','Z')]);m[:3,3]=[t.get('Translation',{}).get(k,0)/100 for k in ('X','Y','Z')]
    return m

def scene(report,map_info):
    import numpy as np
    packages={p['world']:p for p in report['packages']}
    feature=report['feature'];mid=map_info['id']
    roots=[w for w in packages if w.startswith('/'+feature+'/') and '/_Generated_/' not in w and '/Sublevels/' not in w]
    if mid.startswith('MAP_Simulation_'):root='/MAP_Simulation/Simulation'+mid.split('_')[-1]+'/Simulation'+mid.split('_')[-1]+'_Main'
    else:
        mains=[w for w in roots if 'main' in w.rsplit('/',1)[-1].lower()]
        instances=sorted((w for w in roots if w.rsplit('/',1)[-1].startswith('LI_')),reverse=True)
        root=min(mains,key=lambda w:(w.count('/'),len(w))) if mains else instances[0] if instances else min(packages,key=lambda w:(w.count('/'),len(w)))
    if root not in packages:raise ValueError('Missing map root: '+mid)
    active={root:np.eye(4)};todo=[root]
    while todo:
        world=todo.pop()
        for dest in packages[world]['streaming']:
            if dest not in packages:raise ValueError('Missing streamed package')
            if dest not in active:
                active[dest]=active[world]@matrix(packages[world].get('levelTransforms',{}).get(dest));todo.append(dest)
    for world in packages:
        base=world.split('/_Generated_/')[0]
        if '/_Generated_/' in world and base in active:active.setdefault(world,active[base])
    nodes=[]
    for world in sorted(active):
        for wall in sorted(packages[world]['walls'],key=lambda w:w['name']):
            props=wall['properties']
            if props.get('bValidForPlayer',True) is False:continue
            if wall['component'] is None or not all(k in props for k in ('WallOrigin','WallScale')):raise ValueError('Unresolved portal wall')
            t=matrix(wall['transform']);basis=active[world][:3,:3]@t[:3,:3]
            dirs=[basis[:,i]/np.linalg.norm(basis[:,i]) for i in range(3)]
            position=active[world]@np.array([props['WallOrigin'][k]/100 for k in ('X','Y','Z')]+[1])
            width=2*abs(props['WallScale']['Y'])/100*np.linalg.norm(active[world][:3,1]);height=2*abs(props['WallScale']['Z'])/100*np.linalg.norm(active[world][:3,2])
            node={'id':hashlib.sha256(wall['name'].encode()).hexdigest()[:20],'position':position[:3].tolist(),'normal':dirs[0].tolist(),'right':dirs[1].tolist(),'up':dirs[2].tolist(),'width':width,'height':height,'shape':'circle' if 'Circular' in wall['type'] else 'rectangle'}
            if width<=0 or height<=0 or not all(math.isfinite(v) for k in ('position','normal','right','up') for v in node[k]):raise ValueError('Invalid portal geometry')
            nodes.append(node)
    if len(nodes)<6:raise ValueError('Insufficient real portal walls')
    return {'format':'portle-render-scene','version':1,'mapId':mid,'nodes':nodes,'source':{'feature':feature,'root':root,'exportSha256':hashlib.sha256(json.dumps(report,sort_keys=True).encode()).hexdigest()}}

def main():
    p=argparse.ArgumentParser();p.add_argument('--atlas',type=Path,default=ROOT.parent/'PortalAtlas');p.add_argument('--paks',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    atlas=a.atlas.resolve();output=a.output.resolve();output.mkdir(parents=True,exist_ok=True)
    roster=[m for m in json.loads((ROOT/'portle/map_names.json').read_text())['maps'] if m.get('category') not in ('Community','SG1')]
    def feature(mid):return 'MAP_Biome6' if mid=='MAP_Outskirts' else 'MAP_Simulation' if mid.startswith('MAP_Simulation_') else mid
    features=sorted({feature(m['id']) for m in roster})
    dotnet=atlas/'.tools/dotnet/dotnet.exe';project=ROOT/'pipeline/tools/WallExport/WallExport.csproj'
    dll=project.parent/'bin/Release/net10.0/WallExport.dll'
    env=dict(os.environ,DOTNET_PROCESSOR_COUNT='2',CUE4PARSE_SKIP_NATIVE='1')
    subprocess.run([str(dotnet),'build',str(project),'-c','Release','-m:2'],cwd=atlas,env=env,check=True)
    raw=output/'raw';raw.mkdir(exist_ok=True)
    def extract(mid):
        path=raw/(mid+'.json')
        if not path.exists():
            with (raw/(mid+'.log')).open('w',encoding='utf-8') as log:
                subprocess.run([str(dotnet),str(dll),str(a.paks),mid,str(path)],cwd=atlas,env=env,check=True,stdout=log,stderr=log,timeout=1200)
        report=json.loads(path.read_text(encoding='utf-8'))
        if report['errors']:raise ValueError('Incomplete extraction: '+mid)
        print('Extracted',mid,flush=True)
        return mid,report
    with ThreadPoolExecutor(max_workers=2) as pool:reports=dict(pool.map(extract,features))
    index=[]
    for m in roster:
        data=scene(reports[feature(m['id'])],m);payload=json.dumps(data,separators=(',',':')).encode();digest=hashlib.sha256(payload).hexdigest()
        (output/(digest+'.json')).write_bytes(payload);index.append({'mapId':m['id'],'name':m['name'],'sha256':digest,'file':digest+'.json','walls':len(data['nodes'])})
        print(m['name'],len(data['nodes']),flush=True)
    (output/'index.json').write_text(json.dumps({'version':1,'maps':index},indent=2),encoding='utf-8')

if __name__=='__main__':main()
