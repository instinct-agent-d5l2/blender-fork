"""Actual H.264/AAC encode then native movie decode. Not device lip-sync acceptance."""
import bpy,tempfile,os,wave,math,struct
root=tempfile.mkdtemp(prefix='fork-video-');sc=bpy.context.scene
sc.render.engine='CYCLES';sc.cycles.samples=1;sc.cycles.device='CPU'
sc.render.resolution_x=32;sc.render.resolution_y=32;sc.render.resolution_percentage=100
sc.render.threads_mode='FIXED';sc.render.threads=1
sc.frame_start=1;sc.frame_end=4;sc.render.fps=24
sc.view_settings.view_transform='Standard';sc.view_settings.look='None'
sc.sequence_editor_clear();sc.render.use_sequencer=True;sc.render.use_compositing=False
seq=sc.sequence_editor_create()
for name,color,start in (('red',(1,0,0,1),1),('green',(0,1,0,1),3)):
 image=bpy.data.images.new('Encode '+name,width=32,height=32)
 image.pixels=list(color)*(32*32)
 image.file_format='PNG';image.filepath_raw=os.path.join(root,name+'.png');image.save()
 strip=seq.sequences.new_image(name,image.filepath_raw,2,start);strip.frame_final_duration=2
# Sound is actually muxed, rather than testing encoder presence alone.
wav=os.path.join(root,'source.wav')
with wave.open(wav,'wb') as w:
 w.setparams((1,2,24000,0,'NONE','not compressed'))
 w.writeframes(b''.join(struct.pack('<h',int(5000*math.sin(i*2*math.pi*440/24000))) for i in range(4800)))
seq=sc.sequence_editor_create();seq.sequences.new_sound('Source tone',wav,1,1)
sc.render.image_settings.file_format='FFMPEG';sc.render.ffmpeg.format='MPEG4';sc.render.ffmpeg.codec='H264';sc.render.ffmpeg.audio_codec='AAC';sc.render.ffmpeg.constant_rate_factor='HIGH';sc.render.ffmpeg.audio_bitrate=128
sc.render.filepath=os.path.join(root,'encoded.mp4');sc.render.use_file_extension=True
bpy.ops.render.render(animation=True)
path=sc.render.filepath
assert os.path.isfile(path) and os.path.getsize(path)>1000,path
# Decode using Blender's native movie input and actually render first/last frames.
dec=bpy.data.scenes.new('Decode proof');dec.camera=sc.camera;dec.render.engine='CYCLES';dec.cycles.samples=1;dec.cycles.device='CPU';dec.render.threads_mode='FIXED';dec.render.threads=1
dec.render.resolution_x=32;dec.render.resolution_y=32;dec.render.resolution_percentage=100;dec.render.fps=24
dec.render.use_sequencer=True;dec.render.use_compositing=False
dec.view_settings.view_transform='Standard';dec.view_settings.look='None'
bpy.context.window.scene=dec;ed=dec.sequence_editor_create();movie=ed.sequences.new_movie('Encoded movie',path,1,1)
assert movie.frame_final_duration==4,movie.frame_final_duration
for frame,channel in ((1,0),(4,1)):
 dec.frame_set(frame);dec.render.image_settings.file_format='PNG';dec.render.filepath=os.path.join(root,'decoded-%d.png'%frame)
 bpy.ops.render.render(write_still=True,scene=dec.name)
 image=bpy.data.images.load(dec.render.filepath,check_existing=False);pix=list(image.pixels[:4]);assert pix[channel]>.6 and pix[1-channel]<.2,(frame,pix)
# Import the encoded AAC track, mix down, and verify non-silent PCM samples.
audio=ed.sequences.new_sound('Encoded audio',path,2,1)
assert audio.sound is not None
dec.frame_start=1;dec.frame_end=4
out=os.path.join(root,'decoded-audio.wav')
bpy.ops.sound.mixdown(filepath=out,container='WAV',codec='PCM',format='S16',accuracy=1024)
with wave.open(out,'rb') as w:
 raw=w.readframes(w.getnframes());assert w.getnframes()>100
 vals=struct.unpack('<'+'h'*(len(raw)//2),raw);assert max(abs(x) for x in vals)>100
print('VIDEO_H264_AAC_ENCODE_NATIVE_4FRAME_COLOR_DECODE_AND_NONSILENT_AUDIO_OK',flush=True)
