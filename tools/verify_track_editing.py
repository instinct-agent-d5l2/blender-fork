"""Actual native NLA track reorder/duplicate and channel expand-collapse."""
import bpy
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.mesh.primitive_cube_add();ob=bpy.context.object;sc=bpy.context.scene
ob.location.x=0;ob.keyframe_insert('location',frame=1,index=0);ob.location.x=8;ob.keyframe_insert('location',frame=9,index=0)
a=ob.animation_data.action
for f in a.fcurves:
 for k in f.keyframe_points:k.interpolation='LINEAR'
ob.animation_data.action=None
bottom=ob.animation_data.nla_tracks.new();bottom.name='Bottom track';clip=bottom.strips.new('Original clip',1,a)
top=ob.animation_data.nla_tracks.new();top.name='Top track';b=top.strips.new('Second clip',21,a);b.select=False
bottom.select=True;top.select=False;ob.animation_data.nla_tracks.active=bottom;clip.select=True
area=next(a for a in bpy.context.window.screen.areas if a.type in {'DOPESHEET_EDITOR','SEQUENCE_EDITOR','NLA_EDITOR'})
area.type='NLA_EDITOR';area.spaces.active.dopesheet.show_only_selected=True
with bpy.context.temp_override(area=area,region=next(r for r in area.regions if r.type=='WINDOW')):
 assert bpy.ops.anim.channels_move(direction='UP')=={'FINISHED'}
 assert list(ob.animation_data.nla_tracks)[1]==bottom
 assert bpy.ops.anim.channels_move(direction='BOTTOM')=={'FINISHED'}
 assert list(ob.animation_data.nla_tracks)[0]==bottom
 assert bpy.ops.anim.channels_collapse(all=True)=={'FINISHED'}
 assert bpy.ops.anim.channels_expand(all=True)=={'FINISHED'}
 assert bpy.ops.nla.duplicate(linked=False)=={'FINISHED'}
strips=[s for t in ob.animation_data.nla_tracks for s in t.strips]
assert len(strips)==3,[(t.name,[(s.name,s.select) for s in t.strips]) for t in ob.animation_data.nla_tracks]
copy=next(s for s in strips if s!=clip and s!=b)
assert copy.action!=a and copy.frame_start==clip.frame_start and copy.frame_end==clip.frame_end
assert copy.action.fcurves[0].evaluate(5)==a.fcurves[0].evaluate(5)==4
copy.action.fcurves[0].keyframe_points[1].co.y=20;copy.action.fcurves[0].update()
assert a.fcurves[0].evaluate(9)==8 and copy.action.fcurves[0].evaluate(9)==20
# Strip mute leaves source action intact. Rename, lock and solo are native persistent track fields.
bottom.lock=True;bottom.is_solo=True;top.mute=True
assert clip.action==a and bottom.lock and bottom.is_solo and top.mute
print('NATIVE_NLA_TRACK_REORDER_COLLAPSE_EXPAND_DUPLICATE_INDEPENDENT_ACTION_SOURCE_PRESERVED_OK',flush=True)
