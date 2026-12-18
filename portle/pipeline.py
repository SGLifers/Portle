"""Authenticated clue imports; frozen rounds and manual libraries are preserved."""
from datetime import date,timedelta
import hashlib
import json
import os
import re
from urllib.parse import urlparse
from urllib.request import Request,urlopen
from .game import GameError


def fetch(url,token=None,body=None,limit=8*1024*1024):
    parsed=urlparse(url)
    if parsed.scheme!='https':raise GameError('Clue pipeline requires HTTPS.')
    headers={'Authorization':'Bearer '+token} if token else {}
    if body is not None:headers['Content-Type']='application/json'
    request=Request(url,data=json.dumps(body).encode() if body is not None else None,headers=headers)
    with urlopen(request,timeout=30) as response:
        content=response.read(limit+1)
    if len(content)>limit:raise GameError('Clue pipeline response exceeds size limit.')
    return content


class ClueSync:
    def __init__(self,url,token,transport=fetch):
        if not token or len(token)<32:raise GameError('Configure a private clue pipeline token locally.')
        if urlparse(url).scheme!='https':raise GameError('Clue pipeline requires HTTPS.')
        self.url=url;self.token=token;self.transport=transport
    @classmethod
    def from_env(cls):
        url=os.getenv('PORTLE_PIPELINE_URL','').strip()
        return cls(url,os.getenv('PORTLE_PIPELINE_TOKEN','').strip()) if url else None
    def sync(self,store):
        if store.clues is None:raise GameError('Scheduled clues require a manual clue library.')
        data=json.loads(self.transport(self.url,self.token,limit=2*1024*1024))
        if data.get('version')!=1 or data.get('timezone')!=store.zone.key:raise GameError('Clue pipeline format/timezone mismatch.')
        manifests=data.get('manifests')
        if not isinstance(manifests,list) or len(manifests)>32:raise GameError('Invalid clue manifest list.')
        today=store.today();maps={m['id'] for m in store.catalog.maps};verified=[];seen=set();downloaded={}
        def download_set(images):
            if not isinstance(images,list) or len(images)!=6 or len({i.get('sha256') for i in images})!=6:raise GameError('Expected six distinct clue images.')
            digests=[]
            for image in images:
                digest=image.get('sha256','');size=image.get('bytes')
                if not re.fullmatch('[a-f0-9]{64}',digest) or image.get('key')!='images/'+digest+'.png' or not isinstance(size,int) or not 100<=size<=8*1024*1024:raise GameError('Invalid clue image reference.')
                url=image.get('url','');host=urlparse(url).hostname or ''
                if not (host.endswith('.amazonaws.com') and '.s3.' in host):raise GameError('Unexpected clue storage host.')
                if digest not in downloaded:
                    content=self.transport(url,limit=8*1024*1024)
                    if len(content)!=size or hashlib.sha256(content).hexdigest()!=digest:raise GameError('Downloaded clue checksum mismatch.')
                    downloaded[digest]=(store.clues.install(content),len(content))
                if downloaded[digest][1]!=size:raise GameError('Downloaded clue size mismatch.')
                digests.append(downloaded[digest][0])
            if len(set(digests))!=6:raise GameError('Clues must contain six distinct images.')
            return digests
        def installed_images(payload):return payload['images']+(payload.get('hardClues') or {}).get('images',[])
        for m in manifests:
            day=date.fromisoformat(m['day'])
            if day.isoformat()!=m['day']:raise GameError('Invalid scheduled date.')
            if day<today or day>today+timedelta(days=30):continue
            if m['day'] in seen:raise GameError('Duplicate scheduled day.')
            seen.add(m['day'])
            if m.get('version')!=1 or m.get('timezone')!=store.zone.key or (day!=today and m.get('generation')!=data.get('generation')) or m.get('mapId') not in maps:raise GameError('Invalid scheduled puzzle identity.')
            images=m.get('images',[])
            if len(images)!=6 or len({i.get('sha256') for i in images})!=6:raise GameError('Expected six distinct clue images.')
            identity={k:m[k] for k in ('day','mapId','generation','strategyVersion','sceneRevision')}
            identity['images']=[i.get('sha256') for i in images]
            variants=m.get('variants',{})
            if not isinstance(variants,dict):raise GameError('Invalid clue variants.')
            hard=variants.get('hard')
            if hard is not None:
                total=hard.get('wallCount') if isinstance(hard,dict) else None
                if not isinstance(total,int) or isinstance(total,bool) or total<6 or total!=m.get('sceneWallCount') or hard.get('framing')!='whole-map' or hard.get('policy')!='one-more-portal-v1' or hard.get('counts')!=[1,2,3,4,5,total]:raise GameError('Invalid limited-portal clue coverage.')
                hard_images=hard.get('images',[])
                if not isinstance(hard_images,list) or len(hard_images)!=6 or len({i.get('sha256') for i in hard_images})!=6:raise GameError('Expected six distinct limited-portal clues.')
                identity['hardClues']={'policy':hard['policy'],'counts':hard['counts'],'images':[i.get('sha256') for i in hard_images]}
            manifest_id=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()
            with store.connection() as db:prior=db.execute('SELECT * FROM scheduled_clues WHERE day=?',(m['day'],)).fetchone()
            if prior and prior['manifest_id']==manifest_id:
                payload=json.loads(prior['payload'])
                try:
                    for digest in installed_images(payload):store.clues.image(digest)
                    verified.append(payload);continue
                except GameError:pass
            payload=dict(identity,manifestId=manifest_id,images=download_set(images))
            if hard is not None:payload['hardClues']={**identity['hardClues'],'images':download_set(hard['images'])}
            verified.append(payload)
        # Only fully validated sets enter the schedule. An interrupted download
        # cannot replace a working buffer; installed images are immutable.
        with store.transaction() as db:
            for payload in verified:
                pid='manual:daily:'+payload['day']
                if db.execute('SELECT 1 FROM puzzles WHERE id=?',(pid,)).fetchone():continue
                prior=db.execute('SELECT payload FROM scheduled_clues WHERE day=?',(payload['day'],)).fetchone()
                if prior and json.loads(prior['payload'])['mapId']!=payload['mapId']:raise GameError('A frozen scheduled map changed.')
                db.execute('INSERT INTO scheduled_clues VALUES (?,?,?,?) ON CONFLICT(day) DO UPDATE SET manifest_id=excluded.manifest_id,payload=excluded.payload,verified_at=excluded.verified_at',
                    (payload['day'],payload['manifestId'],json.dumps(payload),store.clock().isoformat()))
        # Report the locally installed (including last-known-good) buffer, not
        # merely the objects available in cloud storage.
        with store.connection() as db:rows=list(db.execute('SELECT day,payload FROM scheduled_clues WHERE day>=?',(today.isoformat(),)))
        ready=[]
        for row in rows:
            try:
                for digest in installed_images(json.loads(row['payload'])):store.clues.image(digest)
                ready.append(row['day'])
            except GameError:pass
        self.transport(self.url,self.token,body={'readyDays':ready[:90]},limit=65536)
        return {'importedSets':len(verified),'localReadyDays':len(ready)}
