import bpy,tempfile,os,subprocess
import fork_bookmarks as b
sc=bpy.context.scene;ob=bpy.context.object;selected=list(bpy.context.selected_objects);markers=[(m.name,m.frame,m.camera) for m in sc.timeline_markers]
sc.frame_set(12);assert b._save(sc,'First beat')==12
sc.frame_set(48);b._save(sc,'Reaction')
try:b._save(sc,'First beat');assert False
except ValueError:pass
assert sc['fork_frame_bookmarks']['First beat']==12
b._save(sc,'First beat',True);assert sc['fork_frame_bookmarks']['First beat']==48
sc.frame_set(-5);b._save(sc,'Pre-roll');sc.frame_set(99)
assert b._jump(sc,'Pre-roll')==-5 and bpy.context.object==ob and list(bpy.context.selected_objects)==selected
assert markers==[(m.name,m.frame,m.camera) for m in sc.timeline_markers]
assert bpy.ops.fork.bookmark_jump(name='Reaction')=={'FINISHED'} and sc.frame_current==48
b._remove(sc,'First beat');assert 'First beat' not in sc['fork_frame_bookmarks']
other=bpy.data.scenes.new('Separate scene');assert not other.get('fork_frame_bookmarks')
path=os.path.join(tempfile.mkdtemp(),'Bookmarks.blend');bpy.ops.wm.save_as_mainfile(filepath=path)
code="import bpy,fork_bookmarks as b;s=bpy.context.scene;assert s['fork_frame_bookmarks']['Reaction']==48;assert b._jump(s,'Pre-roll')==-5;assert not bpy.data.scenes['Separate scene'].get('fork_frame_bookmarks')"
r=subprocess.run([bpy.app.binary_path,'-b',path,'--python-exit-code','1','--python-expr',code],capture_output=True,text=True,timeout=60);assert r.returncode==0,r.stdout+r.stderr
print('FRAME_BOOKMARK_SAVE_REPLACE_JUMP_REMOVE_SELECTION_MARKER_PRESERVATION_SCENE_ISOLATION_PERSISTENCE_OK',flush=True)
