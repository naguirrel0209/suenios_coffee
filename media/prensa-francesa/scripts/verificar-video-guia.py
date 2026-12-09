"""Decodificar el MP4 y comparar momentos clave con los WebP originales."""
import bpy,json
import numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OUT=ROOT;CHECK=(ROOT / 'images/revision-video');CHECK.mkdir(exist_ok=True)
s=bpy.data.scenes.new('Verificar MP4 · temporal');s.render.resolution_x=960;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.fps=24
if bpy.context.window:bpy.context.window.scene=s
def enum(o,p,v):
    available=[i.identifier for i in o.bl_rna.properties[p].enum_items]
    try:setattr(o,p,v)
    except (TypeError,ValueError) as exc:raise ValueError((p,v,available,str(exc))) from exc
enum(s.view_settings,'view_transform','Standard');s.view_settings.exposure=0;s.view_settings.gamma=1
enum(s.render.image_settings,'media_type','IMAGE');enum(s.render.image_settings,'file_format','PNG');enum(s.render.image_settings,'color_mode','RGB')
ed=s.sequence_editor_create();strips=ed.strips if hasattr(ed,'strips') else ed.sequences
strip=strips.new_movie('MP4 exportado',str(ROOT / 'videos/prensa-francesa-guia-preview.mp4'),channel=1,frame_start=1)
def pixels(path):
    image=bpy.data.images.load(str(path),check_existing=False);buf=np.empty(960*720*4,dtype=np.float32);image.pixels.foreach_get(buf);bpy.data.images.remove(image);return buf.reshape(720,960,4)[:,:,:3]
checks=[]
for f in [124,251,310,385,536,576]:
    path=(ROOT / 'images/revision-video') / ('decodificado-%04d.png'%f);s.frame_set(f);s.render.filepath=str(path);bpy.ops.render.render(write_still=True,scene=s.name)
    source=pixels((ROOT / 'web/frames') / ('prensa-%04d.webp'%f));decoded=pixels(path)
    error=np.abs(source-decoded);mae=float(np.mean(error));checks.append({'frame':f,'meanAbsoluteError':mae,'percentile99':float(np.percentile(error,99))})
    assert mae<.025,('Diferencia inesperada de color o contenido',f,mae)
result={'passed':True,'decodedFrames':checks,'movieFrameCount':strip.frame_duration,'thresholdMeanAbsoluteError':.025}
(ROOT / 'reports/verificacion-video.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result))
