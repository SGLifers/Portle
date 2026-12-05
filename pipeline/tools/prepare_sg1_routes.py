"""Infer SG1 static aim rays from pinned, locally extracted collision proxies.

This is an offline approximation, not authored portal pairings or validated
player travel. Always-loaded levels, reference-pose physics bodies and native
collision profiles are included. Runtime animation, scripts and optional mode
levels are outside the model. Assets and output must remain private.
"""
import argparse
import collections
import hashlib
import json
import math
from pathlib import Path
import sys


def unreal_tuple(text):
    """Parse Unreal INI tuples without evaluating source text."""
    text=text.strip()
    if not text.startswith('('):return text.strip('"')
    if not text.endswith(')'):raise ValueError('Invalid collision tuple')
    parts=[];start=0;depth=0;quoted=False;escaped=False
    inner=text[1:-1]
    for i,char in enumerate(inner):
        if escaped:escaped=False;continue
        if char=='\\' and quoted:escaped=True;continue
        if char=='"':quoted=not quoted
        if not quoted:
            if char=='(':depth+=1
            elif char==')':depth-=1
            elif char==',' and depth==0:parts.append(inner[start:i].strip());start=i+1
        if depth<0:raise ValueError('Invalid collision tuple nesting')
    if quoted or depth:raise ValueError('Unclosed collision tuple')
    parts.append(inner[start:].strip());parts=[p for p in parts if p]
    if all(p.startswith('(') for p in parts):return [unreal_tuple(p) for p in parts]
    result={}
    for part in parts:
        key,sep,value=part.partition('=')
        if not sep:raise ValueError('Missing collision tuple key')
        result[key]=unreal_tuple(value)
    return result


class CollisionProfiles:
    def __init__(self,sections):
        self.profiles={};self.channels={};self.redirects={}
        allowed=['Engine/Config/BaseEngine.ini','PortalWars/Config/DefaultEngine.ini']
        if {s['path'] for s in sections}!=set(allowed):raise ValueError('Unexpected SG1 collision config sources')
        for path in allowed:
            section=next(s for s in sections if s['path']==path)
            for line in section['lines']:
                key,sep,value=line.partition('=')
                if not sep or key.startswith(';'):continue
                op=key[0] if key[0] in '+-!' else ''
                key=key.lstrip('+-!')
                if key not in ('Profiles','EditProfiles','DefaultChannelResponses','ProfileRedirects'):continue
                if op=='!':
                    if key=='Profiles':self.profiles.clear()
                    else:raise ValueError('Unsupported collision config clear')
                    continue
                row=unreal_tuple(value)
                if op=='-':
                    if key=='Profiles':self.profiles.pop(row['Name'],None)
                    continue
                if key=='DefaultChannelResponses':self.channels[row['Name']]=row
                elif key=='ProfileRedirects':self.redirects[row['OldName']]=row['NewName']
                elif key=='Profiles':self.profiles[row['Name']]=row
                else:
                    profile=self.profiles.get(row['Name'])
                    if profile is None:raise ValueError('Edit of missing collision profile')
                    responses={r['Channel']:r for r in profile.get('CustomResponses',[])}
                    responses.update({r['Channel']:r for r in row.get('CustomResponses',[])})
                    profile['CustomResponses']=list(responses.values())
        channel=self.channels.get('PortalLauncher',{})
        if channel.get('Channel')!='ECC_GameTraceChannel12' or channel.get('bTraceType')!='True':raise ValueError('Unverified SG1 portal trace channel')

    def blocks(self,component,body,channel):
        if component.get('actorCollision') is False or component.get('editorOnly'):return False
        default=(body or {}).get('Properties',{}).get('DefaultInstance') or {}
        override=component.get('collision') or {}
        profile=override.get('CollisionProfileName',default.get('CollisionProfileName',''))
        profile=self.redirects.get(profile,profile)
        named=self.profiles.get(profile,{})
        # A changed named profile replaces the mesh default. Custom retains the
        # default body's serialized fields, with component overrides on top.
        state={**(default if profile in ('','Custom',default.get('CollisionProfileName')) else {}),**override}
        enabled=str(state.get('CollisionEnabled',named.get('CollisionEnabled',''))).split('::')[-1]
        if enabled in ('NoCollision','PhysicsOnly','0','2'):return False
        response=self.channels.get(channel,{}).get('DefaultResponse','ECR_Block')
        for row in named.get('CustomResponses',[]):
            if row['Channel']==channel:response=row['Response']
        for source in ([default] if profile in ('','Custom',default.get('CollisionProfileName')) else [])+[override]:
            for row in (source.get('CollisionResponses') or {}).get('ResponseArray',[]):
                if row['Channel']==channel:response=row.get('Response','ECR_Block')
        return str(response).split('::')[-1] not in ('ECR_Ignore','ECR_Overlap','Ignore','Overlap','0','1')


