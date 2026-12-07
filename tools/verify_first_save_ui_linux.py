import bpy,os
root=os.path.join(os.path.abspath(os.environ.get('FORK_FIRST_SAVE_EVIDENCE','first-save-evidence')),'project');os.makedirs(root,exist_ok=True)
def setup():
 assert not bpy.data.filepath
 bpy.app.timers.register(check,first_interval=40)
def check():
 path=os.path.join(root,'first-save.blend')
 if bpy.data.filepath!=path:
  print('FIRST_SAVE_FLOW_NOT_FINISHED',repr(bpy.data.filepath),flush=True);bpy.ops.wm.quit_blender();return
 assert os.path.getsize(path)>0
 print('REAL_FIRST_SAVE_CANCEL_THEN_FILE_BROWSER_WRITE_OK',flush=True)
 bpy.ops.wm.quit_blender()
bpy.app.timers.register(setup,first_interval=2)
