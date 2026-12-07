import bpy,tempfile,os,hashlib
import fork_projects as p
root=tempfile.mkdtemp(prefix='fork-project-tools-');config=os.path.join(root,'config');os.makedirs(config)
p._config_dir=lambda:config
project=os.path.realpath(os.path.join(root,'current project.blend'))
bpy.ops.wm.save_as_mainfile(filepath=project)
original_hash=hashlib.sha256(open(project,'rb').read()).hexdigest()
assert p._favourite(project)==[project]
assert p._favourite(project)==[project]
assert p._read()==[project]
assert p._favourite(project,remove=True)==[]
for action in (lambda:p._favourite(''),lambda:p._snapshot('','No file')):
 try:action();raise AssertionError('Unsaved project accepted')
 except ValueError:pass
sc=bpy.context.scene
bpy.ops.transform.translate(value=(.1,0,0))
dirty_before=bpy.data.is_dirty
sc['test_version']='first'
a=p._snapshot(project,'First state');sc['test_version']='second'
b=p._snapshot(project,'Second state')
assert a!=b and os.path.isfile(a) and os.path.isfile(b)
assert p._versions(project)==[(b,'Second state'),(a,'First state')]
assert bpy.data.filepath==project and sc['test_version']=='second'
assert bpy.data.is_dirty==dirty_before,'Snapshot changed unsaved-state flag'
assert hashlib.sha256(open(project,'rb').read()).hexdigest()==original_hash
before=hashlib.sha256(open(a,'rb').read()).hexdigest()
recovered=p._recovery_copy(a)
assert recovered!=a and open(recovered,'rb').read()==open(a,'rb').read()
with open(recovered,'ab') as f:f.write(b'\0')
assert hashlib.sha256(open(a,'rb').read()).hexdigest()==before
assert p._versions(project)==[(b,'Second state'),(a,'First state')]
# Load snapshots in a separate Blender process, never replace parent state.
import subprocess
for path,value in ((a,'first'),(b,'second')):
 code="import bpy;assert bpy.context.scene['test_version']=="+repr(value)
 r=subprocess.run([bpy.app.binary_path,'-b',path,'--python-exit-code','1','--python-expr',code],capture_output=True,text=True,timeout=60)
 assert r.returncode==0,r.stdout+r.stderr
assert sc['test_version']=='second' and bpy.data.filepath==project
print('PROJECT_FAVOURITES_DEDUP_REMOVE_TWO_IMMUTABLE_VERSIONS_REOPEN_OK',flush=True)
