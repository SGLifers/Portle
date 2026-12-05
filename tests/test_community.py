from copy import deepcopy
import math
import unittest
from portle.catalog import Catalog
from portle.bot import map_category
from pipeline.tools.prepare_community import build_scene


class CommunityTests(unittest.TestCase):
    def test_spingate_nonofficial_roster_and_aliases(self):
        catalog=Catalog.names();maps=[m for m in catalog.maps if map_category(m)=='Community']
        self.assertEqual(len(catalog.maps),58);self.assertEqual(len(maps),6)
        self.assertEqual({m['name'] for m in maps},{'Forest of Fades','Halls of Torment','Arena of the Dammed','Planetary Fortress','Temple of Abaddon','!Jump Party Sick'})
        self.assertEqual(catalog.resolve('Template of Abaddon')['name'],'Temple of Abaddon')
        self.assertEqual(catalog.resolve('Arena of the Damned')['name'],'Arena of the Dammed')
        self.assertEqual(catalog.resolve('KNA-WUB-B09')['name'],'Halls of Torment')
        self.assertEqual(map_category({'id':'custom','category':'Community'}),'Community')
    def inputs(self):
        item={'id':'MAP_Community_test','name':'Test','creator':'ICEsmoke'}
        prototype={'mesh':'actual-mesh','ancestry':['GF1047PortalWall']}
        actor={'descriptorAssetId':'wall','transform':{'translation':{'x':100,'y':200,'z':300},'scale3D':{'x':1,'y':2,'z':3}}}
        world={'contents':{'customActors':[deepcopy(actor) for _ in range(6)]}}
        return item,{'name':'Test','author':'ICEsmoke'},world,{'wall':prototype},{'actual-mesh':([-.4,-.5,0],[.1,.5,1])},'a'*64,'b'*64
    def test_saved_portals_use_real_mesh_pivot_and_centimetre_transforms(self):
        scene=build_scene(*self.inputs());node=scene['nodes'][0]
        self.assertEqual(node['position'],[1.1,2.,4.5]);self.assertEqual((node['width'],node['height']),(2.,3.))
        self.assertEqual(node['normal'],[1.,0.,0.]);self.assertEqual(len({n['id'] for n in scene['nodes']}),6)
        self.assertEqual(scene['routes']['edges'],[]);self.assertEqual(scene['routes']['validation'],'withheld-incomplete-collision')
    def test_rotation_and_mirrored_scaling_preserve_portal_directions(self):
        args=self.inputs();actor=args[2]['contents']['customActors'][0]
        actor['transform']['rotation']={'z':math.sqrt(.5),'w':math.sqrt(.5)};actor['transform']['scale3D']['y']=-2
        node=build_scene(*args)['nodes'][0]
        for actual,expected in zip(node['position'],[1,2.1,4.5]):self.assertAlmostEqual(actual,expected)
        for actual,expected in zip(node['normal'],[0,1,0]):self.assertAlmostEqual(actual,expected)
        for actual,expected in zip(node['right'],[1,0,0]):self.assertAlmostEqual(actual,expected)
    def test_creator_name_descriptor_and_degenerate_transform_rejected(self):
        for change in [lambda a:a[1].update(author='another creator'),lambda a:a[1].update(name='other map'),
                       lambda a:a[2]['contents']['customActors'][0].update(descriptorAssetId='unknown'),
                       lambda a:a[2]['contents']['customActors'][0]['transform']['scale3D'].update(y=0)]:
            args=self.inputs();change(args)
            with self.assertRaises(ValueError):build_scene(*args)
