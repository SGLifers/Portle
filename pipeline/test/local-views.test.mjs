import test from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from '../renderer/vendor/three.module.js';
import {localCapturePlan,localViewEnabled,projectedPortal,portalHasVisibleFace} from '../renderer/local-views.mjs';
import {portalGeometry} from '../renderer/geometry.mjs';

const recipe={width:1280,height:800,minimum:4,distribution:'progressive',localViews:{enabled:true,categories:['Arena','Royale'],fov:60,minimumWalls:9,maximumWalls:36,radius:35}};
function fixture(){
  const nodes=Array.from({length:81},(_,i)=>({id:String(i),position:[0,(i%9)*5-20,Math.floor(i/9)*3+2],normal:[1,0,0],right:[0,1,0],up:[0,0,1],width:3,height:2,shape:'rectangle'}));
  nodes.push(...[-30,30].map(x=>({...nodes[0],id:'edge'+x,position:[x,0,2]})));
  return {mapId:'MAP_Stadium',nodes};
}

test('local views target Arena/Royale while preserving Simulation/Community strategies',()=>{
  for(const map of ['MAP_Stadium','MAP_Outskirts','MAP_Sanctum'])assert.equal(localViewEnabled(map,recipe.localViews),true);
  for(const map of ['MAP_Simulation_Hectic','MAP_Community_JumpPartySick'])assert.equal(localViewEnabled(map,recipe.localViews),false);
  assert.equal(localViewEnabled('MAP_Stadium',{...recipe.localViews,categories:['Royale']}),false);
  assert.equal(localViewEnabled('MAP_Stadium',{...recipe.localViews,enabled:false}),false);
  assert.equal(localViewEnabled('MAP_SG1_Stadium',{...recipe.localViews,categories:['SG1']}),true);
  assert.equal(localViewEnabled('MAP_SG1_Simulation_Alpha',{...recipe.localViews,categories:['SG1']}),false);
  assert.equal(localViewEnabled('MAP_SG1_Stadium',recipe.localViews),false);
});

test('local perspective stays within bounds, frames readable uncropped walls and completes only its area',()=>{
  const scene=fixture(),plan=localCapturePlan(scene,recipe,'test'),camera=plan.clues[0].camera;
  assert.equal(plan.framing,'local-perspective');assert.equal(plan.sceneWallCount,83);
  assert.ok(plan.wallCount>=9&&plan.wallCount<=36&&plan.wallCount<83*.8);
  assert.ok(camera.position[0]>-30&&camera.position[0]<30);assert.ok(camera.position[2]>-21.5&&camera.position[2]<21.5);
  assert.ok(Math.abs(camera.position[1]-camera.target[1])<1,'Perspective is near level rather than an aerial fit');
  assert.ok(plan.medianPortalPixels>=24);
  for(const [i,clue] of plan.clues.entries()){
    assert.deepEqual(clue.camera,camera);
    if(i)assert.ok(clue.walls.length>plan.clues[i-1].walls.length);
    for(const id of clue.walls){
      const node=scene.nodes.find(n=>n.id===id),projection=projectedPortal(portalGeometry(node).outline,camera,1.6,60,1280,800);
      assert.ok(projection&&projection.shortSide>=12);
    }
  }
  assert.equal(plan.clues[5].walls.length,plan.wallCount);
  assert.equal(new Set(plan.groups.flat()).size,plan.wallCount);
});

test('day seed reproduces the same view and varies future areas without mutating source',()=>{
  const scene=fixture(),before=structuredClone(scene),plan=localCapturePlan(scene,recipe,'first');
  assert.deepEqual(localCapturePlan(scene,recipe,'first'),plan);
  const views=new Set(Array.from({length:6},(_,i)=>JSON.stringify(localCapturePlan(scene,recipe,'day'+i).clues[0].camera)));
  assert.ok(views.size>1);assert.deepEqual(scene,before);
});

