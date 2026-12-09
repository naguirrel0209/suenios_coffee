"""Codificar los renders existentes y preparar póster/contacto. No guarda el editable."""
import bpy,json,shutil,hashlib
import numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OUT=ROOT;web=(ROOT / 'web');frames=(ROOT / 'web/frames')
paths=[(ROOT / 'web/frames') / ('prensa-%04d.webp'%f) for f in range(1,577)]
assert all(p.exists() and p.stat().st_size>1000 for p in paths),'Faltan fotogramas del render'
def enum(o,p,v):
    available=[i.identifier for i in o.bl_rna.properties[p].enum_items]
    try:setattr(o,p,v)
    except (TypeError,ValueError) as exc:raise ValueError((p,v,available,str(exc))) from exc
sc=bpy.data.scenes.new('Codificación temporal · Guía prensa francesa')
if bpy.context.window:bpy.context.window.scene=sc
sc.frame_start=1;sc.frame_end=576;sc.render.fps=24;sc.render.resolution_x=960;sc.render.resolution_y=720;sc.render.resolution_percentage=100
enum(sc.view_settings,'view_transform','Standard');sc.view_settings.exposure=0;sc.view_settings.gamma=1
ed=sc.sequence_editor_create();strips=ed.strips if hasattr(ed,'strips') else ed.sequences
strip=strips.new_image('Guía · Cycles WebP',str(paths[0]),channel=1,frame_start=1)
for p in paths[1:]:strip.elements.append(p.name)
strip.frame_final_duration=576
enum(sc.render.image_settings,'media_type','VIDEO');enum(sc.render.image_settings,'file_format','FFMPEG')
enum(sc.render.ffmpeg,'format','MPEG4');enum(sc.render.ffmpeg,'codec','H264');enum(sc.render.ffmpeg,'constant_rate_factor','HIGH');enum(sc.render.ffmpeg,'ffmpeg_preset','GOOD')
sc.render.ffmpeg.gopsize=12;sc.render.ffmpeg.use_max_b_frames=False
sc.render.filepath=str(ROOT / 'videos/prensa-francesa-guia-preview.mp4')
bpy.ops.render.render(animation=True,scene=sc.name)
shutil.copy2(paths[0],(ROOT / 'web/images/prensa-inicio.webp'));shutil.copy2(paths[-1],(ROOT / 'web/images/prensa-poster.webp'))
for i,f in enumerate([144,251,385,576],1):shutil.copy2(paths[f-1],(ROOT / 'web/images') / ('prensa-paso-%02d.webp'%i))
w,h=960,720;canvas=np.ones((h*2,w*2,4),dtype=np.float32)
for i,f in enumerate([124,251,385,536]):
    im=bpy.data.images.load(str(paths[f-1]),check_existing=False);buf=np.empty(w*h*4,dtype=np.float32);im.pixels.foreach_get(buf)
    row=1-i//2;col=i%2;canvas[row*h:(row+1)*h,col*w:(col+1)*w,:]=buf.reshape(h,w,4);bpy.data.images.remove(im)
contact=bpy.data.images.new('Prensa · cuatro pasos',width=w*2,height=h*2)
contact.pixels.foreach_set(canvas.ravel());contact.filepath_raw=str(ROOT / 'images/prensa-cuatro-pasos.png');enum(contact,'file_format','PNG');contact.save()
records=[]
for p in paths+[(ROOT / 'videos/prensa-francesa-guia-preview.mp4'),(ROOT / 'web/images/prensa-poster.webp'),(ROOT / 'images/prensa-cuatro-pasos.png')]:
    records.append({'file':p.relative_to(OUT).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(ROOT / 'reports/integridad.json').write_text(json.dumps({'frames':576,'fps':24,'duration_s':24,'dimensions':[w,h],'editableSHA256':hashlib.sha256((ROOT / 'blender/prensa-francesa-guia.blend').read_bytes()).hexdigest(),'files':records},indent=2),encoding='utf-8')
print('EXPORT_COMPLETE',len(paths),'frames',flush=True)
