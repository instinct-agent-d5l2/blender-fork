"""Declared UDIM/UVTILE exact dependencies and packed completeness, not glob inference."""
import bpy,tempfile,os
import fork_dependencies as d
from types import SimpleNamespace as NS
root=tempfile.mkdtemp(prefix='udim-check-');path=os.path.join(root,'skin.<UDIM>.png')
im=bpy.data.images.new('Declared tiles',width=4,height=4,tiled=True);im.filepath=path
im.tiles.new(1002)
def state():return d._image_row(im)[2]
assert state()=='MISSING'
for number in (1001,1002):
 source=bpy.data.images.new('fixture',width=4,height=4);source.filepath_raw=path.replace('<UDIM>',str(number));source.file_format='PNG';source.save();bpy.data.images.remove(source)
assert state()=='FOUND'
# Extra unrelated tile files never hide a missing declared tile.
os.rename(path.replace('<UDIM>','1002'),path.replace('<UDIM>','1003'));assert state()=='MISSING'
os.rename(path.replace('<UDIM>','1003'),path.replace('<UDIM>','1002'));im.reload();im.pack();assert state()=='PACKED'
for number in (1001,1002):os.unlink(path.replace('<UDIM>',str(number)))
assert state()=='PACKED'
# Isolate partially packed, token and UVTILE logic without relying on mutating packed RNA.
fake=NS(source='TILED',name='Partial',filepath=path,library=None,tiles=[NS(number=1001),NS(number=1002)],packed_files=[NS(tile_number=1001,packed_file=NS(size=20))],is_multiview=False)
assert d._image_row(fake)[2]=='MISSING'
open(path.replace('<UDIM>','1002'),'wb').write(b'fixture')
assert d._image_row(fake)[2]=='FOUND'
fake.filepath=os.path.join(root,'skin.<UVTILE>.png');os.rename(path.replace('<UDIM>','1002'),fake.filepath.replace('<UVTILE>','u2_v1'));assert d._image_row(fake)[2]=='FOUND'
fake.filepath=os.path.join(root,'no-token.png');assert d._image_row(fake)[2]=='UNVERIFIED'
fake.packed_files.append(NS(tile_number=1002,packed_file=NS(size=20)));assert d._image_row(fake)[2]=='PACKED'
fake.is_multiview=True;assert d._image_row(fake)[2]=='UNVERIFIED'
print('EXACT_DECLARED_UDIM_UVTILE_MISSING_PARTIALLY_PACKED_COMPLETENESS_AND_OFFLINE_OK',flush=True)
