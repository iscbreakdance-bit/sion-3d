"""À exécuter dans Blender 4.x via Scripting. Ne supprime aucun objet."""
import bpy,csv,pathlib
from mathutils import Vector
ROOT=pathlib.Path(__file__).resolve().parents[1]
ORIGIN=(2594000,1120000)
for objfile in sorted((ROOT/'05_BLENDER').glob('terrain_*.obj')):
 if bpy.data.objects.get(objfile.stem):continue
 bpy.ops.wm.obj_import(filepath=str(objfile),forward_axis='Y',up_axis='Z')
 for obj in bpy.context.selected_objects:obj.name=objfile.stem
collection=bpy.data.collections.get('SION_REPERES')
if collection is None:
 collection=bpy.data.collections.new('SION_REPERES');bpy.context.scene.collection.children.link(collection)
terrain=[x for x in bpy.context.scene.objects if x.type=='MESH' and x.name.startswith('terrain_')]
with (ROOT/'02_CARTES/reperes.csv').open(encoding='utf-8') as f:
 for r in csv.DictReader(f):
  name='REP_'+r['nom'];x=float(r['E_LV95'])-ORIGIN[0];y=float(r['N_LV95'])-ORIGIN[1];z=None
  for t in terrain:
   inv=t.matrix_world.inverted();start=inv@Vector((x,y,5000));direction=inv.to_3x3()@Vector((0,0,-1));hit,loc,_,_=t.ray_cast(start,direction)
   if hit:z=(t.matrix_world@loc).z;break
  obj=bpy.data.objects.get(name)
  if obj is None:obj=bpy.data.objects.new(name,None);collection.objects.link(obj)
  obj.empty_display_type='ARROWS';obj.empty_display_size=25;obj.location=(x,y,z if z is not None else 0);obj['altitude_validee']=z is not None;obj['source']=r['source'];obj['notes']=r['notes']
print('SION — import terminé; les repères sans terrain sont à Z=0, non validés.')
