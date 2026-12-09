"""Derivado panorámico de escritorio: mismo equipo y mismos 384 fotogramas.
Extiende el estudio con un render de fondo y compone los WebP originales.
Ejecutar en Blender background; no guarda ni modifica el editable.
"""
import bpy,numpy as np,tempfile,json,hashlib
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
from mathutils import Vector
OUT=ROOT
DEST=(ROOT / 'videos/desktop');DEST.mkdir(exist_ok=True)
W,H,SHIFT=1920,864,40
s=next(sc for sc in bpy.data.scenes if sc.name.startswith('SUEÑOS'))
if bpy.context.window:bpy.context.window.scene=s
prefs=bpy.context.preferences.addons['cycles'].preferences
try:
    prefs.compute_device_type='OPTIX';prefs.get_devices()
    for d in prefs.devices:d.use=d.type=='OPTIX'
    s.cycles.device='GPU'
except (TypeError,RuntimeError):s.cycles.device='CPU'
for o in s.objects:
    if o.type in ('MESH','CURVE'):o.hide_render=o.name!='Estudio · fondo espresso'
s.camera.location+=s.camera.rotation_euler.to_matrix()@Vector((SHIFT/H*6,0,0))
s.camera.data.ortho_scale=6*W/H
s.render.resolution_x=W;s.render.resolution_y=H;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.filepath=str(ROOT / 'web/images/desktop/estudio-panoramico.png')
bpy.ops.render.render(write_still=True,scene=s.name)
plate=bpy.data.images.load(str(ROOT / 'web/images/desktop/estudio-panoramico.png'),check_existing=False)
buf=np.empty(W*H*4,dtype=np.float32);plate.pixels.foreach_get(buf)
background=buf.reshape(H,W,4).copy();bpy.data.images.remove(plate)
left=(W-H)//2-SHIFT
x=np.arange(H,dtype=np.float32)
alpha=np.minimum(np.clip(x/32,0,1),np.clip((H-1-x)/32,0,1))
alpha=(alpha*alpha*(3-2*alpha))[None,:,None]
composite=bpy.data.images.new('V60 panorámico · composición',width=W,height=H)
composite.file_format='PNG'
with tempfile.TemporaryDirectory(prefix='.panorama-',dir=OUT) as temp:
    temp=Path(temp)
    assert temp.resolve().is_relative_to(ROOT)
    for f in range(1,385):
        im=bpy.data.images.load(str((ROOT / 'web/frames') / ('v60-%04d.webp'%f)),check_existing=False)
        im.scale(H,H);sq=np.empty(H*H*4,dtype=np.float32);im.pixels.foreach_get(sq);bpy.data.images.remove(im)
        pixels=background.copy()
        pixels[:,left:left+H,:]=sq.reshape(H,H,4)*alpha+pixels[:,left:left+H,:]*(1-alpha)
        composite.pixels.foreach_set(pixels.ravel());composite.filepath_raw=str(temp/('%04d.png'%f));composite.save()
        if f in (1,150,384):
            composite.filepath_raw=str((ROOT / 'web/images/desktop') / ('v60-desktop-%04d.png'%f));composite.save()
        if f==1:
            composite.file_format='WEBP';composite.filepath_raw=str(ROOT / 'web/images/desktop/v60-desktop-inicio.webp');composite.save();composite.file_format='PNG'
        if f%96==0:print('PANORAMA_FRAME',f,flush=True)
    sc=bpy.data.scenes.new('Codificar panorámica temporal')
    if bpy.context.window:bpy.context.window.scene=sc
    sc.render.resolution_x=W;sc.render.resolution_y=H;sc.render.resolution_percentage=100
    sc.render.fps=24;sc.frame_start=1;sc.frame_end=384
    sc.view_settings.view_transform='Standard';sc.view_settings.exposure=0;sc.view_settings.gamma=1
    ed=sc.sequence_editor_create();strips=ed.strips if hasattr(ed,'strips') else ed.sequences
    strip=strips.new_image('Mismos fotogramas · estudio extendido',str(temp/'0001.png'),channel=1,frame_start=1)
    for f in range(2,385):strip.elements.append('%04d.png'%f)
    strip.frame_final_duration=384
    sc.render.image_settings.media_type='VIDEO';sc.render.image_settings.file_format='FFMPEG'
    sc.render.ffmpeg.format='MPEG4';sc.render.ffmpeg.codec='H264'
    sc.render.ffmpeg.constant_rate_factor='HIGH';sc.render.ffmpeg.ffmpeg_preset='GOOD';sc.render.ffmpeg.gopsize=24
    sc.render.filepath=str(ROOT / 'videos/desktop/v60-desktop.mp4')
    bpy.ops.render.render(animation=True,scene=sc.name)
report={'width':W,'height':H,'fps':24,'frames':384,'duration':16,'square_source_preserved':True,'mobile_unchanged':True,'source_sha256':hashlib.sha256((ROOT / 'videos/v60-preview.mp4').read_bytes()).hexdigest()}
(ROOT / 'reports/desktop/panoramica.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('PANORAMA_COMPLETE',flush=True)
