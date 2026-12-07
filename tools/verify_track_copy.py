import bpy,tempfile,os,subprocess
import fork_track_copy as c
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.mesh.primitive_cube_add();ob=bpy.context.object;ob.name='Track copy owner';sc=bpy.context.scene
ob.location.x=0;ob.keyframe_insert('location',frame=1,index=0);ob.location.x=8;ob.keyframe_insert('location',frame=9,index=0)
a=ob.animation_data.action
for f in a.fcurves:
 for k in f.keyframe_points:k.interpolation='LINEAR'
ob.animation_data.action=None;t=ob.animation_data.nla_tracks.new();t.name='Source track'
s=t.strips.new('Clip A',1,a);s.repeat=2
s2=t.strips.new('Clip B',25,a);s2.use_reverse=True;s2.influence=.75
sc.frame_set(5);before=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).location.x;frame=sc.frame_current
copy=c._copy(bpy.context,t.name)
assert len(copy.strips)==2 and copy.mute and not t.mute and sc.frame_current==frame
sc.frame_set(5);assert abs(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).location.x-before)<1e-5
for source,dst in zip(t.strips,copy.strips):
 assert source.action!=dst.action
 for prop in ('frame_start','frame_end','scale','repeat','use_reverse','influence','blend_type'):assert getattr(source,prop)==getattr(dst,prop),(prop,getattr(source,prop),getattr(dst,prop))
copy.strips[0].action.fcurves[0].keyframe_points[1].co.y=20;copy.strips[0].action.fcurves[0].update()
assert a.fcurves[0].evaluate(9)==8 and copy.strips[0].action.fcurves[0].evaluate(9)==20
# Validation must fail before creating tracks or actions.
s.use_animated_influence=True;nt=len(ob.animation_data.nla_tracks);na=len(bpy.data.actions)
try:c._copy(bpy.context,t.name);assert False
except ValueError:pass
assert len(ob.animation_data.nla_tracks)==nt and len(bpy.data.actions)==na;s.use_animated_influence=False
# A facial owner uses the same native operation without touching object tracks.
ob.shape_key_add(name='Basis');key=ob.shape_key_add(name='Smile');key.value=0;key.keyframe_insert('value',frame=1);key.value=1;key.keyframe_insert('value',frame=9)
k=ob.data.shape_keys;fa=k.animation_data.action;k.animation_data.action=None;ft=k.animation_data.nla_tracks.new();ft.name='Face source';ft.strips.new('Smile',1,fa)
face=c._copy(bpy.context,ft.name,True);assert face.mute and face.strips[0].action!=fa and len(ob.animation_data.nla_tracks)==nt
path=os.path.join(tempfile.mkdtemp(),'Tracks.blend');bpy.ops.wm.save_as_mainfile(filepath=path)
code="import bpy;o=bpy.data.objects['Track copy owner'];t=o.animation_data.nla_tracks;assert t['Source track copy'].mute;assert len(t['Source track copy'].strips)==2;assert t['Source track'].strips[0].action!=t['Source track copy'].strips[0].action;assert o.data.shape_keys.animation_data.nla_tracks['Face source copy'].mute"
r=subprocess.run([bpy.app.binary_path,'-b',path,'--python-exit-code','1','--python-expr',code],capture_output=True,text=True,timeout=60);assert r.returncode==0,r.stdout+r.stderr
print('NATIVE_WHOLE_ACTION_TRACK_COPY_INDEPENDENT_ACTIONS_TIMING_MUTED_NONMUTATION_GUARDS_FACE_PERSISTENCE_OK',flush=True)
