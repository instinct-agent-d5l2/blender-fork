import bpy,tempfile,os
import bl_ui.space_topbar as t
rounds=0
root=tempfile.mkdtemp()
def cycle():
 global rounds
 if rounds:
  assert t._FORK_SAVE_HEADERS,'Header not drawn before replacement'
 if rounds==3:
  print('REPEATED_FACTORY_RESET_HEADER_CACHE_REBUILD_SAVE_OK',flush=True);bpy.ops.wm.quit_blender();return
 bpy.ops.wm.read_factory_settings(use_empty=False)
 assert not t._FORK_SAVE_HEADERS and t._FORK_SAVE_STATE=='IDLE'
 rounds+=1
 bpy.app.timers.register(save,first_interval=.6)
def save():
 bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,str(rounds)+'.blend'))
 assert bpy.ops.fork.save_mainfile()=={'FINISHED'}
 bpy.app.timers.register(cycle,first_interval=.6)
bpy.app.timers.register(cycle,first_interval=4)
