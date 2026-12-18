import test from 'node:test';
import assert from 'node:assert/strict';
import {wholeMapCapturePlan} from '../renderer/framing.mjs';
import {hardCapturePlan} from '../renderer/hard-clues.mjs';
import {validateManifest} from '../core.mjs';

const scene={mapId:'MAP_Test',nodes:Array.from({length:40},(_,i)=>({id:String(i),position:[i*3,(i%7)*4,(i%5)*2],normal:[1,0,0],right:[0,1,0],up:[0,0,1],width:3,height:5,shape:'rectangle'}))};
const recipe={width:1280,height:800,fov:47,capturePadding:24,cameraSelection:'readability-sequence-v1'};

test('hard clues reveal exactly one additional actual face until the full final map',()=>{
 const base=wholeMapCapturePlan(scene,recipe,'hard-test'),before=structuredClone(base),hard=hardCapturePlan(scene,base,recipe);
 assert.deepEqual(hard.clues.map(c=>c.walls.length),[1,2,3,4,5,40]);assert.equal(hard.policy,'one-more-portal-v1');
 assert.equal(new Set(hard.clues[4].walls).size,5);assert.deepEqual(hard.clues[5].walls,base.clues[5].walls);
 assert.equal(new Set(hard.groups.flat()).size,40);assert.deepEqual(hard.groups.map(g=>g.length),[1,1,1,1,1,35]);
 for(let i=0;i<6;i++){
  assert.deepEqual(hard.clues[i].camera,base.clues[i].camera);
  if(i)assert.ok(hard.clues[i-1].walls.every(id=>hard.clues[i].walls.includes(id)));
 }
 assert.deepEqual(hard.crop,base.crop);assert.deepEqual(base,before);
 assert.deepEqual(hardCapturePlan(scene,base,recipe),hard);
 const local=structuredClone(base);local.clues[5].walls=local.clues[5].walls.slice(0,15);
 assert.throws(()=>hardCapturePlan(scene,local,recipe),/whole-map/);
});

test('hard variant manifests reject incomplete coverage, altered identity and malformed images',()=>{
 const images=Array.from({length:6},(_,i)=>({sha256:String(i).repeat(64),key:'images/'+String(i).repeat(64)+'.png',bytes:1000}));
 const hard={policy:'one-more-portal-v1',images,counts:[1,2,3,4,5,40],wallCount:40,sceneWallCount:40,framing:'whole-map'};
 const m={version:1,day:'2026-12-17',mapId:'MAP_Test',generation:'g',timezone:'UTC',strategyVersion:'v13',images,counts:[4,8,15,20,30,40],wallCount:40,sceneWallCount:40,framing:'whole-map',variants:{hard}};
 const config={maps:[{mapId:'MAP_Test'}],generation:'g',timezone:'UTC',recipe:{version:'v13',hardClues:true}};
 validateManifest(m,m.day,config);
 for(const edit of [s=>delete s.variants,s=>s.variants.hard.counts[3]=5,s=>s.variants.hard.wallCount=39,s=>s.variants.hard.images=s.images.slice(1),s=>s.variants.hard.images[0].key='../secret',s=>s.variants.hard.policy='guess',s=>s.variants.hard.mapId='other',s=>s.variants.hard.framing='local-perspective']){
  const bad=structuredClone(m);edit(bad);assert.throws(()=>validateManifest(bad,m.day,config));
 }
 const frozen={...m,strategyVersion:'v12'};delete frozen.variants;validateManifest(frozen,m.day,config);
});
