"""Cinematic scene-tab timeline inspector without any selected 3D object, native strip/marker fields."""
import bpy,os,tempfile,wave,subprocess
from types import SimpleNamespace as NS
import fork_inspector as i
class Layout:
 def __init__(self):self.props=[];self.labels=[]
 def prop(self,data,name,**kw):assert hasattr(data,name);self.props.append((data,name))
 def label(self,**kw):self.labels.append(kw.get('text',''))
 def box(self):return self
sc=bpy.context.scene
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
assert bpy.context.object is None
ctx=NS(scene=sc,workspace=NS(name='Cinematics'),object=None)
assert i.FORK_PT_cinematic_timeline_inspector.poll(ctx)
assert not i.FORK_PT_cinematic_timeline_inspector.poll(NS(workspace=NS(name='Animation')))
def draw():
 ui=Layout();i.FORK_PT_cinematic_timeline_inspector.draw(NS(layout=ui),ctx);return ui
assert not draw().props
root=tempfile.mkdtemp(prefix='timeline-inspector-');wav=os.path.join(root,'voice.wav')
with wave.open(wav,'wb') as w:w.setparams((1,2,24000,0,'NONE','not compressed'));w.writeframes(b'\0\0'*2400)
ed=sc.sequence_editor_create();strip=ed.sequences.new_sound('Dialogue',wav,1,1);ed.active_strip=strip;strip.select=True
marker=sc.timeline_markers.new('Door opens',frame=12);marker.select=True
ui=draw()
assert all(any(data==strip and name==p for data,name in ui.props) for p in ('name','mute','lock','channel','frame_start','volume','pan'))
assert all(any(data==marker and name==p for data,name in ui.props) for p in ('name','frame','camera'))
# Controls bind to native data; inspect persisted edits without duplicating objects or media.
strip.volume=.4;strip.pan=-.2;strip.frame_start=7;strip.lock=True;marker.name='Door opens revised';marker.frame=18
second=sc.timeline_markers.new('Other',frame=24);second.select=True
assert not any(data==marker for data,name in draw().props)
second.select=False;strip.select=False
assert not any(data==strip for data,name in draw().props)
strip.select=True
camera=bpy.data.objects.new('Shot camera',bpy.data.cameras.new('Shot camera'));sc.collection.objects.link(camera);marker.camera=camera
assert any('Shot marker'==label for label in draw().labels)
assert bpy.context.object is None
path=os.path.join(root,'Timeline.blend');bpy.ops.wm.save_as_mainfile(filepath=path)
code="import bpy;s=bpy.context.scene;st=s.sequence_editor.sequences_all['Dialogue'];m=s.timeline_markers['Door opens revised'];assert abs(st.volume-.4)<1e-5 and abs(st.pan+.2)<1e-5 and st.lock and st.frame_start==7;assert m.frame==18 and m.camera.name=='Shot camera';assert len(bpy.data.objects)==1"
r=subprocess.run([bpy.app.binary_path,'-b','--disable-autoexec',path,'--python-exit-code','1','--python-expr',code],capture_output=True,text=True,timeout=60);assert r.returncode==0,r.stdout+r.stderr
print('CINEMATIC_TIMELINE_INSPECTOR_WITHOUT_OBJECT_STRIP_MARKER_NATIVE_BINDINGS_REOPEN_OK',flush=True)
