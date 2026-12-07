"""Actual native clip edit results. Does not prove a unified domain-track editor."""
import bpy,tempfile,os
sc=bpy.context.scene;sc.sequence_editor_clear();ed=sc.sequence_editor_create()
sc.render.resolution_x=16;sc.render.resolution_y=16;sc.render.resolution_percentage=100;sc.render.use_compositing=False;sc.render.use_sequencer=True
sc.view_settings.view_transform='Standard';sc.view_settings.look='None'
root=tempfile.mkdtemp(prefix='sequence-edit-')
image=bpy.data.images.new('Red source',width=16,height=16);image.pixels=[1,0,0,1]*256;image.file_format='PNG';image.filepath_raw=os.path.join(root,'red.png');image.save()
clip=ed.sequences.new_image('Source clip',image.filepath_raw,1,1);clip.frame_final_duration=20
area=next(a for a in bpy.context.window.screen.areas if a.type in {'DOPESHEET_EDITOR','SEQUENCE_EDITOR','GRAPH_EDITOR','NLA_EDITOR'});area.type='SEQUENCE_EDITOR';area.spaces.active.view_type='SEQUENCER'
def op(name,**kw):
 with bpy.context.temp_override(area=area,region=next(r for r in area.regions if r.type=='WINDOW')):
  result=getattr(bpy.ops.sequencer,name)(**kw)
 assert result=={'FINISHED'},(name,result)
def select(clip):
 for s in ed.sequences_all:s.select=False
 clip.select=True;ed.active_strip=clip
select(clip)
# Split retains shared source and exact contiguous frame bounds.
op('split',frame=11,type='SOFT',side='BOTH')
parts=sorted(ed.sequences,key=lambda s:s.frame_final_start);assert len(parts)==2
left,right=parts;assert (left.frame_final_start,left.frame_final_end,right.frame_final_start,right.frame_final_end)==(1,11,11,21)
assert left.elements[0].filename==right.elements[0].filename=='red.png'
# Duplicate is a real independent strip with shared media, not a new media file.
select(right);op('duplicate');assert len(ed.sequences)==3
copy=ed.active_strip;assert copy!=right and copy.elements[0].filename==right.elements[0].filename
copy.channel=2;assert copy.channel==2
# Native mute and lock flags affect selected clip; selection of others preserved.
select(copy);op('mute');assert copy.mute and not left.mute
op('unmute');assert not copy.mute
op('lock');assert copy.lock
op('unlock');assert not copy.lock
# Trim changes visible range, keeps file identity, and can be reversed.
original_start=copy.frame_final_start;original_end=copy.frame_final_end
copy.frame_final_start=13;copy.frame_final_end=19
assert (copy.frame_final_start,copy.frame_final_end)==(13,19)
copy.frame_final_start=original_start;copy.frame_final_end=original_end
assert copy.elements[0].filename=='red.png'
# A gap-close/ripple operation moves a later clip to the playhead gap boundary.
ed.sequences.remove(copy);right.frame_start+=5
assert right.frame_final_start==16
sc.frame_set(11);select(right);op('gap_remove',all=False)
assert right.frame_final_start==11,right.frame_final_start
# Actual post-edit image output still decodes the original media.
sc.frame_set(15);sc.render.image_settings.file_format='PNG';sc.render.filepath=os.path.join(root,'edited.png');bpy.ops.render.render(write_still=True)
result=bpy.data.images.load(sc.render.filepath);pix=list(result.pixels[:4]);assert pix[0]>.9 and pix[1]<.05,pix
print('SEQUENCER_SPLIT_DUPLICATE_RECHANNEL_MUTE_LOCK_TRIM_RIPPLE_AND_PIXELS_OK',flush=True)
