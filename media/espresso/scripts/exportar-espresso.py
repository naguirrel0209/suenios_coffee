"""Codificar WebP a MP4 y crear recursos fijos; nunca guarda escenas temporales."""
import bpy,json,shutil,hashlib
import numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OUT=ROOT;WEB=(ROOT / 'web');paths=[(ROOT / 'web/frames') / ('espresso-%04d.webp'%f) for f in range(1,577)]
assert all(p.exists() and p.stat().st_size>1000 for p in paths),'Render incompleto'
def enum(o,p,v):
    available=[i.identifier for i in o.bl_rna.properties[p].enum_items]
    try:setattr(o,p,v)
    except (ValueError,TypeError) as ex:raise ValueError((p,v,available,str(ex))) from ex
s=bpy.data.scenes.new('Espresso · codificación temporal')
if bpy.context.window:bpy.context.window.scene=s
s.render.resolution_x=s.render.resolution_y=768;s.render.resolution_percentage=100;s.render.fps=24;s.frame_start=1;s.frame_end=576
enum(s.view_settings,'view_transform','Standard');s.view_settings.exposure=0;s.view_settings.gamma=1
ed=s.sequence_editor_create();strips=ed.strips if hasattr(ed,'strips') else ed.sequences
strip=strips.new_image('Espresso · WebP finales',str(paths[0]),channel=1,frame_start=1)
for p in paths[1:]:strip.elements.append(p.name)
strip.frame_final_duration=576
enum(s.render.image_settings,'media_type','VIDEO');enum(s.render.image_settings,'file_format','FFMPEG')
enum(s.render.ffmpeg,'format','MPEG4');enum(s.render.ffmpeg,'codec','H264');enum(s.render.ffmpeg,'constant_rate_factor','HIGH');enum(s.render.ffmpeg,'ffmpeg_preset','GOOD')
s.render.ffmpeg.gopsize=12;s.render.ffmpeg.use_max_b_frames=True;s.render.ffmpeg.max_b_frames=0;s.render.filepath=str(ROOT / 'videos/espresso-preview.mp4')
bpy.ops.render.render(animation=True,scene=s.name)
shutil.copy2(paths[0],(ROOT / 'web/images/espresso-inicio.webp'));shutil.copy2(paths[-1],(ROOT / 'web/images/espresso-poster.webp'))
for i,f in enumerate([108,278,430,576],1):shutil.copy2(paths[f-1],(ROOT / 'web/images') / ('espresso-paso-%02d.webp'%i))
size=768;canvas=np.ones((size*2,size*2,4),dtype=np.float32)
for i,f in enumerate([70,234,390,576]):
    image=bpy.data.images.load(str(paths[f-1]),check_existing=False);buf=np.empty(size*size*4,dtype=np.float32);image.pixels.foreach_get(buf);bpy.data.images.remove(image)
    row=1-i//2;col=i%2;canvas[row*size:(row+1)*size,col*size:(col+1)*size,:]=buf.reshape(size,size,4)
contact=bpy.data.images.new('Espresso · cuatro pasos',width=size*2,height=size*2);contact.pixels.foreach_set(canvas.ravel());contact.filepath_raw=str(ROOT / 'images/espresso-cuatro-pasos.png');enum(contact,'file_format','PNG');contact.save()
comparison=np.ones((size,size*2,4),dtype=np.float32)
for i,f in enumerate([144,278]):
    im=bpy.data.images.load(str(paths[f-1]),check_existing=False);buf=np.empty(size*size*4,dtype=np.float32);im.pixels.foreach_get(buf);bpy.data.images.remove(im)
    comparison[:,i*size:(i+1)*size,:]=buf.reshape(size,size,4)
beforeafter=bpy.data.images.new('Espresso · lecho antes y después',width=size*2,height=size);beforeafter.pixels.foreach_set(comparison.ravel());beforeafter.filepath_raw=str(ROOT / 'images/espresso-lecho-antes-despues.png');enum(beforeafter,'file_format','PNG');beforeafter.save()
records=[]
for p in paths+[(ROOT / 'videos/espresso-preview.mp4'),(ROOT / 'web/images/espresso-inicio.webp'),(ROOT / 'web/images/espresso-poster.webp'),(ROOT / 'images/espresso-cuatro-pasos.png'),(ROOT / 'images/espresso-lecho-antes-despues.png')]:
    records.append({'file':p.relative_to(OUT).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(ROOT / 'reports/integridad-espresso.json').write_text(json.dumps({'editableSHA256':hashlib.sha256((ROOT / 'blender/espresso-suenos.blend').read_bytes()).hexdigest(),'frameCount':576,'fps':24,'durationSeconds':24,'dimensions':[768,768],'files':records},indent=2),encoding='utf-8')
print('SQUARE_EXPORT_COMPLETE',flush=True)
