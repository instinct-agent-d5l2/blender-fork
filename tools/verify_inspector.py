"""Validate inspector RNA bindings per object type and actual context actions.
The UI must also be visually checked. No full artistic workflow claim.
"""
import bpy
from types import SimpleNamespace
import fork_inspector as f
class Layout:
    def __init__(self):self.props=[]
    def prop(self,data,name,**kw):
        assert hasattr(data,name),(type(data),name)
        self.props.append((data,name))
    def label(self,**kw):pass
    def separator(self):pass
    def operator(self,*args,**kw):return SimpleNamespace()
    def box(self):return self
    def row(self):return self
    def column(self):return self
sc=bpy.context.scene
seen=set()
for kind in ('CAMERA','LIGHT','MESH','ARMATURE'):
    if kind=='CAMERA':data=bpy.data.cameras.new('Inspector camera')
    elif kind=='LIGHT':data=bpy.data.lights.new('Inspector light','AREA')
    elif kind=='MESH':data=bpy.data.meshes.new('Inspector mesh')
    else:data=bpy.data.armatures.new('Inspector rig')
    ob=bpy.data.objects.new('Inspector '+kind,data);sc.collection.objects.link(ob)
    for obj in sc.objects:obj.select_set(False)
    ob.select_set(True);bpy.context.view_layer.objects.active=ob
    if kind=='MESH':
        ob.shape_key_add(name='Basis');ob.shape_key_add(name='Smile')
    variants=('PERSP','ORTHO','PANO') if kind=='CAMERA' else ('DEFAULT',)
    for variant in variants:
        if kind=='CAMERA':ob.data.type=variant
        ui=Layout()
        ctx=SimpleNamespace(object=ob,active_pose_bone=None,workspace=bpy.context.workspace,scene=sc)
        f.FORK_PT_inspector.draw(SimpleNamespace(layout=ui),ctx)
        assert ui.props
        seen.update(name for data,name in ui.props)
    if kind=='CAMERA':
        # Real operator changes camera perspective, not camera transform.
        before=ob.matrix_world.copy()
        assert bpy.ops.fork.preview_camera()=={'FINISHED'}
        assert sc.camera==ob and ob.matrix_world==before
        assert any(a.type=='VIEW_3D' and a.spaces.active.region_3d.view_perspective=='CAMERA' for a in bpy.context.window.screen.areas)
# Native pose-bone and animation controls.
bpy.ops.object.mode_set(mode='EDIT')
bone=ob.data.edit_bones.new('Inspector bone');bone.head=(0,0,0);bone.tail=(0,0,1)
bpy.ops.object.mode_set(mode='POSE')
pb=ob.pose.bones[0];pb.constraints.new('COPY_LOCATION')
pb.keyframe_insert(data_path='location',frame=1)
ui=Layout();ctx=SimpleNamespace(object=ob,active_pose_bone=pb,workspace=bpy.context.workspace,scene=sc)
f.FORK_PT_inspector.draw(SimpleNamespace(layout=ui),ctx)
assert any(data==pb and name=='location' for data,name in ui.props)
assert any(name=='action' for data,name in ui.props)
bpy.ops.object.mode_set(mode='OBJECT')
# An actual sound strip in Cinematics must expose volume and pan.
import tempfile,wave,os
wav=os.path.join(tempfile.gettempdir(),'inspector-sound.wav')
with wave.open(wav,'wb') as w:w.setparams((1,2,24000,0,'NONE','not compressed'));w.writeframes(b'\0\0'*2400)
seq=sc.sequence_editor_create();strip=seq.sequences.new_sound('Inspector audio',wav,1,1);seq.active_strip=strip
ui=Layout();ctx=SimpleNamespace(object=ob,active_pose_bone=None,workspace=SimpleNamespace(name='Cinematics'),scene=sc)
f.FORK_PT_inspector.draw(SimpleNamespace(layout=ui),ctx)
assert any(data==strip and name=='volume' for data,name in ui.props)
assert any(data==strip and name=='pan' for data,name in ui.props)
# Test output-property bindings and an actual Properties context switch.
ui=Layout();f.FORK_PT_inspector_output.draw(SimpleNamespace(layout=ui),bpy.context)
assert any(name=='fps' for data,name in ui.props)
area=next(a for a in bpy.context.window.screen.areas if a.type=='PROPERTIES')
with bpy.context.temp_override(area=area,region=next(r for r in area.regions if r.type=='WINDOW')):
    assert bpy.ops.fork.inspector_section(section='RENDER')=={'FINISHED'}
    assert area.spaces.active.context=='RENDER'
assert {'location','rotation_euler','scale','lens','use_dof','energy','color','value'}.issubset(seen),seen
print('INSPECTOR_CONTEXT_BINDINGS_CAMERA_PREVIEW_NATIVE_SECTION_OK',flush=True)
