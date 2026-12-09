"""Codifica la vista previa desde los WebP ya renderizados, sin volver a renderizar 3D."""
import bpy,json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OUT=ROOT
paths=[(ROOT / 'web/frames') / ('v60-%04d.webp'%f) for f in range(1,385)]
assert all(p.exists() and p.stat().st_size>1000 for p in paths),'Faltan fotogramas'
sc=bpy.data.scenes.new('Codificación temporal · V60')
sc.render.resolution_x=sc.render.resolution_y=768
sc.render.resolution_percentage=100;sc.render.fps=24
sc.frame_start=1;sc.frame_end=384
try:sc.view_settings.view_transform='Standard'
except (TypeError,ValueError):pass
sc.view_settings.exposure=0;sc.view_settings.gamma=1
ed=sc.sequence_editor_create();strips=ed.strips if hasattr(ed,'strips') else ed.sequences
strip=strips.new_image('V60 · fotogramas renderizados',str(paths[0]),channel=1,frame_start=1)
for p in paths[1:]:strip.elements.append(p.name)
strip.frame_final_duration=384
sc.render.image_settings.media_type='VIDEO'
sc.render.image_settings.file_format='FFMPEG'
sc.render.ffmpeg.format='MPEG4';sc.render.ffmpeg.codec='H264'
sc.render.ffmpeg.constant_rate_factor='HIGH';sc.render.ffmpeg.ffmpeg_preset='GOOD'
sc.render.ffmpeg.gopsize=24;sc.render.ffmpeg.use_max_b_frames=False
sc.render.filepath=str(ROOT / 'videos/v60-preview.mp4')
bpy.ops.render.render(animation=True,scene=sc.name)
print('PREVIEW_EXPORTED',flush=True)
# Mantener los cuatro controles estáticos sincronizados con el master final.
proof=(ROOT / 'images/pruebas-realismo')
if proof.exists():
    for f in [90,150,250,354]:
        im=bpy.data.images.load(str(paths[f-1]),check_existing=False)
        im.filepath_raw=str((ROOT / 'images/pruebas-realismo') / ('v60-%04d.png'%f));im.file_format='PNG';im.save();bpy.data.images.remove(im)
# Póster idéntico al último fotograma, listo para movimiento reducido.
import shutil
shutil.copy2(paths[-1],(ROOT / 'web/images/v60-poster.webp'))
# Contacto cuadrado 2x2: cada celda corresponde a un paso. Sin títulos incrustados.
import numpy as np
size=768;canvas=np.ones((size*2,size*2,4),dtype=np.float32)
for idx,f in enumerate([90,150,250,384]):
    img=bpy.data.images.load(str(paths[f-1]),check_existing=False)
    buf=np.empty(size*size*4,dtype=np.float32);img.pixels.foreach_get(buf)
    pix=buf.reshape(size,size,4)
    row=1-idx//2;col=idx%2
    canvas[row*size:(row+1)*size,col*size:(col+1)*size,:]=pix
    bpy.data.images.remove(img)
contact=bpy.data.images.new('V60 · cuatro pasos',width=size*2,height=size*2)
contact.pixels.foreach_set(canvas.ravel())
contact.filepath_raw=str(ROOT / 'images/v60-cuatro-pasos.png');contact.file_format='PNG';contact.save()
print('CONTACT_EXPORTED',flush=True)
# Antes (izquierda) y después (derecha), mismo momento de floración.
before=(ROOT / 'images/pruebas-realismo/v60-antes.webp')
if before.exists():
    comparison=np.ones((size,size*2,4),dtype=np.float32)
    for idx,path in enumerate([before,paths[149]]):
        img=bpy.data.images.load(str(path),check_existing=False)
        buf=np.empty(size*size*4,dtype=np.float32);img.pixels.foreach_get(buf)
        comparison[:,idx*size:(idx+1)*size,:]=buf.reshape(size,size,4)
        bpy.data.images.remove(img)
    comp=bpy.data.images.new('V60 · antes y después',width=size*2,height=size)
    comp.pixels.foreach_set(comparison.ravel());comp.filepath_raw=str(ROOT / 'images/comparacion-realismo.png');comp.file_format='PNG';comp.save()
    print('COMPARISON_EXPORTED',flush=True)
# Nada de esta escena temporal se guarda en el editable.
