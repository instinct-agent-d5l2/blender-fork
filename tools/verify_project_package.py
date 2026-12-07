import bpy,tempfile,os,subprocess,hashlib,wave
import fork_project_package as p
bpy.ops.wm.read_factory_settings(use_empty=True)
root=tempfile.mkdtemp(prefix='packaged-project-');original=os.path.join(root,'Original.blend');dest=os.path.join(root,'Portable.blend')
image=bpy.data.images.new('Packed image',width=4,height=4);image.generated_color=(1,0,0,1)
ip=os.path.join(root,'image.png');image.filepath_raw=ip;image.file_format='PNG';image.save();bpy.data.images.remove(image)
image=bpy.data.images.load(ip);image.name='Packed image';image.use_fake_user=True
sp=os.path.join(root,'tone.wav')
with wave.open(sp,'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(8000);w.writeframes(b'\x01\x01'*800)
sound=bpy.data.sounds.load(sp);sound.use_fake_user=True
bpy.ops.wm.save_as_mainfile(filepath=original);before=hashlib.sha256(open(original,'rb').read()).hexdigest();path=bpy.data.filepath;dirty=bpy.data.is_dirty
size=p._package(bpy.context.scene,dest)
assert size>0 and bpy.data.filepath==path and bpy.data.is_dirty==dirty and not image.packed_file and not sound.packed_file
assert hashlib.sha256(open(original,'rb').read()).hexdigest()==before
try:p._package(bpy.context.scene,dest);assert False
except ValueError:pass
assert os.path.getsize(dest)==size
# Delete source media: packed project must still load both embedded data items.
os.unlink(ip);os.unlink(sp)
code="import bpy;assert bpy.data.images['Packed image'].packed_file;assert bpy.data.sounds['tone.wav'].packed_file;assert bpy.data.images['Packed image'].size[0]==4;print('OFFLINE_EMBEDDED_MEDIA_OK')"
r=subprocess.run([bpy.app.binary_path,'-b',dest,'--disable-autoexec','--python-exit-code','1','--python-expr',code],capture_output=True,text=True,timeout=60);assert r.returncode==0 and 'OFFLINE_EMBEDDED_MEDIA_OK' in r.stdout,r.stdout+r.stderr
# Missing files fail before producing any destination.
other=os.path.join(root,'Refused.blend')
try:p._package(bpy.context.scene,other);assert False
except ValueError:pass
assert not os.path.exists(other)
# Unsupported media in a different scene also blocks packaging.
for im in list(bpy.data.images):bpy.data.images.remove(im)
for so in list(bpy.data.sounds):bpy.data.sounds.remove(so)
other_scene=bpy.data.scenes.new('Other sequence')
other_scene.sequence_editor_create().sequences.new_image('Missing sequence',ip,channel=1,frame_start=1)
try:p._package(bpy.context.scene,other);assert False
except ValueError:pass
assert not os.path.exists(other)
print('PACKED_SEPARATE_COPY_ORIGINAL_HASH_PATH_DIRTY_UNCHANGED_EMBEDDED_MEDIA_OFFLINE_NO_OVERWRITE_OK',flush=True)
