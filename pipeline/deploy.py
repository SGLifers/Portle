"""Deploy/update an independently versioned clue renderer through an AWS profile."""
import argparse
from datetime import datetime,timedelta,timezone
import hashlib
import json
import re
from pathlib import Path
import secrets
import time
import zipfile
from zoneinfo import ZoneInfo
import boto3
from botocore.exceptions import ClientError
from infra import storage_template,pipeline_template

ROOT=Path(__file__).resolve().parents[1]

def wait_ready(s3,bucket,config,timeout=900):
    """A deployment succeeds only after its complete working buffer exists."""
    today=datetime.now(ZoneInfo(config['timezone'])).date()
    start=max(today,datetime.fromisoformat(config['firstDate']).date())
    days=[(start+timedelta(days=i)).isoformat() for i in range((today+timedelta(days=config['horizon'])-start).days+1)]
    deadline=time.monotonic()+timeout
    while True:
        ready=set();prefix='ready/'+config['generation']+'/'
        for page in s3.get_paginator('list_objects_v2').paginate(Bucket=bucket,Prefix=prefix):
            ready.update(o['Key'][len(prefix):-5] for o in page.get('Contents',[]) if o['Key'].endswith('.json'))
        try:
            s3.head_object(Bucket=bucket,Key='frozen/'+today.isoformat()+'.json');ready.add(today.isoformat())
        except ClientError as e:
            if e.response['Error']['Code'] not in ('404','NoSuchKey'):raise
        count=sum(day in ready for day in days)
        print(f'Rendered buffer: {count}/{len(days)} days',flush=True)
        if count==len(days):return
        if time.monotonic()>=deadline:raise RuntimeError('Render buffer did not finish; inspect worker logs and dead-letter queue. Previous clues remain intact.')
        time.sleep(15)

def apply(cf,name,template,parameters=None):
    args=dict(StackName=name,TemplateBody=json.dumps(template),Capabilities=['CAPABILITY_IAM'],Parameters=parameters or [])
    try:
        cf.describe_stacks(StackName=name);exists=True
    except ClientError as e:
        if 'does not exist' not in str(e):raise
        exists=False
    try:
        (cf.update_stack if exists else cf.create_stack)(**args)
    except ClientError as e:
        if 'No updates are to be performed' in str(e):return cf.describe_stacks(StackName=name)['Stacks'][0]
        raise
    print('Waiting for',name,flush=True)
    while True:
        stack=cf.describe_stacks(StackName=name)['Stacks'][0];status=stack['StackStatus']
        if status in ('CREATE_COMPLETE','UPDATE_COMPLETE'):return stack
        if 'FAILED' in status or 'ROLLBACK' in status:
            events=cf.describe_stack_events(StackName=name)['StackEvents'];reason=next((e.get('ResourceStatusReason','') for e in events if 'FAILED' in e['ResourceStatus']),'')
            raise RuntimeError('Stack failed: '+status+' '+reason)
        time.sleep(5)

