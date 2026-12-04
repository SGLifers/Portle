import asyncio
from datetime import datetime,timedelta,timezone
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import AsyncMock,Mock

import discord
from discord import app_commands

from helpers import fixture_catalog
from test_discord import interaction
from portle.bot import PortleClient,post_daily_result,result_permissions
from portle.game import GameError
from portle.store import GameStore


class AutopostTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp=tempfile.TemporaryDirectory();self.path=Path(self.temp.name)/'results.db'
        self.now=datetime(2026,12,4,12,tzinfo=timezone.utc)
        self.store=GameStore(self.path,fixture_catalog(),clock=lambda:self.now)
        state=self.store.start('11')
        self.state=self.store.act(state['id'],'11',0,guess=state['puzzle']['map']['name'])
        self.event=interaction();self.store.results.configure(22,33)
        self.channels={33:self.event.channel};self.event.client.get_channel=self.channels.get
        self.event.client.guilds=[]
        self.client=PortleClient(self.store);self.group=self.client.tree.get_command('portle')
    async def asyncTearDown(self):
        await self.client.close();self.temp.cleanup()
    def destination(self,guild_id=23,configured=True):
        guild=SimpleNamespace(id=guild_id,me=SimpleNamespace(id=77),unavailable=False)
        member=SimpleNamespace(id=11,guild=guild,pending=False)
        guild.fetch_member=AsyncMock(return_value=member)
        channel=SimpleNamespace(id=guild_id*100,guild=guild,
            permissions_for=lambda member:discord.Permissions(view_channel=True,send_messages=True),
            send=AsyncMock(return_value=SimpleNamespace(id=444)))
        self.event.client.guilds.append(guild);self.channels[channel.id]=channel
        if configured:self.store.results.configure(guild.id,channel.id)
        return guild,member,channel
    def rows(self):
        with self.store.connection() as db:return [dict(r) for r in db.execute('SELECT * FROM server_result_posts')]
    async def post(self):await post_daily_result(self.event,self.store,self.state)

    async def test_defaults_post_in_all_verified_configured_servers_without_previous_participation(self):
        first,_,a=self.destination();second,_,b=self.destination(24)
        other,_,c=self.destination(25);other.fetch_member.side_effect=discord.NotFound(SimpleNamespace(status=404,reason='missing'),{'code':10007})
        await self.post()
        for guild,channel in [(first,a),(second,b)]:
            guild.fetch_member.assert_awaited_once_with(11);channel.send.assert_awaited_once()
            text=channel.send.call_args.args[0]
            self.assertIn('1/6',text);self.assertNotIn(self.state['puzzle']['map']['name'],text)
            self.assertNotIn(self.state['puzzle']['map']['id'],text)
            self.assertEqual(channel.send.call_args.kwargs['allowed_mentions'].to_dict()['parse'],[])
            self.assertTrue(channel.send.call_args.kwargs['view'].is_persistent())
        c.send.assert_not_awaited();self.event.channel.send.assert_awaited_once()
        self.assertEqual(len(self.rows()),3)
        self.assertEqual(self.store.leaderboard(23)[0]['user_id'],'11')
        self.assertEqual(self.store.stats('11')['played'],1)

    async def test_global_and_server_user_optouts_persist_and_manual_share_is_explicit(self):
        _,_,channel=self.destination()
        self.store.results.user_autopost('11',enabled=False)
        await self.post();channel.send.assert_not_awaited();self.event.channel.send.assert_not_awaited()
        restart=GameStore(self.path,self.store.catalog,clock=lambda:self.now)
        self.assertFalse(restart.results.automatic_allowed('11',23))
        self.assertFalse(restart.results.user_autopost('11',23,True)['enabled'])
        await post_daily_result(self.event,restart,self.state,manual=True)
        self.event.channel.send.assert_awaited_once();channel.send.assert_not_awaited()
        self.store.results.user_autopost('11',enabled=True)
        self.store.results.user_autopost('11',23,False)
        await self.post();channel.send.assert_not_awaited()
        self.assertTrue(self.store.results.automatic_allowed('11',22))
        self.assertTrue(self.store.results.automatic_allowed('99',23))

    async def test_server_optout_needs_no_channel_and_disabled_result_config_also_blocks(self):
        guild,_,channel=self.destination()
        self.assertFalse(self.store.results.server_autopost(99,False))
        self.store.results.server_autopost(guild.id,False)
        await self.post();channel.send.assert_not_awaited();guild.fetch_member.assert_not_awaited()
        restart=GameStore(self.path,self.store.catalog,clock=lambda:self.now)
        self.assertFalse(restart.results.server_autopost(guild.id))
        self.store.results.server_autopost(guild.id,True)
        self.store.results.configure(guild.id,enabled=False)
        await self.post();channel.send.assert_not_awaited()

    async def test_no_config_no_membership_wrong_recipient_and_pending_members_are_skipped(self):
        guild,member,channel=self.destination(configured=False)
        await self.post();guild.fetch_member.assert_not_awaited()
        self.store.results.configure(guild.id,channel.id)
        member.id=99;await self.post();channel.send.assert_not_awaited()
        member.id=11;member.guild=SimpleNamespace(id=99);await self.post();channel.send.assert_not_awaited()
        member.guild=guild;member.pending=True;await self.post();channel.send.assert_not_awaited()
        member.pending=False;guild.unavailable=True;await self.post();channel.send.assert_not_awaited()
        self.assertEqual(len(self.rows()),1)

    async def test_permissions_are_checked_for_the_destination_server_member_and_bot(self):
        guild,member,channel=self.destination()
        for denied in [member,guild.me]:
            for permission in ['view_channel','send_messages']:
                def permissions(actor):
                    values={'view_channel':True,'send_messages':True}
                    if actor is denied:values[permission]=False
                    return discord.Permissions(**values)
                channel.permissions_for=permissions
                await self.post();channel.send.assert_not_awaited()
        self.assertEqual(len(self.rows()),1)

    async def test_wrong_server_channel_and_setting_changes_before_claim_do_not_post(self):
        guild,_,channel=self.destination()
        channel.guild=SimpleNamespace(id=99)
        await self.post();channel.send.assert_not_awaited()
        channel.guild=guild
        def lookup(cid):
            if cid==channel.id:self.store.results.user_autopost('11',23,False)
            return self.channels.get(cid)
        self.event.client.get_channel=lookup
        await self.post();channel.send.assert_not_awaited();self.assertEqual(len(self.rows()),1)
        with self.assertRaises(GameError):self.store.results.claim(self.state['id'],'11',23,channel.id)

    async def test_concurrent_completions_and_restart_do_not_repeat_any_destination(self):
        _,_,a=self.destination();_,_,b=self.destination(24)
        await asyncio.gather(self.post(),self.post(),self.post())
        restart=GameStore(self.path,self.store.catalog,clock=lambda:self.now)
        await post_daily_result(self.event,restart,self.state)
        for channel in [self.event.channel,a,b]:channel.send.assert_awaited_once()
        self.assertEqual(len(self.rows()),3)

    async def test_uncertain_send_is_held_without_blocking_other_servers(self):
        _,_,bad=self.destination();_,_,good=self.destination(24)
        bad.send.side_effect=OSError('private network detail')
        with self.assertLogs('portle.bot',level='WARNING') as logs:await self.post()
        self.assertNotIn('private network detail',' '.join(logs.output))
        bad.send.assert_awaited_once();good.send.assert_awaited_once()
        bad.send.side_effect=None
        await self.post();bad.send.assert_awaited_once()
        self.assertEqual(next(r for r in self.rows() if r['guild_id']=='23')['status'],'uncertain')

    async def test_rejected_send_needs_explicit_manual_retry_in_that_server(self):
        guild,member,channel=self.destination()
        bad=discord.Forbidden(SimpleNamespace(status=403,reason='forbidden'),{'code':50013})
        channel.send.side_effect=bad
        with self.assertLogs('portle.bot',level='WARNING'):await self.post()
        channel.send.side_effect=None
        await self.post();channel.send.assert_awaited_once()
        event=interaction();event.guild=guild;event.guild_id=guild.id;event.user=member
        event.client=self.event.client;event.channel=channel
        await post_daily_result(event,self.store,self.state,manual=True)
        self.assertEqual(channel.send.await_count,2)
        self.assertEqual(next(r for r in self.rows() if r['guild_id']=='23')['status'],'sent')

    async def test_unfinished_practice_foreign_old_and_legacy_rounds_never_fan_out(self):
        guild,_,channel=self.destination()
        practice=self.store.start('11','practice')
        practice=self.store.act(practice['id'],'11',0,guess=practice['puzzle']['map']['name'])
        playing=self.store.start('99')
        for state in [practice,playing]:await post_daily_result(self.event,self.store,state)
        other=self.store.start('99');other=self.store.act(other['id'],'99',0,guess=other['puzzle']['map']['name'])
        await post_daily_result(self.event,self.store,other)
        self.now+=timedelta(days=1);await self.post();self.now-=timedelta(days=1)
        self.store.claim_result_post(self.state['id'],'11');await self.post()
        guild.fetch_member.assert_not_awaited();channel.send.assert_not_awaited();self.assertEqual(self.rows(),[])

    async def test_loss_posts_once_and_removed_config_is_rechecked_before_reservation(self):
        state=self.store.start('99')
        for _ in range(6):state=self.store.act(state['id'],'99',state['version'],skip=True)
        event=interaction('99');event.client=self.event.client
        guild,member,channel=self.destination();member.id=99
        await post_daily_result(event,self.store,state)
        self.assertIn('X/6',channel.send.call_args.args[0])
        self.assertNotIn(state['puzzle']['map']['name'],channel.send.call_args.args[0])
        second,_,other=self.destination(24)
        def lookup(cid):
            if cid==other.id:
                with self.store.transaction() as db:db.execute('DELETE FROM result_config WHERE guild_id=?',('24',))
            return self.channels.get(cid)
        self.event.client.get_channel=lookup
        with self.assertLogs('portle.bot',level='WARNING'):await self.post()
        other.send.assert_not_awaited()
        self.assertFalse(any(r['guild_id']=='24' for r in self.rows()))

    async def test_optout_commands_are_private_scoped_and_server_control_is_admin_only(self):
        command=self.group.get_command('autopost')
        await command.callback(self.group,self.event,enabled=False)
        self.assertTrue(self.event.response.flags['ephemeral'])
        self.assertFalse(self.store.results.automatic_allowed('11',23))
        await command.callback(self.group,self.event,enabled=True)
        await command.callback(self.group,self.event,enabled=False,server_only=True)
        self.assertFalse(self.store.results.automatic_allowed('11',22));self.assertTrue(self.store.results.automatic_allowed('11',23))
        server=self.group.get_command('serverautopost')
        with self.assertRaises(app_commands.MissingPermissions):await server._check_can_run(self.event)
        with self.assertRaises(app_commands.MissingPermissions):await server.callback(self.group,self.event,enabled=False)
        admin=interaction(administrator=True)
        await server.callback(self.group,admin,enabled=False)
        self.assertTrue(admin.response.flags['ephemeral']);self.assertFalse(self.store.results.server_autopost(22))
        self.assertIn('disabled',admin.edit_original_response.call_args.kwargs['content'])

    async def test_thread_checks_use_send_messages_in_threads(self):
        channel=Mock(spec=discord.Thread)
        channel.permissions_for.return_value=discord.Permissions(view_channel=True,send_messages=False,send_messages_in_threads=True)
        self.assertTrue(result_permissions(channel,object()))
        channel.permissions_for.return_value=discord.Permissions(view_channel=True,send_messages=True,send_messages_in_threads=False)
        self.assertFalse(result_permissions(channel,object()))
