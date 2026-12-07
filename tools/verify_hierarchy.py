import bpy,tempfile,os,wave,subprocess
import fork_hierarchy as h
sc=bpy.context.scene;ob=bpy.context.object;ob.name='Hero'
objects={o.as_pointer() for o in bpy.data.objects};links=set(c.as_pointer() for c in ob.users_collection)
col=h._assign(bpy.context,'Characters');assert ob in list(col.objects)
assert h._assign(bpy.context,'Characters')==col
assert len([c for c in sc.collection.children if c.get('fork_scene_role')=='Characters'])==1
assert objects=={o.as_pointer() for o in bpy.data.objects}
assert links.issubset({c.as_pointer() for c in ob.users_collection})
assert h._visible_objects(bpy.context,'hero','Characters')==[ob]
assert h._visible_objects(bpy.context,'hero','Facial Meshes')==[]
sc.sequence_editor_clear();ed=sc.sequence_editor_create();root=tempfile.mkdtemp();wav=os.path.join(root,'audio.wav')
with wave.open(wav,'wb') as w:w.setparams((1,2,24000,0,'NONE','not compressed'));w.writeframes(b'\0\0'*2400)
s=ed.sequences.new_sound('Voice',wav,1,5);s.select=True
assert bpy.ops.fork.audio_role(role='Dialogue')=={'FINISHED'};assert s['fork_audio_role']=='Dialogue'
assert bpy.ops.fork.sequence_item(kind='STRIP',name='Voice')=={'FINISHED'};assert ed.active_strip==s and sc.frame_current==5
m=sc.timeline_markers.new('Shot',frame=12);m['fork_shot']=True;m.camera=sc.camera
assert bpy.ops.fork.sequence_item(kind='SHOT',name='Shot')=={'FINISHED'};assert sc.frame_current==12 and m.select
e=sc.timeline_markers.new('Event',frame=17)
assert bpy.ops.fork.sequence_item(kind='EVENT',name='Event')=={'FINISHED'};assert sc.frame_current==17 and e.select
path=os.path.join(root,'Hierarchy.blend');bpy.ops.wm.save_as_mainfile(filepath=path)
code="import bpy;sc=bpy.context.scene;assert bpy.data.objects['Hero']['fork_scene_role']=='Characters';assert sc.sequence_editor.sequences_all['Voice']['fork_audio_role']=='Dialogue'"
r=subprocess.run([bpy.app.binary_path,'-b',path,'--python-exit-code','1','--python-expr',code],capture_output=True,text=True,timeout=60);assert r.returncode==0,r.stdout+r.stderr
print('HIERARCHY_EXPLICIT_ROLES_NATIVE_COLLECTIONS_AUDIO_SHOT_EVENT_SELECTION_PERSISTENCE_OK',flush=True)
# Outliner selections, including non-active objects, are the hierarchy authority.
area=next(a for a in bpy.context.window.screen.areas if a.type=='OUTLINER')
left=bpy.data.objects.new('Outliner-only target',None);sc.collection.objects.link(left)
old_role=ob.get('fork_scene_role')
header=next(r for r in area.regions if r.type=='HEADER')
with bpy.context.temp_override(area=area,region=header,selected_ids=[left]):
 h._assign(bpy.context,'Environments')
assert left.get('fork_scene_role')=='Environments' and ob.get('fork_scene_role')==old_role
assert left in list(sc.collection.children.get('Environments').objects)
print('LEFT_OUTLINER_EXPLICIT_SELECTION_ROLE_ASSIGNMENT_OK',flush=True)
