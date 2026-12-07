import bpy,os,tempfile
import bl_ui.space_topbar as t
root=tempfile.mkdtemp();path=os.path.join(root,'Save probe.blend')
bpy.ops.wm.save_as_mainfile(filepath=path)
seen=[]
def pre(dummy):seen.append(t._FORK_SAVE_STATE)
bpy.app.handlers.save_pre.append(pre)
bpy.context.object.location.x+=1
sc=bpy.context.scene;sc.frame_set(3,subframe=.5)
assert bpy.ops.fork.save_mainfile()=={'FINISHED'}
assert sc.frame_current==3 and sc.frame_subframe==.5,'Save redraw changed sample time'
assert seen==['SAVING'] and t._FORK_SAVE_STATE=='SAVED'
bpy.app.handlers.save_pre.remove(pre)
# The native failure path, not a fake save function, changes state and reports error.
for name in os.listdir(root):os.remove(os.path.join(root,name))
os.rmdir(root)
try:
 result=bpy.ops.fork.save_mainfile()
 assert result=={'CANCELLED'}
except RuntimeError as e:assert 'Save failed' in str(e)
assert t._FORK_SAVE_STATE=='FAILED'
# A delayed old success reset must not clear a newer failure.
t._fork_save_reset();assert t._FORK_SAVE_STATE=='FAILED'
print('REAL_FILE_SAVE_PRE_STATE_SUCCESS_FAILURE_AND_DELAYED_RESET_GUARD_OK',flush=True)

# The persistent lifecycle guard drops RNA references before/after replacing a file.
t._FORK_SAVE_HEADERS[123]=object();t._FORK_SAVE_STATE='SAVED'
t._fork_clear_save_headers(None)
assert not t._FORK_SAVE_HEADERS and t._FORK_SAVE_STATE=='IDLE'
assert t._fork_clear_save_headers in bpy.app.handlers.load_pre
assert t._fork_clear_save_headers in bpy.app.handlers.load_factory_startup_post
print('FILE_REPLACEMENT_HEADER_CACHE_LIFECYCLE_GUARDS_OK',flush=True)

# Saved project must keep the precise sample time after a native reopen.
import subprocess
valid=os.path.join(tempfile.mkdtemp(),'Fractional frame.blend')
bpy.ops.wm.save_as_mainfile(filepath=valid);sc.frame_set(7,subframe=.25)
assert bpy.ops.fork.save_mainfile()=={'FINISHED'}
code="import bpy;assert bpy.context.scene.frame_current==7 and bpy.context.scene.frame_subframe==.25"
r=subprocess.run([bpy.app.binary_path,'-b',valid,'--python-exit-code','1','--python-expr',code],capture_output=True,text=True,timeout=60)
assert r.returncode==0,r.stdout+r.stderr
print('SAVE_FRACTIONAL_FRAME_PRESERVED_AND_REOPENED_OK',flush=True)
