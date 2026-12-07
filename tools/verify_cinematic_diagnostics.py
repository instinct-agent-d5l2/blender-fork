import bpy,tempfile,os,wave
import fork_features as f
import fork_diagnostic_fixes
sc=bpy.context.scene
for m in list(sc.timeline_markers):sc.timeline_markers.remove(m)
sc.sequence_editor_clear();sc.frame_end=10
camera=bpy.data.objects.new('Diagnostic camera',bpy.data.cameras.new('Diagnostic lens'));sc.collection.objects.link(camera);sc.camera=camera
marker=sc.timeline_markers.new('Ordinary event',frame=3)
shot=sc.timeline_markers.new('Unbound shot',frame=5);shot['fork_shot']=True
issues=f._cinematic_diagnostics()
assert not any('Ordinary event' in i for i in issues)
assert any('Unbound shot' in i and 'frame 5' in i for i in issues)
shot.camera=camera;ed=sc.sequence_editor_create();strip=ed.sequences.new_effect('Exact range',type='COLOR',channel=1,frame_start=1,frame_end=11)
issues=f._cinematic_diagnostics();assert not any('Exact range' in i for i in issues)
strip.frame_final_end=12;issues=f._cinematic_diagnostics();assert any('Exact range' in i and 'frame 11' in i for i in issues)
# Packed media must not be diagnosed missing after its external file is gone.
root=tempfile.mkdtemp();path=os.path.join(root,'voice.wav')
with wave.open(path,'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(8000);w.writeframes(b'\x01\x01'*800)
if bpy.app.build_options.audaspace:
 audio=ed.sequences.new_sound('Packed voice',path,channel=2,frame_start=1);audio.sound.pack();os.unlink(path)
else:
 print('LOCAL_NO_AUDASPACE_PACKED_AUDIO_PROBE_SKIPPED',flush=True)
issues=f._cinematic_diagnostics();assert not any('Packed voice' in i or 'voice.wav' in i for i in issues),issues
# Every VSE image reference is checked, not only the first image in a sequence.
img=ed.sequences.new_image('Missing sequence',os.path.join(root,'missing1.png'),channel=3,frame_start=1);img.elements.append('missing2.png')
issues=f._cinematic_diagnostics();assert any('missing1.png' in i for i in issues) and any('missing2.png' in i for i in issues)
# Diagnostics are read-only with respect to frame, selection, camera, and markers.
before=(sc.frame_current,sc.camera,[(m.name,m.frame,m.camera) for m in sc.timeline_markers],{o.as_pointer() for o in bpy.data.objects})
f._cinematic_diagnostics();after=(sc.frame_current,sc.camera,[(m.name,m.frame,m.camera) for m in sc.timeline_markers],{o.as_pointer() for o in bpy.data.objects});assert before==after
print('CINEMATIC_DIAGNOSTICS_SHOT_EVENT_PACKED_MEDIA_EXCLUSIVE_RANGE_ALL_IMAGES_READONLY_OK',flush=True)
