import {clueCapturePlan} from './atlas-batch.js';
import {portalGeometry,viewPoint} from './geometry.mjs';
import {layoutQuality} from './camera-quality.mjs';

const sub=(a,b)=>a.map((v,i)=>v-b[i]);
const dot=(a,b)=>a.reduce((sum,v,i)=>sum+v*b[i],0);
const unit=a=>{const length=Math.hypot(...a);return a.map(v=>v/length);};
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];

// Plan in logical pixels so higher-resolution output cannot change puzzle
// selection, camera fitting, readability thresholds or the fixed crop.
export function captureDimensions(recipe){
  const {width,height}=recipe,scale=recipe.captureScale??1;
  if(!Number.isInteger(width)||!Number.isInteger(height)||width<640||width>1920||height<400||height>1080||![1,2].includes(scale))throw Error('Unsupported capture dimensions');
  return {width,height,scale,outputWidth:width*scale,outputHeight:height*scale};
}

function basis(camera){
  const back=unit(sub(camera.position,camera.target)),right=unit(cross(back.map(v=>-v),[0,1,0]));
  return {back,right,up:cross(right,back.map(v=>-v))};
}

export function projectCapturePoints(points,camera,width,height,fov){
  const {back,right,up}=basis(camera),vertical=Math.tan(fov*Math.PI/360),horizontal=vertical*width/height;
  return points.map(point=>{
    const relative=sub(point,camera.position),depth=-dot(relative,back);
    if(!Number.isFinite(depth)||depth<=0)throw Error('Portal behind capture camera');
    return [(dot(relative,right)/(depth*horizontal)+1)*width/2,(1-dot(relative,up)/(depth*vertical))*height/2];
  });
}

export function captureCrop(points,camera,width,height,fov,padding=24){
  if(!points.length||points.some(p=>p.length!==3||p.some(v=>!Number.isFinite(v)))||![width,height,fov,padding].every(Number.isFinite)||width<=0||height<=0||fov<=0||fov>=180||padding<4||padding>=Math.min(width,height)/4)throw Error('Invalid capture framing');
  const projected=projectCapturePoints(points,camera,width,height,fov);
  const min=[0,1].map(axis=>Math.min(...projected.map(p=>p[axis]))),max=[0,1].map(axis=>Math.max(...projected.map(p=>p[axis])));
  if(min[0]<padding-1e-5||min[1]<padding-1e-5||max[0]>width-padding+1e-5||max[1]>height-padding+1e-5)throw Error('Portal outside padded capture frame');
  const left=Math.max(0,Math.floor(min[0]-padding+1e-7)),top=Math.max(0,Math.floor(min[1]-padding+1e-7));
  const right=Math.min(width,Math.ceil(max[0]+padding-1e-7)),bottom=Math.min(height,Math.ceil(max[1]+padding-1e-7));
  return {x:left,y:top,width:right-left,height:bottom-top};
}

export function fitCaptureFrame(points,pose,width,height,fov,padding=24){
  if(!points.length||points.some(p=>p.length!==3||p.some(v=>!Number.isFinite(v)))||![width,height,fov,padding].every(Number.isFinite)||width<=0||height<=0||fov<=0||fov>=180||padding<4||padding>=Math.min(width,height)/4)throw Error('Invalid capture framing');
  const {back,right,up}=basis(pose),vertical=Math.tan(fov*Math.PI/360),horizontal=vertical*width/height;
  const xLimit=1-2*padding/width,yLimit=1-2*padding/height;
  // Fit actual portal corners in this perspective, rather than fitting a large
  // bounding sphere. Hidden walls participate exactly like revealed walls.
  let distance=1;
  for(const point of points){
    const relative=sub(point,pose.target),towardEye=dot(relative,back);
    distance=Math.max(distance,towardEye+1,towardEye+Math.abs(dot(relative,right))/(horizontal*xLimit),towardEye+Math.abs(dot(relative,up))/(vertical*yLimit));
  }
  const camera={...pose,distance,position:pose.target.map((v,i)=>v+back[i]*distance)};
  if(camera.position.some(v=>!Number.isFinite(v)))throw Error('Invalid capture camera direction');
  return {camera,crop:captureCrop(points,camera,width,height,fov,padding)};
}

export function wholeMapCapturePlan(scene,recipe,seed){
  const points=scene.nodes.flatMap(node=>portalGeometry(node).outline);
  const box={min:[0,1,2].map(i=>Math.min(...points.map(p=>p[i]))),max:[0,1,2].map(i=>Math.max(...points.map(p=>p[i])))};
  const fov=recipe.fov||47;
  const plan=clueCapturePlan({seed,mapId:scene.mapId,wallIds:scene.nodes.map(n=>n.id),box,aspect:recipe.width/recipe.height,fov,distribution:recipe.distribution||'progressive',fixedCamera:true,cumulative:true,minimum:recipe.minimum||4});
  const padding=recipe.capturePadding??recipe.wholeMapPadding??24;
  let frame=fitCaptureFrame(points,plan.clues[0].camera,recipe.width,recipe.height,fov,padding),cameraQuality;
  if(recipe.cameraSelection!==undefined&&recipe.cameraSelection!=='readability-v1')throw Error('Unsupported camera selection');
  if(recipe.cameraSelection==='readability-v1'){
    const walls=scene.nodes.map(node=>({outline:portalGeometry(node).outline,center:viewPoint(node.position),normal:unit(viewPoint(node.normal))}));
    const quality=camera=>layoutQuality(walls.map(wall=>({polygon:projectCapturePoints(wall.outline,camera,recipe.width,recipe.height,fov),faceCosine:Math.min(1,Math.abs(dot(wall.normal,unit(sub(camera.position,wall.center)))))})));
    const baseline=quality(frame.camera);let best=baseline,candidateCount=1;
    // Include the prior seeded view, so optimization cannot worsen its score.
    // Search the same aerial elevation range, with a daily seeded azimuth phase.
    const first=plan.clues[0].camera;
    const consider=(azimuth,elevation)=>{
      const direction=[Math.cos(elevation)*Math.sin(azimuth),Math.sin(elevation),Math.cos(elevation)*Math.cos(azimuth)];
      const pose={...first,azimuth,elevation,position:first.target.map((v,i)=>v+direction[i]*first.distance)};
      const candidate=fitCaptureFrame(points,pose,recipe.width,recipe.height,fov,padding),score=quality(candidate.camera);candidateCount++;
      if(score.score<best.score-1e-9){frame=candidate;best=score;}
    };
    for(let turn=0;turn<16;turn++)for(const degrees of [35,50,65])consider(first.azimuth+turn*Math.PI/8,degrees*Math.PI/180);
    const coarse=frame.camera;
    for(const turn of [-1,0,1])for(const rise of [-1,0,1])if(turn||rise)consider(coarse.azimuth+turn*Math.PI/48,Math.max(35*Math.PI/180,Math.min(65*Math.PI/180,coarse.elevation+rise*5*Math.PI/180)));
    cameraQuality={policy:'readability-v1',candidateCount,baseline,selected:best};
  }
  for(const clue of plan.clues)clue.camera=frame.camera;
  return {...plan,crop:frame.crop,...(cameraQuality?{cameraQuality}:{})};
}
