import bpy,os,tempfile,json,subprocess
import fork_action_library as lib
ob=bpy.context.object
for frame,x in [(1,0),(9,8)]:ob.location.x=x;ob.keyframe_insert('location',frame=frame,index=0)
a=ob.animation_data.action;a.name='Walk / ../ reference'
b=a.copy();b.name='Walk : reference'
root=tempfile.mkdtemp(prefix='action-batch-')
folder,manifest=lib._batch_export([a,b],root)
print('DBG manifest',manifest,flush=True)
for row in manifest:
 code=("import bpy;print('DBG actions',[x.name for x in bpy.data.actions]);print('DBG objects',[o.name for o in bpy.data.objects]);"
  "a=bpy.data.actions[0];print('DBG name',repr(a.name),'want',"+repr(row['action'])+");print('DBG fc',len(a.fcurves),[f.evaluate(9) for f in a.fcurves])")
 r=subprocess.run([bpy.app.binary_path,'-b','--disable-autoexec',os.path.join(folder,row['file']),'--python-exit-code','1','--python-expr',code],capture_output=True,text=True,timeout=60)
 print('DBG row',row,'rc',r.returncode,flush=True);print(r.stdout[-1500:],r.stderr[-500:],flush=True)
