"""Inferred shot bounds honor explicit missing-camera shots, ignore events, and agree with render range; overrides remain authoritative."""
import bpy
import fork_features as f
import fork_render_queue as q
sc=bpy.context.scene;sc.timeline_markers.clear();sc.frame_end=80
start=sc.timeline_markers.new('Opening',frame=10);start.camera=sc.camera;start['fork_shot']=True
end=sc.timeline_markers.new('Needs camera',frame=20);end['fork_shot']=True
sc.timeline_markers.new('Event not a cut',frame=15)
assert f._shot_end(sc,start)==19
sc.frame_set(12);assert q._shot_range(sc)==(10,19)
assert bpy.ops.fork.shot_template(marker=start.name)=={'FINISHED'}
assert sc['fork_shot_templates']['Opening']['duration']==10
sc.frame_set(40);assert bpy.ops.fork.shot_reuse(marker=start.name)=={'FINISHED'}
copy=sc.timeline_markers['Opening.002'];assert copy['fork_end']==49
native=sc.timeline_markers.new('Native untagged cut',frame=30);native.camera=sc.camera
assert f._shot_end(sc,end)==29
sc.frame_set(32);assert q._shot_range(sc)==(30,39)
start['fork_end']=17;assert f._shot_end(sc,start)==17
sc.frame_set(12);assert q._shot_range(sc)==(10,17)
assert sc.timeline_markers.get('Event not a cut') and end.camera is None
print('SHOT_RANGE_DISPLAY_TEMPLATE_REUSE_QUEUE_AGREE_EXPLICIT_MISSING_CAMERA_BOUNDARY_EVENTS_IGNORED_OVERRIDE_RETAINED_OK',flush=True)
import tempfile,os,subprocess
root=tempfile.mkdtemp(prefix='shot-bounds-');path=os.path.join(root,'Shot bounds.blend');bpy.ops.wm.save_as_mainfile(filepath=path)
code="import bpy;import fork_features as f;import fork_render_queue as q;s=bpy.context.scene;assert f._shot_end(s,s.timeline_markers['Opening'])==17;s.frame_set(32);assert q._shot_range(s)==(30,39);assert s.timeline_markers['Needs camera'].camera is None;assert s.timeline_markers.get('Event not a cut');assert s['fork_shot_templates']['Opening']['duration']==10;print('SHOT_RANGE_FRESH_REOPEN_OK')"
r=subprocess.run([bpy.app.binary_path,'-b','--disable-autoexec',path,'--python-exit-code','1','--python-expr',code],capture_output=True,text=True,timeout=60);assert r.returncode==0,r.stdout+r.stderr
print('SHOT_RANGE_TEMPLATE_AND_NATIVE_MARKERS_FRESH_PROCESS_PERSISTENCE_OK',flush=True)
