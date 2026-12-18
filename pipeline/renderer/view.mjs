import * as THREE from './three.js';
import {wholeMapCapturePlan,captureDimensions} from './framing.mjs';
import {portalGeometry,guideLayout,portalConnections,visibleConnections,displayConnections,connectionTethers,viewPoint} from './geometry.mjs';
import {stroke,segmentStrokes,segmentGeometry} from './stroke.mjs';
import {localCapturePlan,localViewEnabled} from './local-views.mjs';
import {hardCapturePlan} from './hard-clues.mjs';
let renderer,world,camera,plan,objects,guides,gizmo,gizmoCamera,recipe,connections,routeLines,routeTethers,routeNodes;
let sourceScene,captureSeed;

function orientationGizmo(){
  const scene=new THREE.Scene();
  for(const [label,direction,color] of [['X',[1,0,0],'#c64f59'],['Y',[0,0,1],'#85ad38'],['Z',[0,1,0],'#3888e8']]){
    const vector=new THREE.Vector3(...direction);
    scene.add(new THREE.ArrowHelper(vector,new THREE.Vector3(),.8,color,.14,.08));
    const canvas=document.createElement('canvas');canvas.width=canvas.height=64;
    const context=canvas.getContext('2d');context.fillStyle=color;context.beginPath();context.arc(32,32,28,0,Math.PI*2);context.fill();
    context.fillStyle='#17202a';context.font='bold 37px sans-serif';context.textAlign='center';context.textBaseline='middle';context.fillText(label,32,34);
    const sprite=new THREE.Sprite(new THREE.SpriteMaterial({map:new THREE.CanvasTexture(canvas),depthTest:false}));
    sprite.scale.setScalar(.33);sprite.position.copy(vector.multiplyScalar(.98));scene.add(sprite);
  }
  return scene;
}

function groundGuides(bounds){
  const group=new THREE.Group(),layout=guideLayout(bounds.min.toArray(),bounds.max.toArray());
  if(recipe.grid.lines!==false)for(const [density,color,opacity] of [[5,recipe.grid.minor,.12],[1,recipe.grid.major,.3]]){
    const grid=new THREE.GridHelper(layout.size,layout.divisions*density,color,color);
    grid.material.transparent=true;grid.material.opacity=opacity;grid.material.depthWrite=false;group.add(grid);
  }
  for(const [direction,color] of [[[1,0,0],'#d65160'],[[0,0,1],'#87b840']]){
    const d=new THREE.Vector3(...direction).multiplyScalar(layout.size/2);
    const start=d.clone().negate().toArray(),end=d.toArray(),width=recipe.grid.axisWidth||3.5;
    for(const [tint,pixels,order] of [['#232323',width+2,1],[color,width,2]]){
      const line=stroke(start,end,tint,pixels,[recipe.width,recipe.height],order);
      line.position.y=.04;group.add(line);
    }
  }
  group.position.fromArray(layout.origin);return group;
}

