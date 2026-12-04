"""Restore Atlas's collision-checked portal connections to private render scenes."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[2]


def attach_routes(scene,graph):
    coverage=graph.get('source',{}).get('coverage',{})
    if graph.get('modelVersion')!=5 or graph.get('finalizeVersion')!=1 or not graph.get('source',{}).get('geometryUsable'):
        raise ValueError('Atlas collision coverage is incomplete; routes withheld')
    if graph.get('rootPackage')!=scene['source']['root']:
        raise ValueError('Route graph belongs to a different map root')
    if coverage.get('missingStreaming') or coverage.get('blockingErrors') or coverage.get('blockingVolumesExpected')!=coverage.get('blockingVolumesRead'):
        raise ValueError('Atlas streaming/brush coverage is incomplete')
    nodes={n['id']:n for n in scene['nodes']}
    actual={n['id']:n for n in graph['nodes'] if n.get('enabled',True)}
    if nodes.keys()!=actual.keys():raise ValueError('Route graph does not match the portal set')
    for key,node in nodes.items():
        other=actual[key]
        for field in ('position','normal','right','up'):
            if any(not math.isfinite(v) or abs(v-other[field][i])>.002 for i,v in enumerate(node[field])):
                raise ValueError('Route graph portal transform mismatch')
        if any(abs(node[field]-other[field])>.002 for field in ('width','height')):
            raise ValueError('Route graph portal size mismatch')
    edges=[]
    for edge in graph['edges']:
        if edge['kind']!='portal':continue
        if edge['source'] not in nodes or edge['target'] not in nodes:continue
        path=edge.get('path',[])
        if edge['source']==edge['target'] or len(path)!=4 or any(len(p)!=3 or any(not math.isfinite(v) for v in p) for p in path):
            raise ValueError('Malformed portal route')
        # Exactly the overlay drawn by Atlas: approach/aim position to target
        # wall. Preserve direction; omit movement, timing and answer metadata.
        edges.append({'source':edge['source'],'target':edge['target'],'path':path[1:3]})
    return {**scene,'routes':{'version':1,'validation':'asset-collision-proxy','revision':graph['revision'],'edges':edges}}


def main():
    p=argparse.ArgumentParser();p.add_argument('--atlas',type=Path,default=ROOT.parent/'PortalAtlas');p.add_argument('--paks',type=Path,required=True)
    p.add_argument('--scenes',type=Path,default=ROOT/'.local/pipeline/scenes');p.add_argument('--output',type=Path,default=ROOT/'.local/pipeline/scenes-routes');p.add_argument('--maps',nargs='*');a=p.parse_args()
    atlas=a.atlas.resolve();source=a.scenes.resolve();output=a.output.resolve();output.mkdir(parents=True,exist_ok=True)
    versions=json.loads((atlas/'tools/versions.json').read_text(encoding='utf-8'))
    executables=list((a.paks.resolve().parent.parent/'Binaries/Win64').glob('*Shipping.exe'))
    if len(executables)!=1:raise ValueError('Cannot identify the installed game executable')
    with executables[0].open('rb') as stream:build=hashlib.file_digest(stream,'sha256').hexdigest()
    if build!=versions['game_executable_sha256']:raise ValueError('Unrecognized game build; route extraction stopped')
    cache=ROOT/'.local/pipeline/routes';extracted=cache/'extracted';compiled=cache/'compiled';compiled.mkdir(parents=True,exist_ok=True)
    dotnet=atlas/'.tools/dotnet/dotnet.exe';project=ROOT/'pipeline/tools/RouteExport/RouteExport.csproj';dll=project.parent/'bin/Release/net10.0/RouteExport.dll'
    env=dict(os.environ,DOTNET_PROCESSOR_COUNT='2',CUE4PARSE_SKIP_NATIVE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
    with (cache/'build.log').open('w') as log:subprocess.run([str(dotnet),'build',str(project),'-c','Release','-m:2'],cwd=ROOT,env=env,check=True,stdout=log,stderr=log)
    sys.path.insert(0,str(atlas))
    from tools.compile_scene import compile_scene
    index=json.loads((source/'index.json').read_text(encoding='utf-8'));result=[]
    for item in index['maps']:
        scene=json.loads((source/item['file']).read_text(encoding='utf-8'));mid=scene['mapId']
        if a.maps and mid not in a.maps:continue
        feature=scene['source']['feature'];graph_id=mid if mid.startswith('MAP_Simulation_') else feature
        manifest=extracted/(feature+'.json');graphfile=compiled/(graph_id+'.json')
        if not manifest.exists():
            if shutil.disk_usage(output).free<4*1024**3:raise RuntimeError('Insufficient space for route extraction')
            print('Extracting collision geometry:',mid,flush=True)
            with (cache/(feature+'-export.log')).open('w',encoding='utf-8') as log:
                subprocess.run([str(dotnet),str(dll),str(a.paks.resolve()),feature,str(extracted),str(atlas)],cwd=ROOT,env=env,check=True,stdout=log,stderr=log,timeout=1800)
        if not graphfile.exists():
            print('Checking directed connections:',mid,flush=True)
            graph=compile_scene(feature,extracted,compiled,scene['source']['root'],graph_id)
        else:graph=json.loads(graphfile.read_text(encoding='utf-8'))
        updated=attach_routes(scene,graph);payload=json.dumps(updated,separators=(',',':'),allow_nan=False).encode();digest=hashlib.sha256(payload).hexdigest()
        (output/(digest+'.json')).write_bytes(payload)
        result.append({**item,'sha256':digest,'file':digest+'.json','routes':len(updated['routes']['edges'])})
        (output/'progress.json').write_text(json.dumps({'version':1,'maps':result},indent=2))
        print(json.dumps({'map':mid,'walls':len(scene['nodes']),'portalConnections':len(updated['routes']['edges'])}),flush=True)
    if not result:raise ValueError('No matching maps')
    temporary=output/'index.json.tmp';temporary.write_text(json.dumps({'version':1,'maps':result},indent=2));temporary.replace(output/'index.json')


if __name__=='__main__':main()
