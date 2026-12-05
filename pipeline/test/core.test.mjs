import test from 'node:test';import assert from 'node:assert/strict';
import {daysFor,planFor,dateInZone,contiguous,validateManifest} from '../core.mjs';
import {progressiveGroupSizes,clueCapturePlan} from '../renderer/atlas-batch.js';
const config={timezone:'America/Los_Angeles',firstDate:'2026-12-05',horizon:14,generation:'v1',scheduleSeed:'test',maps:[{mapId:'A'},{mapId:'B'}]};
test('buffer covers fourteen future days across timezone and DST boundaries',()=>{
 assert.equal(dateInZone(new Date('2026-12-05T01:00:00Z'),config.timezone),'2026-12-04');
 assert.equal(daysFor(config,new Date('2026-12-05T01:00:00Z')).length,14);
 assert.equal(daysFor(config,new Date('2026-12-08T12:00:00Z')).length,15);
 const days=daysFor({...config,firstDate:'2026-03-01'},new Date('2026-03-08T12:00:00Z'));assert.equal(new Set(days).size,15);
});
test('frozen-map planning is reproducible and independent of rendering recipe',()=>{
 assert.deepEqual(planFor(config,'2026-12-05'),planFor({...config,generation:'v2',recipe:{version:'different'}},'2026-12-05'));
 assert.notEqual(planFor(config,'2026-12-05').mapId,planFor(config,'2026-12-06').mapId);
 assert.equal(contiguous(['2026-12-05','2026-12-07'],'2026-12-05'),1);
});
test('progression has exact coverage and configurable strategy minimum',()=>{
 assert.deepEqual(progressiveGroupSizes(50),[5,7,8,9,10,11]);
 for(let total=6;total<700;total++){
  const sizes=progressiveGroupSizes(total);assert.equal(sizes.reduce((a,b)=>a+b,0),total);assert.ok(sizes[0]>=4);
 }
 const input={seed:'real-seed',mapId:'test',wallIds:Array.from({length:54},(_,i)=>''+i),box:{min:[0,0,0],max:[10,10,10]},aspect:1.6};
 const plan=clueCapturePlan(input);assert.equal(new Set(plan.groups.flat()).size,54);assert.equal(plan.clues[5].walls.length,54);
 assert.deepEqual(clueCapturePlan(input),plan);assert.notDeepEqual(progressiveGroupSizes(54,6),progressiveGroupSizes(54,4));
});
test('manifest rejects incomplete clues, wrong generations and unsafe object keys',()=>{
 const m={version:1,day:'2026-12-05',generation:'v1',timezone:config.timezone,mapId:'A',images:Array.from({length:6},(_,i)=>({sha256:(''+i).repeat(64),key:'images/'+(''+i).repeat(64)+'.png',bytes:1000})),counts:[4,8,12,16,20,24],wallCount:24};
 validateManifest(m,m.day,config);
 validateManifest({...m,captureScale:2,floorGrid:false},m.day,config);
 for(const extra of [{captureScale:0},{captureScale:1.5},{captureScale:4},{floorGrid:'false'}])assert.throws(()=>validateManifest({...m,...extra},m.day,config));
 const stats={score:1,maxOverlap:.2,overlapBurden:.1,overlapPairs:2,severeOverlapPairs:0,edgeOnPenalty:0,thinWallPenalty:0,unreadableWalls:0};
 const quality={...m,framing:'whole-map',cameraQuality:{policy:'readability-v1',candidateCount:57,baseline:stats,selected:{...stats,score:.9}}};
 validateManifest(quality,m.day,config);
 const motion={policy:'six-viewpoints-v1',views:6,sharedDistance:true,sharedFov:true};
 const sequence={...m,framing:'whole-map',cameraMotion:motion,cameraQuality:{policy:'readability-sequence-v1',candidateCount:91,stages:Array.from({length:6},()=>({baseline:stats,selected:{...stats,score:.9}}))}};
 validateManifest(sequence,m.day,config);
 for(const edit of [s=>s.cameraMotion.views=5,s=>s.cameraMotion.sharedDistance=false,s=>delete s.cameraMotion,s=>s.cameraQuality.stages.pop(),s=>s.cameraQuality.stages[5].selected.score=5,s=>s.cameraQuality.candidateCount=57]){const bad=structuredClone(sequence);edit(bad);assert.throws(()=>validateManifest(bad,m.day,config));}
 for(const edit of [q=>q.candidateCount=0,q=>q.policy='random',q=>q.selected.score=2,q=>q.selected.maxOverlap=2,q=>q.selected.unreadableWalls=25,q=>q.selected.overlapPairs=-1,q=>q.selected.severeOverlapPairs=3]){const bad=structuredClone(quality);edit(bad.cameraQuality);assert.throws(()=>validateManifest(bad,m.day,config));}
 validateManifest({...m,connectionCounts:[0,0,1,4,8,12]},m.day,config);
 const display={...m,connectionCounts:[0,0,1,4,8,12],displayConnectionCounts:[0,0,1,3,5,8],connectionDisplay:'one-per-wall-pair'};
 validateManifest(display,m.day,config);
 validateManifest({...display,connectionAnchors:'dashed-wall-tethers'},m.day,config);
 assert.throws(()=>validateManifest({...display,connectionAnchors:'checked-travel'},m.day,config));
 assert.throws(()=>validateManifest({...m,connectionAnchors:'dashed-wall-tethers'},m.day,config));
 for(const bad of [{...display,displayConnectionCounts:[0,0,2,3,5,8]},{...display,displayConnectionCounts:[0,0,1,0,5,8]},{...display,displayConnectionCounts:[0,1]},{...display,connectionCounts:undefined},{...display,connectionDisplay:'all-links'},{...display,connectionDisplay:undefined},{...display,displayConnectionCounts:undefined}])assert.throws(()=>validateManifest(bad,m.day,config));
 const local={...m,framing:'local-perspective',sceneWallCount:500,medianPortalPixels:40};
 validateManifest(local,m.day,config);
 validateManifest({...local,cameraMotion:motion,cameraQuality:{...sequence.cameraQuality,policy:'local-readability-sequence-v1',candidateCount:48}},m.day,config);
 for(const bad of [{...local,sceneWallCount:24},{...local,sceneWallCount:undefined},{...local,medianPortalPixels:5},{...local,framing:'invented'}])assert.throws(()=>validateManifest(bad,m.day,config));
 for(const bad of [{...m,generation:'old'},{...m,images:m.images.slice(1)},{...m,images:m.images.map(i=>({...i,key:'../secret'}))},{...m,counts:[4,8,12,16,20,23]},{...m,connectionCounts:[0,2,1,4,8,12]},{...m,connectionCounts:[0,1]}])assert.throws(()=>validateManifest(bad,m.day,config));
});
