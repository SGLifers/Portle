import {seededRandom,clueCapturePlan} from './atlas-batch.js';
import {portalGeometry,viewPoint} from './geometry.mjs';
import {captureCrop} from './framing.mjs';

const sub=(a,b)=>a.map((v,i)=>v-b[i]);
const dot=(a,b)=>a.reduce((n,v,i)=>n+v*b[i],0);
const unit=a=>{const n=Math.hypot(...a);return a.map(v=>v/n);};
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];

// Measure actual portal corners, not just centers: a close-up must not crop its
// selected walls or count a thin edge as a readable portal.
export function projectedPortal(outline,camera,aspect,fov,width,height){
  const forward=unit(sub(camera.target,camera.position)),right=unit(cross(forward,[0,1,0])),up=cross(right,forward);
  const vertical=Math.tan(fov*Math.PI/360),horizontal=vertical*aspect;
  const points=outline.map(p=>{
    const delta=sub(p,camera.position),depth=dot(delta,forward);
    return [dot(delta,right)/(depth*horizontal),dot(delta,up)/(depth*vertical),depth];
  });
  if(points.some(p=>!p.every(Number.isFinite)||p[2]<1||Math.abs(p[0])>.87||Math.abs(p[1])>.84))return null;
  const pixels=[0,1].map((axis)=>(Math.max(...points.map(p=>p[axis]))-Math.min(...points.map(p=>p[axis])))*[width,height][axis]/2);
  return {pixels,shortSide:Math.min(...pixels)};
}

export function localViewEnabled(mapId,settings){
  if(!settings?.enabled||mapId.startsWith('MAP_Simulation_')||mapId.startsWith('MAP_SG1_Simulation_')||mapId.startsWith('MAP_Community_'))return false;
  if(mapId.startsWith('MAP_SG1_'))return settings.categories?.includes('SG1')||false;
  const royale=new Set(['MAP_Erosion','MAP_Fracture','MAP_Glacier','MAP_Inferno','MAP_Outskirts','MAP_Sanctum']);
  return settings.categories?.includes(royale.has(mapId)?'Royale':'Arena')||false;
}

export function portalHasVisibleFace(item,selected,eye){
  const right=viewPoint(item.node.right),up=viewPoint(item.node.up);
  // Sample the face interior. Exclude walls completely hidden by nearer portal
  // faces, otherwise a fixed-camera reveal could add an invisible wall.
  return [-.35,0,.35].some(x=>[-.35,0,.35].some(y=>{
    const point=item.center.map((v,i)=>v+right[i]*item.node.width*x+up[i]*item.node.height*y),ray=sub(point,eye);
    return !selected.some(other=>{
      if(item===other)return false;
      const normal=viewPoint(other.node.normal),denominator=dot(ray,normal);
      if(Math.abs(denominator)<1e-8)return false;
      const t=dot(sub(other.center,eye),normal)/denominator;
      if(t<=0||t>=.9999)return false;
      const hit=eye.map((v,i)=>v+ray[i]*t-other.center[i]);
      const u=dot(hit,viewPoint(other.node.right))/(other.node.width/2),v=dot(hit,viewPoint(other.node.up))/(other.node.height/2);
      return other.node.shape==='circle'?u*u+v*v<=1:Math.abs(u)<=1&&Math.abs(v)<=1;
    });
  }));
}

