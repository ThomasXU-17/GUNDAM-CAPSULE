// One GLB with four named scenes. Instance transforms stay on the nodes.
// Only normals use a lossy filter. Moving interfaces retain Float32 positions.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { join } from 'node:path';
import { gzipSync } from 'node:zlib';
import { Document, NodeIO, PropertyType } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions';
import { dedup, mergeDocuments, prune, reorder, unpartition } from '@gltf-transform/functions';
import { MeshoptEncoder } from 'meshoptimizer';
import { spare } from './guide-data.mjs';

function fingerprint(mesh) {
  const h=createHash('sha256');
  for (const p of mesh.listPrimitives()) {
    h.update(p.getMaterial()?.getName() || '');
    h.update(p.getIndices().getArray());
    for (const key of p.listSemantics().sort()) {
      h.update(key);
      h.update(p.getAttribute(key).getArray());
    }
  }
  return h.digest('hex');
}

export async function library(cache, models, json) {
  await MeshoptEncoder.ready;
  const io=new NodeIO().registerExtensions(ALL_EXTENSIONS)
    .registerDependencies({'meshopt.encoder':MeshoptEncoder});
  const target=new Document(), masters=new Map();
  const root=target.getRoot();
  const read=async name=>{
    const source=await io.read(join(cache,name+'.glb'));
    const scenes=source.getRoot().listScenes();
    assert.equal(scenes.length,1);
    return mergeDocuments(target,source).get(scenes[0]);
  };
  for (const [mode,model] of Object.entries(models)) {
    const scene=await read(mode);
    assert.equal(scene.getName(),mode);
    const expected=new Map(json('manifests/'+mode+'.json').map(r=>[r.id,r.geometry_id]));
    assert.deepEqual(scene.listChildren().map(n=>n.getExtras().part_id).sort(),model.ids);
    const id=spare(mode);
    if (id) {
      // The canopy and the stored gunsight are visible only in the guide.
      const temporary=await read(id);
      const [part]=temporary.listChildren();
      assert.equal(temporary.listChildren().length,1);
      assert.equal(part.getExtras().part_id,id);
      part.setExtras({...part.getExtras(),guide_only:true});
      temporary.removeChild(part);
      scene.addChild(part);
      temporary.dispose();
      expected.set(id,id);
    }
    for (const node of scene.listChildren()) {
      const part=node.getExtras(), key=part.geometry_id;
      assert.equal(key,expected.get(part.part_id),mode+' lost a master ID');
      const mesh=node.getMesh(), hash=fingerprint(mesh);
      const saved=masters.get(key);
      if (!saved) masters.set(key,{mesh:mesh.setName(key),hash});
      else {
        // Do not hide a modelling error by accepting either version.
        assert.equal(hash,saved.hash,'Different Blender geometry for '+key);
        node.setMesh(saved.mesh);
      }
    }
  }
  assert.deepEqual([...masters.keys()].sort(),Object.keys(json('manifests/Parts.json').meshes).sort());
  root.setDefaultScene(root.listScenes().find(s=>s.getName()==='Combined'));
  await target.transform(
    prune({keepAttributes:true}),
    dedup({propertyTypes:[PropertyType.MATERIAL],keepUniqueNames:true}),
    unpartition(),
    reorder({encoder:MeshoptEncoder,target:'size'})
  );
  assert.equal(root.listMeshes().length,masters.size);
  assert.equal(root.listScenes().length,4);
  target.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({
    method:EXTMeshoptCompression.EncoderMethod.FILTER
  });
  const raw=await io.writeBinary(target);
  const bytes=gzipSync(raw,{level:9});
  console.log(masters.size,'shared meshes,',root.listNodes().length,'placements,',bytes.length,'compressed bytes');
  return bytes.toString('base64');
}
