"""Explicit project-local retarget bone-map presets, no bake on save, fresh-process reuse."""
import bpy,tempfile,os,subprocess,runpy
import fork_retarget as r
# Existing test establishes valid rigs and verifies the original world-rotation bake.
runpy.run_path(os.path.join(os.path.dirname(__file__),'verify_retarget.py'),run_name='__main__')
sc=bpy.context.scene;source=bpy.data.objects['Source'];target=bpy.data.objects['Target']
pairs=[('SourceRoot','TargetRoot'),('SourceArm','TargetArm')]
root=tempfile.mkdtemp(prefix='retarget-preset-');csv=os.path.join(root,'map.csv')
with open(csv,'w') as f:f.write('source,target\nSourceRoot,TargetRoot\nSourceArm,TargetArm\n')
bpy.context.view_layer.objects.active=target
old=target.animation_data.action;frame=sc.frame_current;objects=len(bpy.data.objects);actions=len(bpy.data.actions)
assert bpy.ops.fork.retarget_preset_save(filepath=csv,name='Different lengths',source_name=source.name)=={'FINISHED'}
assert target.animation_data.action==old and sc.frame_current==frame and objects==len(bpy.data.objects) and actions==len(bpy.data.actions)
assert r._preset_pairs(sc,'Different lengths',source,target)==pairs
for name,p,replace in [('Different lengths',pairs,False),(' ',pairs,False),('Bad duplicate',[pairs[0],pairs[0]],False),('Empty',[],False)]:
 before=repr(sc['fork_retarget_presets'].to_dict())
 try:r._save_preset(sc,name,p,replace);raise AssertionError('Invalid preset mutation accepted')
 except ValueError:pass
 assert repr(sc['fork_retarget_presets'].to_dict())==before
r._save_preset(sc,'Different lengths',pairs,True)
target.data.bones['TargetArm'].name='Renamed'
try:r._preset_pairs(sc,'Different lengths',source,target);raise AssertionError('Missing target bone accepted')
except ValueError:pass
assert target.animation_data.action==old;target.data.bones['Renamed'].name='TargetArm'
path=os.path.join(root,'presets.blend');bpy.ops.wm.save_as_mainfile(filepath=path)
# Delete original map CSV: named preset must be enough after reopen, but target protection still applies.
os.unlink(csv)
code="""import bpy,fork_retarget as r
sc=bpy.context.scene;s=bpy.data.objects['Source'];t=bpy.data.objects['Target'];bpy.context.view_layer.objects.active=t
assert r._preset_pairs(sc,'Different lengths',s,t)==[('SourceRoot','TargetRoot'),('SourceArm','TargetArm')]
source_action=s.animation_data.action
try:r._bake(bpy.context,s,t,r._preset_pairs(sc,'Different lengths',s,t),1,9,True);raise AssertionError('Existing target animation overwritten')
except ValueError:pass
t.animation_data_clear()
assert bpy.ops.fork.retarget_preset_bake(name='Different lengths',source_name=s.name,start=1,end=9,root_location=True)=={'FINISHED'}
assert s.animation_data.action==source_action
for frame in (1,5,9):
 sc.frame_set(frame);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();a=s.evaluated_get(dg);b=t.evaluated_get(dg)
 for sn,tn in r._preset_pairs(sc,'Different lengths',s,t):
  qa=(a.matrix_world@a.pose.bones[sn].matrix).to_quaternion();qb=(b.matrix_world@b.pose.bones[tn].matrix).to_quaternion()
  assert abs(qa.rotation_difference(qb).angle)<.001
 assert abs((b.matrix_world@b.pose.bones['TargetRoot'].head).x-(frame-1)/4)<.001
print('PROJECT_RETARGET_PRESET_FRESH_REOPEN_NO_CSV_EXACT_BAKE_OK',flush=True)
"""
p=subprocess.run([bpy.app.binary_path,'-b','--disable-autoexec',path,'--python-exit-code','1','--python-expr',code],capture_output=True,text=True,timeout=90);assert p.returncode==0,p.stdout+p.stderr
print('PROJECT_RETARGET_PRESET_EXPLICIT_MAP_NO_BAKE_OVERWRITE_MISSING_GUARDS_AND_REOPEN_OK',flush=True)
