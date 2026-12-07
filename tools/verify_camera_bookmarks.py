import bpy,tempfile,os,subprocess
import fork_camera_bookmarks as b
sc=bpy.context.scene;camera=sc.camera
for ob in sc.objects:ob.select_set(False)
camera.select_set(True);bpy.context.view_layer.objects.active=camera
camera.location=(2,3,4);camera.rotation_euler=(.2,.3,.4);camera.data.lens=73;camera.data.shift_x=.1;camera.data.dof.use_dof=True;camera.data.dof.focus_distance=8;camera.data.dof.aperture_fstop=2.8
camera.keyframe_insert('location',frame=1);camera.location.x=6;camera.keyframe_insert('location',frame=9);sc.frame_set(5);bpy.context.view_layer.update()
act=camera.animation_data.action;matrix=camera.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.copy();frame=sc.frame_current
marker=sc.timeline_markers.new('Retained shot',frame=1);marker.camera=camera
value=b._save(bpy.context,'Close-up')
try:b._save(bpy.context,'Close-up');assert False
except ValueError:pass
before={o.as_pointer() for o in bpy.data.objects};new=b._create(bpy.context,'Close-up')
assert len(bpy.data.objects)==len(before)+1 and new!=camera and new.data!=camera.data and new.animation_data is None
assert max(abs(a-c) for r,t in zip(new.matrix_world,matrix) for a,c in zip(r,t))<1e-5
assert new.data.lens==73 and abs(new.data.shift_x-.1)<1e-5 and abs(new.data.dof.focus_distance-8)<1e-5
assert camera.animation_data.action==act and marker.camera==camera and sc.frame_current==frame and bpy.context.object==camera and sc.camera==new
new.data.lens=35;assert camera.data.lens==73
path=os.path.join(tempfile.mkdtemp(),'Camera bookmarks.blend');bpy.ops.wm.save_as_mainfile(filepath=path)
code="import bpy,fork_camera_bookmarks as b;sc=bpy.context.scene;assert 'Close-up' in sc['fork_camera_bookmarks'];n=b._create(bpy.context,'Close-up');assert n.data.lens==73;assert sc.timeline_markers['Retained shot'].camera.animation_data.action"
r=subprocess.run([bpy.app.binary_path,'-b',path,'--python-exit-code','1','--python-expr',code],capture_output=True,text=True,timeout=60);assert r.returncode==0,r.stdout+r.stderr
print('CAMERA_BOOKMARK_EVALUATED_VIEW_LENS_FOCUS_NEW_INDEPENDENT_CAMERA_SOURCE_ACTION_MARKERS_PRESERVED_REOPEN_OK',flush=True)
