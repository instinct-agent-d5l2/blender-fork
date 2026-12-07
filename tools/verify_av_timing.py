"""End-to-end synthetic rig + mouth-shape + audio pulse export timing.
Not speech recognition, human lip-sync or device playback acceptance.
"""
import bpy,os,wave,math,struct,json
from mathutils import Vector
root=os.path.abspath('av-timing-evidence');os.makedirs(root,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
sc=bpy.context.scene;sc.sequence_editor_clear();sc.render.use_sequencer=False;sc.render.use_compositing=False
sc.render.engine='CYCLES';sc.cycles.samples=1;sc.cycles.use_denoising=False;sc.render.threads_mode='FIXED';sc.render.threads=1
sc.render.resolution_x=64;sc.render.resolution_y=64;sc.render.resolution_percentage=100;sc.render.fps=24;sc.render.fps_base=1;sc.frame_start=1;sc.frame_end=24
sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.render.image_settings.file_format='PNG'
world=bpy.data.worlds.new('Timing world');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Strength'].default_value=0;sc.world=world
camera=bpy.data.objects.new('Timing camera',bpy.data.cameras.new('Timing camera'));sc.collection.objects.link(camera);camera.location=(0,0,5);camera.data.type='ORTHO';camera.data.ortho_scale=4;sc.camera=camera
mat=bpy.data.materials.new('Mouth white emission');mat.use_nodes=True;nodes=mat.node_tree.nodes;nodes.clear();em=nodes.new('ShaderNodeEmission');em.inputs['Color'].default_value=(1,1,1,1);out=nodes.new('ShaderNodeOutputMaterial');mat.node_tree.links.new(em.outputs[0],out.inputs['Surface'])
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,0,0));mouth=bpy.context.object;mouth.name='Timed mouth shape';mouth.data.materials.append(mat)
basis=mouth.shape_key_add(name='Basis');opened=mouth.shape_key_add(name='AA')
for v in basis.data:v.co.y*=.05
for i,v in enumerate(opened.data):v.co.y=.5 if v.co.y>0 else -.5
for frame,value in [(1,0),(6,0),(7,1),(12,1),(13,0),(24,0)]:opened.value=value;opened.keyframe_insert('value',frame=frame)
for f in mouth.data.shape_keys.animation_data.action.fcurves:
 for k in f.keyframe_points:k.interpolation='CONSTANT'
# Real skeletal movement accompanies the face, in the same scene/project/export.
bpy.ops.object.armature_add(location=(0,0,-.1));rig=bpy.context.object;rig.name='Timing rig'
for frame,x in [(1,-.5),(24,.5)]:rig.pose.bones[0].location.x=x;rig.pose.bones[0].keyframe_insert('location',frame=frame)
for f in rig.animation_data.action.fcurves:
 for k in f.keyframe_points:k.interpolation='LINEAR'
mod=mouth.modifiers.new('Actual skeletal deformation','ARMATURE');mod.object=rig;group=mouth.vertex_groups.new(name=rig.data.bones[0].name);group.add(list(range(4)),1,'REPLACE')
# Render all frames from actual evaluated mesh, not generated color strips.
paths=[]
for frame in range(1,25):
 sc.frame_set(frame);sc.render.filepath=os.path.join(root,'source-%02d.png'%frame);bpy.ops.render.render(write_still=True);paths.append(sc.render.filepath)
# Tone is audible exactly in the same frame interval as the open-mouth plateau.
sample_rate=24000;wav=os.path.join(root,'pulse.wav')
with wave.open(wav,'wb') as w:
 w.setparams((1,2,sample_rate,0,'NONE','not compressed'))
 w.writeframes(b''.join(struct.pack('<h',int(10000*math.sin(i*2*math.pi*440/sample_rate))) if 6000<=i<12000 else b'\0\0' for i in range(sample_rate)))
sc.render.use_sequencer=True;ed=sc.sequence_editor_create();images=ed.sequences.new_image('Rendered rig and face',paths[0],2,1)
for path in paths[1:]:images.elements.append(os.path.basename(path))
audio=ed.sequences.new_sound('Explicit timed audio pulse',wav,1,1)
sc.render.image_settings.file_format='FFMPEG';sc.render.ffmpeg.format='MPEG4';sc.render.ffmpeg.codec='H264';sc.render.ffmpeg.audio_codec='AAC';sc.render.ffmpeg.audio_bitrate=128;sc.render.ffmpeg.constant_rate_factor='HIGH';sc.render.filepath=os.path.join(root,'timing.mp4');bpy.ops.render.render(animation=True)
moviepath=sc.render.filepath;assert os.path.isfile(moviepath)
# Native decode of the exported movie checks visible opening on the same frames.
dec=bpy.data.scenes.new('Timing decode');dec.camera=camera;dec.render.engine='CYCLES';dec.cycles.samples=1;dec.render.threads_mode='FIXED';dec.render.threads=1
dec.render.resolution_x=64;dec.render.resolution_y=64;dec.render.resolution_percentage=100;dec.render.fps=24;dec.frame_start=1;dec.frame_end=24;dec.render.use_sequencer=True;dec.render.use_compositing=False;dec.view_settings.view_transform='Standard';dec.view_settings.look='None'
bpy.context.window.scene=dec;ds=dec.sequence_editor_create();movie=ds.sequences.new_movie('Exported image stream',moviepath,1,1);ds.sequences.new_sound('Exported AAC stream',moviepath,2,1)
assert movie.frame_final_duration==24
pixels={}
for frame in (1,6,7,12,13,24):
 dec.frame_set(frame);dec.render.image_settings.file_format='PNG';dec.render.filepath=os.path.join(root,'decoded-%02d.png'%frame);bpy.ops.render.render(write_still=True,scene=dec.name)
 im=bpy.data.images.load(dec.render.filepath,check_existing=False);values=list(im.pixels);pixels[frame]=sum(1 for i in range(0,len(values),4) if values[i]>.5)
assert pixels[7]>pixels[6]*5 and pixels[12]>pixels[13]*5,(pixels)
# Decode exported AAC to PCM, compare timing energy in individual frame windows.
dec.frame_set(1);pcm=os.path.join(root,'decoded-pulse.wav');bpy.ops.sound.mixdown(filepath=pcm,container='WAV',codec='PCM',format='S16',accuracy=1024)
with wave.open(pcm,'rb') as w:
 rate=w.getframerate();channels=w.getnchannels();raw=w.readframes(w.getnframes());samples=struct.unpack('<'+'h'*(len(raw)//2),raw)
 mono=[sum(samples[i:i+channels])/channels for i in range(0,len(samples),channels)]
energy=[]
for i in range(24):
 values=mono[round(i*rate/24):round((i+1)*rate/24)];energy.append(math.sqrt(sum(x*x for x in values)/max(1,len(values))))
active=[i+1 for i,e in enumerate(energy) if e>1500]
assert active==list(range(7,13)),(active,energy)
assert max(energy[:5]+energy[13:])<200,energy
with open(os.path.join(root,'timing-metrics.json'),'w') as f:json.dump({'white_pixel_counts':pixels,'audio_rms_per_frame':energy,'active_audio_frames':active,'visual_open_frames':[7,12],'fps':24,'limit':'Synthetic pulse, not human speech or device playback'},f,indent=2)
print('SYNTHETIC_RIG_FACE_RENDER_H264_AAC_EXPORT_NATIVE_DECODE_VISUAL_AUDIO_FRAME7_TO12_ALIGNMENT_OK',flush=True)
