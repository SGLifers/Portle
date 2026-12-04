import argparse
import json
import os
from pathlib import Path
import sys
from dotenv import load_dotenv

ROOT=Path(__file__).resolve().parents[1]


def main():
    load_dotenv(ROOT/'.env',override=False)
    parser=argparse.ArgumentParser(description='Portle · guess the arena from portal placements')
    sub=parser.add_subparsers(dest='command',required=True)
    importer=sub.add_parser('import-assets');importer.add_argument('--source',default=str(ROOT.parent/'PortalAtlas/data/scenes'))
    sub.add_parser('bot');sub.add_parser('doctor');sub.add_parser('sync-clues')
    editor=sub.add_parser('editor');editor.add_argument('--port',type=int,default=8742)
    sample=sub.add_parser('render-sample');sample.add_argument('--stage',type=int,choices=range(1,7),default=4);sample.add_argument('--view',choices=['iso','top'],default='iso')
    args=parser.parse_args()
    from .catalog import Catalog,import_catalog
    catalog_path=Path(os.getenv('PORTLE_CATALOG',str(ROOT/'data/catalog.json')))
    if args.command=='import-assets':
        print(json.dumps(import_catalog(args.source,catalog_path)));return 0
    source=os.getenv('PORTLE_CLUE_SOURCE','manual')
    if source not in ('manual','generated'):parser.exit(2,'PORTLE_CLUE_SOURCE must be manual or generated.\n')
    if args.command=='editor' and source!='manual':parser.exit(2,'The clue editor requires PORTLE_CLUE_SOURCE=manual.\n')
    from .clues import ClueLibrary
    clues=ClueLibrary(Path(os.getenv('PORTLE_CLUES',str(ROOT/'data/clues')))) if source=='manual' else None
    if source=='manual':catalog=Catalog.names(os.getenv('PORTLE_CATALOG'))
    else:
        if not catalog_path.exists():parser.exit(2,'Import the real portal data first: .venv/bin/python -m portle import-assets\n')
        catalog=Catalog.load(catalog_path)
    if args.command=='editor':
        from .editor import serve
        serve(catalog,clues,args.port);return 0
    from .config import reset_guild_ids
    try:reset_servers=reset_guild_ids(os.getenv('PORTLE_RESET_GUILD_IDS','')) if args.command in ('bot','doctor') else frozenset()
    except ValueError as error:parser.exit(2,str(error)+'\n')
    from .store import GameStore
    from .pipeline import ClueSync
    pipeline=ClueSync.from_env() if args.command in ('bot','doctor','sync-clues') else None
    timezone_name=os.getenv('PORTLE_TIMEZONE','UTC')
    database=Path(os.getenv('PORTLE_DATABASE',str(ROOT/'data/portle.sqlite3')))
    store=GameStore(database,catalog,timezone_name,clues=clues,schedule_enabled=bool(pipeline))
    store.clue_sync=pipeline
    if args.command=='sync-clues':
        if pipeline is None:parser.exit(2,'Configure PORTLE_PIPELINE_URL and PORTLE_PIPELINE_TOKEN locally.\n')
        try:print(json.dumps(pipeline.sync(store)))
        except Exception:parser.exit(2,'Clue sync failed; existing clues are preserved. Check configuration and pipeline health.\n')
        return 0
    if args.command=='render-sample':
        from .game import apply_action,GameError
        try:state=store.start('local-art-preview','practice')
        except GameError as exc:parser.exit(2,str(exc)+'\n')
        for _ in range(args.stage-1):apply_action(state,skip=True)
        path=ROOT/'.local/sample.png';path.parent.mkdir(exist_ok=True);path.write_bytes(store.image(state,args.view));print(path);return 0
    from .bot import PortleClient,DiscordSetupError
    guild=os.getenv('DISCORD_GUILD_ID','').strip()
    if guild and (not guild.isdigit() or int(guild)<=0):parser.exit(2,'DISCORD_GUILD_ID must be a positive server ID.\n')
    client=PortleClient(store,int(guild) if guild else None,reset_guild_ids=reset_servers)
    if args.command=='doctor':
        print(json.dumps({'maps':len(catalog.maps),'portals':sum(len(m.get('portals',[])) for m in catalog.maps),'clueSource':source,'publishedClueSets':len(clues.published()) if clues else None,'timezone':timezone_name,'scheduledClueSyncConfigured':bool(pipeline),
            'commandScope':'single development server' if guild else 'global: all installed servers','serverInstallOnly':True,
            'resetAllowlistedServerCount':len(reset_servers),
            'discordSdk':__import__('discord').__version__,'commands':client.tree.get_commands()[0].to_dict(client.tree),
            'tokenConfigured':bool(os.getenv('DISCORD_BOT_TOKEN')),'networkConnectionAttempted':False},indent=2))
        return 0
    token=os.getenv('DISCORD_BOT_TOKEN','').strip()
    if not token or token.startswith('replace_'):parser.exit(2,'DISCORD_BOT_TOKEN is not configured. Copy .env.example to .env and add your bot token locally; do not paste it into chat. See docs/DISCORD_SETUP.md.\n')
    import discord
    try:client.run(token)
    except discord.LoginFailure:parser.exit(2,'Discord rejected the configured bot token. Update .env locally.\n')
    except DiscordSetupError as error:parser.exit(2,str(error)+'\n')
    return 0


if __name__=='__main__':raise SystemExit(main())
