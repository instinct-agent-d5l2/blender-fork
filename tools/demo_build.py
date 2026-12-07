import bpy, math, wave, struct
from mathutils import Matrix

LOG = open('/tmp/fork/demo.log', 'w', buffering=1)
def log(*a):
    m=' '.join(str(x) for x in a); LOG.write(m+'\n'); print('DEMO:', m, flush=True)

scn = bpy.context.scene
scn.frame_start=1; scn.frame_end=48; scn.render.fps=24

# clear default cube, keep light+camera
for o in list(bpy.data.objects):
    if o.name=='Cube': bpy.data.objects.remove(o, do_unlink=True)

# ground plane
bpy.ops.mesh.primitive_plane_add(size=12, location=(0,0,0))
plane=bpy.context.active_object; plane.name='Ground'

# armature
arm_data=bpy.data.armatures.new('Rig')
arm=bpy.data.objects.new('Rig', arm_data)
scn.collection.objects.link(arm)
bpy.context.view_layer.objects.active=arm
bpy.ops.object.mode_set(mode='EDIT')
BONES={
 'Torso':((0,0,0.9),(0,0,1.4)), 'Head':((0,0,1.45),(0,0,1.75)),
 'Arm.L':((-0.18,0,1.35),(-0.18,0,0.98)), 'Forearm.L':((-0.18,0,0.98),(-0.18,0,0.62)),
 'Arm.R':((0.18,0,1.35),(0.18,0,0.98)), 'Forearm.R':((0.18,0,0.98),(0.18,0,0.62)),
 'Thigh.L':((-0.1,0,0.9),(-0.1,0,0.48)), 'Shin.L':((-0.1,0,0.48),(-0.1,0,0.06)),
 'Thigh.R':((0.1,0,0.9),(0.1,0,0.48)), 'Shin.R':((0.1,0,0.48),(0.1,0,0.06))}
for n,(h,t) in BONES.items():
    b=arm_data.edit_bones.new(n); b.head=h; b.tail=t
bpy.ops.object.mode_set(mode='POSE')

# keyframed poses
def key(bone, frame, rx):
    scn.frame_set(frame)
    pb=arm.pose.bones[bone]
    pb.rotation_mode='XYZ'; pb.rotation_euler=(math.radians(rx),0,0)
    pb.keyframe_insert('rotation_euler', frame=frame)
for bone,a1,a2 in [('Torso',0,6),('Head',0,-10),('Arm.L',-15,30),('Arm.R',15,-30),
                   ('Forearm.L',0,-25),('Forearm.R',0,-25),('Thigh.L',-10,20),('Thigh.R',10,-20)]:
    key(bone,1,a1); key(bone,24,a2); key(bone,48,a1)
bpy.ops.object.mode_set(mode='OBJECT')

# visible stick figure: one box per bone, bone-parented
for n,(h,t) in BONES.items():
    if n=='Head': continue
    hv=Matrix.Translation(h).to_translation(); tv=Matrix.Translation(t).to_translation()
    mid=(hv+tv)/2; d=tv-hv; L=d.length
    bpy.ops.mesh.primitive_cube_add(size=2)
    c=bpy.context.active_object; c.name='Seg.'+n
    q=d.to_track_quat('Z','Y')
    c.matrix_world = Matrix.Translation(mid) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((0.055,0.055,L/2,1))
    c.parent=arm; c.parent_type='BONE'; c.parent_bone=n
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.13, location=(0,0,1.62))
hd=bpy.context.active_object; hd.name='Seg.Head'
hd.parent=arm; hd.parent_type='BONE'; hd.parent_bone='Head'
hd.matrix_world = Matrix.Translation((0,0,1.62))

# camera with guides
cam=bpy.data.objects.get('Camera')
if cam:
    cam.location=(4.6,-4.6,2.7)
    cam.rotation_euler=((Matrix.Translation((0,0,0.95)).to_translation()-cam.location).to_track_quat('-Z','Y')).to_euler()
    cam.data.lens=50; cam.data.show_safe_areas=True
    cam.data.show_composition_thirds=True; cam.data.show_passepartout=True
    scn.camera=cam
    log('camera set')

# WAV tone + sequencer strips
sr=44100; dur=2.0
with wave.open('/tmp/fork/demo.wav','wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    frames=b''.join(struct.pack('<h', int(12000*math.sin(2*math.pi*440*i/sr))) for i in range(int(sr*dur)))
    w.writeframes(frames)
se=scn.sequence_editor_create()
se.sequences.new_effect('Shot 01','COLOR',1,frame_start=1,frame_end=24)
se.sequences.new_effect('Shot 02','COLOR',2,frame_start=25,frame_end=48)
se.sequences.new_sound('Music','/tmp/fork/demo.wav',3,1)
log('strips:', [s.name for s in se.sequences])

scn.frame_set(24)
bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True); bpy.context.view_layer.objects.active=arm
bpy.ops.wm.save_homefile()
log('saved homefile')
bpy.ops.wm.quit_blender()
