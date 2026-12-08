"""Explicit selected native Action batch libraries, unique files, persistence and failed-batch cleanup."""
import bpy,os,tempfile,json,subprocess
import fork_action_library as lib
ob=bpy.context.object
for frame,x in [(1,0),(9,8)]:ob.location.x=x;ob.keyframe_insert('location',frame=frame,index=0)
a=ob.animation_data.action;a.name='Walk / ../ reference'
b=a.copy();b.name='Walk : reference'
root=tempfile.mkdtemp(prefix='action-batch-');open(os.path.join(root,'existing.blend'),'wb').write(b'keep')
path=bpy.data.filepath;frame=bpy.context.scene.frame_current;act=ob.animation_data.action;objects=set(o.as_pointer() for o in bpy.data.objects)
folder,manifest=lib._batch_export([a,b],root)
assert len(manifest)==2 and len({row['file'] for row in manifest})==2
assert json.load(open(os.path.join(folder,'manifest.json')))==manifest
assert open(os.path.join(root,'existing.blend'),'rb').read()==b'keep'
assert bpy.data.filepath==path and bpy.context.scene.frame_current==frame and ob.animation_data.action==act
assert objects==set(o.as_pointer() for o in bpy.data.objects)
for row in manifest:
 code="import bpy;assert len(bpy.data.actions)==1;assert not bpy.data.objects;a=bpy.data.actions[0];assert a.name=="+repr(row['action'])+";f=[c for c in a.fcurves if c.data_path=='location' and c.array_index==0];assert len(f)==1 and f[0].evaluate(9)==8"
 r=subprocess.run([bpy.app.binary_path,'-b','--disable-autoexec',os.path.join(folder,row['file']),'--python-exit-code','1','--python-expr',code],capture_output=True,text=True,timeout=60);assert r.returncode==0,r.stdout+r.stderr
folder2,_=lib._batch_export([a,b],root);assert folder2!=folder
for actions in ([],[a,a],[None]):
 before=set(os.listdir(root))
 try:lib._batch_export(actions,root);raise AssertionError('Invalid selection accepted')
 except ValueError:pass
 assert set(os.listdir(root))==before
# Failure in a later Action removes only this batch folder, preserving existing batches.
original=lib._export_action;count=0
before=set(os.listdir(root))
def failed(action,path):
 global count
 count+=1
 if count==2:raise OSError('Injected second write failure')
 return original(action,path)
lib._export_action=failed
try:
 try:lib._batch_export([a,b],root);raise AssertionError('Write failure accepted')
 except OSError:pass
finally:lib._export_action=original
assert set(os.listdir(root))==before
# Operator executes the exact reviewed checkbox set, not every Action in the project.
op=bpy.ops.fork.action_batch_export
assert op(directory=root,items=[{'name':a.name,'action_name':a.name,'selected':True},{'name':b.name,'action_name':b.name,'selected':False}])=={'FINISHED'}
last=bpy.context.scene['fork_last_action_batch_folder'];assert len(json.load(open(os.path.join(last,'manifest.json'))))==1
print('BATCH_NATIVE_ACTION_EXPLICIT_SELECTION_UNIQUE_FILES_REOPEN_STATE_AND_FAILURE_CLEANUP_OK',flush=True)
