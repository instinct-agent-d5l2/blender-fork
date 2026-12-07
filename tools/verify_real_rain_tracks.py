"""Real Rain muted whole-track copy and explicit activation preserve evaluated motion.
External fixture only with --disable-autoexec. Rain Rig (CC) Blender Foundation | studio.blender.org
Source https://studio.blender.org/characters/rain/v3/ , CC-BY4.0.
"""
import bpy,os,json,tempfile,subprocess
from mathutils import Vector
import fork_track_copy as tracks
rig=bpy.data.objects['RIG-rain'];head=bpy.data.objects['GEO-rain-head'];sc=bpy.context.scene
bpy.context.view_layer.objects.active=rig
if rig.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
anim=rig.animation_data;source=anim.action
assert source and all(t.mute and not t.is_solo for t in anim.nla_tracks)
stashed={t.name:tuple(s.action for s in t.strips) for t in anim.nla_tracks}
source.use_fake_user=True
frames=[1,5,9,13,17]
def points(frame):
 sc.frame_set(frame);bpy.context.view_layer.update();e=head.evaluated_get(bpy.context.evaluated_depsgraph_get())
 return [e.matrix_world@v.co for v in e.data.vertices]
reference={f:points(f) for f in frames}
anim.action=None;track=anim.nla_tracks.new();track.name='Rain head jaw eye source';strip=track.strips.new('Rain character motion',1,source)
assert strip.frame_start==1 and strip.frame_end==17
for f in frames:assert max((a-b).length for a,b in zip(reference[f],points(f)))<1e-5
sc.frame_set(7,subframe=.25);objects={ob.as_pointer() for ob in bpy.data.objects};scene_count=len(bpy.data.scenes)
copy=tracks._copy(bpy.context,track.name)
assert copy.mute and not track.mute and len(copy.strips)==1 and copy.strips[0].action!=source
assert all(t.mute and tuple(s.action for s in t.strips)==stashed[t.name] for t in anim.nla_tracks if t.name in stashed)
assert sc.frame_current==7 and sc.frame_subframe==.25
assert objects=={ob.as_pointer() for ob in bpy.data.objects} and scene_count==len(bpy.data.scenes)
muted={f:max((a-b).length for a,b in zip(reference[f],points(f))) for f in frames};assert max(muted.values())<1e-5,muted
track.mute=True;copy.mute=False
active={f:max((a-b).length for a,b in zip(reference[f],points(f))) for f in frames};assert max(active.values())<1e-5,active
# Explicitly prove edits to the copied Action cannot edit source key values.
curve=copy.strips[0].action.fcurves.find('pose.bones["FK-Head"].rotation_euler',index=2)
source_curve=source.fcurves.find('pose.bones["FK-Head"].rotation_euler',index=2)
original=[tuple(p.co) for p in source_curve.keyframe_points]
curve.keyframe_points[1].co.y+=.1;curve.update()
assert original==[tuple(p.co) for p in source_curve.keyframe_points]
changed=max((a-b).length for a,b in zip(reference[9],points(9)));assert changed>.001
# Restore copied motion before persistence.
curve.keyframe_points[1].co.y-=.1;curve.update();copy.mute=True;track.mute=False
root=os.environ.get('FORK_RAIN_EVIDENCE') or tempfile.mkdtemp(prefix='rain-track-');os.makedirs(root,exist_ok=True)
path=os.path.join(root,'rain-tracks.blend');bpy.ops.wm.save_as_mainfile(filepath=path)
refpath=os.path.join(root,'rain-track-reference.json')
with open(refpath,'w') as f:json.dump({str(k):[list(p) for p in v] for k,v in reference.items()},f)
code="""import bpy,json
from mathutils import Vector
r=bpy.data.objects['RIG-rain'];h=bpy.data.objects['GEO-rain-head'];s=bpy.context.scene
tracks=r.animation_data.nla_tracks
source=tracks['Rain head jaw eye source'];copy=tracks['Rain head jaw eye source copy']
assert copy.mute and not source.mute
assert source.strips[0].action!=copy.strips[0].action
with open(REF) as f:ref=json.load(f)
for state in (0,1):
 source.mute=bool(state);copy.mute=not bool(state)
 for frame,points in ref.items():
  s.frame_set(int(frame));bpy.context.view_layer.update();e=h.evaluated_get(bpy.context.evaluated_depsgraph_get())
  assert max((Vector(a)-e.matrix_world@v.co).length for a,v in zip(points,e.data.vertices))<1e-5
print('REAL_RAIN_NLA_SOURCE_AND_COPY_REOPEN_MOTION_OK',flush=True)
""".replace('REF',repr(refpath))
r=subprocess.run([bpy.app.binary_path,'-b','--disable-autoexec',path,'--python-exit-code','1','--python-expr',code],capture_output=True,text=True,timeout=90)
with open(os.path.join(root,'reopen.log'),'w') as f:f.write(r.stdout+r.stderr)
assert r.returncode==0,r.stdout+r.stderr
print('REAL_RAIN_WHOLE_TRACK_COPY_MUTED_ACTIVE_INDEPENDENT_EDIT_REOPEN_OK',json.dumps({'muted_copy_vertex_errors':muted,'activated_copy_vertex_errors':active,'independent_edit_delta':changed}),flush=True)