def infer_edges(nodes,faceowners,shot_hit,pawn_hit):
    """Keep the exact tested eye-to-wall segment, never a guessed center link."""
    edges=[];counts=collections.Counter()
    for source in nodes:
        center=source['position'];normal=source['normal'];eye=[v+normal[i]*1.1 for i,v in enumerate(center)]
        floor=pawn_hit(eye,[eye[0],eye[1],eye[2]-4],ignore=[faceowners[source['id']]])
        if floor is not None and abs(floor[2][2])>.65:eye=[floor[1][0],floor[1][1],floor[1][2]+1.7]
        for target in nodes:
            if source is target:continue
            end=target['position'];distance=math.dist(end,eye)
            if distance<1 or target['width']<.9 or target['height']<1.8:continue
            if sum((eye[i]-end[i])*target['normal'][i] for i in range(3))/distance<=.035 or sum((end[i]-center[i])*normal[i] for i in range(3))<=.035:continue
            counts['tested']+=1
            if shot_hit(eye,end,ignore=[faceowners[source['id']],faceowners[target['id']]]) is not None:
                counts['blocked']+=1;continue
            edges.append({'source':source['id'],'target':target['id'],'sourceSide':1,'path':[list(eye),list(end)]})
    return sorted(edges,key=lambda e:(e['source'],e['target'])),dict(counts)


