import {S3Client,GetObjectCommand,PutObjectCommand} from '@aws-sdk/client-s3';
import {SQSClient,SendMessageCommand} from '@aws-sdk/client-sqs';
import {CloudWatchClient,PutMetricDataCommand} from '@aws-sdk/client-cloudwatch';
import {getSignedUrl} from '@aws-sdk/s3-request-presigner';
import {timingSafeEqual} from 'node:crypto';
import {sha,daysFor,dateInZone,contiguous,planFor,validateManifest} from './core.mjs';
const s3=new S3Client({}),sqs=new SQSClient({}),cw=new CloudWatchClient({});
const Bucket=process.env.BUCKET;
async function read(key){try{const r=await s3.send(new GetObjectCommand({Bucket,Key:key}));return await r.Body.transformToByteArray();}catch(e){if(e.$metadata?.httpStatusCode===404)return null;throw e;}}
async function json(key){const b=await read(key);return b?JSON.parse(Buffer.from(b).toString()):null;}
async function write(key,value,once=false){try{await s3.send(new PutObjectCommand({Bucket,Key:key,Body:JSON.stringify(value),ContentType:'application/json',...(once?{IfNoneMatch:'*'}:{})}));return true;}catch(e){if(once&&[409,412].includes(e.$metadata?.httpStatusCode))return false;throw e;}}
async function metric(name,value){await cw.send(new PutMetricDataCommand({Namespace:'PortleClues',MetricData:[{MetricName:name,Value:value,Unit:'Count',Dimensions:[{Name:'Pipeline',Value:process.env.PIPELINE_NAME||'portle'}]}]}));}
async function configuration(){const c=await json('config/active.json');if(!c)throw Error('Pipeline configuration missing');return c;}
async function ready(config,day){
  const frozen=day===dateInZone(new Date(),config.timezone)?await json(`frozen/${day}.json`):null;
  const m=frozen||await json(`ready/${config.generation}/${day}.json`);
  return m?validateManifest(m,day,frozen?{...config,generation:m.generation}:config):null;
}
export async function reconcile(){
  const config=await configuration(),days=daysFor(config),complete=[];
  const today=dateInZone(new Date(),config.timezone),current=await ready(config,today);
  if(current)await write(`frozen/${today}.json`,current,true);
  for(const day of days){
    let plan=await json(`plans/${day}.json`);
    if(!plan){await write(`plans/${day}.json`,planFor(config,day),true);plan=await json(`plans/${day}.json`);}
    if(plan.timezone!==config.timezone||!config.maps.some(m=>m.mapId===plan.mapId))throw Error('Scheduled map unavailable in this release');
    const m=await ready(config,day);
    if(m){if(m.mapId!==plan.mapId)throw Error('Ready map does not match frozen plan');complete.push(day);continue;}
    await sqs.send(new SendMessageCommand({QueueUrl:process.env.QUEUE_URL,MessageBody:JSON.stringify({day,generation:config.generation})}));
  }
  await metric('ProducerReadyDays',contiguous(complete,days[0]));
  return {generation:config.generation,ready:complete.length,requested:days.length-complete.length};
}
async function work(job){
  const config=await configuration();if(job.generation!==config.generation)return;
  const day=job.day;if(!daysFor(config).includes(day))return;
  if(await ready(config,day))return;
  const plan=await json(`plans/${day}.json`);if(!plan||plan.timezone!==config.timezone)throw Error('Missing frozen plan');
  const source=config.maps.find(m=>m.mapId===plan.mapId);if(!source)throw Error('Missing source map');
  const bytes=await read(source.key);if(!bytes||sha(bytes)!==source.sha256)throw Error('Scene checksum mismatch');
  const scene=JSON.parse(Buffer.from(bytes).toString());if(scene.mapId!==plan.mapId)throw Error('Scene map mismatch');
  const {render}=await import('./renderer/render.mjs');
  const result=await render(scene,config.recipe,plan.seed);
  async function uploadImages(buffers){
    const images=[];
    for(const b of buffers){
      if(b.length>8*1024*1024||b.subarray(0,8).toString('hex')!=='89504e470d0a1a0a')throw Error('Invalid rendered PNG');
      const digest=sha(b),key='images/'+digest+'.png';
      await s3.send(new PutObjectCommand({Bucket,Key:key,Body:b,ContentType:'image/png'}));images.push({key,sha256:digest,bytes:b.length});
    }
    return images;
  }
  const images=await uploadImages(result.images);
  const manifest={version:1,day,mapId:plan.mapId,timezone:config.timezone,generation:config.generation,strategyVersion:config.recipe.version,sceneRevision:source.sha256,images,counts:result.counts,captureScale:result.captureScale,floorGrid:result.floorGrid,cameraQuality:result.cameraQuality,cameraMotion:result.cameraMotion,connectionCounts:result.connectionCounts,displayConnectionCounts:result.displayConnectionCounts,connectionDisplay:result.connectionDisplay,connectionAnchors:result.connectionAnchors,connectionValidation:scene.routes?.validation,wallCount:result.wallCount,sceneWallCount:result.sceneWallCount,framing:result.framing,medianPortalPixels:result.medianPortalPixels,created:new Date().toISOString()};
  if(result.variants?.hard){
    const v=result.variants.hard;
    manifest.variants={hard:{policy:v.policy,images:await uploadImages(v.images),counts:v.counts,wallCount:v.wallCount,sceneWallCount:v.sceneWallCount,framing:v.framing,captureScale:v.captureScale,floorGrid:v.floorGrid,cameraQuality:v.cameraQuality,cameraMotion:v.cameraMotion,connectionCounts:v.connectionCounts,displayConnectionCounts:v.displayConnectionCounts,connectionDisplay:v.connectionDisplay,connectionAnchors:v.connectionAnchors,connectionValidation:scene.routes?.validation}};
  }
  validateManifest(manifest,day,config);
  // Releases have distinct immutable keys: a late old worker cannot replace a
  // newer release or erase a previous working buffer.
  await write(`ready/${config.generation}/${day}.json`,manifest,true);
  const days=daysFor(config),complete=[];for(const d of days)if(await ready(config,d))complete.push(d);
  await metric('ProducerReadyDays',contiguous(complete,days[0]));
}
function authorized(event){if(!process.env.SYNC_TOKEN||process.env.SYNC_TOKEN.length<32)return false;const got=Buffer.from(event.headers?.authorization||'');const want=Buffer.from('Bearer '+process.env.SYNC_TOKEN);return got.length===want.length&&timingSafeEqual(got,want);}
const response=(statusCode,value)=>({statusCode,headers:{'content-type':'application/json','cache-control':'no-store'},body:JSON.stringify(value)});
async function api(event){
  if(!authorized(event))return response(401,{error:'Unauthorized'});
  const config=await configuration(),days=daysFor(config);
  if(event.requestContext?.http?.method==='POST'){
    const body=JSON.parse(event.body||'{}');
    if(!Array.isArray(body.readyDays)||body.readyDays.length>90||body.readyDays.some(d=>!/^\d{4}-\d{2}-\d{2}$/.test(d)))return response(400,{error:'Invalid acknowledgement'});
    const count=contiguous(body.readyDays,days[0]);await metric('HostReadyDays',count);
    await write('health/host.json',{at:new Date().toISOString(),readyDays:count});return response(200,{readyDays:count});
  }
  const manifests=[];
  const signImages=images=>Promise.all(images.map(async image=>({...image,url:await getSignedUrl(s3,new GetObjectCommand({Bucket,Key:image.key}),{expiresIn:600})})));
  for(const day of days){
    const m=await ready(config,day);if(!m)continue;
    const signed={...m,images:await signImages(m.images)};
    if(m.variants?.hard)signed.variants={hard:{...m.variants.hard,images:await signImages(m.variants.hard.images)}};
    manifests.push(signed);
  }
  return response(200,{version:1,timezone:config.timezone,generation:config.generation,firstDate:config.firstDate,days,manifests});
}
export async function handler(event){
  if(event.requestContext?.http){try{return await api(event);}catch{console.error('Clue sync API failed');return response(500,{error:'Sync unavailable'});}}
  if(event.Records){const batchItemFailures=[];for(const record of event.Records){try{await work(JSON.parse(record.body));}catch(e){console.error('Clue render failed',e.name);await metric('RenderFailures',1);batchItemFailures.push({itemIdentifier:record.messageId});}}return {batchItemFailures};}
  return reconcile();
}
