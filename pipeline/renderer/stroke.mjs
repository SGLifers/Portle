import * as THREE from './three.js';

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
