import {createHash} from 'node:crypto';
export const sha=bytes=>createHash('sha256').update(bytes).digest('hex');
export function dateInZone(now,zone){const parts=new Intl.DateTimeFormat('en-CA',{timeZone:zone,year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(now);return ['year','month','day'].map(k=>parts.find(p=>p.type===k).value).join('-');}
export function addDays(day,n){const d=new Date(day+'T12:00:00Z');d.setUTCDate(d.getUTCDate()+n);return d.toISOString().slice(0,10);}
export function daysFor(config,now=new Date()){
  const today=dateInZone(now,config.timezone),start=today<config.firstDate?config.firstDate:today;
  const end=addDays(today,config.horizon);
  const out=[];for(let day=start;day<=end;day=addDays(day,1))out.push(day);return out;
}
export function planFor(config,day){
  const maps=[...config.maps].sort((a,b)=>sha(config.scheduleSeed+a.mapId).localeCompare(sha(config.scheduleSeed+b.mapId)));
  if(!maps.length)throw Error('Empty map pool');
  const index=Math.floor(Date.parse(day+'T12:00:00Z')/86400000)%maps.length;
  return {version:1,day,mapId:maps[index].mapId,seed:sha(config.scheduleSeed+':'+day),timezone:config.timezone};
}
export function contiguous(days,start){const ready=new Set(days);let n=0;while(ready.has(addDays(start,n)))n++;return n;}
export function validateManifest(m,day,config){
  if(m.version!==1||m.day!==day||m.generation!==config.generation||m.timezone!==config.timezone||!config.maps.some(x=>x.mapId===m.mapId))throw Error('Invalid manifest identity');
  if(!Array.isArray(m.images)||m.images.length!==6||new Set(m.images.map(i=>i.sha256)).size!==6)throw Error('Expected six distinct clues');
  for(const i of m.images)if(!/^[a-f0-9]{64}$/.test(i.sha256)||i.key!=='images/'+i.sha256+'.png'||!Number.isInteger(i.bytes)||i.bytes<100||i.bytes>8*1024*1024)throw Error('Invalid image reference');
  if(!Array.isArray(m.counts)||m.counts.length!==6||m.counts[5]!==m.wallCount||m.counts.some((n,i)=>!Number.isInteger(n)||n<1||(i&&n<m.counts[i-1])))throw Error('Invalid reveal counts');
  if(m.framing!==undefined&&!['whole-map','local-perspective'].includes(m.framing))throw Error('Invalid clue framing');
  if(m.sceneWallCount!==undefined&&(!Number.isInteger(m.sceneWallCount)||m.sceneWallCount<m.wallCount))throw Error('Invalid scene coverage');
  if(m.framing==='local-perspective'&&(!Number.isInteger(m.sceneWallCount)||m.wallCount>=m.sceneWallCount*.8||!Number.isFinite(m.medianPortalPixels)||m.medianPortalPixels<24))throw Error('Invalid local perspective coverage');
  if(m.connectionCounts!==undefined&&(!Array.isArray(m.connectionCounts)||m.connectionCounts.length!==6||m.connectionCounts.some((n,i)=>!Number.isInteger(n)||n<0||(i&&n<m.connectionCounts[i-1]))))throw Error('Invalid connection counts');
  if(m.connectionDisplay!==undefined||m.displayConnectionCounts!==undefined){
    if(m.connectionDisplay!=='one-per-wall-pair'||!Array.isArray(m.connectionCounts)||!Array.isArray(m.displayConnectionCounts)||m.displayConnectionCounts.length!==6||m.displayConnectionCounts.some((n,i)=>!Number.isInteger(n)||n<0||n>m.connectionCounts[i]||(i&&n<m.displayConnectionCounts[i-1])))throw Error('Invalid displayed connection counts');
  }
  if(m.connectionAnchors!==undefined&&(m.connectionAnchors!=='dashed-wall-tethers'||m.connectionDisplay!=='one-per-wall-pair'))throw Error('Invalid connection anchors');
  if(m.captureScale!==undefined&&![1,2].includes(m.captureScale))throw Error('Invalid capture scale');
  if(m.floorGrid!==undefined&&typeof m.floorGrid!=='boolean')throw Error('Invalid floor grid policy');
  if(m.cameraMotion!==undefined){
    const motion=m.cameraMotion;
    if(!motion||motion.policy!=='six-viewpoints-v1'||motion.views!==6||motion.sharedDistance!==true||motion.sharedFov!==true)throw Error('Invalid camera motion');
  }
  if(m.cameraQuality!==undefined){
    const q=m.cameraQuality,sequence=q?.policy==='readability-sequence-v1'||q?.policy==='local-readability-sequence-v1';
    const local=q?.policy==='local-readability-sequence-v1';
    if(!q||(!sequence&&q.policy!=='readability-v1')||q.candidateCount!==(sequence?(local?48:91):57)||m.framing!==(local?'local-perspective':'whole-map'))throw Error('Invalid camera quality policy');
    if(sequence&&(!m.cameraMotion||!Array.isArray(q.stages)||q.stages.length!==6))throw Error('Invalid camera sequence');
    for(const stage of sequence?q.stages:[q]){
      if(!stage?.baseline||!stage.selected)throw Error('Invalid camera quality');
      for(const stats of [stage.baseline,stage.selected]){
        for(const key of ['score','maxOverlap','overlapBurden','edgeOnPenalty','thinWallPenalty'])if(!Number.isFinite(stats[key])||stats[key]<0)throw Error('Invalid camera quality');
        if(['maxOverlap','edgeOnPenalty','thinWallPenalty'].some(key=>stats[key]>1))throw Error('Invalid camera quality');
        for(const key of ['overlapPairs','severeOverlapPairs','unreadableWalls'])if(!Number.isInteger(stats[key])||stats[key]<0)throw Error('Invalid camera quality');
        if(stats.unreadableWalls>m.wallCount||stats.overlapPairs>m.wallCount*(m.wallCount-1)/2||stats.severeOverlapPairs>stats.overlapPairs)throw Error('Invalid camera quality');
      }
      if(stage.selected.score>stage.baseline.score+1e-7)throw Error('Camera quality regressed');
    }
  }
  if(m.connectionValidation==='withheld-incomplete-collision'&&(!Array.isArray(m.connectionCounts)||m.connectionCounts.some(n=>n!==0)))throw Error('Unverified connection coverage');
  if(m.variants!==undefined){
    if(!m.variants||typeof m.variants!=='object'||Object.keys(m.variants).some(k=>k!=='hard'))throw Error('Invalid clue variants');
    const v=m.variants.hard;
    if(!v||v.policy!=='one-more-portal-v1'||v.framing!=='whole-map'||v.wallCount!==m.sceneWallCount||v.sceneWallCount!==m.sceneWallCount||v.wallCount<6||JSON.stringify(v.counts)!==JSON.stringify([1,2,3,4,5,v.wallCount]))throw Error('Invalid hard clue coverage');
    if(['version','day','mapId','generation','timezone','strategyVersion','sceneRevision','variants'].some(k=>k in v))throw Error('Invalid hard clue identity');
    validateManifest({...m,...v,variants:undefined},day,{...config,recipe:undefined});
  }
  if(config.recipe?.hardClues===true&&m.strategyVersion===config.recipe.version&&!m.variants?.hard)throw Error('Missing hard clue set');
  return m;
}
