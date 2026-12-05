// Unreal is Z-up; the screenshot camera uses Three's Y-up coordinates.
export const viewPoint=p=>[p[0],p[2],p[1]];
const add=(a,b)=>a.map((v,i)=>v+b[i]);
const sub=(a,b)=>a.map((v,i)=>v-b[i]);
const scale=(a,n)=>a.map(v=>v*n);
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const dot=(a,b)=>a.reduce((n,v,i)=>n+v*b[i],0);

export function portalGeometry(node){
  const center=viewPoint(node.position),right=scale(viewPoint(node.right),node.width/2),up=scale(viewPoint(node.up),node.height/2);
  const outline=node.shape==='circle'
    ?Array.from({length:48},(_,i)=>add(add(center,scale(right,Math.cos(i/48*Math.PI*2))),scale(up,Math.sin(i/48*Math.PI*2))))
    :[sub(sub(center,right),up),sub(add(center,right),up),add(add(center,right),up),add(sub(center,right),up)];
  // Swapping Y/Z reverses handedness. Wind faces toward the actual wall normal
  // so pink/purple describe a consistent physical side, including floor portals.
  const normal=viewPoint(node.normal),facing=dot(cross(sub(outline[1],center),sub(outline[2],center)),normal);
  if(!Number.isFinite(facing)||Math.abs(facing)<1e-12)throw Error('Invalid portal orientation');
  const indices=[];
  for(let i=0;i<outline.length;i++){
    const a=i+1,b=(i+1)%outline.length+1;
    indices.push(0,...(facing>0?[a,b]:[b,a]));
  }
  return {vertices:[...center,...outline.flat()],outline,indices};
}

export function guideLayout(min,max){
  const span=max.map((v,i)=>v-min[i]);
  const radius=Math.max(1,Math.hypot(...span)/2);
  const desired=Math.max(40,Math.hypot(span[0],span[2])*6);
  const unit=10**Math.floor(Math.log10(desired/60));
  const step=[1,2,5,10].find(n=>n*unit>=desired/60)*unit;
  const divisions=Math.ceil(desired/step);
  // Recenter orientation guides on the map. No map coordinates are printed.
  return {size:divisions*step,divisions,origin:[(min[0]+max[0])/2,min[1]-Math.max(.5,radius*.015),(min[2]+max[2])/2]};
}

export function portalConnections(scene,required=false){
  if(!scene.routes){if(required)throw Error('Collision-checked portal routes are missing');return [];}
  const graph=scene.routes,ids=new Set(scene.nodes.map(n=>n.id));
  // Community saves contain live construction instructions, not the baked
  // collision graphs used by installed arenas. Explicitly withhold unverified
  // routes while retaining genuine portal clues; never substitute guessed edges.
  const community=scene.mapId?.startsWith('MAP_Community_')&&scene.source?.kind==='community-map-save'&&scene.source.root===scene.mapId&&['saveSha256','worldSha256','prototypeSha256'].every(k=>/^[a-f0-9]{64}$/.test(scene.source[k]||''));
  const sg1=scene.mapId?.startsWith('MAP_SG1_')&&scene.source?.kind==='sg1-installed-map'&&scene.source.root==='/Game/Maps/'+scene.mapId.slice(8)&&['executableSha256','exportSha256'].every(k=>/^[a-f0-9]{64}$/.test(scene.source[k]||''));
  if((community||sg1)&&graph.version===1&&graph.validation==='withheld-incomplete-collision'&&Array.isArray(graph.edges)&&graph.edges.length===0&&typeof graph.reason==='string'&&graph.reason.length>0)return [];
  if(graph.version!==1||graph.validation!=='asset-collision-proxy'||!Array.isArray(graph.edges))throw Error('Unverified portal routes');
  if(scene.mapId?.startsWith('MAP_SG1_')&&(!sg1||graph.model!=='sg1-static-aim-v1'||!/^[a-f0-9]{64}$/.test(scene.source.collisionExportSha256||'')||graph.collisionExportSha256!==scene.source.collisionExportSha256))throw Error('Unverified SG1 collision provenance');
  for(const edge of graph.edges){
    if(edge.source===edge.target||!ids.has(edge.source)||!ids.has(edge.target)||!Array.isArray(edge.path)||edge.path.length!==2||edge.path.some(p=>!Array.isArray(p)||p.length!==3||p.some(v=>!Number.isFinite(v))))throw Error('Invalid portal connection');
  }
  return graph.edges;
}

// An edge never reveals the position of a portal absent from this clue.
export const visibleConnections=(edges,visible)=>edges.filter(e=>visible.has(e.source)&&visible.has(e.target));

// Keep one existing checked ray per unordered wall pair. Do not manufacture a
// center-to-center segment: that segment was never collision checked. Stable
// ordering keeps the representative unchanged as additional walls are revealed.
export function displayConnections(edges,visible){
  const pairs=new Map();
  for(const edge of visibleConnections(edges,visible)){
    const key=JSON.stringify([edge.source,edge.target].sort());
    const rank=JSON.stringify([edge.source,edge.target,edge.path]);
    if(!pairs.has(key)||rank<pairs.get(key).rank)pairs.set(key,{rank,edge});
  }
  return [...pairs.keys()].sort().map(key=>pairs.get(key).edge);
}

// Visual tethers connect wall centres to the sampled shot endpoints. Keep these
// separate from checked rays: the wall-to-eye segment is a diagram aid, not a
// collision-validated shot or player movement. Call after display filtering so
// hidden walls and suppressed reciprocal rays cannot leak through the tethers.
export function connectionTethers(edges,nodes){
  const byId=new Map(nodes.map(n=>[n.id,n])),segments=new Map();
  for(const edge of edges)for(const [id,point] of [[edge.source,edge.path[0]],[edge.target,edge.path[1]]]){
    const center=byId.get(id)?.position;
    if(!center||center.length!==3||center.some(v=>!Number.isFinite(v)))throw Error('Missing connection wall');
    if(Math.hypot(...sub(center,point))<1e-4)continue;
    const segment=[center,point],key=JSON.stringify(segment);
    segments.set(key,segment);
  }
  return [...segments.keys()].sort().map(k=>segments.get(k));
}

// Expand each original segment into a screen-width quad, keeping the endpoints
// intact. Native WebGL lines stay one physical pixel wide even at 2x capture.
export function strokeGeometry(segments){
  const data={positions:[],starts:[],ends:[],sides:[],alongs:[],indices:[]};
  for(const segment of segments){
    if(!Array.isArray(segment)||segment.length!==2||segment.some(p=>!Array.isArray(p)||p.length!==3||p.some(v=>!Number.isFinite(v))))throw Error('Invalid stroke segment');
    const [start,end]=segment,base=data.positions.length/3;
    data.positions.push(...start,...start,...end,...end);
    for(let i=0;i<4;i++){data.starts.push(...start);data.ends.push(...end);}
    data.sides.push(-1,1,-1,1);data.alongs.push(0,0,1,1);
    data.indices.push(base,base+2,base+1,base+2,base+3,base+1);
  }
  return data;
}
