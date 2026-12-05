from copy import deepcopy
import unittest
from pipeline.tools.prepare_sg1_routes import CollisionProfiles,unreal_tuple,infer_edges


def settings():
    return [{'path':'Engine/Config/BaseEngine.ini','lines':[
        '+Profiles=(Name="BlockAll",CollisionEnabled=QueryAndPhysics,CustomResponses=())',
        '+Profiles=(Name="NoCollision",CollisionEnabled=NoCollision,CustomResponses=())',
        '+Profiles=(Name="InvisibleWall",CollisionEnabled=QueryAndPhysics,CustomResponses=())',
        '+Profiles=(Name="Trigger",CollisionEnabled=QueryOnly,CustomResponses=((Channel="Pawn",Response=ECR_Overlap)))',
    ]},{'path':'PortalWars/Config/DefaultEngine.ini','lines':[
        '+DefaultChannelResponses=(Channel=ECC_GameTraceChannel12,DefaultResponse=ECR_Block,bTraceType=True,Name="PortalLauncher")',
        '+EditProfiles=(Name="InvisibleWall",CustomResponses=((Channel="PortalLauncher",Response=ECR_Ignore)))',
        '+ProfileRedirects=(OldName="BlockingVolume",NewName="InvisibleWall")',
    ]}]


class SG1RouteTests(unittest.TestCase):
    def test_rays_keep_actual_endpoints_and_only_exclude_the_two_portal_roots(self):
        a={'id':'A','position':[0,0,2],'normal':[1,0,0],'width':3,'height':4}
        b={**a,'id':'B','position':[10,0,2],'normal':[-1,0,0]}
        owners={'A':10,'B':20};calls=[]
        def shot(start,end,ignore):
            calls.append((start,end,ignore));return None
        edges,counts=infer_edges([a,b],owners,shot,lambda *a,**k:None)
        self.assertEqual(len(edges),2);self.assertEqual(counts,{'tested':2})
        self.assertEqual(edges[0]['path'],[[1.1,0,2],[10,0,2]])
        self.assertEqual(calls[0][2],[10,20])
        blocked,_=infer_edges([a,b],owners,lambda *a,**k:(5,[5,0,2],[1,0,0],30),lambda *a,**k:None)
        self.assertEqual(blocked,[])
        self.assertEqual(infer_edges([a,b],owners,shot,lambda *a,**k:None)[0],edges)

    def test_front_sides_usable_target_size_and_floor_supported_eye(self):
        a={'id':'A','position':[0,0,2],'normal':[1,0,0],'width':3,'height':4}
        b={**a,'id':'B','position':[10,0,2],'normal':[-1,0,0]};owners={'A':1,'B':2}
        floor=lambda *a,**k:(2,[1.1,0,0],[0,0,1],3)
        edges,_=infer_edges([a,b],owners,lambda *a,**k:None,floor)
        self.assertEqual(edges[0]['path'][0],[1.1,0,1.7])
        # Facing the same way prevents a front-to-front connection in either direction.
        self.assertEqual(infer_edges([a,{**b,'normal':[1,0,0]}],owners,lambda *a,**k:None,lambda *a,**k:None)[0],[])
        edges,_=infer_edges([a,{**b,'width':.5}],owners,lambda *a,**k:None,lambda *a,**k:None)
        self.assertFalse(any(e['target']=='B' for e in edges))

    def test_ini_nested_arrays_and_quoted_commas_are_not_split(self):
        value=unreal_tuple('(Name="a,b",CustomResponses=((Channel="Pawn",Response=ECR_Overlap),(Channel="PortalLauncher",Response=ECR_Ignore)),HelpMessage="(quoted, text)")')
        self.assertEqual(value['Name'],'a,b')
        self.assertEqual(value['CustomResponses'][1],{'Channel':'PortalLauncher','Response':'ECR_Ignore'})
        for text in ['(Name="x)','(Name=(Broken=1)','(MissingKey)','(Name=1))']:
            with self.assertRaises(ValueError):unreal_tuple(text)

    def test_native_portal_query_channel_and_config_sources_are_required(self):
        for change in [lambda s:s.pop(),lambda s:s[1]['lines'].__setitem__(0,s[1]['lines'][0].replace('Channel12','Channel4')),lambda s:s[1]['lines'].__setitem__(0,s[1]['lines'][0].replace('bTraceType=True','bTraceType=False'))]:
            s=settings();change(s)
            with self.assertRaises(ValueError):CollisionProfiles(s)

    def test_portal_shots_pass_through_native_invisible_wall_profiles(self):
        profiles=CollisionProfiles(settings())
        for profile in ('InvisibleWall','BlockingVolume'):
            component={'collision':{'CollisionProfileName':profile}}
            self.assertFalse(profiles.blocks(component,None,'PortalLauncher'))
            self.assertTrue(profiles.blocks(component,None,'Pawn'))

    def test_component_override_mesh_defaults_and_query_enablement(self):
        profiles=CollisionProfiles(settings());body={'Properties':{'DefaultInstance':{'CollisionProfileName':'BlockAll'}}}
        self.assertTrue(profiles.blocks({},body,'PortalLauncher'))
        self.assertFalse(profiles.blocks({'collision':{'CollisionProfileName':'NoCollision'}},body,'PortalLauncher'))
        component={'collision':{'CollisionProfileName':'Custom','CollisionResponses':{'ResponseArray':[{'Channel':'PortalLauncher','Response':'ECR_Ignore'}]}}}
        self.assertFalse(profiles.blocks(component,body,'PortalLauncher'))
        self.assertTrue(profiles.blocks(component,body,'Pawn'))
        for enabled in ('NoCollision','PhysicsOnly','Unknown::0','Unknown::2'):
            self.assertFalse(profiles.blocks({'collision':{'CollisionEnabled':enabled}},body,'PortalLauncher'))
        for enabled in ('QueryOnly','QueryAndPhysics','Unknown::1','Unknown::3'):
            self.assertTrue(profiles.blocks({'collision':{'CollisionEnabled':enabled}},body,'PortalLauncher'))
        self.assertFalse(profiles.blocks({'actorCollision':False},body,'Pawn'))
        self.assertFalse(profiles.blocks({'editorOnly':True},body,'PortalLauncher'))
        self.assertTrue(profiles.blocks({'visible':False},body,'PortalLauncher'))

    def test_unknown_profiles_conservatively_block_and_overlap_does_not(self):
        profiles=CollisionProfiles(settings())
        self.assertTrue(profiles.blocks({'collision':None},None,'PortalLauncher'))
        self.assertTrue(profiles.blocks({'collision':{'CollisionProfileName':'UnresolvedNativeProfile'}},None,'PortalLauncher'))
        self.assertFalse(profiles.blocks({'collision':{'CollisionProfileName':'Trigger'}},None,'Pawn'))

    def test_named_profile_replaces_mesh_default_custom_responses(self):
        profiles=CollisionProfiles(settings());body={'Properties':{'DefaultInstance':{'CollisionProfileName':'NoCollision','CollisionEnabled':'NoCollision','CollisionResponses':{'ResponseArray':[{'Channel':'PortalLauncher','Response':'ECR_Ignore'}]}}}}
        self.assertTrue(profiles.blocks({'collision':{'CollisionProfileName':'BlockAll'}},body,'PortalLauncher'))
        before=deepcopy(settings());CollisionProfiles(before);self.assertEqual(before,settings())