export function localCapturePlan(scene,recipe,seed){
  const settings=recipe.localViews,aspect=recipe.width/recipe.height,fov=settings.fov??60;
  const minimum=settings.minimumWalls??9,maximum=settings.maximumWalls??36,radius=settings.radius??35;
  if(!Number.isInteger(minimum)||minimum<9||!Number.isInteger(maximum)||maximum<minimum||maximum>100||!Number.isFinite(radius)||radius<=0||!Number.isFinite(fov)||fov<35||fov>85)throw Error('Invalid local-view settings');
  const nodes=scene.nodes.map(node=>({node,center:viewPoint(node.position),outline:portalGeometry(node).outline}));
  const min=[0,1,2].map(i=>Math.min(...nodes.flatMap(n=>n.outline.map(p=>p[i]))));
  const max=[0,1,2].map(i=>Math.max(...nodes.flatMap(n=>n.outline.map(p=>p[i]))));
  const random=seededRandom(`${seed}:${scene.mapId}:local-view`);
  const anchors=nodes.filter(n=>Math.abs(n.node.normal[2])<.5&&n.node.width<30&&n.node.height<20).map(n=>({n,order:random()})).sort((a,b)=>a.order-b.order);
  const candidates=[];
  for(const {n:anchor} of anchors){
    const normal=unit([anchor.node.normal[0],0,anchor.node.normal[1]]);
    for(const distance of [8,12,18,26])for(const turn of [-.35,0,.35]){
      const direction=[normal[0]*Math.cos(turn)-normal[2]*Math.sin(turn),0,normal[0]*Math.sin(turn)+normal[2]*Math.cos(turn)];
      const eyeY=Math.max(min[1]+1.6,Math.min(max[1]-.5,anchor.center[1]-anchor.node.height/2+1.7));
      const position=[anchor.center[0]+direction[0]*distance,eyeY,anchor.center[2]+direction[2]*distance];
      // These are portal-only perspectives inside the map's horizontal bounds,
      // not claims of collision-verified player spawn/navigation positions.
      if([0,2].some(i=>position[i]<min[i]+.5||position[i]>max[i]-.5))continue;
      const target=[anchor.center[0],eyeY+.4,anchor.center[2]],camera={position,target,distance:Math.hypot(...sub(target,position))};
      let selected=[];
      for(const item of nodes){
        if(Math.hypot(item.center[0]-anchor.center[0],item.center[2]-anchor.center[2])>radius||Math.hypot(...sub(item.center,position))>radius*1.6)continue;
        const projection=projectedPortal(item.outline,camera,aspect,fov,recipe.width,recipe.height);
        if(projection&&projection.shortSide>=12)selected.push({...item,projection});
      }
      selected.sort((a,b)=>Math.hypot(...sub(a.center,anchor.center))-Math.hypot(...sub(b.center,anchor.center))||a.node.id.localeCompare(b.node.id));
      selected=selected.slice(0,maximum);
      // Keep a portion even on small arenas; never silently revert to a map-wide
      // view when the local planner cannot find a suitable perspective.
      if(selected.length<minimum||selected.length>=scene.nodes.length*.8)continue;
      const sizes=selected.map(n=>n.projection.shortSide).sort((a,b)=>a-b),median=sizes[Math.floor(sizes.length/2)];
      if(median<24)continue;
      const score=Math.min(selected.length,28)*3+Math.min(median,80)*.4;
      candidates.push({selected,camera,score,median});
    }
  }
  const topScore=Math.max(...candidates.map(c=>c.score));
  const preferred=candidates.filter(c=>c.score>=topScore*.8).map(c=>({...c,order:random()})).sort((a,b)=>a.order-b.order);
  const choices=[...preferred,...candidates.filter(c=>c.score<topScore*.8).sort((a,b)=>b.score-a.score)];
  let best;
  for(const choice of choices){
    const selected=choice.selected.filter(item=>portalHasVisibleFace(item,choice.selected,choice.camera.position));
    if(selected.length>=minimum){const sizes=selected.map(n=>n.projection.shortSide).sort((a,b)=>a-b),median=sizes[Math.floor(sizes.length/2)];if(median>=24){best={...choice,selected,median};break;}}
  }
  if(!best)throw Error('No readable local portal perspective found');
  const wallIds=best.selected.map(n=>n.node.id);
  const plan=clueCapturePlan({seed,mapId:scene.mapId,wallIds,box:{min,max},aspect,fov,minimum:recipe.minimum||4,fixedCamera:true,cumulative:true,distribution:recipe.distribution||'progressive'});
  // A fixed perspective gives each reveal context; the day seed chooses a new
  // local area/viewpoint. The final clue still shows this area, not the map.
  for(const clue of plan.clues)clue.camera=best.camera;
  const crop=captureCrop(best.selected.flatMap(item=>item.outline),best.camera,recipe.width,recipe.height,fov,recipe.capturePadding??24);
  return {...plan,fov,crop,wallCount:wallIds.length,sceneWallCount:scene.nodes.length,framing:'local-perspective',medianPortalPixels:best.median};
}
