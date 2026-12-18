from datetime import datetime,timedelta,timezone
import hashlib
from io import BytesIO
import json
from pathlib import Path
import tempfile
import unittest
from PIL import Image
from helpers import fixture_catalog
from portle.clues import ClueLibrary
from portle.catalog import Catalog
from portle.game import GameError,public_view
from portle.pipeline import ClueSync,fetch
from portle.store import GameStore


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        self.catalog=fixture_catalog();self.clues=ClueLibrary(self.root/'clues')
        self.now=datetime(2026,12,4,12,tzinfo=timezone.utc)
        self.store=GameStore(self.root/'game.db',self.catalog,clock=lambda:self.now,clues=self.clues,schedule_enabled=True)
        self.blobs={};self.calls=[]
        self.data={'version':1,'timezone':'UTC','generation':'release-one','manifests':[self.manifest('2026-12-05')]}
        self.sync=ClueSync('https://private.example/', 'x'*48,transport=self.transport)
    def tearDown(self):self.temp.cleanup()
    def manifest(self,day,offset=0,map_id=None):
        images=[]
        for i in range(6):
            output=BytesIO();Image.new('RGB',(32,24),(20+i*25,10+offset,30)).save(output,format='PNG');content=output.getvalue();digest=hashlib.sha256(content).hexdigest()
            url='https://private.s3.us-east-1.amazonaws.com/images/'+digest+'.png?signature=private'
            self.blobs[url]=content;images.append({'sha256':digest,'key':'images/'+digest+'.png','bytes':len(content),'url':url})
        return {'version':1,'day':day,'timezone':'UTC','generation':'release-one','mapId':map_id or self.catalog.maps[0]['id'],'strategyVersion':'strategy-one','sceneRevision':'a'*64,'images':images,'counts':[4,8,12,16,20,24],'wallCount':24}
    def transport(self,url,token=None,body=None,limit=None):
        self.calls.append((url,token,body))
        if body is not None:return b'{"ok":true}'
        if url==self.sync.url:return json.dumps(self.data).encode()
        return self.blobs[url]
    def test_ready_schedule_loads_after_rollover_without_publishing_or_exposing_answer(self):
        self.assertEqual(self.sync.sync(self.store)['importedSets'],1)
        self.assertEqual(self.clues.published(),{})
        self.now+=timedelta(days=1);state=self.store.start('11')
        self.assertEqual(state['puzzle']['map']['id'],self.catalog.maps[0]['id'])
        self.assertEqual(len(state['puzzle']['clueImages']),6)
        view=json.dumps(public_view(state));self.assertNotIn(state['puzzle']['map']['id'],view)
        for digest in state['puzzle']['clueImages']:self.assertNotIn(digest,view)
        self.assertTrue(self.store.image(state).startswith(b'\x89PNG'))
        with self.assertRaises(GameError):self.store.image(state,clue=2)
        state=self.store.act(state['id'],'11',0,skip=True)
        self.assertTrue(self.store.image(state,clue=2).startswith(b'\x89PNG'))
        restart=GameStore(self.store.path,self.catalog,clock=lambda:self.now,clues=self.clues,schedule_enabled=True)
        self.assertEqual(restart.start('11'),state)
    def test_new_strategy_updates_future_clues_but_preserves_started_puzzles(self):
        self.sync.sync(self.store);self.now+=timedelta(days=1);state=self.store.start('11');before=self.store.image(state)
        self.data['generation']='release-two';m=self.manifest('2026-12-05',offset=20);m['generation']='release-two';m['strategyVersion']='strategy-two';self.data['manifests']=[m]
        self.sync.sync(self.store)
        self.assertEqual(self.store.start('11'),state);self.assertEqual(self.store.image(state),before)
        self.assertEqual(self.store.start('99')['puzzle'],state['puzzle'])
    def test_failed_download_cannot_replace_working_buffer_or_clear_manual_drafts(self):
        self.clues.upload(self.catalog.maps[1]['id'],1,next(iter(self.blobs.values())))
        original_index=(self.clues.root/'index.json').read_bytes()
        self.sync.sync(self.store)
        with self.store.connection() as db:prior=db.execute('SELECT payload FROM scheduled_clues').fetchone()[0]
        m=self.manifest('2026-12-05',offset=30);self.data['manifests']=[m];self.blobs[m['images'][5]['url']]=b'corrupt'
        with self.assertRaises(GameError):self.sync.sync(self.store)
        with self.store.connection() as db:self.assertEqual(db.execute('SELECT payload FROM scheduled_clues').fetchone()[0],prior)
        self.assertEqual((self.clues.root/'index.json').read_bytes(),original_index)
        self.now+=timedelta(days=1);self.assertTrue(self.store.image(self.store.start('11')))
    def test_bad_identity_and_partial_manifest_are_rejected(self):
        for alter in [lambda m:m.update(mapId='unknown'),lambda m:m.update(day='20261205'),lambda m:m.update(timezone='America/Los_Angeles'),lambda m:m.update(images=m['images'][:5]),lambda m:m['images'][0].update(key='../secret')]:
            self.data['manifests']=[self.manifest('2026-12-05')];alter(self.data['manifests'][0])
            with self.assertRaises(GameError):self.sync.sync(self.store)
        with self.store.connection() as db:self.assertEqual(db.execute('SELECT count(*) FROM scheduled_clues').fetchone()[0],0)
    def test_no_secret_goes_to_image_downloads_and_repeat_sync_reuses_verified_files(self):
        self.sync.sync(self.store)
        image_calls=[c for c in self.calls if c[0]!=self.sync.url];self.assertEqual(len(image_calls),6);self.assertTrue(all(c[1] is None for c in image_calls))
        self.calls.clear();self.sync.sync(self.store);self.assertFalse(any(c[0]!=self.sync.url for c in self.calls))
    def test_scheduled_map_cannot_change_and_local_corrupt_images_are_repaired(self):
        self.sync.sync(self.store)
        with self.store.connection() as db:payload=json.loads(db.execute('SELECT payload FROM scheduled_clues').fetchone()[0])
        (self.clues.root/'images'/(payload['images'][0]+'.png')).unlink()
        self.sync.sync(self.store);self.assertTrue(self.clues.image(payload['images'][0]))
        self.data['manifests']=[self.manifest('2026-12-05',map_id=self.catalog.maps[1]['id'])]
        with self.assertRaises(GameError):self.sync.sync(self.store)
    def test_api_authentication_failure_keeps_previously_installed_clues(self):
        self.sync.sync(self.store)
        def offline(*args,**kwargs):raise OSError('offline')
        self.sync.transport=offline
        with self.assertRaises(OSError):self.sync.sync(self.store)
        self.now+=timedelta(days=1);self.assertTrue(self.store.image(self.store.start('11')))
    def test_disabled_schedule_uses_published_manual_sets(self):
        self.sync.sync(self.store)
        for i,content in enumerate(list(self.blobs.values())[:6],1):self.clues.upload(self.catalog.maps[1]['id'],i,content)
        self.clues.publish(self.catalog.maps[1]['id']);self.now+=timedelta(days=1)
        manual=GameStore(self.root/'manual.db',self.catalog,clock=lambda:self.now,clues=self.clues)
        self.assertEqual(manual.start('11')['puzzle']['map']['id'],self.catalog.maps[1]['id'])
    def test_http_configuration_is_rejected_without_network_access(self):
        with self.assertRaises(GameError):ClueSync('http://example','x'*48)
        with self.assertRaises(GameError):ClueSync('https://example','short')
        with self.assertRaises(GameError):fetch('http://example')
    def test_community_daily_import_retains_category_and_frozen_snapshot(self):
        self.store.catalog=Catalog.names();item=self.store.catalog.resolve('Forest of Fades')
        manifest=self.manifest('2026-12-05',map_id=item['id'])
        manifest['connectionCounts']=[0]*6;manifest['connectionValidation']='withheld-incomplete-collision'
        self.data['manifests']=[manifest];self.sync.sync(self.store);self.now+=timedelta(days=1)
        state=self.store.start('11')
        self.assertEqual(state['puzzle']['map']['category'],'Community')
        self.assertEqual(state['puzzle']['map']['id'],item['id'])
        self.assertNotIn(item['id'],json.dumps(public_view(state)))
        self.assertTrue(self.store.image(state).startswith(b'\x89PNG'))
        resumed=GameStore(self.store.path,self.store.catalog,clock=lambda:self.now,clues=self.clues,schedule_enabled=True)
        self.assertEqual(resumed.start('11'),state)

    def test_local_perspective_import_keeps_metadata_private_and_freezes_images(self):
        manifest=self.data['manifests'][0]
        manifest.update(framing='local-perspective',sceneWallCount=500,medianPortalPixels=45,strategyVersion='atlas-local-v4')
        self.sync.sync(self.store);self.now+=timedelta(days=1)
        state=self.store.start('11');view=json.dumps(public_view(state))
        for key in ('framing','sceneWallCount','medianPortalPixels'):self.assertNotIn(key,view)
        self.assertTrue(self.store.image(state).startswith(b'\x89PNG'))
        before=self.store.image(state)
        self.data['generation']='future';replacement=self.manifest('2026-12-05',offset=30)
        replacement['generation']='future';self.data['manifests']=[replacement]
        self.sync.sync(self.store)
        self.assertEqual(self.store.image(self.store.start('11')),before)

    def test_sg1_scheduled_clues_import_and_resume_without_exposing_game_identity(self):
        self.store.catalog=Catalog.names();item=self.store.catalog.resolve('Stadium (SG1)')
        manifest=self.manifest('2026-12-05',map_id=item['id']);manifest['connectionCounts']=[0]*6
        manifest['connectionValidation']='withheld-incomplete-collision';self.data['manifests']=[manifest]
        self.sync.sync(self.store);self.now+=timedelta(days=1);state=self.store.start('11')
        self.assertEqual(state['puzzle']['map']['category'],'SG1')
        self.assertNotIn('SG1',json.dumps(public_view(state)))
        restart=GameStore(self.store.path,self.store.catalog,clock=lambda:self.now,clues=self.clues,schedule_enabled=True)
        self.assertEqual(restart.start('11'),state);self.assertTrue(restart.image(state).startswith(b'\x89PNG'))

    def hard_manifest(self):
        m=self.data['manifests'][0];m['sceneWallCount']=24;m['framing']='whole-map'
        m['variants']={'hard':{'policy':'one-more-portal-v1','counts':[1,2,3,4,5,24],'wallCount':24,'framing':'whole-map','images':self.manifest(m['day'],offset=60)['images']}}
        return m

    def test_hard_clues_import_select_by_user_and_freeze_without_exposing_alternative_images(self):
        m=self.hard_manifest();self.sync.sync(self.store)
        self.store.configure_hard_clues('99',True,actor_id='11',guild_id='22',event_id='add');self.now+=timedelta(days=1)
        normal=self.store.start('11');hard=self.store.start('99')
        self.assertEqual(normal['puzzle']['map'],hard['puzzle']['map']);self.assertNotEqual(normal['puzzle']['clueImages'],hard['puzzle']['clueImages'])
        self.assertNotIn('clueVariants',normal['puzzle']);self.assertNotIn('clueVariants',hard['puzzle']);self.assertNotIn('clueDifficulty',json.dumps(public_view(hard)))
        self.assertEqual(hard['puzzle']['clueDifficulty'],'hard');self.assertNotEqual(self.store.image(normal),self.store.image(hard))
        self.store.configure_hard_clues('99',False,actor_id='11',guild_id='22',event_id='remove')
        self.assertEqual(self.store.start('99'),hard)
        restart=GameStore(self.store.path,self.catalog,clock=lambda:self.now,clues=self.clues,schedule_enabled=True)
        self.assertEqual(restart.start('99'),hard)
        for stage in range(6):
            self.assertTrue(restart.image(hard).startswith(b'\x89PNG'));hard=restart.act(hard['id'],'99',hard['version'],skip=True)

    def test_hard_variant_download_failure_does_not_publish_partial_standard_or_hard_sets(self):
        m=self.hard_manifest();self.blobs[m['variants']['hard']['images'][4]['url']]=b'corrupt'
        with self.assertRaises(GameError):self.sync.sync(self.store)
        with self.store.connection() as db:self.assertEqual(db.execute('SELECT COUNT(*) FROM scheduled_clues').fetchone()[0],0)

    def test_missing_hard_set_never_silently_gives_listed_users_standard_images(self):
        self.sync.sync(self.store);self.store.configure_hard_clues('99',True,actor_id='11',guild_id='22',event_id='add');self.now+=timedelta(days=1)
        with self.assertRaisesRegex(GameError,'not available'):self.store.start('99')
        self.assertTrue(self.store.image(self.store.start('11')))

    def test_hard_mode_enable_requires_pipeline_but_removal_is_always_available(self):
        self.store.schedule_enabled=False
        with self.assertRaisesRegex(GameError,'AWS clue pipeline'):self.store.configure_hard_clues('99',True,actor_id='11',guild_id='22',event_id='add')
        self.store.configure_hard_clues('99',False,actor_id='11',guild_id='22',event_id='remove')
        self.assertEqual(self.store.hard_clue_users()['total'],0)

    def test_missing_hard_image_is_repaired_and_coverage_metadata_is_validated(self):
        m=self.hard_manifest();self.sync.sync(self.store)
        with self.store.connection() as db:payload=json.loads(db.execute('SELECT payload FROM scheduled_clues').fetchone()[0])
        file=self.clues.root/'images'/(payload['hardClues']['images'][0]+'.png');file.unlink();self.sync.sync(self.store);self.assertTrue(file.is_file())
        for key,value in [('counts',[1,2,3,4,6,24]),('wallCount',23),('policy','unverified'),('framing','local-perspective')]:
            old=m['variants']['hard'][key];m['variants']['hard'][key]=value
            with self.assertRaises(GameError):self.sync.sync(self.store)
            m['variants']['hard'][key]=old
