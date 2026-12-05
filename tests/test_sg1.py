from copy import deepcopy
import math
import struct
import unittest
from portle.catalog import Catalog
from portle.bot import map_category
from pipeline.tools.prepare_sg1 import build_scene,mesh_faces,EXECUTABLE_SHA256


def cube_mesh():
    vertices=[];normals=[];indices=[]
    for axis in range(3):
        right,up=([1,2] if axis==0 else [0,2] if axis==1 else [0,1])
        for sign in [-1,1]:
            start=len(vertices)
            for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]:
                p=[0.,0.,0.];p[axis]=sign*50;p[right]=x*200;p[up]=y*300
                vertices.append(p);n=[0.,0.,0.];n[axis]=sign;normals.append(n)
            indices.extend([start,start+2,start+1,start,start+3,start+2])
    content=struct.pack('<II',len(vertices),len(indices))+b''.join(struct.pack('<fff',*p) for p in vertices)+struct.pack('<'+str(len(indices))+'I',*indices)
    return content,b''.join(struct.pack('<fff',*p) for p in normals)


class SG1Tests(unittest.TestCase):
    def test_roster_distinguishes_shared_names_and_only_contains_playable_maps(self):
        catalog=Catalog.names();maps=[m for m in catalog.maps if map_category(m).startswith('SG1 ')]
        self.assertEqual(len(maps),22);self.assertEqual(len(catalog.maps),58)
        self.assertEqual(sum('Simulation ' in m['name'] for m in maps),8)
        self.assertEqual(sum(map_category(m)=='SG1 Arena' for m in maps),14)
        self.assertEqual(sum(map_category(m)=='SG1 Simulation' for m in maps),8)
        self.assertEqual(catalog.resolve('Stadium')['id'],'MAP_Stadium')
        self.assertEqual(catalog.resolve('SG1 Stadium')['id'],'MAP_SG1_Stadium')
        self.assertEqual(catalog.resolve('Splitgate 1 Stadium')['name'],'Stadium (SG1)')
        self.assertEqual(catalog.resolve('Club Silo (SG1)')['id'],'MAP_SG1_Silo')
        self.assertTrue(all(m['name'].endswith(' (SG1)') for m in maps))
        self.assertFalse(any('Blockout' in m['name'] or 'Juliet' in m['name'] or 'India' in m['name'] for m in maps))

    def test_mesh_faces_use_authored_normals_and_cube_has_six_distinct_planes(self):
        content,normals=cube_mesh();faces=mesh_faces(content,'cube',normals)
        self.assertEqual(len(faces),6);self.assertEqual(len({(f['axis'],f['sign']) for f in faces}),6)
        front=mesh_faces(content,'rectangle',normals)[0]
        self.assertEqual(front['axis'],0);self.assertEqual(front['sign'],1)
        self.assertEqual(front['center'],[.5,0,0]);self.assertEqual((front['width'],front['height']),(4,6))
        for bad in [content[:-1],content[:8]]:
            with self.assertRaises(ValueError):mesh_faces(bad,'cube',normals)
        with self.assertRaises(ValueError):mesh_faces(content,'cube',normals[:-1])

    def inputs(self):
        item={'id':'MAP_SG1_Test','name':'Test (SG1)'}
        face={'axis':0,'sign':1,'rightAxis':1,'upAxis':2,'center':[.5,0,0],'width':4,'height':6}
        walls=[{'name':'wall'+str(i),'kind':'rectangle','ancestry':['PortalWallBP_C','PortalWall'],'mesh':'real-mesh','transform':{'Translation':{'X':i*100,'Y':200,'Z':300},'Scale3D':{'X':1,'Y':2,'Z':3}}} for i in range(9)]
        report={'engine':'GAME_UE4_27','executableSha256':EXECUTABLE_SHA256,'roster':[{'id':item['id'],'name':'Test','root':'/Game/Maps/Test'}],
                'packages':[{'world':'/Game/Maps/Test','streaming':[],'walls':walls}]}
        return item,report,{('real-mesh','rectangle'):[face]},'a'*64

    def test_installed_transforms_dimensions_and_native_provenance(self):
        scene=build_scene(*self.inputs());node=scene['nodes'][0]
        self.assertEqual(node['position'],[.5,2,3]);self.assertEqual((node['width'],node['height']),(8,18))
        self.assertEqual(scene['source']['kind'],'sg1-installed-map');self.assertEqual(scene['routes']['edges'],[])
        self.assertEqual(scene['routes']['validation'],'withheld-incomplete-collision')
        self.assertEqual(len({n['id'] for n in scene['nodes']}),9)

    def test_streamed_level_rotation_and_translation_are_applied_once(self):
        args=self.inputs();root=args[1]['packages'][0]
        child={'world':'/Game/Maps/Child','streaming':[],'walls':root['walls']};root['walls']=[]
        root['streaming']=[{'world':child['world'],'transform':{'Translation':{'X':100},'Rotation':{'Z':math.sqrt(.5),'W':math.sqrt(.5)}}}]
        args[1]['packages'].append(child)
        node=build_scene(*args)['nodes'][0]
        for actual,expected in zip(node['position'],[-1,.5,3]):self.assertAlmostEqual(actual,expected)
        for actual,expected in zip(node['normal'],[0,1,0]):self.assertAlmostEqual(actual,expected)

    def test_wrong_build_identity_missing_stream_or_native_actor_is_rejected(self):
        for change in [lambda a:a[1].update(executableSha256='b'*64),lambda a:a[1].update(engine='GAME_Splitgate'),
                       lambda a:a[0].update(name='Other'),lambda a:a[1]['packages'][0]['streaming'].append({'world':'missing'}),
                       lambda a:a[1]['packages'][0]['walls'][0].update(ancestry=['DecorativeMesh']),
                       lambda a:a[1]['packages'][0]['walls'][0]['transform']['Scale3D'].update(Y=0)]:
            args=deepcopy(self.inputs());change(args)
            with self.assertRaises(ValueError):build_scene(*args)
