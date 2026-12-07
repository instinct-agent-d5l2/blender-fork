import bpy,os,tempfile,subprocess,json
from bpy.app.handlers import persistent
import bl_ui.space_topbar as top
root=tempfile.mkdtemp(prefix='ActualSaveProbe-');results={};capture=False
evidence=os.path.abspath(os.environ.get('FORK_SAVE_EVIDENCE','save-ui-evidence'));os.makedirs(evidence,exist_ok=True)

def shot(name):
 subprocess.run(['import','-window','root',os.path.join(evidence,'blender-save-'+name+'.png')],check=True)
@persistent
def pre(dummy):
 if capture:
  assert top._FORK_SAVE_STATE=='SAVING'
  shot('blue-during-real-write')
  results['during_state']=top._FORK_SAVE_STATE

def setup():
 global capture
 bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,'Test.blend'))
 bpy.context.object.location.x+=1
 bpy.app.handlers.save_pre.append(pre)
 capture=True
 r=bpy.ops.fork.save_mainfile();capture=False
 assert r=={'FINISHED'} and top._FORK_SAVE_STATE=='SAVED'
 assert os.path.getsize(bpy.data.filepath)>0
 results['saved_state']=top._FORK_SAVE_STATE
 shot('green-after-real-write')
 bpy.app.timers.register(fail,first_interval=1)
def fail():
 path=bpy.data.filepath;os.remove(path)
 for fn in os.listdir(root):os.remove(os.path.join(root,fn))
 os.rmdir(root)
 bpy.context.object.location.x+=1
 try:r=bpy.ops.fork.save_mainfile()
 except RuntimeError as e:r={'CANCELLED'};results['failure_report']=str(e)
 results['failure_state']=top._FORK_SAVE_STATE
 assert top._FORK_SAVE_STATE=='FAILED'
 shot('red-failed-write')
 open(os.path.join(tempfile.gettempdir(),'fork-save-ui-result.json'),'w').write(json.dumps(results,indent=2))
 print('ACTUAL_SAVE_PRE_BLUE_SAVED_GREEN_MISSING_DIRECTORY_RED_OK',flush=True)
 bpy.app.timers.register(end,first_interval=3)
def end():bpy.ops.wm.quit_blender()
bpy.app.timers.register(setup,first_interval=4)
