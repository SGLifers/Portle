import * as THREE from './three.js';
import {strokeGeometry} from './geometry.mjs';

export function segmentGeometry(segments){
  const data=strokeGeometry(segments),geometry=new THREE.BufferGeometry();
  for(const [name,values,size] of [['position',data.positions,3],['lineStart',data.starts,3],['lineEnd',data.ends,3],['side',data.sides,1],['along',data.alongs,1]])geometry.setAttribute(name,new THREE.Float32BufferAttribute(values,size));
  geometry.setIndex(data.indices);return geometry;
}

// One batched draw for all checked rays (or their separate dashed tethers).
// Width is in logical pixels and therefore scales with the capture resolution.
export function segmentStrokes(color,width,resolution,order,{opacity=1,dashSize=0,gapSize=0}={}){
  const material=new THREE.ShaderMaterial({
    uniforms:{color:{value:new THREE.Color(color)},width:{value:width},resolution:{value:new THREE.Vector2(...resolution)},opacity:{value:opacity},dashSize:{value:dashSize},gapSize:{value:gapSize}},
    vertexShader:`attribute vec3 lineStart; attribute vec3 lineEnd; attribute float side; attribute float along;
      uniform float width; uniform vec2 resolution; varying float lineDistance;
      void main(){
        vec4 a=projectionMatrix*modelViewMatrix*vec4(lineStart,1.0);
        vec4 b=projectionMatrix*modelViewMatrix*vec4(lineEnd,1.0);
        vec2 direction=(b.xy/b.w-a.xy/a.w)*resolution;
        vec2 normal=vec2(-direction.y,direction.x)/max(length(direction),0.0001);
        gl_Position=mix(a,b,along);gl_Position.xy+=normal*side*width/resolution*gl_Position.w;
        lineDistance=along*length(lineEnd-lineStart);
      }`,
    fragmentShader:`uniform vec3 color; uniform float opacity; uniform float dashSize; uniform float gapSize; varying float lineDistance;
      void main(){
        if(dashSize>0.0 && mod(lineDistance,dashSize+gapSize)>dashSize)discard;
        gl_FragColor=vec4(color,opacity);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
    side:THREE.DoubleSide,transparent:true,depthTest:false,depthWrite:false,
  });
  const mesh=new THREE.Mesh(segmentGeometry([]),material);mesh.frustumCulled=false;mesh.renderOrder=order;return mesh;
}

// WebGL's native line width is fixed at one pixel on Chromium. Extrude a quad
// in clip space instead, so the center axes remain bold at every camera angle.
export function stroke(start,end,color,width,resolution,order){
  const geometry=new THREE.BufferGeometry();
  geometry.setAttribute('position',new THREE.Float32BufferAttribute([...start,...start,...end,...end],3));
  geometry.setAttribute('side',new THREE.Float32BufferAttribute([-1,1,-1,1],1));
  geometry.setAttribute('along',new THREE.Float32BufferAttribute([0,0,1,1],1));
  geometry.setIndex([0,2,1,2,3,1]);
  const material=new THREE.ShaderMaterial({
    uniforms:{start:{value:new THREE.Vector3(...start)},end:{value:new THREE.Vector3(...end)},color:{value:new THREE.Color(color)},width:{value:width},resolution:{value:new THREE.Vector2(...resolution)}},
    vertexShader:`attribute float side; attribute float along;
      uniform vec3 start; uniform vec3 end; uniform float width; uniform vec2 resolution;
      void main(){
        vec4 a=projectionMatrix*modelViewMatrix*vec4(start,1.0);
        vec4 b=projectionMatrix*modelViewMatrix*vec4(end,1.0);
        vec2 direction=(b.xy/b.w-a.xy/a.w)*resolution;
        vec2 normal=vec2(-direction.y,direction.x)/max(length(direction),0.0001);
        gl_Position=mix(a,b,along);
        gl_Position.xy+=normal*side*width/resolution*gl_Position.w;
      }`,
    fragmentShader:`uniform vec3 color; void main(){gl_FragColor=vec4(color,1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
    side:THREE.DoubleSide,transparent:true,depthWrite:false,
  });
  const mesh=new THREE.Mesh(geometry,material);mesh.frustumCulled=false;mesh.renderOrder=order;
  return mesh;
}
