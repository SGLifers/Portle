import test from 'node:test';
import assert from 'node:assert/strict';
import {portalGeometry,viewPoint,guideLayout,portalConnections,visibleConnections,displayConnections,connectionTethers,strokeGeometry} from '../renderer/geometry.mjs';
const sub=(a,b)=>a.map((v,i)=>v-b[i]);
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];

test('front faces follow source normals for vertical, horizontal, and reversed portals',()=>{
  for(const [normal,right,up] of [
    [[1,0,0],[0,1,0],[0,0,1]],
    [[-1,0,0],[0,1,0],[0,0,1]],
    [[0,0,1],[1,0,0],[0,1,0]],
    [[0,0,-1],[1,0,0],[0,1,0]],
  ])for(const shape of ['rectangle','circle']){
    const geometry=portalGeometry({position:[10,-20,30],width:4,height:6,normal,right,up,shape});
    const points=Array.from({length:geometry.vertices.length/3},(_,i)=>geometry.vertices.slice(i*3,i*3+3));
    for(let i=0;i<geometry.indices.length;i+=3){
      const [a,b,c]=geometry.indices.slice(i,i+3).map(n=>points[n]);
      const n=cross(sub(b,a),sub(c,a));
      assert.ok(n.reduce((sum,v,j)=>sum+v*viewPoint(normal)[j],0)>0,'Triangle faces away from source normal');
    }
    assert.deepEqual(points[0],[10,30,-20]);
  }
});

test('grid stays below the map and scales without disclosing coordinates',()=>{
  for(const size of [1,100,2000]){
    const min=[-size,-size/2,-size],max=[size,size/2,size],layout=guideLayout(min,max);
    assert.ok(layout.origin[1]<min[1]);assert.ok(layout.size>Math.hypot(2*size,2*size));
    assert.ok(layout.divisions>0&&layout.divisions<=60);assert.deepEqual([layout.origin[0],layout.origin[2]],[0,0]);
  }
});

test('connections reveal neither endpoint until both portals are visible',()=>{
  const scene={nodes:[{id:'A'},{id:'B'},{id:'C'}],routes:{version:1,validation:'asset-collision-proxy',edges:[
    {source:'A',target:'B',path:[[0,0,0],[1,0,0]]},
    {source:'B',target:'C',path:[[1,0,0],[2,0,0]]},
  ]}};
  const edges=portalConnections(scene,true);
  assert.equal(visibleConnections(edges,new Set(['A'])).length,0);
  assert.equal(visibleConnections(edges,new Set(['A','C'])).length,0);
  assert.deepEqual(visibleConnections(edges,new Set(['A','B'])),[edges[0]]);
  assert.equal(visibleConnections(edges,new Set(['A','B','C'])).length,2);
  assert.deepEqual(visibleConnections(edges,new Set()),[]);
});

test('display collapses directions and face variants using an existing checked ray',()=>{
  const edges=[
    {source:'B',target:'A',path:[[9,0,0],[0,0,0]]},
    {source:'A',target:'B',path:[[1,0,0],[10,0,0]]},
    {source:'A',target:'B',path:[[-1,0,0],[10,0,0]]},
    {source:'C',target:'B',path:[[20,1,0],[10,0,0]]},
  ],before=structuredClone(edges),visible=new Set(['A','B','C']);
  const shown=displayConnections(edges,visible);
  assert.equal(shown.length,2);assert.ok(shown.every(e=>edges.includes(e)));
  assert.equal(new Set(shown.map(e=>JSON.stringify([e.source,e.target].sort()))).size,2);
  assert.ok(shown.some(e=>e.source==='C'&&e.target==='B'),'One-way direction was altered');
  assert.deepEqual(displayConnections([...edges].reverse(),visible),shown);
  assert.deepEqual(edges,before,'Underlying directed graph was changed');
});

test('display never invents links or exposes hidden partners, and stays stable between reveals',()=>{
  const edges=[{source:'B',target:'A',path:[[9,0,0],[0,0,0]]},{source:'A',target:'B',path:[[1,0,0],[10,0,0]]},{source:'B',target:'C',path:[[11,0,0],[20,0,0]]}];
  assert.deepEqual(displayConnections(edges,new Set(['A','isolated'])),[]);
  const first=displayConnections(edges,new Set(['A','B','isolated'])),later=displayConnections(edges,new Set(['A','B','C','isolated']));
  assert.equal(first.length,1);assert.equal(later.length,2);assert.ok(later.includes(first[0]));
  assert.ok(later.every(e=>e.source!=='isolated'&&e.target!=='isolated'));
});

test('route rendering rejects absent provenance, unknown endpoints, and invalid paths',()=>{
  assert.throws(()=>portalConnections({nodes:[]},true),/missing/);
  assert.deepEqual(portalConnections({nodes:[]}),[]);
  const scene={nodes:[{id:'A'},{id:'B'}],routes:{version:1,validation:'asset-collision-proxy',edges:[{source:'A',target:'B',path:[[0,0,0],[1,0,0]]}]}};
  for(const change of [
    s=>s.routes.validation='estimated',s=>s.routes.edges[0].target='hidden',
    s=>s.routes.edges[0].target='A',s=>s.routes.edges[0].path[1][0]=NaN,
    s=>s.routes.edges[0].path.push([2,0,0]),
  ]){const bad=structuredClone(scene);change(bad);assert.throws(()=>portalConnections(bad,true));}
});

