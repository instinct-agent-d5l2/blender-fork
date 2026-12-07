"""Real Rain evaluated control rotations to an explicit clean, different-proportion target.
External fixture only. Use --disable-autoexec. No embedded rig scripts or geometry bundled.
Rain Rig (CC) Blender Foundation | studio.blender.org
Source https://studio.blender.org/characters/rain/v3/ , CC-BY4.0.
"""
import bpy,os,json,tempfile,subprocess
import fork_retarget as r
sc=bpy.context.scene;source=bpy.data.objects['RIG-rain'];names=['FK-Head','MSTR-Jaw','TGT-Eyes'];frames=[1,5,9,13,17]
if bpy.context.object and bpy.context.object.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
source_action=source.animation_data.action
keys=[(f.data_path,f.array_index,[tuple(p.co) for p in f.keyframe_points]) for f in source_action.fcurves]
constraints=[(b.name,[(c.name,c.type,c.influence) for c in b.constraints]) for b in source.pose.bones]
arm=bpy.data.armatures.new('Rain rotation target');target=bpy.data.objects.new('Rain rotation target',arm);sc.collection.objects.link(target)
for ob in bpy.context.selected_objects:ob.select_set(False)
target.select_set(True);bpy.context.view_layer.objects.active=target
bpy.ops.object.mode_set(mode='EDIT')
for i,name in enumerate(names):
 b=arm.edit_bones.new('Target '+name);b.head=(i*.4,0,0);b.tail=(i*.4,0,.2+i*.1)
bpy.ops.object.mode_set(mode='OBJECT');target.rotation_euler.z=.3
pairs=[(n,'Target '+n) for n in names];r._save_preset(sc,'Rain explicit three controls',pairs)
lengths={b.name:b.length for b in arm.bones}
reference={}
for f in frames:
 sc.frame_set(f);bpy.context.view_layer.update();e=source.evaluated_get(bpy.context.evaluated_depsgraph_get())
 reference[str(f)]={n:list((e.matrix_world@e.pose.bones[n].matrix).to_quaternion()) for n in names}
# Camera markers must not replace a manually chosen active camera while baking.
bound=bpy.data.objects.new('Bound test camera',bpy.data.cameras.new('Bound test camera'));sc.collection.objects.link(bound)
manual=bpy.data.objects.new('Manual test camera',bpy.data.cameras.new('Manual test camera'));sc.collection.objects.link(manual)
marker=sc.timeline_markers.new('Retarget camera cut',frame=1);marker.camera=bound
sc.frame_set(7,subframe=.25);sc.camera=manual;selected={ob.name for ob in bpy.context.selected_objects}
assert bpy.ops.fork.retarget_preset_bake(name='Rain explicit three controls',source_name=source.name,start=1,end=17)=={'FINISHED'}
assert sc.frame_current==7 and sc.frame_subframe==.25 and sc.camera==manual
assert selected=={ob.name for ob in bpy.context.selected_objects} and bpy.context.object==target
assert target.mode=='OBJECT' and not any(b.constraints for b in target.pose.bones)
assert source.animation_data.action==source_action
assert keys==[(f.data_path,f.array_index,[tuple(p.co) for p in f.keyframe_points]) for f in source_action.fcurves]
assert constraints==[(b.name,[(c.name,c.type,c.influence) for c in b.constraints]) for b in source.pose.bones]
assert lengths=={b.name:b.length for b in arm.bones}
from mathutils import Quaternion
errors={}
for f in frames:
 sc.frame_set(f);bpy.context.view_layer.update();e=target.evaluated_get(bpy.context.evaluated_depsgraph_get())
 errors[str(f)]={a:abs((e.matrix_world@e.pose.bones[b].matrix).to_quaternion().rotation_difference(Quaternion(reference[str(f)][a])).angle) for a,b in pairs}
assert max(v for row in errors.values() for v in row.values())<.001,errors
root=os.environ.get('FORK_RAIN_EVIDENCE') or tempfile.mkdtemp(prefix='rain-retarget-');os.makedirs(root,exist_ok=True)
project=os.path.join(root,'rain-retarget.blend');bpy.ops.wm.save_as_mainfile(filepath=project)
refpath=os.path.join(root,'reference.json')
with open(refpath,'w') as f:json.dump(reference,f)
code="""import bpy,json
from mathutils import Quaternion
import fork_retarget as r
sc=bpy.context.scene;s=bpy.data.objects['RIG-rain'];t=bpy.data.objects['Rain rotation target']
with open(REF) as f:ref=json.load(f)
pairs=r._preset_pairs(sc,'Rain explicit three controls',s,t)
assert t.animation_data.action and not any(b.constraints for b in t.pose.bones)
for frame,row in ref.items():
 sc.frame_set(int(frame));bpy.context.view_layer.update();e=t.evaluated_get(bpy.context.evaluated_depsgraph_get())
 for a,b in pairs:
  assert abs((e.matrix_world@e.pose.bones[b].matrix).to_quaternion().rotation_difference(Quaternion(row[a])).angle)<.001
print('REAL_RAIN_EXPLICIT_PRESET_RETARGET_REOPEN_ROTATIONS_OK',flush=True)
""".replace('REF',repr(refpath))
p=subprocess.run([bpy.app.binary_path,'-b','--disable-autoexec',project,'--python-exit-code','1','--python-expr',code],capture_output=True,text=True,timeout=90)
with open(os.path.join(root,'reopen.log'),'w') as f:f.write(p.stdout+p.stderr)
assert p.returncode==0,p.stdout+p.stderr
print('REAL_RAIN_EVALUATED_CONTROL_ROTATION_PRESET_TO_CLEAN_TARGET_SOURCE_STATE_REOPEN_OK',json.dumps(errors),flush=True)