window.prepare=(scene,settings,seed)=>{
  sourceScene=scene;captureSeed=seed;
  recipe=settings;
  const capture=captureDimensions(recipe);
  renderer=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});renderer.setPixelRatio(capture.scale);renderer.setSize(recipe.width,recipe.height);renderer.setClearColor(recipe.background||'#0d141d');document.body.replaceChildren(renderer.domElement);
  world=new THREE.Scene();camera=new THREE.PerspectiveCamera(recipe.fov||47,recipe.width/recipe.height,.1,100000);camera.up.set(0,1,0);objects=new Map();const bounds=new THREE.Box3();
  for(const node of scene.nodes){
    const data=portalGeometry(node),geometry=new THREE.BufferGeometry();
    geometry.setAttribute('position',new THREE.Float32BufferAttribute(data.vertices,3));geometry.setIndex(data.indices);geometry.computeVertexNormals();
    for(const p of data.outline)bounds.expandByPoint(new THREE.Vector3(...p));
    const items=[];
    if(recipe.backColor){
      for(const [side,color] of [[THREE.FrontSide,recipe.color],[THREE.BackSide,recipe.backColor]])items.push(new THREE.Mesh(geometry,new THREE.MeshBasicMaterial({color,side})));
    }else items.push(new THREE.Mesh(geometry,new THREE.MeshBasicMaterial({color:recipe.color||'#60cbbf',side:THREE.DoubleSide,transparent:true,opacity:.46,depthWrite:false})));
    if(recipe.outline)items.push(new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(data.outline.map(p=>new THREE.Vector3(...p))),new THREE.LineBasicMaterial({color:recipe.outline,transparent:true,opacity:.45})));
    world.add(...items);objects.set(node.id,items);
  }
  plan=localViewEnabled(scene.mapId,recipe.localViews)?localCapturePlan(scene,recipe,seed):wholeMapCapturePlan(scene,recipe,seed);
  camera.fov=plan.fov||recipe.fov||47;
  const selected=new Set(plan.clues[5].walls),guideBounds=new THREE.Box3();
  for(const node of scene.nodes)if(selected.has(node.id))for(const point of portalGeometry(node).outline)guideBounds.expandByPoint(new THREE.Vector3(...point));
  if(recipe.grid?.enabled){guides=groundGuides(guideBounds);world.add(guides);}else guides=null;
  connections=recipe.routes?.enabled?portalConnections(scene,true):[];
  const routeColor=recipe.routes?.color||'#cbb0ff',routeWidth=recipe.routes?.width??1,routeStyle={opacity:recipe.routes?.opacity??.3};
  if(!Number.isFinite(routeWidth)||routeWidth<=0||routeWidth>4)throw Error('Unsupported route width');
  routeLines=segmentStrokes(routeColor,routeWidth,[recipe.width,recipe.height],3,routeStyle);world.add(routeLines);
  routeNodes=scene.nodes;
  routeTethers=segmentStrokes(routeColor,routeWidth,[recipe.width,recipe.height],3,{...routeStyle,dashSize:.18,gapSize:.12});world.add(routeTethers);
  gizmo=recipe.axes?orientationGizmo():null;gizmoCamera=new THREE.OrthographicCamera(-1.4,1.4,1.4,-1.4,.1,10);
  return captureMetadata();
};
function captureMetadata(){
  const scene=sourceScene,capture=captureDimensions(recipe),wallCount=plan.wallCount||scene.nodes.length;
  const counts=plan.clues.map(c=>c.walls.length);if(counts.length!==6||counts[5]!==wallCount||counts.some((n,i)=>i&&(plan.framing?n<=counts[i-1]:n<counts[i-1])))throw Error('Incomplete clue coverage');
  return {counts,wallCount,sceneWallCount:scene.nodes.length,framing:plan.framing||'whole-map',medianPortalPixels:plan.medianPortalPixels,crop:plan.crop,...(plan.policy?{policy:plan.policy}:{}),...(plan.cameraQuality?{cameraQuality:plan.cameraQuality}:{}),...(plan.cameraMotion?{cameraMotion:plan.cameraMotion}:{}),captureScale:capture.scale,floorGrid:!!recipe.grid?.enabled&&recipe.grid.lines!==false,connectionCounts:plan.clues.map(c=>visibleConnections(connections,new Set(c.walls)).length),displayConnectionCounts:plan.clues.map(c=>displayConnections(connections,new Set(c.walls)).length),connectionDisplay:'one-per-wall-pair',...(recipe.routes?.tethers?{connectionAnchors:'dashed-wall-tethers'}:{})};
}
window.prepareHardClues=()=>{
  const base=plan.framing==='local-perspective'?wholeMapCapturePlan(sourceScene,recipe,captureSeed):plan;
  plan=hardCapturePlan(sourceScene,base,recipe);camera.fov=plan.fov||recipe.fov||47;
  if(guides){world.remove(guides);guides.traverse(obj=>{obj.geometry?.dispose();obj.material?.dispose();});}
  const bounds=new THREE.Box3();
  for(const node of sourceScene.nodes)for(const point of portalGeometry(node).outline)bounds.expandByPoint(new THREE.Vector3(...point));
  guides=recipe.grid?.enabled?groundGuides(bounds):null;if(guides)world.add(guides);
  return captureMetadata();
};
window.renderClue=stage=>{
  const clue=plan.clues[stage],visible=new Set(clue.walls);
  for(const [id,items] of objects)for(const item of items)item.visible=visible.has(id);
  const shown=displayConnections(connections,visible);
  routeLines.geometry.dispose();routeLines.geometry=segmentGeometry(shown.map(e=>e.path.map(viewPoint)));
  const anchors=recipe.routes?.tethers?connectionTethers(shown,routeNodes):[];
  routeTethers.geometry.dispose();routeTethers.geometry=segmentGeometry(anchors.map(s=>s.map(viewPoint)));
  camera.position.fromArray(clue.camera.position);camera.lookAt(new THREE.Vector3().fromArray(clue.camera.target));camera.far=Math.max(5000,clue.camera.distance*4);camera.updateProjectionMatrix();
  // Check portal pixels alone. Guides must not make an invisible clue pass.
  if(guides)guides.visible=false;
  routeLines.visible=false;
  routeTethers.visible=false;
  renderer.render(world,camera);
  const gl=renderer.getContext(),pixels=new Uint8Array(gl.drawingBufferWidth*gl.drawingBufferHeight*4);gl.readPixels(0,0,gl.drawingBufferWidth,gl.drawingBufferHeight,gl.RGBA,gl.UNSIGNED_BYTE,pixels);
  let changed=0;const first=pixels.slice(0,3);for(let i=0;i<pixels.length;i+=4)if(Math.abs(pixels[i]-first[0])+Math.abs(pixels[i+1]-first[1])+Math.abs(pixels[i+2]-first[2])>15)changed++;
  if(guides)guides.visible=true;
  routeLines.visible=true;
  routeTethers.visible=true;
  renderer.render(world,camera);
  if(gizmo){
    const size=90;
    gizmoCamera.position.copy(camera.position).sub(new THREE.Vector3(...clue.camera.target)).normalize().multiplyScalar(4);gizmoCamera.lookAt(0,0,0);
    renderer.autoClear=false;renderer.clearDepth();renderer.setViewport(recipe.width-size-12,recipe.height-size-12,size,size);renderer.render(gizmo,gizmoCamera);renderer.setViewport(0,0,recipe.width,recipe.height);renderer.autoClear=true;
  }
  return changed;
};
