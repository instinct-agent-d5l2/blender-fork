"""Isolated workflow acceptance probes, not interactive/artistic acceptance.
Use --factory-startup --python-exit-code 1. Creates only temporary test data.
"""
import bpy, tempfile, os, math, wave, struct
from mathutils import Vector
sc=bpy.context.scene
with tempfile.TemporaryDirectory(prefix='Blender workflow ') as d:
    # Skeletal posing and keyframe evaluation through an actual armature.
    bpy.ops.object.armature_add()
    rig=bpy.context.object
    bone=rig.pose.bones[0]
    bone.rotation_mode='XYZ'
    bone.rotation_euler=(0,0,0);bone.keyframe_insert('rotation_euler',frame=1)
    bone.rotation_euler=(0,0,math.pi/2);bone.keyframe_insert('rotation_euler',frame=11)
    for fc in rig.animation_data.action.fcurves:
        for k in fc.keyframe_points:k.interpolation='LINEAR'
    sc.frame_set(6)
    assert abs(bone.rotation_euler.z-math.pi/4)<1e-5
    # Evaluated bone endpoint changes, not only key values.
    evaluated=rig.evaluated_get(bpy.context.evaluated_depsgraph_get())
    endpoint=evaluated.pose.bones[0].tail
    assert abs(endpoint.x)>0.5,tuple(endpoint)
    print('WORKFLOW_SKELETAL_KEYFRAMES_OK',flush=True)
    # Facial deformation: shape-key evaluation and actual mesh coordinates.
    bpy.ops.mesh.primitive_cube_add()
    face=bpy.context.object
    face.shape_key_add(name='Basis')
    smile=face.shape_key_add(name='Mouth open')
    smile.data[0].co.z += .5
    smile.value=0;smile.keyframe_insert('value',frame=1)
    smile.value=1;smile.keyframe_insert('value',frame=11)
    for fc in face.data.shape_keys.animation_data.action.fcurves:
        for k in fc.keyframe_points:k.interpolation='LINEAR'
    sc.frame_set(6)
    ev=face.evaluated_get(bpy.context.evaluated_depsgraph_get())
    assert abs(ev.data.vertices[0].co.z-face.data.vertices[0].co.z-.25)<1e-5
    print('WORKFLOW_SHAPEKEY_DEFORMATION_OK',flush=True)
    # Two-link IK against an actual target with the evaluated tip checked.
    bpy.ops.object.armature_add(location=(4,0,0))
    ikrig=bpy.context.object
    bpy.ops.object.mode_set(mode='EDIT')
    root=ikrig.data.edit_bones[0];root.name='Upper';root.head=(0,0,0);root.tail=(0,1,0)
    lower=ikrig.data.edit_bones.new('Lower');lower.head=(0,1,0);lower.tail=(0,2,0);lower.parent=root;lower.use_connect=True
    bpy.ops.object.mode_set(mode='OBJECT')
    target=bpy.data.objects.new('IK target',None);sc.collection.objects.link(target);target.location=(5,1,0)
    con=ikrig.pose.bones['Lower'].constraints.new('IK');con.target=target;con.chain_count=2
    bpy.context.view_layer.update()
    ev=ikrig.evaluated_get(bpy.context.evaluated_depsgraph_get())
    tip=ev.matrix_world@ev.pose.bones['Lower'].tail
    assert (tip-target.location).length<.03, (tuple(tip),tuple(target.location))
    print('WORKFLOW_IK_EVALUATION_OK',flush=True)
    # Camera cuts: Blender evaluates marker-bound cameras at actual frames.
    sc.timeline_markers.clear()
    cam1=sc.camera
    cam2=bpy.data.objects.new('Second camera',bpy.data.cameras.new('Second camera'))
    sc.collection.objects.link(cam2)
    m=sc.timeline_markers.new('Camera A',frame=1);m.camera=cam1
    m=sc.timeline_markers.new('Camera B',frame=10);m.camera=cam2
    sc.frame_set(5);assert sc.camera==cam1
    sc.frame_set(15);assert sc.camera==cam2
    print('WORKFLOW_MARKER_CAMERA_CUTS_OK',flush=True)
    # Actual OBJ/PLY/STL file export then import, checking geometry count.
    for obj in sc.objects:obj.select_set(False)
    face.select_set(True);bpy.context.view_layer.objects.active=face
    count=len(bpy.data.objects)
    for kind in ('obj','ply','stl'):
        path=os.path.join(d,'mesh.'+kind)
        getattr(bpy.ops.wm,kind+'_export')(filepath=path,export_selected_objects=True)
        assert os.path.getsize(path)>0
        getattr(bpy.ops.wm,kind+'_import')(filepath=path)
        assert len(bpy.data.objects)>count
        imported=[o for o in bpy.data.objects if o.select_get() and o!=face]
        assert any(o.type=='MESH' and len(o.data.vertices)>=8 for o in imported)
        for ob in imported:bpy.data.objects.remove(ob,do_unlink=True)
        for ob in sc.objects:ob.select_set(False)
        face.select_set(True);bpy.context.view_layer.objects.active=face
    print('WORKFLOW_OBJ_PLY_STL_ROUNDTRIP_OK',flush=True)
    # Generated audio imported as dialogue strip, volume keyframes and WAV mix.
    src=os.path.join(d,'dialogue.wav')
    with wave.open(src,'wb') as wav:
        wav.setparams((1,2,24000,0,'NONE','not compressed'))
        wav.writeframes(b''.join(struct.pack('<h',int(5000*math.sin(2*math.pi*440*i/24000))) for i in range(24000)))
    sc.sequence_editor_clear();ed=sc.sequence_editor_create()
    strip=ed.sequences.new_sound('Dialogue probe',src,channel=1,frame_start=1)
    strip.volume=.4;strip.keyframe_insert('volume',frame=1)
    strip.volume=.8;strip.keyframe_insert('volume',frame=12)
    sc.frame_start=1;sc.frame_end=24;sc.render.fps=24
    output=os.path.join(d,'mix.wav')
    bpy.ops.sound.mixdown(filepath=output,container='WAV',codec='PCM',format='S16',accuracy=1024)
    with wave.open(output,'rb') as wav:
        assert wav.getnframes()>1000
        samples=wav.readframes(wav.getnframes())
        assert max(abs(v[0]) for v in struct.iter_unpack('<h',samples))>100
    print('WORKFLOW_AUDIO_IMPORT_AUTOMATION_MIXDOWN_OK',flush=True)
    # Compositor result: constant RGB goes through actual Compositor nodes.
    sc.sequence_editor_clear();sc.render.use_sequencer=False
    sc.camera=cam1;sc.render.engine='CYCLES';sc.cycles.samples=1
    sc.render.resolution_x=sc.render.resolution_y=16;sc.render.resolution_percentage=100
    sc.view_settings.view_transform='Standard'
    sc.use_nodes=True;tree=sc.node_tree;tree.nodes.clear()
    rgb=tree.nodes.new('CompositorNodeRGB');rgb.outputs[0].default_value=(1,0,0,1)
    out=tree.nodes.new('CompositorNodeComposite');tree.links.new(rgb.outputs[0],out.inputs[0])
    sc.render.image_settings.file_format='PNG';sc.render.filepath=os.path.join(d,'composite.png')
    bpy.ops.render.render(write_still=True)
    img=bpy.data.images.load(sc.render.filepath);r,g,b,a=img.pixels[4*(8*16+8):4*(8*16+8)+4]
    assert r>.9 and g<.05 and b<.05,(r,g,b)
    print('WORKFLOW_COMPOSITOR_PIXELS_OK',flush=True)
    # Persist skeletal, shape-key, and IK setup as native project data.
    path=os.path.join(d,'animated scene.blend')
    names=(rig.name,face.name,ikrig.name)
    bpy.ops.wm.save_as_mainfile(filepath=path);bpy.ops.wm.open_mainfile(filepath=path)
    assert bpy.data.objects[names[0]].animation_data.action
    assert bpy.data.objects[names[1]].data.shape_keys.key_blocks['Mouth open']
    assert bpy.data.objects[names[2]].pose.bones['Lower'].constraints[0].target
    print('WORKFLOW_ANIMATED_PROJECT_ROUNDTRIP_OK',flush=True)
print('WORKFLOW_PROBES_PASS',flush=True)