def package(destination):
    files=[p for p in (ROOT/'pipeline').rglob('*') if p.is_file() and not any(x in p.parts for x in ('test','tools','__pycache__')) and p.suffix not in ('.py','.md')]
    with zipfile.ZipFile(destination,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in sorted(files):
            entry=zipfile.ZipInfo(p.relative_to(ROOT/'pipeline').as_posix(),date_time=(2020,1,1,0,0,0));entry.compress_type=zipfile.ZIP_DEFLATED;entry.external_attr=0o644<<16;z.writestr(entry,p.read_bytes())
    return hashlib.sha256(destination.read_bytes()).hexdigest()

def main():
    p=argparse.ArgumentParser();p.add_argument('--profile');p.add_argument('--region',default='us-east-1');p.add_argument('--timezone',default='America/Los_Angeles');p.add_argument('--scenes',type=Path,default=ROOT/'.local/pipeline/scenes-routes');p.add_argument('--reuse-scenes',action='store_true');p.add_argument('--alert-email');a=p.parse_args()
    session=boto3.Session(profile_name=a.profile,region_name=a.region);account=session.client('sts').get_caller_identity()['Account'];print('Authenticated AWS deployment in',a.region,flush=True)
    cf=session.client('cloudformation');s3=session.client('s3');lam=session.client('lambda');local=ROOT/'.local/pipeline';local.mkdir(parents=True,exist_ok=True)
    storage=apply(cf,'PortleCluesStorage',storage_template());bucket=next(o['OutputValue'] for o in storage['Outputs'] if o['OutputKey']=='Bucket')
    prior=None
    try:prior=json.loads(s3.get_object(Bucket=bucket,Key='config/active.json')['Body'].read())
    except ClientError as e:
        if e.response['Error']['Code']!='NoSuchKey':raise
    settings=local/'deployment-private.json'
    if settings.exists():private=json.loads(settings.read_text())
    else:
        private={'syncToken':secrets.token_urlsafe(48),'scheduleSeed':secrets.token_hex(32)};settings.write_text(json.dumps(private));settings.chmod(0o600)
    if prior and prior['timezone']!=a.timezone:raise RuntimeError('Refusing to change an active schedule timezone')
    if prior:
        private['syncToken']=lam.get_function_configuration(FunctionName='portle-clues-sync')['Environment']['Variables']['SYNC_TOKEN']
        settings.write_text(json.dumps(private));settings.chmod(0o600)
    recipe=json.loads((ROOT/'pipeline/recipe.json').read_text())
    if a.reuse_scenes:
        if not prior:raise RuntimeError('No deployed scene set is available')
        maps=prior['maps']
    else:
        index=json.loads((a.scenes/'index.json').read_text());maps=[]
        for m in index['maps']:
            data=(a.scenes/m['file']).read_bytes()
            if hashlib.sha256(data).hexdigest()!=m['sha256']:raise RuntimeError('Scene checksum mismatch')
            scene=json.loads(data);routes=scene.get('routes',{})
            if scene.get('mapId')!=m['mapId']:raise RuntimeError('Scene identity mismatch')
            checked=routes.get('validation')=='asset-collision-proxy'
            origin=scene.get('source',{})
            community=scene.get('mapId','').startswith('MAP_Community_') and origin.get('kind')=='community-map-save' and origin.get('root')==scene['mapId'] and all(re.fullmatch('[a-f0-9]{64}',origin.get(k,'')) for k in ('saveSha256','worldSha256','prototypeSha256'))
            sg1=scene.get('mapId','').startswith('MAP_SG1_') and origin.get('kind')=='sg1-installed-map' and origin.get('root')=='/Game/Maps/'+scene['mapId'][8:] and all(re.fullmatch('[a-f0-9]{64}',origin.get(k,'')) for k in ('executableSha256','exportSha256'))
            if scene.get('mapId','').startswith('MAP_SG1_') and checked and (not sg1 or routes.get('model')!='sg1-static-aim-v1' or not re.fullmatch('[a-f0-9]{64}',origin.get('collisionExportSha256','')) or routes.get('collisionExportSha256')!=origin['collisionExportSha256']):raise RuntimeError('Unverified SG1 collision provenance')
            withheld=(community or sg1) and routes.get('validation')=='withheld-incomplete-collision' and routes.get('edges')==[] and bool(routes.get('reason'))
            if recipe.get('routes',{}).get('enabled') and (routes.get('version')!=1 or not (checked or withheld) or not isinstance(routes.get('edges'),list)):raise RuntimeError('Prepare checked route scenes or explicitly withheld Community coverage before deployment')
            key='scenes/'+m['sha256']+'.json';s3.put_object(Bucket=bucket,Key=key,Body=data,ContentType='application/json');maps.append({'mapId':m['mapId'],'key':key,'sha256':m['sha256'],'routeVersion':routes.get('version'),'connections':len(routes.get('edges',[])),**({'routeModel':routes.get('model')} if sg1 else {})})
    if recipe.get('routes',{}).get('enabled') and any(m.get('routeVersion')!=1 for m in maps):raise RuntimeError('Upload route-enabled scenes before reusing this source set')
    if recipe.get('cameraSelection')=='readability-sequence-v1' and any(m['mapId'].startswith('MAP_SG1_') and m.get('routeModel')!='sg1-static-aim-v1' for m in maps):raise RuntimeError('Upload the checked SG1 source scenes before deploying the rotating recipe; --reuse-scenes cannot upgrade withheld SG1 routes')
    expected={m['id'] for m in json.loads((ROOT/'portle/map_names.json').read_text())['maps'] if m.get('automatedClues',True)}
    if len(maps)!=len(expected) or {m['mapId'] for m in maps}!=expected:raise RuntimeError('The source scene set must cover every answer enabled for automated clues')
    archive=local/'lambda.zip';code_hash=package(archive);code_key='code/'+code_hash+'.zip';s3.upload_file(str(archive),bucket,code_key)
    generation=hashlib.sha256(json.dumps({'recipe':recipe,'maps':maps,'code':code_hash},sort_keys=True).encode()).hexdigest()[:24]
    tomorrow=(datetime.now(ZoneInfo(a.timezone)).date()+timedelta(days=1)).isoformat()
    config={'version':1,'generation':generation,'timezone':a.timezone,'firstDate':prior['firstDate'] if prior else tomorrow,'horizon':14,'scheduleSeed':prior['scheduleSeed'] if prior else private['scheduleSeed'],'recipe':recipe,'maps':maps}
    stack=apply(cf,'PortleCluesPipeline',pipeline_template(bucket,code_key,a.timezone),[{'ParameterKey':'SyncToken','ParameterValue':private['syncToken']}])
    # Freeze today's old release before activating a replacement recipe.
    if prior:
        result=lam.invoke(FunctionName='portle-clues-coordinator',Payload=b'{}');result['Payload'].read()
        if result.get('FunctionError'):raise RuntimeError('Could not freeze the current schedule')
    s3.put_object(Bucket=bucket,Key='releases/'+generation+'/config.json',Body=json.dumps(config).encode(),ContentType='application/json')
    s3.put_object(Bucket=bucket,Key='config/active.json',Body=json.dumps(config).encode(),ContentType='application/json')
    outputs={o['OutputKey']:o['OutputValue'] for o in stack['Outputs']}
    if a.alert_email:
        sns=session.client('sns');subs=sns.list_subscriptions_by_topic(TopicArn=outputs['AlertsTopic'])['Subscriptions']
        if not any(s['Endpoint']==a.alert_email for s in subs):sns.subscribe(TopicArn=outputs['AlertsTopic'],Protocol='email',Endpoint=a.alert_email)
    envfile=local/'hosting.env';envfile.write_text('PORTLE_PIPELINE_URL='+outputs['SyncUrl']+'\nPORTLE_PIPELINE_TOKEN='+private['syncToken']+'\nPORTLE_TIMEZONE='+a.timezone+'\n');envfile.chmod(0o600)
    public={'region':a.region,'bucket':bucket,'generation':generation,'firstDate':config['firstDate'],'outputs':outputs,'account':account}
    (local/'deployment.json').write_text(json.dumps(public,indent=2))
    result=lam.invoke(FunctionName='portle-clues-coordinator',Payload=b'{}');body=result['Payload'].read()
    if result.get('FunctionError'):raise RuntimeError('Initial coordinator invocation failed; inspect CloudWatch logs')
    wait_ready(s3,bucket,config)
    print('Deployment complete:',json.dumps({'generation':generation,'maps':len(maps),'firstDate':config['firstDate'],'coordinator':json.loads(body)}),flush=True)
    print('Private hosting settings saved to .local/pipeline/hosting.env; token not printed.',flush=True)

if __name__=='__main__':main()
