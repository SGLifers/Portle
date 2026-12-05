import test from 'node:test';
import assert from 'node:assert/strict';
import {intersectPolygons,signedArea,layoutQuality} from '../renderer/camera-quality.mjs';
import {wholeMapCapturePlan,projectCapturePoints,captureSequenceCrop} from '../renderer/framing.mjs';
import {portalGeometry} from '../renderer/geometry.mjs';

const square=(x,y,size=20)=>[[x,y],[x+size,y],[x+size,y+size],[x,y+size]];
const wall=(polygon,faceCosine=1)=>({polygon,faceCosine});

test('face intersections handle winding, containment and touching edges',()=>{
  const a=square(0,0),b=square(10,0);
  assert.equal(Math.abs(signedArea(intersectPolygons(a,b))),200);
  assert.equal(Math.abs(signedArea(intersectPolygons([...a].reverse(),[...b].reverse()))),200);
  assert.equal(Math.abs(signedArea(intersectPolygons(a,square(3,3,2)))),4);
  assert.equal(Math.abs(signedArea(intersectPolygons(a,square(20,0)))),0);
  assert.equal(Math.abs(signedArea(intersectPolygons(a,square(30,0)))),0);
});

test('overlap score uses actual faces instead of overlapping bounding boxes',()=>{
  const a=[[0,0],[20,20],[20,21],[0,1]],b=[[0,3],[20,23],[20,24],[0,4]];
  const q=layoutQuality([wall(a),wall(b)]);
  assert.equal(q.overlapPairs,0);assert.equal(q.maxOverlap,0);
  assert.ok(q.thinWallPenalty>0,'Thin diagonal face escaped readability penalty');
});

test('quality penalizes stacking, edge-on faces and unreadably small walls',()=>{
  const clean=layoutQuality([wall(square(0,0)),wall(square(40,0))]);
  const stacked=layoutQuality([wall(square(0,0)),wall(square(0,0))]);
  const edge=layoutQuality([wall(square(0,0),.01)]),small=layoutQuality([wall(square(0,0,1))]);
  assert.equal(clean.score,0);assert.equal(stacked.maxOverlap,1);assert.equal(stacked.severeOverlapPairs,1);
  assert.ok(stacked.score>clean.score);assert.ok(edge.score>clean.score);assert.ok(small.score>clean.score);
  assert.equal(edge.unreadableWalls,1);assert.equal(small.unreadableWalls,1);
  assert.equal(layoutQuality([wall([[0,0],[1,1],[2,2]])]).unreadableWalls,1);
  for(const bad of [[],[wall([])],[wall(square(0,0),NaN)],[wall(square(0,0),-1)]])assert.throws(()=>layoutQuality(bad));
});

test('angle search improves a layered layout without moving walls or changing any reveal',()=>{
  const scene={mapId:'MAP_Layered',nodes:Array.from({length:40},(_,i)=>({id:String(i),position:[i*3,(i%7)*4,(i%5)*2],normal:[1,0,0],right:[0,1,0],up:[0,0,1],width:3,height:5,shape:i%2?'circle':'rectangle'}))};
  const before=structuredClone(scene),recipe={width:1280,height:800,fov:47,capturePadding:24,minimum:4};
  const old=wholeMapCapturePlan(scene,recipe,'camera-test'),plan=wholeMapCapturePlan(scene,{...recipe,cameraSelection:'readability-v1'},'camera-test');
  assert.equal(plan.cameraQuality.candidateCount,57);
  assert.ok(plan.cameraQuality.selected.score<plan.cameraQuality.baseline.score);
  assert.deepEqual(plan.groups,old.groups);assert.deepEqual(plan.clues.map(c=>c.walls),old.clues.map(c=>c.walls));
  for(const clue of plan.clues)assert.deepEqual(clue.camera,plan.clues[0].camera);
  const projected=projectCapturePoints(scene.nodes.flatMap(n=>portalGeometry(n).outline),plan.clues[0].camera,1280,800,47);
  for(const p of projected)assert.ok(p[0]>=plan.crop.x+23.99&&p[0]<=plan.crop.x+plan.crop.width-23.99&&p[1]>=plan.crop.y+23.99&&p[1]<=plan.crop.y+plan.crop.height-23.99);
  assert.deepEqual(wholeMapCapturePlan(scene,{...recipe,cameraSelection:'readability-v1'},'camera-test'),plan);
  assert.deepEqual(wholeMapCapturePlan(scene,{...recipe,cameraSelection:'readability-v1',captureScale:2},'camera-test'),plan);
  assert.deepEqual(scene,before);assert.equal(old.cameraQuality,undefined);
  assert.throws(()=>wholeMapCapturePlan(scene,{...recipe,cameraSelection:'unknown'},'camera-test'));
});

test('six viewpoints rotate around the whole map with one radius, field of view and padded crop',()=>{
  const scene={mapId:'MAP_SG1_Test',nodes:Array.from({length:40},(_,i)=>({id:String(i),position:[i*3,(i%7)*4,(i%5)*2],normal:[1,0,0],right:[0,1,0],up:[0,0,1],width:3,height:5,shape:i%2?'circle':'rectangle'}))};
  const before=structuredClone(scene),recipe={width:1280,height:800,fov:47,capturePadding:24,minimum:4,cameraSelection:'readability-sequence-v1'};
  const plan=wholeMapCapturePlan(scene,recipe,'rotate'),old=wholeMapCapturePlan(scene,{...recipe,cameraSelection:'readability-v1'},'rotate');
  assert.deepEqual(plan.groups,old.groups);assert.deepEqual(plan.clues.map(c=>c.walls),old.clues.map(c=>c.walls));
  assert.equal(new Set(plan.clues.map(c=>JSON.stringify(c.camera.position))).size,6);
  assert.equal(new Set(plan.clues.map(c=>c.camera.distance)).size,1);
  assert.deepEqual(plan.cameraMotion,{policy:'six-viewpoints-v1',views:6,sharedDistance:true,sharedFov:true});
  assert.equal(plan.cameraQuality.candidateCount,91);assert.equal(plan.cameraQuality.stages.length,6);
  for(const stage of plan.cameraQuality.stages)assert.ok(stage.selected.score<=stage.baseline.score+1e-7);
  const points=scene.nodes.flatMap(n=>portalGeometry(n).outline);
  for(const clue of plan.clues){
    assert.deepEqual(clue.camera.target,plan.clues[0].camera.target);
    assert.ok(Math.abs(Math.hypot(...clue.camera.position.map((v,i)=>v-clue.camera.target[i]))-clue.camera.distance)<1e-7);
    for(const p of projectCapturePoints(points,clue.camera,1280,800,47)){
      assert.ok(p[0]>=plan.crop.x+23.99&&p[0]<=plan.crop.x+plan.crop.width-23.99);
      assert.ok(p[1]>=plan.crop.y+23.99&&p[1]<=plan.crop.y+plan.crop.height-23.99);
    }
  }
  assert.deepEqual(wholeMapCapturePlan(scene,{...recipe,captureScale:2},'rotate'),plan);
  assert.notDeepEqual(wholeMapCapturePlan(scene,recipe,'another-day').clues[0].camera,plan.clues[0].camera);
  assert.deepEqual(scene,before);
  for(const [width,height,fov,padding] of [[NaN,800,47,24],[1280,0,47,24],[1280,800,180,24],[1280,800,47,0]])assert.throws(()=>captureSequenceCrop(points,plan.clues.map(c=>c.camera),width,height,fov,padding));
  assert.throws(()=>captureSequenceCrop([[NaN,0,0]],plan.clues.map(c=>c.camera),1280,800,47,24));
});
