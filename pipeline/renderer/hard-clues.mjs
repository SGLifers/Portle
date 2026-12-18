import {portalGeometry} from './geometry.mjs';
import {projectCapturePoints} from './framing.mjs';
import {signedArea} from './camera-quality.mjs';

// All camera fitting, hidden-wall bounds and the final reveal remain unchanged.
// Choose five distinct source faces, preferring an area visible at each early
// viewpoint. This is still an exact count of faces, never a crop of an old PNG.
export function hardCapturePlan(scene,base,recipe){
  const ids=base.clues[5].walls;
  if(ids.length!==scene.nodes.length||new Set(ids).size!==ids.length||ids.length<6)throw Error('Hard clues require a complete whole-map plan');
  const outlines=new Map(scene.nodes.map(n=>[n.id,portalGeometry(n).outline])),chosen=[];
  for(let stage=0;stage<5;stage++){
    const area=id=>Math.abs(signedArea(projectCapturePoints(outlines.get(id),base.clues[stage].camera,recipe.width,recipe.height,base.fov||recipe.fov||47)));
    const available=ids.filter(id=>!chosen.includes(id));
    const next=available.find(id=>area(id)>=16)||available.reduce((best,id)=>area(id)>area(best)?id:best);
    chosen.push(next);
  }
  return {...base,policy:'one-more-portal-v1',framing:'whole-map',wallCount:ids.length,
    groups:[...chosen.map(id=>[id]),ids.filter(id=>!chosen.includes(id))],
    clues:base.clues.map((clue,stage)=>({...clue,walls:stage===5?[...ids]:chosen.slice(0,stage+1)}))};
}
