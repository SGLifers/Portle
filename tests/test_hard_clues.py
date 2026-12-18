from datetime import datetime,timezone,timedelta
from pathlib import Path
import tempfile
import unittest
from helpers import fixture_catalog
from portle.game import GameError,clue_count,public_view,share_text
from portle.store import GameStore


class HardClueTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.now=datetime(2026,12,17,12,tzinfo=timezone.utc)
        self.store=GameStore(Path(self.temp.name)/'game.db',fixture_catalog(),clock=lambda:self.now)
    def tearDown(self):self.temp.cleanup()
    def configure(self,user='99',enabled=True,event='event-1'):
        return self.store.configure_hard_clues(user,enabled,actor_id='11',guild_id='22',event_id=event)

    def test_difficulty_is_per_user_global_persistent_and_frozen_for_started_rounds(self):
        normal=self.store.start('55',guild_id=333);before=self.store.start('99',guild_id=222)
        self.configure();self.assertEqual(self.store.start('99',guild_id=444),before)
        self.now+=timedelta(days=1);hard=self.store.start('99',guild_id=444)
        self.assertEqual(hard['puzzle']['clueDifficulty'],'hard');self.assertEqual(clue_count(hard),1)
        for count in [1,2,3,4,5,40]:
            self.assertEqual(clue_count(hard),count);hard=self.store.act(hard['id'],'99',hard['version'],skip=True)
        self.assertEqual(hard['status'],'lost');self.assertNotIn('hard',share_text(hard));self.assertNotIn('clueDifficulty',public_view(hard))
        self.configure(enabled=False,event='remove');self.assertEqual(self.store.start('99'),hard)
        self.now+=timedelta(days=1);self.assertNotIn('clueDifficulty',self.store.start('99')['puzzle'])
        self.assertEqual(self.store.get(normal['id'],'55'),normal)
        restart=GameStore(self.store.path,self.store.catalog,clock=lambda:self.now)
        self.assertEqual(restart.hard_clue_users()['total'],0)

    def test_audit_replay_and_validated_ids(self):
        self.configure();self.configure();self.assertEqual(self.store.hard_clue_users()['userIds'],['99'])
        with self.store.connection() as db:self.assertEqual(db.execute('SELECT COUNT(*) FROM hard_clue_audit').fetchone()[0],1)
        with self.assertRaises(GameError):self.configure(enabled=False)
        for value in ['',0,-1,'<@99>','abc','１２３',str(2**64)]:
            with self.subTest(value=value),self.assertRaises(GameError):self.configure(value,event='bad')
        self.configure('00099',False,event='canonical-remove');self.assertEqual(self.store.hard_clue_users()['userIds'],[])

    def test_practice_unaffected_and_reset_preserves_round_variant(self):
        self.configure();practice=self.store.start('99','practice');self.assertNotIn('clueDifficulty',practice['puzzle'])
        hard=self.store.start('99');hard=self.store.act(hard['id'],'99',hard['version'],skip=True)
        self.configure(enabled=False,event='remove')
        self.store.reset_daily('99',actor_id='11',guild_id='22',event_id='reset')
        reset=self.store.start('99');self.assertNotEqual(reset['id'],hard['id']);self.assertEqual(reset['puzzle'],hard['puzzle']);self.assertEqual(clue_count(reset),1)

    def test_private_user_list_is_paginated(self):
        for user in range(1,28):self.configure(str(user),event=str(user))
        first=self.store.hard_clue_users();second=self.store.hard_clue_users(2)
        self.assertEqual(first['total'],27);self.assertEqual(len(first['userIds']),25);self.assertEqual(second['userIds'],['26','27'])
        with self.assertRaises(GameError):self.store.hard_clue_users(0)
