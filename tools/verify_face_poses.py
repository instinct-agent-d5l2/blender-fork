import bpy,tempfile,os,subprocess
import fork_face_poses as f
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.mesh.primitive_cube_add();ob=bpy.context.object;ob.name='Face pose fixture'
basis=ob.shape_key_add(name='Basis');smile=ob.shape_key_add(name='Smile');blink=ob.shape_key_add(name='Blink')
smile.data[0].co.z+=2;smile.value=.75;blink.value=.2
f._save(bpy.context,'Warm smile')
try:f._save(bpy.context,'Warm smile');assert False
except ValueError:pass
smile.value=0;blink.value=0;f._apply(bpy.context,'Warm smile')
assert abs(smile.value-.75)<1e-5 and abs(blink.value-.2)<1e-5
bpy.context.view_layer.update();evaluated=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
assert abs(evaluated.data.vertices[0].co.z-basis.data[0].co.z-1.5)<1e-5
# Validate every key before applying any value.
blink.name='Wrong key';smile.value=.1
try:f._apply(bpy.context,'Warm smile');assert False
except ValueError:pass
assert abs(smile.value-.1)<1e-5
blink.name='Blink';blink.mute=True
try:f._apply(bpy.context,'Warm smile');assert False
except ValueError:pass
assert abs(smile.value-.1)<1e-5;blink.mute=False
smile.slider_max=.5
try:f._apply(bpy.context,'Warm smile');assert False
except ValueError:pass
assert abs(smile.value-.1)<1e-5;smile.slider_max=1
smile.driver_add('value')
try:f._apply(bpy.context,'Warm smile');assert False
except ValueError:pass
smile.driver_remove('value');f._apply(bpy.context,'Warm smile')
path=os.path.join(tempfile.mkdtemp(),'Face.blend');bpy.ops.wm.save_as_mainfile(filepath=path)
code="import bpy,fork_face_poses as f;ob=bpy.data.objects['Face pose fixture'];bpy.context.view_layer.objects.active=ob;k=ob.data.shape_keys.key_blocks;k['Smile'].value=0;f._apply(bpy.context,'Warm smile');assert abs(k['Smile'].value-.75)<1e-5"
p=subprocess.run([bpy.app.binary_path,'-b',path,'--python-exit-code','1','--python-expr',code],capture_output=True,text=True,timeout=60);assert p.returncode==0,p.stdout+p.stderr
print('FACE_POSE_VALUES_ACTUAL_DEFORMATION_MISSING_RANGE_MUTE_DRIVER_GUARDS_PERSISTENCE_OK',flush=True)
