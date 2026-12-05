"""Verify live imports in disposable storage, without acknowledging production health."""
import argparse
from datetime import datetime,timezone
import json
from pathlib import Path
import sys
import tempfile
from urllib.error import HTTPError

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from portle.catalog import Catalog
from portle.clues import ClueLibrary
from portle.game import public_view
from portle.pipeline import ClueSync,fetch
from portle.store import GameStore


def main():
    p=argparse.ArgumentParser();p.add_argument('--settings',type=Path,default=ROOT/'.local/pipeline/hosting.env');p.add_argument('--strategy');p.add_argument('--expect-connections',action='store_true');a=p.parse_args()
    settings=dict(line.split('=',1) for line in a.settings.read_text().splitlines() if line and not line.startswith('#'))
    url=settings['PORTLE_PIPELINE_URL'];token=settings['PORTLE_PIPELINE_TOKEN']
    for candidate in (None,'invalid-token'):
        try:fetch(url,candidate)
        except HTTPError as error:
            if error.code!=401:raise RuntimeError('Unexpected authentication response') from None
        else:raise RuntimeError('Unauthenticated sync request was accepted')
    metadata={}
    def transport(address,secret=None,body=None,limit=8*1024*1024):
        # A temporary installation is not the production bot. Suppress health ACKs.
        if body is not None:return b'{}'
        content=fetch(address,secret,limit=limit)
        if address==url:metadata.update(json.loads(content))
        return content
    with tempfile.TemporaryDirectory(prefix='portle-pipeline-verify-') as directory:
        root=Path(directory);catalog=Catalog.names();clues=ClueLibrary(root/'clues')
        store=GameStore(root/'game.db',catalog,settings['PORTLE_TIMEZONE'],clues=clues,schedule_enabled=True)
        sync=ClueSync(url,token,transport=transport);result=sync.sync(store)
        with store.connection() as db:rows=list(db.execute('SELECT day,payload FROM scheduled_clues ORDER BY day'))
        if len(rows)<14:raise RuntimeError('Fewer than fourteen days installed')
        future=[m for m in metadata['manifests'] if m['day']>store.today().isoformat()]
        if a.strategy and any(m.get('strategyVersion')!=a.strategy for m in future):raise RuntimeError('Unexpected deployed strategy')
        connection_count=0;directed_connection_count=0
        if a.expect_connections:
            for manifest in future:
                counts=manifest.get('connectionCounts')
                if not isinstance(counts,list) or len(counts)!=6 or any(not isinstance(n,int) or n<0 or (i and n<counts[i-1]) for i,n in enumerate(counts)):raise RuntimeError('Invalid deployed route coverage')
                shown=manifest.get('displayConnectionCounts',counts)
                if 'displayConnectionCounts' in manifest and manifest.get('connectionDisplay')!='one-per-wall-pair':raise RuntimeError('Unexpected connection display policy')
                if not isinstance(shown,list) or len(shown)!=6 or any(not isinstance(n,int) or n<0 or n>counts[i] or (i and n<shown[i-1]) for i,n in enumerate(shown)):raise RuntimeError('Invalid displayed route coverage')
                connection_count+=shown[-1];directed_connection_count+=counts[-1]
            if connection_count==0:raise RuntimeError('No displayed placement connections in the deployed buffer')
        for row in rows:
            store.clock=lambda day=row['day']:datetime.fromisoformat(day+'T12:00:00+00:00')
            state=store.start('pipeline-validation');payload=json.loads(row['payload'])
            if state['puzzle']['map']['id']!=payload['mapId']:raise RuntimeError('Daily map mismatch')
            view=json.dumps(public_view(state))
            if payload['mapId'] in view or any(digest in view for digest in payload['images']):raise RuntimeError('Private clue identity exposed')
            for stage in range(6):
                if not store.image(state).startswith(b'\x89PNG\r\n\x1a\n'):raise RuntimeError('Invalid playable clue')
                state=store.act(state['id'],'pipeline-validation',state['version'],skip=True)
            if state['status']=='playing':raise RuntimeError('Turn limit failed')
        restart=GameStore(store.path,catalog,settings['PORTLE_TIMEZONE'],clock=store.clock,clues=clues,schedule_enabled=True)
        if restart.start('pipeline-validation')!=state:raise RuntimeError('Restart changed a saved round')
        def offline(*args,**kwargs):raise OSError('Simulated outage')
        sync.transport=offline
        try:sync.sync(restart)
        except OSError:pass
        else:raise RuntimeError('Outage was not simulated')
        if not restart.image(restart.start('pipeline-validation')):raise RuntimeError('Outage lost installed clues')
        if clues.published():raise RuntimeError('Import altered the published manual library')
        print(json.dumps({'authentication':'passed','installedDays':len(rows),'playableImages':len(rows)*6,'renderedConnections':connection_count if a.expect_connections else None,'inferredDirectedConnections':directed_connection_count if a.expect_connections else None,'restart':'passed','outageRetention':'passed','productionHealthAcknowledged':False}))


if __name__=='__main__':main()
