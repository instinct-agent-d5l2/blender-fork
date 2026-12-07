import bpy
import fork_animation_tracks as v
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.mesh.primitive_cube_add();ob=bpy.context.object;ob.name='Character owner';sc=bpy.context.scene
ob.location.x=2;ob.keyframe_insert('location',frame=1);ob.location.x=6;ob.keyframe_insert('location',frame=9)
a=ob.animation_data.action
for f in a.fcurves:
 for k in f.keyframe_points:k.interpolation='LINEAR'
ob.animation_data.action=None;t=ob.animation_data.nla_tracks.new();t.name='Body';s=t.strips.new('Body clip',1,a)
basis=ob.shape_key_add(name='Basis');key=ob.shape_key_add(name='Smile');key.data[0].co.z+=1
key.value=0;key.keyframe_insert('value',frame=1);key.value=1;key.keyframe_insert('value',frame=9)
keys=ob.data.shape_keys;fa=keys.animation_data.action;keys.animation_data.action=None
ft=keys.animation_data.nla_tracks.new();ft.name='Face';fs=ft.strips.new('Smile clip',1,fa)
assert [(o.name,k) for o,k,a in v._owners(sc)]==[('Character owner','Object / rig'),('Character owner','Face / shape keys')]
assert not list(v._owners(sc,'unknown'))
sc.frame_set(5);assert abs(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).location.x-4)<1e-5
assert abs(key.value-.5)<1e-5
t.mute=True;ob.location.x=0;sc.frame_set(5);bpy.context.view_layer.update();assert abs(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).location.x)<1e-5
t.mute=False;ft.mute=True;key.value=0;sc.frame_set(5);bpy.context.view_layer.update();assert abs(key.value)<1e-5
ft.mute=False;ft.lock=True;t.is_solo=True
frame=sc.frame_current;scene=sc;before={x.as_pointer() for x in bpy.data.objects}
area=next(a for a in bpy.context.window.screen.areas if a.type in {'DOPESHEET_EDITOR','NLA_EDITOR','SEQUENCE_EDITOR','GRAPH_EDITOR'})
with bpy.context.temp_override(area=area):assert bpy.ops.fork.open_animation_tracks(name=ob.name)=={'FINISHED'}
assert area.type=='NLA_EDITOR' and area.spaces.active.dopesheet.show_only_selected
assert bpy.context.object==ob and sc.frame_current==frame and bpy.context.scene==scene and before=={x.as_pointer() for x in bpy.data.objects}
print('NATIVE_OBJECT_FACE_NLA_TRACK_DISCOVERY_MUTE_LOCK_SOLO_EDITOR_ROUTING_NONCOPY_OK',flush=True)
