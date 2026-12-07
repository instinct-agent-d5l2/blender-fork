import bpy,os,tempfile,wave
import fork_dependencies as d
root=tempfile.mkdtemp(prefix='dependency-tests-')
sc=bpy.context.scene;sc.sequence_editor_clear()
# A saved project supplies an unambiguous relative-path anchor.
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,'project.blend'))
image=bpy.data.images.new('Dependency image',width=4,height=4);image.filepath_raw=os.path.join(root,'image.png');image.file_format='PNG';image.save();image.source='FILE';image.filepath='//image.png'
missing=bpy.data.images.new('Missing image',width=4,height=4);missing.source='FILE';missing.filepath='//missing.png'
packed=bpy.data.images.load(os.path.join(root,'image.png'),check_existing=False);packed.name='Packed image';packed.pack();packed.filepath='//absent-packed.png'
wav=os.path.join(root,'sound.wav')
with wave.open(wav,'wb') as w:w.setparams((1,2,24000,0,'NONE','not compressed'));w.writeframes(b'\0\0'*2400)
sound=bpy.data.sounds.load(wav);sound.filepath='//sound.wav'
ed=sc.sequence_editor_create();strip=ed.sequences.new_image('VSE existing',os.path.join(root,'image.png'),1,1)
strip2=ed.sequences.new_image('VSE missing',os.path.join(root,'image.png'),2,1);strip2.elements[0].filename='missing-frame.png'
rows=d._scan(sc)
def status(kind,name):return next(r[2] for r in rows if r[:2]==(kind,name))
assert status('Image',image.name)=='FOUND'
assert status('Image',missing.name)=='MISSING'
assert status('Image',packed.name)=='PACKED'
assert status('Sound',sound.name)=='FOUND'
assert status('Sequence image','VSE missing')=='MISSING'
assert d._file_row('Sequence','Frames','//frame_####.png',pattern=True)[2]=='UNVERIFIED'
# Deleted file changes current result; no stale remembered success.
os.remove(wav);rows=d._scan(sc);assert status('Sound',sound.name)=='MISSING'
# Scan/report never relinks paths or modifies disk files.
old=image.filepath;before=set(os.listdir(root));assert bpy.ops.fork.dependency_report()=={'FINISHED'}
assert image.filepath==old and set(os.listdir(root))==before
print('DEPENDENCIES_RELATIVE_FOUND_MISSING_PACKED_SEQUENCE_AND_READONLY_OK',flush=True)