def compile_routes(scene,report,export_path,atlas):
    sys.path.insert(0,str(atlas.resolve()))
    import numpy as np
    from server.geometry import InstanceBVH,transform
    from tools.collision import simple_collision,box,BOX_INDICES
    from tools.compile_scene import load_mesh
    from prepare_sg1 import EXECUTABLE_SHA256
    raw=export_path.read_bytes();data=json.loads(raw)
    config_path=export_path.parent/'config.json';config_raw=config_path.read_bytes()
    profiles=CollisionProfiles(json.loads(config_raw))
    if data.get('version')!=3 or data.get('engine')!='GAME_UE4_27' or data.get('executableSha256')!=EXECUTABLE_SHA256 or data.get('errors') or data.get('mapId')!=scene['mapId'] or data.get('root')!=scene['source']['root']:raise ValueError('Unverified SG1 collision export')
    # Verify the immutable portal geometry against its original native export.
    from prepare_sg1 import build_scene,mesh_faces
    meshes={};mesh_hashes={}
    for package in report['packages']:
        for wall in package['walls']:
            key=(wall['mesh'],wall['kind'])
            if key not in meshes:
                meshroot=export_path.parent.parent/'meshes'
                content=(meshroot/(wall['mesh']+'.bin')).read_bytes();normals=(meshroot/(wall['mesh']+'.normals.bin')).read_bytes()
                meshes[key]=mesh_faces(content,wall['kind'],normals);mesh_hashes[wall['mesh']]=hashlib.sha256(content+normals).hexdigest()
    digest=hashlib.sha256((export_path.parent.parent/'maps.json').read_bytes()+json.dumps(mesh_hashes,sort_keys=True).encode()).hexdigest()
    item=next(m for m in report['roster'] if m['id']==scene['mapId'])
    original=build_scene({'id':item['id'],'name':item['name']+' (SG1)'},report,meshes,digest)
    if original['nodes']!=scene['nodes'] or original['source']['exportSha256']!=scene['source']['exportSha256']:raise ValueError('SG1 portal geometry no longer matches the native export')
    if any(d.get('level') in ('Error','Fatal') for d in data.get('diagnostics',[])):raise ValueError('Native collision reader reported errors')
    if any(p['type'].find('ProceduralMesh')>=0 for w in data['coverage'] for p in w.get('unsupportedPrimitives',[])):raise ValueError('Unsupported procedural collision')
    # Never silently omit a streaming dependency or apply unrelated transforms.
    packages={p['world']:p for p in report['packages']};levels={data['root']:np.eye(4)};todo=[data['root']]
    while todo:
        world=todo.pop()
        for child in packages[world]['streaming']:
            m=levels[world]@transform(child.get('transform'));key=child['world']
            if key in levels:
                if not np.allclose(levels[key],m):raise ValueError('Instanced SG1 level')
            else:levels[key]=m;todo.append(key)
    if set(levels)!=set(data['packages']) or set(levels)!={w['world'] for w in data['coverage']}:raise ValueError('Incomplete SG1 level collision coverage')
    shapes={};shot=[];pawn=[];owners={};metrics=collections.Counter();meshmeta={m['id']:m for m in data['meshes']};meshdir=export_path.parent/'meshes';hashes={}
    def add(row,key,vertices,indices,body=None,matrix=None):
        if len(vertices)==0 or len(indices)==0:return
        if not np.isfinite(vertices).all() or indices.max()>=len(vertices):raise ValueError('Invalid collision proxy geometry '+str(key))
        shapes.setdefault(key,(vertices,indices))
        entry={'id':len(owners),'mesh':key,'matrix':matrix if matrix is not None else levels[row['world']]@transform(row.get('transform'))}
        owners[entry['id']]=row['name']
        if profiles.blocks(row,body,'PortalLauncher'):shot.append(entry)
        if profiles.blocks(row,body,'Pawn'):pawn.append(entry)
        metrics['instances']+=1
        return entry['id']
    portal_owners={}
    for row in data['components']:
        row=dict(row);row.setdefault('world',row.get('package'))
        if row.get('collisionEnabled') is not None:row['collision']=row['collisionEnabled'] if isinstance(row['collisionEnabled'],dict) else {'CollisionEnabled':row['collisionEnabled']}
        meta=meshmeta[row['mesh']];file=meshdir/(row['mesh']+'.bin')
        if row['mesh'] not in hashes:hashes[row['mesh']]=hashlib.sha256(file.read_bytes()).hexdigest()
        key=row['mesh']
        body=meta.get('body');override=row.get('deformed')
        if override:body=override['body'];key=row['name']+':deformed'
        if key not in shapes:
            vertices,indices=load_mesh(file)
            render_vertices,render_indices=vertices,indices
            vertices,indices,kind=simple_collision({'body':body},vertices,indices)
            if not np.isfinite(vertices).all() or kind=='render-proxy' and meta.get('lod')!=meta.get('lodForCollision'):
                # Missing collision LODs or non-finite cooked convex data use a
                # conservative box around readable render geometry. Record this
                # approximation, and never silently omit the collider.
                if not len(render_vertices) or not np.isfinite(render_vertices).all():raise ValueError('Unreadable collision and render geometry')
                vertices,indices=box(render_vertices.min(axis=0),render_vertices.max(axis=0)),BOX_INDICES
                kind='conservative-render-bounds-proxy'
            shapes[key]=(vertices,indices);metrics[kind]+=1
        vertices,indices=shapes[key]
        m=levels[row['world']]@transform(row.get('transform'))
        instances=row.get('instances')
        if instances is None:
            owner=add(row,key,vertices,indices,body,m)
            if row.get('portalRoot'):portal_owners[row['actor']]=owner
        else:
            for i,instance in enumerate(instances):
                local=transform(instance['TransformData'])
                add({**row,'name':row['name']+':'+str(i)},key,vertices,indices,body,m@local)
    empty_v=np.empty((0,3));empty_i=np.empty((0,3),dtype=np.uint32)
    for row in data['blockingVolumes']:
        if row.get('empty'):continue
        v,i,kind=simple_collision({'body':row['body']},empty_v,empty_i)
        if not len(v):raise ValueError('Brush has no usable collision')
        add(row,row['name'],v,i,row['body']);metrics[kind]+=1
    visual={'DrawSphereComponent','ParticleSystemComponent','NiagaraComponent','SplineComponent','ArrowComponent','BillboardComponent'}
    for coverage in data['coverage']:
        for row in coverage['otherPrimitives']:
            row={**row,'world':coverage['world']};kind=row['type']
            # Native engine preview shapes and spawn markers are not placed map
            # blockers. Hidden-in-game alone is never an exclusion criterion.
            if kind in visual or row['actorType'] in ('BoxReflectionCapture','PortalWarsTeamStart'):
                metrics['excluded-engine-visual-or-spawn']+=1;continue
            if not profiles.blocks(row,None,'PortalLauncher') and not profiles.blocks(row,None,'Pawn'):
                metrics['excluded-query-profile']+=1;continue
            if kind=='SkeletalMeshComponent':
                sk=row.get('skeletal') or {}
                if not sk.get('assigned'):metrics['unassigned-runtime-skeletal']+=1;continue
                if sk.get('perPoly'):raise ValueError('Unsupported skeletal per-poly collision')
                bones={};bone_list=sk['bones']
                for b in bone_list:
                    bones[b['name']]=(np.eye(4) if b['parent']<0 else bones[bone_list[b['parent']]['name']])@transform(b['transform'])
                for n,b in enumerate(sk.get('bodies') or []):
                    v,i,proxy=simple_collision({'body':b['body']},empty_v,empty_i)
                    m=levels[row['world']]@transform(row['transform'])@bones[b['bone']]
                    add(row,row['name']+':bone:'+str(n),v,i,b['body'],m);metrics['reference-pose-'+proxy]+=1
                continue
            if kind=='BoxComponent':extent=np.array([row['boxExtent'][k] for k in 'XYZ'])/100
            elif kind in ('SphereComponent','CapsuleComponent'):
                radius=row['sphereRadius'] if kind=='SphereComponent' else row['capsuleRadius'];extent=np.array([radius,radius,radius if kind=='SphereComponent' else row['capsuleHalfHeight']])/100
            else:raise ValueError('Unsupported collidable primitive '+kind)
            add(row,row['name'],box(-extent,extent),BOX_INDICES);metrics['simple-bounds-proxy']+=1
    # Map each immutable portal face back to its exact native root component.
    faceowners={}
    for world in levels:
        for wall in packages[world]['walls']:
            owner=portal_owners.get(wall['name'])
            if owner is None:raise ValueError('Missing SG1 portal collision owner')
            for axis in range(3):
                for sign in (-1,1):
                    key=hashlib.sha256((scene['mapId']+':'+wall['name']+':'+str(axis)+':'+str(sign)).encode()).hexdigest()[:20]
                    faceowners[key]=owner
    nodes=scene['nodes']
    if any(n['id'] not in faceowners for n in nodes):raise ValueError('Unmatched SG1 portal face')
    used={entry['mesh'] for entry in shot+pawn};shapes={k:v for k,v in shapes.items() if k in used}
    shot_bvh=InstanceBVH(shapes,shot);pawn_bvh=InstanceBVH(shapes,pawn)
    edges,counts=infer_edges(nodes,faceowners,shot_bvh.hit,pawn_bvh.hit)
    digest=hashlib.sha256(raw+config_raw+json.dumps(hashes,sort_keys=True).encode()).hexdigest()
    scene['source']['collisionExportSha256']=digest
    scene['routes']={'version':1,'validation':'asset-collision-proxy','model':'sg1-static-aim-v1','collisionExportSha256':digest,
        'scope':'always-loaded base-map collision proxies; reference-pose skeletal bodies; no runtime animation, script or optional mode validation',
        'sampling':'one front-side eye per source face; one target face center; portal-launcher query channel; source and target root components excluded',
        'coverage':dict(metrics),'checks':dict(counts),'edges':edges}
    return scene


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--atlas',type=Path,default=Path('../PortalAtlas'));parser.add_argument('--scenes',type=Path,default=Path('.local/pipeline/scenes-routes'));parser.add_argument('--exports',type=Path,default=Path('.local/pipeline/sg1'));parser.add_argument('--map');args=parser.parse_args()
    index_path=args.scenes/'index.json';index=json.loads(index_path.read_text());report=json.loads((args.exports/'maps.json').read_text())
    for item in index['maps']:
        if not item['mapId'].startswith('MAP_SG1_') or args.map and args.map!=item['mapId']:continue
        scene=json.loads((args.scenes/item['file']).read_text());scene=compile_routes(scene,report,args.exports/'collision'/(item['mapId']+'.json'),args.atlas)
        payload=json.dumps(scene,separators=(',',':'),allow_nan=False).encode();sha=hashlib.sha256(payload).hexdigest();(args.scenes/(sha+'.json')).write_bytes(payload)
        item.update(sha256=sha,file=sha+'.json',routes=len(scene['routes']['edges']),routeValidation=scene['routes']['validation'])
        temp=index_path.with_suffix('.json.tmp');temp.write_text(json.dumps(index,indent=2));temp.replace(index_path)
        print(json.dumps({'map':item['name'],'walls':item['walls'],'rays':item['routes'],'checks':scene['routes']['checks']}),flush=True)


if __name__=='__main__':main()
