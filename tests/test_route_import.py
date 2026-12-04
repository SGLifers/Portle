from copy import deepcopy
import unittest
from pipeline.tools.prepare_routes import attach_routes


class RouteImportTests(unittest.TestCase):
    def setUp(self):
        self.nodes=[{'id':key,'position':[i*10.,0.,0.],'normal':[1.,0.,0.],'right':[0.,1.,0.],'up':[0.,0.,1.],'width':4.,'height':6.} for i,key in enumerate(('A','B'))]
        self.scene={'nodes':deepcopy(self.nodes),'source':{'root':'/actual/map'}}
        self.graph={'nodes':deepcopy(self.nodes),'rootPackage':'/actual/map','modelVersion':5,'finalizeVersion':1,'revision':'a'*16,
                    'source':{'geometryUsable':True,'coverage':{'missingStreaming':[],'blockingErrors':[],'blockingVolumesExpected':2,'blockingVolumesRead':2}},
                    'edges':[{'kind':'portal','source':'A','target':'B','path':[[0.,0.,0.],[1.,0.,0.],[10.,0.,0.],[11.,0.,0.]]},
                             {'kind':'walk','source':'A','target':'B','path':[[0.,0.,0.],[10.,0.,0.]]}]}
    def test_import_preserves_portals_and_only_atlas_aim_connections(self):
        result=attach_routes(self.scene,self.graph)
        self.assertEqual(result['nodes'],self.scene['nodes']);self.assertNotIn('routes',self.scene)
        self.assertEqual(result['routes']['validation'],'asset-collision-proxy')
        self.assertEqual(result['routes']['edges'],[{'source':'A','target':'B','path':[[1.,0.,0.],[10.,0.,0.]]}])
    def test_missing_geometry_streaming_or_brushes_withhold_routes(self):
        for change in [lambda g:g['source'].update(geometryUsable=False),lambda g:g.update(finalizeVersion=0),
                       lambda g:g['source']['coverage'].update(missingStreaming=['unknown']),
                       lambda g:g['source']['coverage'].update(blockingVolumesRead=1),
                       lambda g:g['source']['coverage'].update(blockingErrors=['failed'])]:
            graph=deepcopy(self.graph);change(graph)
            with self.assertRaises(ValueError):attach_routes(self.scene,graph)
    def test_different_root_portal_set_or_transforms_rejected(self):
        for change in [lambda g:g.update(rootPackage='/other/map'),lambda g:g['nodes'].pop(),
                       lambda g:g['nodes'][0]['position'].__setitem__(0,5.),
                       lambda g:g['nodes'][0].update(width=5.)]:
            graph=deepcopy(self.graph);change(graph)
            with self.assertRaises(ValueError):attach_routes(self.scene,graph)
    def test_invalid_route_points_rejected(self):
        self.graph['edges'][0]['path'][1][0]=float('nan')
        with self.assertRaises(ValueError):attach_routes(self.scene,self.graph)
