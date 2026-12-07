import bpy,json,os
evidence=os.path.abspath(os.environ.get('FORK_PLAYBACK_EVIDENCE','playback-ui-evidence'));os.makedirs(evidence,exist_ok=True)
rows=[]
def setup():
 sc=bpy.context.scene;sc.frame_start=1;sc.frame_end=240;sc.render.fps=24;sc.frame_set(12)
 bpy.app.timers.register(sample,first_interval=.25)
def sample():
 rows.append({'playing':bpy.context.screen.is_animation_playing,'frame':bpy.context.scene.frame_current})
 if len(rows)>=70:
  open(os.path.join(evidence,'playback.json'),'w').write(json.dumps(rows))
  assert any(r['playing'] and r['frame']>12 for r in rows),'Play did not advance'
  active=next(i for i,r in enumerate(rows) if r['playing'])
  assert any(not r['playing'] for r in rows[active+1:]),'STOP did not stop'
  assert rows[-1]['frame']==12,'Native STOP did not restore playback start'
  print('FINAL_PLAYBACK_FRAME',rows[-1]['frame'],flush=True)
  print('ACTUAL_HEADER_PLAY_ADVANCES_STOP_ENDS_PLAYBACK_OK',flush=True);bpy.ops.wm.quit_blender();return
 return .25
bpy.app.timers.register(setup,first_interval=2)
