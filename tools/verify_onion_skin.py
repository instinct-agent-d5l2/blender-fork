import bpy
import fork_onion_skin as o
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.mesh.primitive_cube_add();source=bpy.context.object;sc=bpy.context.scene
source.location.x=0;source.keyframe_insert('location',frame=1)
source.location.x=8;source.keyframe_insert('location',frame=9)
for f in source.animation_data.action.fcurves:
 for k in f.keyframe_points:k.interpolation='LINEAR'
base=source.data.vertices[0].co.copy();mesh=source.data;act=source.animation_data.action
sc.frame_set(5,subframe=.25);selected=list(bpy.context.selected_objects)
made=o._capture(bpy.context,1,1,4)
assert sc.frame_current==5 and abs(sc.frame_subframe-.25)<1e-6
assert len(made)==2 and {g['fork_onion_frame'] for g in made}=={1,9}
assert abs(made[0].matrix_world.translation.x-.25)<1e-5 and abs(made[1].matrix_world.translation.x-8)<1e-5
assert source.data==mesh and source.animation_data.action==act and source.data.vertices[0].co==base
assert list(bpy.context.selected_objects)==selected and bpy.context.object==source
assert all(g.hide_render and g.hide_select and g.display_type=='WIRE' for g in made)
# Native shape-key deformation must be captured, not the undeformed source mesh.
basis=source.shape_key_add(name='Basis');key=source.shape_key_add(name='Raise');key.data[0].co.z+=2
key.value=0;key.keyframe_insert('value',frame=1);key.value=1;key.keyframe_insert('value',frame=9)
sc.frame_set(5);made=o._capture(bpy.context,1,1,4)
assert len([g for g in sc.objects if g.get('fork_onion_snapshot')])==2
assert abs(made[0].data.vertices[0].co.z-base.z)<1e-5
assert abs(made[1].data.vertices[0].co.z-base.z-2)<1e-5
# Guard failure preserves prior snapshots and frame, and cleanup leaves unrelated items.
old={g.as_pointer() for g in made}
try:o._capture(bpy.context,0,0,1);assert False
except ValueError:pass
assert old=={g.as_pointer() for g in sc.objects if g.get('fork_onion_snapshot')} and sc.frame_current==5
col=next(c for c in sc.collection.children if c.get('fork_onion_collection'))
ordinary=bpy.data.objects.new('User object in onion collection',None);col.objects.link(ordinary)
o._clear(sc);assert ordinary.name in sc.objects and source.name in sc.objects
assert not [g for g in sc.objects if g.get('fork_onion_snapshot')]
print('EVALUATED_ONION_SKIN_MOTION_DEFORMATION_RESTORED_FRAME_NONMUTATION_SAFE_CLEAR_OK',flush=True)
