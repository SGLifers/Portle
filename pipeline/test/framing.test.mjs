import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as THREE from '../renderer/vendor/three.module.js';
import {captureCrop,fitCaptureFrame,wholeMapCapturePlan,captureDimensions} from '../renderer/framing.mjs';
import {portalGeometry} from '../renderer/geometry.mjs';
import {localViewEnabled} from '../renderer/local-views.mjs';

function project(points,pose,width=1280,height=800,fov=47){
  const camera=new THREE.PerspectiveCamera(fov,width/height,.1,100000);
  camera.position.fromArray(pose.position);camera.lookAt(...pose.target);camera.updateMatrixWorld(true);
  return points.map(point=>{const p=new THREE.Vector3(...point).project(camera);return [(p.x+1)*width/2,(1-p.y)*height/2];});
}

test('tight framing leaves only the configured margin around the projected outer walls',()=>{
  for(const spans of [[100,3,4],[2,60,5],[20,15,30]]){
    const points=Array.from({length:8},(_,i)=>spans.map((v,j)=>(i>>j&1?1:-1)*v));
    const pose={target:[0,0,0],position:[150,180,140]};
    const {camera,crop}=fitCaptureFrame(points,pose,1280,800,47,24),projected=project(points,camera);
    for(const axis of [0,1]){
      const start=axis?crop.y:crop.x,size=axis?crop.height:crop.width;
      const near=Math.min(...projected.map(p=>p[axis]))-start,far=start+size-Math.max(...projected.map(p=>p[axis]));
      assert.ok(near>=23.999&&near<=25.001,`Near buffer ${near}`);
      assert.ok(far>=23.999&&far<=25.001,`Far buffer ${far}`);
    }
    assert.ok(crop.width<=1280&&crop.height<=800&&crop.width>48&&crop.height>48);
  }
});

test('hidden walls determine the same camera and crop as fully revealed walls',()=>{
  const scene={mapId:'MAP_Simulation_Test',nodes:Array.from({length:40},(_,i)=>({id:String(i),position:[i*3,(i%7)*4,(i%5)*2],normal:[1,0,0],right:[0,1,0],up:[0,0,1],width:3,height:5,shape:i%2?'circle':'rectangle'}))};
  const recipe={width:1280,height:800,fov:47,capturePadding:24,minimum:4};
  const plan=wholeMapCapturePlan(scene,recipe,'crop-test'),allPoints=scene.nodes.flatMap(n=>portalGeometry(n).outline);
  assert.ok(plan.clues[0].walls.length<scene.nodes.length);
  for(const clue of plan.clues){
    assert.deepEqual(clue.camera,plan.clues[0].camera);
    for(const point of project(allPoints,clue.camera)){
      assert.ok(point[0]>=plan.crop.x+23.99&&point[0]<=plan.crop.x+plan.crop.width-23.99);
      assert.ok(point[1]>=plan.crop.y+23.99&&point[1]<=plan.crop.y+plan.crop.height-23.99);
    }
  }
  assert.equal(plan.clues[5].walls.length,scene.nodes.length);
  assert.deepEqual(wholeMapCapturePlan(scene,recipe,'crop-test'),plan);
  assert.notDeepEqual(wholeMapCapturePlan(scene,recipe,'another-day').clues[0].camera,plan.clues[0].camera);
});

test('framing rejects invalid points, camera directions and buffers',()=>{
  const pose={target:[0,0,0],position:[10,10,10]};
  for(const points of [[],[[NaN,0,0]],[[0,0]]])assert.throws(()=>fitCaptureFrame(points,pose,1280,800,47,24));
  for(const padding of [0,-1,200,Infinity])assert.throws(()=>fitCaptureFrame([[0,0,0]],pose,1280,800,47,padding));
  assert.throws(()=>fitCaptureFrame([[0,0,0]],{target:[0,0,0],position:[0,0,0]},1280,800,47,24));
  assert.throws(()=>captureCrop([[1000,1000,1000]],pose,1280,800,47,24));
});

test('2x output preserves the exact logical camera, crop and reveals',()=>{
  const scene={mapId:'MAP_Test',nodes:Array.from({length:36},(_,i)=>({id:String(i),position:[i*3,(i%7)*4,(i%5)*2],normal:[1,0,0],right:[0,1,0],up:[0,0,1],width:3,height:5,shape:'rectangle'}))};
  const recipe={width:1280,height:800,fov:47,capturePadding:24,minimum:4};
  assert.deepEqual(captureDimensions(recipe),{width:1280,height:800,scale:1,outputWidth:1280,outputHeight:800});
  assert.deepEqual(captureDimensions({...recipe,captureScale:2}),{width:1280,height:800,scale:2,outputWidth:2560,outputHeight:1600});
  assert.deepEqual(wholeMapCapturePlan(scene,recipe,'quality'),wholeMapCapturePlan(scene,{...recipe,captureScale:2},'quality'));
  for(const bad of [{captureScale:0},{captureScale:1.5},{captureScale:4},{width:2560},{height:1600}])assert.throws(()=>captureDimensions({...recipe,...bad}));
});

test('active capture recipe doubles output, removes the floor grid and preserves axes and Royale views',()=>{
  const recipe=JSON.parse(fs.readFileSync(new URL('../recipe.json',import.meta.url)));
  assert.equal(recipe.axes,false);assert.equal(recipe.capturePadding,24);
  assert.equal(recipe.fixedCamera,false);assert.equal(recipe.cameraSelection,'readability-sequence-v1');
  assert.equal(recipe.captureScale,2);assert.equal(recipe.grid.lines,false);
  assert.equal(recipe.grid.enabled,true);assert.equal(recipe.grid.axisWidth,3.5);assert.equal(recipe.routes.width,1);
  assert.equal(localViewEnabled('MAP_Outskirts',recipe.localViews),true);
  for(const map of ['MAP_Stadium','MAP_Simulation_Hectic','MAP_Community_test','MAP_SG1_Stadium','MAP_SG1_Simulation_Alpha'])assert.equal(localViewEnabled(map,recipe.localViews),false);
});
