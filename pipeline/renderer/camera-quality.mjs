const sub=(a,b)=>a.map((v,i)=>v-b[i]);
const cross=(a,b)=>a[0]*b[1]-a[1]*b[0];
export const signedArea=polygon=>polygon.reduce((sum,p,i)=>{const q=polygon[(i+1)%polygon.length];return sum+cross(p,q);},0)/2;

// Projected portal outlines are convex, including the sampled circular walls.
// Clip the actual faces, rather than their boxes (which overcount diagonal walls).
export function intersectPolygons(subject,clip){
  let output=subject;const winding=Math.sign(signedArea(clip));
  if(!winding)return [];
  for(let i=0;i<clip.length&&output.length;i++){
    const a=clip[i],edge=sub(clip[(i+1)%clip.length],a),input=output;output=[];
    const side=p=>winding*cross(edge,sub(p,a));
    for(let j=0;j<input.length;j++){
      const p=input[j],q=input[(j+1)%input.length],sp=side(p),sq=side(q);
      if(sp>=0)output.push(p);
      if((sp>=0)!==(sq>=0)){const t=sp/(sp-sq);output.push(p.map((v,k)=>v+(q[k]-v)*t));}
    }
  }
  return output;
}

function shortSide(polygon){
  // Minimum caliper width detects thin diagonal faces that have large AABBs.
  let width=Infinity;
  for(let i=0;i<polygon.length;i++){
    const edge=sub(polygon[(i+1)%polygon.length],polygon[i]),length=Math.hypot(...edge);
    if(length<1e-8)continue;
    const projections=polygon.map(p=>cross(edge,p)/length);
    width=Math.min(width,Math.max(...projections)-Math.min(...projections));
  }
  return Number.isFinite(width)?width:0;
}

export function layoutQuality(walls){
  if(!walls.length)throw Error('Missing camera walls');
  const projected=walls.map(wall=>{
    const polygon=wall.polygon;
    if(!Array.isArray(polygon)||polygon.length<3||polygon.some(p=>!Array.isArray(p)||p.length!==2||p.some(v=>!Number.isFinite(v)))||!Number.isFinite(wall.faceCosine)||wall.faceCosine<0||wall.faceCosine>1)throw Error('Invalid projected wall');
    return {polygon,area:Math.abs(signedArea(polygon)),width:shortSide(polygon),faceCosine:wall.faceCosine,
      min:[0,1].map(i=>Math.min(...polygon.map(p=>p[i]))),max:[0,1].map(i=>Math.max(...polygon.map(p=>p[i])))};
  });
  let overlap=0,maxOverlap=0,overlapPairs=0,severeOverlapPairs=0;
  for(let i=0;i<projected.length;i++)for(let j=i+1;j<projected.length;j++){
    const a=projected[i],b=projected[j],smaller=Math.min(a.area,b.area);
    if(smaller<1e-6||[0,1].some(k=>a.max[k]<=b.min[k]||b.max[k]<=a.min[k]))continue;
    const fraction=Math.min(1,Math.abs(signedArea(intersectPolygons(a.polygon,b.polygon)))/smaller);
    if(fraction<1e-5)continue;
    overlap+=fraction;maxOverlap=Math.max(maxOverlap,fraction);overlapPairs++;
    if(fraction>=.8)severeOverlapPairs++;
  }
  const count=walls.length,mean=fn=>projected.reduce((sum,p)=>sum+fn(p),0)/count;
  const overlapBurden=overlap/count;
  const edgeOnPenalty=mean(p=>(Math.max(0,.15-p.faceCosine)/.15)**2);
  const thinWallPenalty=mean(p=>(Math.max(0,8-p.width)/8)**2);
  const unreadableWalls=projected.filter(p=>p.width<2||p.faceCosine<.025).length;
  const score=2*maxOverlap+6*overlapBurden+6*severeOverlapPairs/count+2*edgeOnPenalty+2*thinWallPenalty+12*unreadableWalls/count;
  return {score,maxOverlap,overlapBurden,overlapPairs,severeOverlapPairs,edgeOnPenalty,thinWallPenalty,unreadableWalls};
}