test('local clues rotate six times at a shared zoom while every selected wall stays framed',()=>{
  const scene=fixture(),rotating={...recipe,cameraSelection:'readability-sequence-v1'},plan=localCapturePlan(scene,rotating,'rotation-test');
  assert.equal(new Set(plan.clues.map(c=>JSON.stringify(c.camera.position))).size,6);
  assert.equal(new Set(plan.clues.map(c=>c.camera.distance)).size,1);
  assert.equal(plan.cameraMotion.views,6);assert.equal(plan.cameraQuality.candidateCount,48);
  const all=plan.clues[5].walls.map(id=>scene.nodes.find(n=>n.id===id));
  for(const clue of plan.clues){
    for(const node of all){
      const projection=projectedPortal(portalGeometry(node).outline,clue.camera,1.6,60,1280,800);
      assert.ok(projection&&projection.shortSide>=12);
    }
    assert.ok(clue.camera.position[0]>-30&&clue.camera.position[0]<30);
    assert.ok(clue.camera.position[2]>-21.5&&clue.camera.position[2]<21.5);
  }
  assert.deepEqual(localCapturePlan(scene,{...rotating,captureScale:2},'rotation-test'),plan);
  assert.ok(plan.wallCount>=9&&plan.wallCount<scene.nodes.length*.8);
});

test('local viewpoint crop includes unrevealed selected walls without moving the camera',()=>{
  const scene=fixture(),normal=localCapturePlan(scene,{...recipe,capturePadding:24},'local-crop'),small=localCapturePlan(scene,{...recipe,capturePadding:12},'local-crop');
  assert.deepEqual(normal.clues.map(c=>c.camera),small.clues.map(c=>c.camera));
  assert.deepEqual(normal.clues.map(c=>c.walls),small.clues.map(c=>c.walls));
  assert.equal(normal.crop.width-small.crop.width,24);assert.equal(normal.crop.height-small.crop.height,24);
  assert.ok(normal.crop.width<recipe.width&&normal.crop.height<recipe.height);
  assert.ok(normal.clues[0].walls.length<normal.wallCount);
  for(const clue of normal.clues)assert.deepEqual(clue.camera,normal.clues[0].camera);
  const pose=normal.clues[0].camera,camera=new THREE.PerspectiveCamera(normal.fov,1.6,.1,100000);
  camera.position.fromArray(pose.position);camera.lookAt(...pose.target);camera.updateMatrixWorld(true);
  for(const id of normal.clues[5].walls)for(const point of portalGeometry(scene.nodes.find(n=>n.id===id)).outline){
    const p=new THREE.Vector3(...point).project(camera),x=(p.x+1)*640,y=(1-p.y)*400;
    assert.ok(x>=normal.crop.x+23.99&&x<=normal.crop.x+normal.crop.width-23.99);
    assert.ok(y>=normal.crop.y+23.99&&y<=normal.crop.y+normal.crop.height-23.99);
  }
});

test('a wall completely behind a nearer portal face does not become a reveal',()=>{
  const node=fixture().nodes[0],front={node:{...node,width:6,height:6},center:[0,0,0]},back={node,center:[-2,0,0]};
  const eye=[10,0,0];
  assert.equal(portalHasVisibleFace(front,[front,back],eye),true);
  assert.equal(portalHasVisibleFace(back,[front,back],eye),false);
  const beside={...back,center:[-2,0,8]};
  assert.equal(portalHasVisibleFace(beside,[front,beside],eye),true);
});

test('local framing rejects cropped, behind-camera, invalid and insufficient views',()=>{
  const camera={position:[0,0,0],target:[0,0,-10]};
  assert.equal(projectedPortal([[0,0,1],[1,1,1]],camera,1.6,60,1280,800),null);
  assert.equal(projectedPortal([[100,0,-10],[101,1,-10]],camera,1.6,60,1280,800),null);
  assert.throws(()=>localCapturePlan(fixture(),{...recipe,localViews:{...recipe.localViews,minimumWalls:2}},'test'),/Invalid/);
  assert.throws(()=>localCapturePlan({...fixture(),nodes:fixture().nodes.slice(0,3)},recipe,'test'),/No readable/);
});
