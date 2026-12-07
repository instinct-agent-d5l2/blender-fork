import bpy,tempfile,os,subprocess
import fork_phoneme_keys as p
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.mesh.primitive_cube_add();ob=bpy.context.object;ob.name='Timed face';sc=bpy.context.scene
basis=ob.shape_key_add(name='Basis');aa=ob.shape_key_add(name='AA');mm=ob.shape_key_add(name='MM')
aa.data[0].co.z+=2;mm.data[1].co.x+=1
root=tempfile.mkdtemp();path=os.path.join(root,'timing.csv')
def write(text):
 with open(path,'w') as f:f.write(text)
# Invalid final row must not create action data or partially key an earlier row.
for data in ('1,AA,0\n2,Unknown,1\n','1,AA,0\n1,AA,1\n','1,AA,0\n2,MM,nan\n','1,AA,0\n2,MM,2\n'):
 write('frame,shape,value\n'+data);before=set(a.as_pointer() for a in bpy.data.actions)
 try:p._import(bpy.context,path);assert False
 except ValueError:pass
 assert set(a.as_pointer() for a in bpy.data.actions)==before and ob.data.shape_keys.animation_data is None
write('frame,shape,value\n1,AA,0\n5,AA,1\n9,AA,0\n1,MM,0\n5,MM,0\n9,MM,1\n')
frame=sc.frame_current;action=p._import(bpy.context,path);assert len(action.fcurves)==2 and sc.frame_current==frame
sc.frame_set(3);bpy.context.view_layer.update();assert abs(aa.value-.5)<1e-5 and abs(mm.value)<1e-5
e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());assert abs(e.data.vertices[0].co.z-basis.data[0].co.z-1)<1e-5
sc.frame_set(9);assert abs(aa.value)<1e-5 and abs(mm.value-1)<1e-5
try:p._import(bpy.context,path);assert False
except ValueError:pass
assert ob.data.shape_keys.animation_data.action==action
out=os.path.join(root,'Phonemes.blend');bpy.ops.wm.save_as_mainfile(filepath=out)
code="import bpy;s=bpy.context.scene;s.frame_set(3);k=bpy.data.objects['Timed face'].data.shape_keys.key_blocks;assert abs(k['AA'].value-.5)<1e-5;s.frame_set(9);assert abs(k['MM'].value-1)<1e-5"
r=subprocess.run([bpy.app.binary_path,'-b',out,'--python-exit-code','1','--python-expr',code],capture_output=True,text=True,timeout=60);assert r.returncode==0,r.stdout+r.stderr
print('EXPLICIT_PHONEME_TIMINGS_ACTUAL_FACE_DEFORMATION_VALIDATION_NO_OVERWRITE_PERSISTENCE_OK',flush=True)
