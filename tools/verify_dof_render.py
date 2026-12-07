"""Actual rendered focus pulling: two identical checker cards at different depths."""
import bpy,os,tempfile,json
from mathutils import Vector
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
sc=bpy.context.scene;sc.sequence_editor_clear();sc.render.use_sequencer=False;sc.render.use_compositing=False
sc.render.engine='CYCLES';sc.cycles.samples=32;sc.cycles.use_denoising=False;sc.cycles.seed=19
sc.render.resolution_x=192;sc.render.resolution_y=96;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.view_settings.view_transform='Standard';sc.view_settings.look='None'
world=bpy.data.worlds.new('Focus fixture world');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Strength'].default_value=0;sc.world=world
camera=bpy.data.objects.new('Focus camera',bpy.data.cameras.new('Focus lens'));sc.collection.objects.link(camera);sc.camera=camera
camera.data.lens=50;camera.data.dof.use_dof=True;camera.data.dof.aperture_fstop=.5
# Same projected size and separate screen positions. Emission removes lighting ambiguity.
for name,x,z,size in [('Near',-.55,-3,.8),('Far',1.467,-8,2.133)]:
 bpy.ops.mesh.primitive_plane_add(size=size,location=(x,0,z));ob=bpy.context.object;ob.name=name
 mat=bpy.data.materials.new(name+' checker');mat.use_nodes=True;nodes=mat.node_tree.nodes;nodes.clear()
 tex=nodes.new('ShaderNodeTexChecker');tex.inputs['Scale'].default_value=16;tex.inputs['Color1'].default_value=(0,0,0,1);tex.inputs['Color2'].default_value=(1,1,1,1)
 coords=nodes.new('ShaderNodeTexCoord');emit=nodes.new('ShaderNodeEmission');out=nodes.new('ShaderNodeOutputMaterial')
 mat.node_tree.links.new(coords.outputs['Generated'],tex.inputs['Vector']);mat.node_tree.links.new(tex.outputs['Color'],emit.inputs['Color']);mat.node_tree.links.new(emit.outputs[0],out.inputs['Surface']);ob.data.materials.append(mat)
root=os.path.abspath('focus-render-evidence');os.makedirs(root,exist_ok=True)
def metric(image,x0,x1):
 pixels=list(image.pixels);width=image.size[0]
 def v(x,y):return sum(pixels[(y*width+x)*4:(y*width+x)*4+3])/3
 # Central portion of each card, away from silhouettes.
 return sum(abs(v(x,y)-v(x+1,y))+abs(v(x,y)-v(x,y+1)) for y in range(40,55) for x in range(x0,x1))/(15*(x1-x0)*2)
results={}
for focus,name in [(3,'near-focus'),(8,'far-focus')]:
 camera.data.dof.focus_distance=focus;sc.render.filepath=os.path.join(root,name+'.png');bpy.ops.render.render(write_still=True)
 im=bpy.data.images.load(sc.render.filepath,check_existing=False);results[name]={'left':metric(im,38,53),'right':metric(im,137,152)}
print('FOCUS_PIXEL_METRICS',json.dumps(results),flush=True)
with open(os.path.join(root,'metrics.json'),'w') as f:json.dump(results,f,indent=2)
assert results['near-focus']['left']>results['far-focus']['left']*1.5,results
assert results['far-focus']['right']>results['near-focus']['right']*1.5,results
print('ACTUAL_RENDERED_DEPTH_OF_FIELD_FOCUS_PULL_SHARPNESS_SWAPS_BETWEEN_DEPTHS_OK',flush=True)
