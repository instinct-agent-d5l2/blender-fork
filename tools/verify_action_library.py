import bpy,os,tempfile,math
import fork_action_library as lib
root=tempfile.mkdtemp(prefix='native-action-libraries-')
# A real skeletal animation Action, exported without the rig.
bpy.ops.object.armature_add();rig=bpy.context.object;rig.name='Source rig'
pb=rig.pose.bones[0];pb.rotation_mode='XYZ';pb.rotation_euler.z=0;pb.keyframe_insert(data_path='rotation_euler',frame=1)
pb.rotation_euler.z=math.pi/2;pb.keyframe_insert(data_path='rotation_euler',frame=11)
action=rig.animation_data.action
for f in action.fcurves:
 for key in f.keyframe_points:key.interpolation='LINEAR'
path=os.path.join(root,'Rig action.blend');lib._export_action(action,path)
# Verify action-only library content before importing.
with bpy.data.libraries.load(path,link=False) as (source,dest):
 assert source.actions and not source.objects and not source.scenes
bpy.ops.object.armature_add();target=bpy.context.object;target.name='Target rig'
objects={o.as_pointer() for o in bpy.data.objects};scenes={s.as_pointer() for s in bpy.data.scenes}
imported=lib._import_actions(path);assert len(imported)==1 and imported[0]!=action
assert objects=={o.as_pointer() for o in bpy.data.objects} and scenes=={s.as_pointer() for s in bpy.data.scenes}
target.animation_data_create();target.animation_data.action=imported[0]
for label in ('Animation','Cinematics'):
 ws=bpy.data.workspaces.get(label)
 if ws is None:
  ws=next(w for w in bpy.data.workspaces if w.name!=bpy.context.workspace.name);ws.name=label
 bpy.context.window.workspace=ws
 bpy.context.scene.frame_set(6);bpy.context.view_layer.update()
 evaluated=target.evaluated_get(bpy.context.evaluated_depsgraph_get())
 assert abs(evaluated.pose.bones[0].rotation_euler.z-math.pi/4)<.001
# Shape-key Action survives export/import and drives a different matching mesh.
mesh=bpy.data.meshes.new('Shape mesh');mesh.from_pydata([(0,0,0)],[],[])
ob=bpy.data.objects.new('Source face',mesh);bpy.context.scene.collection.objects.link(ob)
ob.shape_key_add(name='Basis');key=ob.shape_key_add(name='Mouth');key.data[0].co.z=1
key.value=0;key.keyframe_insert(data_path='value',frame=1);key.value=1;key.keyframe_insert(data_path='value',frame=11)
action=mesh.shape_keys.animation_data.action
for f in action.fcurves:
 for k in f.keyframe_points:k.interpolation='LINEAR'
path=os.path.join(root,'Face action.blend');lib._export_action(action,path)
copy=ob.copy();copy.data=mesh.copy();bpy.context.scene.collection.objects.link(copy)
copy.data.shape_keys.animation_data_clear();copy.data.shape_keys.animation_data_create();copy.data.shape_keys.animation_data.action=lib._import_actions(path)[0]
bpy.context.scene.frame_set(6);bpy.context.view_layer.update()
e=copy.evaluated_get(bpy.context.evaluated_depsgraph_get());assert abs(e.to_mesh().vertices[0].co.z-.5)<.001;e.to_mesh_clear()
print('NATIVE_ACTION_LIBRARY_RIG_AND_SHAPE_COPY_REUSE_NO_OBJECT_DUPLICATION_OK',flush=True)
