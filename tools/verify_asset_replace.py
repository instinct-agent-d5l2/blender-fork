import bpy,tempfile,os,subprocess
import fork_asset_replace as r
sc=bpy.context.scene
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.mesh.primitive_cube_add();target=bpy.context.object;target.name='Replacement target';target.location=(2,3,4);target.keyframe_insert('location',frame=1)
parent=bpy.data.objects.new('Parent',None);sc.collection.objects.link(parent);target.parent=parent
bpy.ops.mesh.primitive_uv_sphere_add();asset=bpy.context.object;asset.name='Sphere native asset';asset.asset_mark()
for o in sc.objects:o.select_set(False)
target.select_set(True);bpy.context.view_layer.objects.active=target
pointer=target.as_pointer();matrix=target.matrix_basis.copy();anim=target.animation_data.action;old=target.data
r._replace(bpy.context,'OBJECT',asset.name)
assert target.as_pointer()==pointer and target.parent==parent and target.matrix_basis==matrix and target.animation_data.action==anim
assert target.data==asset.data and old in list(bpy.data.meshes)
# Refuse an unsafe remap before changing the target mesh.
mod=target.modifiers.new('Keep rig','ARMATURE');before=target.data
try:r._replace(bpy.context,'OBJECT',asset.name);assert False
except ValueError:pass
assert target.data==before;target.modifiers.remove(mod)
# Shared DATA material slot must not silently affect the source asset.
mat=bpy.data.materials.new('Marked material');mat.asset_mark();asset.data.materials.append(None)
try:r._replace(bpy.context,'MATERIAL',mat.name);assert False
except ValueError:pass
assert asset.active_material is None
target.material_slots[0].link='OBJECT';r._replace(bpy.context,'MATERIAL',mat.name)
assert target.active_material==mat and asset.active_material is None
world=bpy.data.worlds.new('Marked world');world.asset_mark();r._replace(bpy.context,'WORLD',world.name);assert sc.world==world
coll=bpy.data.collections.new('Marked collection');coll.asset_mark()
inst=bpy.data.objects.new('Existing instance',None);sc.collection.objects.link(inst);inst.instance_type='COLLECTION';inst.location=(5,6,7)
bpy.context.view_layer.objects.active=inst;r._replace(bpy.context,'COLLECTION',coll.name);assert inst.instance_collection==coll and tuple(inst.location)==(5,6,7)
inst.instance_collection=None;coll.objects.link(inst)
try:r._replace(bpy.context,'COLLECTION',coll.name);assert False
except ValueError:pass
assert inst.instance_collection is None
coll.objects.unlink(inst);r._replace(bpy.context,'COLLECTION',coll.name)
path=os.path.join(tempfile.mkdtemp(),'Replaced.blend');bpy.ops.wm.save_as_mainfile(filepath=path)
code="import bpy;t=bpy.data.objects['Replacement target'];a=bpy.data.objects['Sphere native asset'];assert t.data==a.data;assert t.parent.name=='Parent';assert t.animation_data.action;assert t.active_material.name=='Marked material';assert a.active_material is None;assert bpy.context.scene.world.name=='Marked world';assert bpy.data.objects['Existing instance'].instance_collection.name=='Marked collection'"
p=subprocess.run([bpy.app.binary_path,'-b',path,'--python-exit-code','1','--python-expr',code],capture_output=True,text=True,timeout=90);assert p.returncode==0,p.stdout+p.stderr
print('SAFE_NATIVE_ASSET_REPLACEMENT_IDENTITY_TRANSFORM_ANIMATION_SHARED_MATERIAL_GUARDS_PERSISTENCE_OK',flush=True)
