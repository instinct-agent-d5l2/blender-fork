"""Exercise sampling and bake tools against animated camera markers and a manual active camera.
Runs the existing behavior suites with additional per-call state checks, including rejected calls.
"""
import bpy,os,runpy,sys
root=os.path.dirname(__file__)
if '--' not in sys.argv:raise ValueError('Run one isolated module with -- fork_take_compare, fork_foot_lock, fork_retarget or fork_onion_skin')
checks=0
for module,function,test in [('fork_take_compare','_compare','verify_take_compare.py'),('fork_foot_lock','_lock','verify_foot_lock.py'),('fork_retarget','_bake','verify_retarget.py'),('fork_onion_skin','_capture','verify_onion_skin.py')]:
 if '--' in sys.argv and module!=sys.argv[sys.argv.index('--')+1]:continue
 mod=__import__(module);original=getattr(mod,function)
 def wrapped(*args,_original=original,**kwargs):
  global checks
  sc=bpy.context.scene;old=sc.camera;frame=sc.frame_current;sub=sc.frame_subframe
  bound=bpy.data.objects.new('State guard bound camera',bpy.data.cameras.new('State guard bound camera'));sc.collection.objects.link(bound)
  manual=bpy.data.objects.new('State guard manual camera',bpy.data.cameras.new('State guard manual camera'));sc.collection.objects.link(manual)
  marker=sc.timeline_markers.new('State guard camera cut',frame=-1000000);marker.camera=bound
  sc.frame_set(frame,subframe=sub);sc.camera=manual
  try:
   return _original(*args,**kwargs)
  finally:
   try:
    assert sc.frame_current==frame and abs(sc.frame_subframe-sub)<1e-6,'Sampling changed exact time'
    assert sc.camera==manual,'Sampling overwrote manually chosen active camera'
    checks+=1
   finally:
    sc.timeline_markers.remove(marker)
    for ob in (bound,manual):
     data=ob.data;bpy.data.objects.remove(ob,do_unlink=True);bpy.data.cameras.remove(data)
    sc.camera=old
 setattr(mod,function,wrapped)
 runpy.run_path(os.path.join(root,test),run_name='__main__')
 print('CAMERA_MARKER_MANUAL_SELECTION_SAMPLER_STATE_OK',module,checks,flush=True)