test('SG1 checked routes require matching native collision provenance',()=>{
 const hash='a'.repeat(64),scene={mapId:'MAP_SG1_Stadium',source:{kind:'sg1-installed-map',root:'/Game/Maps/Stadium',executableSha256:hash,exportSha256:hash,collisionExportSha256:hash},nodes:[{id:'A'},{id:'B'}],routes:{version:1,model:'sg1-static-aim-v1',validation:'asset-collision-proxy',collisionExportSha256:hash,edges:[{source:'A',target:'B',path:[[1,0,0],[10,0,0]]}]}};
 assert.equal(portalConnections(scene,true).length,1);
 for(const change of [s=>delete s.source.collisionExportSha256,s=>s.routes.collisionExportSha256='b'.repeat(64),s=>s.routes.model='guessed',s=>s.source.root='/Game/Maps/Other']){const bad=structuredClone(scene);change(bad);assert.throws(()=>portalConnections(bad,true),/provenance/);}
});

test('wall tethers touch both ends without moving checked shots or leaking hidden partners',()=>{
  const nodes=[{id:'A',position:[0,0,0]},{id:'B',position:[10,0,0]},{id:'C',position:[20,0,0]}];
  const edges=[{source:'A',target:'B',path:[[1,0,1],[10,0,0]]},{source:'B',target:'C',path:[[11,0,0],[20,0,1]]}];
  const before=structuredClone(edges),shown=displayConnections(edges,new Set(['A','B']));
  assert.deepEqual(connectionTethers(shown,nodes),[[[0,0,0],[1,0,1]]]);
  assert.deepEqual(connectionTethers(displayConnections(edges,new Set(['A'])),nodes),[]);
  const all=connectionTethers(displayConnections(edges,new Set(['A','B','C'])),nodes);
  assert.ok(all.some(s=>JSON.stringify(s)===JSON.stringify([[20,0,0],[20,0,1]])),'Offset target lost its wall tether');
  assert.deepEqual(edges,before);
  assert.throws(()=>connectionTethers(shown,[]),/Missing connection wall/);
  assert.equal(connectionTethers([...shown,...shown],nodes).length,1,'Identical tethers should not overdraw');
});

test('batched strokes retain original endpoints with no cross-segment triangles',()=>{
  const segments=[[[1,2,3],[4,5,6]],[[-10,0,1],[2,0,1]]],before=structuredClone(segments),data=strokeGeometry(segments);
  assert.deepEqual(segments,before);
  assert.equal(data.positions.length,24);assert.equal(data.indices.length,12);
  for(let i=0;i<2;i++){
    assert.deepEqual(data.positions.slice(i*12,i*12+12),[...segments[i][0],...segments[i][0],...segments[i][1],...segments[i][1]]);
    assert.ok(data.indices.slice(i*6,i*6+6).every(n=>Math.floor(n/4)===i));
    assert.deepEqual(data.starts.slice(i*12,i*12+3),segments[i][0]);
    assert.deepEqual(data.ends.slice(i*12,i*12+3),segments[i][1]);
  }
  assert.equal(strokeGeometry([]).indices.length,0);
  for(const segments of [[[[0,0,NaN],[1,2,3]]],[[[0,0],[1,2,3]]],[[[0,0,0]]]])assert.throws(()=>strokeGeometry(segments),/Invalid stroke segment/);
});

test('Community saves can explicitly withhold unverified routes but cannot smuggle edges',()=>{
 const scene={mapId:'MAP_Community_test',nodes:[{id:'A'},{id:'B'}],source:{kind:'community-map-save',root:'MAP_Community_test',saveSha256:'a'.repeat(64),worldSha256:'b'.repeat(64),prototypeSha256:'c'.repeat(64)},routes:{version:1,validation:'withheld-incomplete-collision',reason:'Runtime construction collision unavailable',edges:[]}};
 assert.deepEqual(portalConnections(scene,true),[]);
 const hidden=structuredClone(scene);hidden.routes.edges.push({source:'A',target:'B',path:[[0,0,0],[1,0,0]]});assert.throws(()=>portalConnections(hidden,true));
 const arena=structuredClone(scene);delete arena.source;assert.throws(()=>portalConnections(arena,true));
 const mislabeled=structuredClone(scene);mislabeled.mapId='MAP_Academy';assert.throws(()=>portalConnections(mislabeled,true));
 const missingProvenance=structuredClone(scene);delete missingProvenance.source.saveSha256;assert.throws(()=>portalConnections(missingProvenance,true));
});

test('SG1 route withholding requires installed provenance and the exact map root',()=>{
 const scene={mapId:'MAP_SG1_Stadium',nodes:[{id:'A'},{id:'B'}],source:{kind:'sg1-installed-map',root:'/Game/Maps/Stadium',executableSha256:'a'.repeat(64),exportSha256:'b'.repeat(64)},routes:{version:1,validation:'withheld-incomplete-collision',reason:'SG1 collision unverified',edges:[]}};
 assert.deepEqual(portalConnections(scene,true),[]);
 for(const change of [s=>s.source.root='/Game/Maps/Other',s=>delete s.source.executableSha256,s=>s.mapId='MAP_Stadium',s=>s.routes.edges.push({source:'A',target:'B',path:[[0,0,0],[1,0,0]]})]){
  const bad=structuredClone(scene);change(bad);assert.throws(()=>portalConnections(bad,true));
 }
});
