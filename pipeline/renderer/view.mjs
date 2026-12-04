import * as THREE from './three.js';
import {clueCapturePlan} from './atlas-batch.js';
let renderer,world,camera,plan,objects;
const vec=p=>new THREE.Vector3(p[0],p[2],p[1]);
window.prepare=(scene,recipe,seed)=>{
  if(!Number.isInteger(recipe.width)||!Number.isInteger(recipe.height)||recipe.width<640||recipe.width>1920||recipe.height<400||recipe.height>1080)throw Error('Unsupported dimensions');
  renderer=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});renderer.setPixelRatio(1);renderer.setSize(recipe.width,recipe.height);renderer.setClearColor(recipe.background||'#0d141d');document.body.replaceChildren(renderer.domElement);
  world=new THREE.Scene();camera=new THREE.PerspectiveCamera(recipe.fov||47,recipe.width/recipe.height,.1,100000);camera.up.set(0,1,0);objects=new Map();const bounds=new THREE.Box3();
  for(const n of scene.nodes){
    const center=vec(n.position),right=vec(n.right).multiplyScalar(n.width/2),up=vec(n.up).multiplyScalar(n.height/2);
    let outline=[center.clone().sub(right).sub(up),center.clone().add(right).sub(up),center.clone().add(right).add(up),center.clone().sub(right).add(up)];
    if(n.shape==='circle')outline=Array.from({length:48},(_,i)=>center.clone().addScaledVector(right,Math.cos(i/48*Math.PI*2)).addScaledVector(up,Math.sin(i/48*Math.PI*2)));
    for(const p of outline)bounds.expandByPoint(p);
    const vertices=[...center.toArray(),...outline.flatMap(v=>v.toArray())],indices=[];
    for(let i=0;i<outline.length;i++)indices.push(0,i+1,(i+1)%outline.length+1);
    const geometry=new THREE.BufferGeometry();geometry.setAttribute('position',new THREE.Float32BufferAttribute(vertices,3));geometry.setIndex(indices);
    const mesh=new THREE.Mesh(geometry,new THREE.MeshBasicMaterial({color:recipe.color||'#60cbbf',side:THREE.DoubleSide,transparent:true,opacity:.46,depthWrite:false}));
    const line=new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(outline),new THREE.LineBasicMaterial({color:recipe.outline||'#91ffe8',transparent:true,opacity:.65}));
    world.add(mesh,line);objects.set(n.id,[mesh,line]);
  }
  plan=clueCapturePlan({seed,mapId:scene.mapId,wallIds:scene.nodes.map(n=>n.id),box:{min:bounds.min.toArray(),max:bounds.max.toArray()},aspect:recipe.width/recipe.height,fov:recipe.fov||47,distribution:recipe.distribution||'progressive',fixedCamera:!!recipe.fixedCamera,cumulative:true,minimum:recipe.minimum||4});
  const counts=plan.clues.map(c=>c.walls.length);if(counts.length!==6||counts[5]!==scene.nodes.length||counts.some((n,i)=>i&&n<counts[i-1]))throw Error('Incomplete clue coverage');
  return {counts};
};
window.renderClue=stage=>{
  const clue=plan.clues[stage],visible=new Set(clue.walls);
  for(const [id,items] of objects)for(const item of items)item.visible=visible.has(id);
  camera.position.fromArray(clue.camera.position);camera.lookAt(new THREE.Vector3().fromArray(clue.camera.target));camera.far=Math.max(5000,clue.camera.distance*4);camera.updateProjectionMatrix();renderer.render(world,camera);
  const gl=renderer.getContext(),pixels=new Uint8Array(gl.drawingBufferWidth*gl.drawingBufferHeight*4);gl.readPixels(0,0,gl.drawingBufferWidth,gl.drawingBufferHeight,gl.RGBA,gl.UNSIGNED_BYTE,pixels);
  let changed=0;const first=pixels.slice(0,3);for(let i=0;i<pixels.length;i+=4)if(Math.abs(pixels[i]-first[0])+Math.abs(pixels[i+1]-first[1])+Math.abs(pixels[i+2]-first[2])>15)changed++;
  return changed;
};
