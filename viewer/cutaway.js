// Cut the actual moving and stationary meshes at the registered bearing face.
// Only the two displayed instances are clipped. Shared positions, materials
// and export geometry remain intact.
import * as T from 'three';
import { frame } from './kinematics.js';

const V=T.Vector3;
export function jointSection(sections,shot,pair) {
  if (!pair) return;
  return sections.find(c=>c.keys.includes(pair.a) && c.keys.includes(pair.b)
    && shot.runs.some(r=>c.paths.includes(r.path)));
}

export function sectionFrame(cut,key,stationary) {
  // The basis of the drawing is X, Y, Z in Blender and X, -Z, Y in glTF.
  const mat=stationary.clone().multiply(frame(cut.local[key]));
  return {
    origin:new V().setFromMatrixPosition(mat),
    u:new V(1,0,0).transformDirection(mat),
    v:new V(0,0,-1).transformDirection(mat),
    normal:new V(0,1,0).transformDirection(mat)
  };
}

// Invert one stencil bit at each surface crossing. An odd count means the
// ray was inside the solid when it reached the cut. This works through hollow
// shafts, material boundaries and spring deformation without generating caps
// in the part library or counting front and back faces of transparent glass.
function stencil(plane) {
  return new T.MeshBasicMaterial({
    side:T.DoubleSide, colorWrite:false, depthTest:false, depthWrite:false,
    clippingPlanes:[plane], stencilWrite:true, stencilWriteMask:1,
    stencilFunc:T.AlwaysStencilFunc, stencilZPass:T.InvertStencilOp
  });
}

function sectionPaint(first) {
  return new T.ShaderMaterial({
    side:T.DoubleSide, stencilWrite:true, stencilWriteMask:1, stencilFuncMask:1,
    stencilRef:0, stencilFunc:T.NotEqualStencilFunc,
    stencilZPass:T.ZeroStencilOp, stencilZFail:T.ZeroStencilOp,
    uniforms:{
      fill:{value:new T.Color(first?0x447ff3:0xf1a439)},
      slope:{value:first?1:-1}
    },
    vertexShader:`
      void main() { gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }
    `,
    fragmentShader:`
      uniform vec3 fill;
      uniform float slope;
      void main() {
        float t = (gl_FragCoord.x + slope*gl_FragCoord.y)*0.052;
        float stripe = smoothstep(0.34,0.48,abs(fract(t)-0.5));
        gl_FragColor = vec4(mix(fill,vec3(1.),0.29*stripe),1.);
        #include <colorspace_fragment>
      }
    `
  });
}

export class Cutaway {
  constructor(stage,cut,flip) {
    this.stage=stage;
    this.cut=cut;
    this.flip=flip;
    const {pair,parts,v:viewer}=stage;
    const fixed=parts.get(pair.b).node;
    const drawing=sectionFrame(cut,pair.b,stage.root.clone().multiply(fixed.matrix));
    const {origin,u,v,normal}=drawing;
    this.origin=origin;
    this.basis=u;
    this.width=cut.width*viewer.scale;
    // Approach the plane slightly off-axis so a pin is still recognisable
    // behind the hatched section. Flip removes the opposite half instead.
    const direction=normal.clone().multiplyScalar(flip?-1:1);
    this.eye=direction.clone().addScaledVector(u,.16).addScaledVector(v,.19).normalize();
    this.plane=new T.Plane().setFromNormalAndCoplanarPoint(direction.negate(),origin);
    viewer.renderer.localClippingEnabled=true;
    this.layers=[];
    this.mask=stencil(this.plane);
    this.surface=new T.PlaneGeometry(48,48);
    for (const [i,key] of [pair.a,pair.b].entries()) {
      const layer=new T.Group();
      layer.renderOrder=-10+i;
      const meshes=[];
      parts.get(key).node.traverse(mesh=>{
        if (!mesh.isMesh) return;
        meshes.push(mesh);
        const mask=new T.Mesh(mesh.geometry,this.mask);
        mask.matrixAutoUpdate=mask.matrixWorldAutoUpdate=false;
        mask.matrixWorld=mesh.matrixWorld;
        mask.frustumCulled=false;
        layer.add(mask);
      });
      const face=new T.Mesh(this.surface,sectionPaint(key===stage.blue));
      face.position.copy(origin);
      face.quaternion.setFromUnitVectors(new V(0,0,1),normal);
      face.frustumCulled=false;
      face.renderOrder=1;
      face.onAfterRender=renderer=>renderer.clearStencil();
      layer.add(face);
      viewer.scene.add(layer);
      this.layers.push({layer,face,meshes});
    }
  }

  clip() {
    // Called after tint created private copies of the two materials.
    for (const {meshes} of this.layers) for (const mesh of meshes) {
      const m=mesh.material;
      m.clippingPlanes=[this.plane];
      m.clipShadows=true;
      m.needsUpdate=true;
    }
  }

  pick(ray,nodes) {
    // Find the first remaining surface. If its normal points away from the
    // viewer, the ray entered via the flat cap. Use that point for dragging.
    const originals=new Map();
    for (const {meshes} of this.layers) for (const mesh of meshes) {
      originals.set(mesh.material,mesh.material.side);
      mesh.material.side=T.DoubleSide;
    }
    let hit;
    try {
      hit=ray.intersectObjects(nodes,true).find(h=>this.plane.distanceToPoint(h.point)>=0);
    } finally {
      for (const [material,side] of originals) material.side=side;
    }
    if (hit && hit.face.normal.clone().transformDirection(hit.object.matrixWorld).dot(ray.ray.direction)>0) {
      const point=ray.ray.intersectPlane(this.plane,new V());
      if (point && point.distanceTo(ray.ray.origin)<hit.distance) hit.point.copy(point);
    }
    return hit;
  }

  dispose() {
    for (const {layer,face} of this.layers) {
      layer.removeFromParent();
      face.material.dispose();
    }
    this.surface.dispose();
    this.mask.dispose();
    this.stage.v.renderer.localClippingEnabled=false;
  }
}
