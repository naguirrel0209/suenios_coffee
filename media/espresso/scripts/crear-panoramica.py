"""Derivado para el escenario ancho: conserva el encuadre cuadrado sobre fondo espresso."""
import bpy,numpy as np,tempfile,json,hashlib,sys,time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OUT=ROOT;DEST=(ROOT / 'videos/desktop');DEST.mkdir(exist_ok=True)
W,H,LEFT=1920,864,296
wait_render='--wait-render' in sys.argv
def wait_file(path):
    deadline=time.monotonic()+900
    while not path.exists() or path.stat().st_size<1000:
        if time.monotonic()>deadline:raise TimeoutError(str(path))
        time.sleep(.25)
    # Si acaba de escribirse, dejar que se cierre el archivo antes de decodificarlo.
    if time.time()-path.stat().st_mtime<1:time.sleep(.20)
def enum(o,p,v):
    available=[i.identifier for i in o.bl_rna.properties[p].enum_items]
    try:setattr(o,p,v)
    except (ValueError,TypeError) as ex:raise ValueError((p,v,available,str(ex))) from ex
# Fondo de estudio oscuro y margen derecho para las instrucciones HTML del escenario ancho.
yy=np.linspace(0,1,H,dtype=np.float32)[:,None,None]
bottom=np.array([.17,.145,.12,1],dtype=np.float32)[None,None,:];top=np.array([.055,.049,.044,1],dtype=np.float32)[None,None,:]
background=np.repeat(bottom*(1-yy)+top*yy,W,axis=1)
x=np.arange(H,dtype=np.float32);alpha=np.minimum(np.clip(x/54,0,1),np.clip((H-1-x)/54,0,1));alpha=(alpha*alpha*(3-2*alpha))[None,:,None]
image=bpy.data.images.new('Espresso · panorama derivado',width=W,height=H);enum(image,'file_format','PNG')
with tempfile.TemporaryDirectory(prefix='.panorama-',dir=OUT) as task_temp:
    tmp=Path(task_temp);assert tmp.resolve().is_relative_to(ROOT)
    for f in ([1,390,576] if '--proof' in sys.argv else range(1,577)):
        source=(ROOT / 'web/frames') / ('espresso-%04d.webp'%f)
        if wait_render:wait_file(source)
        assert source.exists()
        im=bpy.data.images.load(str(source),check_existing=False);im.scale(H,H);buf=np.empty(H*H*4,dtype=np.float32);im.pixels.foreach_get(buf);bpy.data.images.remove(im)
        pixels=background.copy();pixels[:,LEFT:LEFT+H,:]=buf.reshape(H,H,4)*alpha+pixels[:,LEFT:LEFT+H,:]*(1-alpha)
        image.pixels.foreach_set(pixels.ravel());image.filepath_raw=str(tmp/('%04d.png'%f));image.save()
        if f in [1,390,576]:
            enum(image,'file_format','WEBP');image.filepath_raw=str((ROOT / 'web/images/desktop') / ('espresso-desktop-%s.webp'%('inicio' if f==1 else 'poster' if f==576 else 'control')));image.save();enum(image,'file_format','PNG')
        if f%144==0:print('PANORAMA_FRAME',f,flush=True)
    if '--proof' in sys.argv:
        print('PANORAMA_PROOF_COMPLETE',flush=True)
        raise SystemExit(0)
    s=bpy.data.scenes.new('Espresso · codificar panorama temporal')
    if bpy.context.window:bpy.context.window.scene=s
    s.render.resolution_x=W;s.render.resolution_y=H;s.render.resolution_percentage=100;s.render.fps=24;s.frame_start=1;s.frame_end=576
    enum(s.view_settings,'view_transform','Standard');s.view_settings.exposure=0;s.view_settings.gamma=1
    editor=s.sequence_editor_create();strips=editor.strips if hasattr(editor,'strips') else editor.sequences
    strip=strips.new_image('Encuadres originales · fondo extendido',str(tmp/'0001.png'),channel=1,frame_start=1)
    for f in range(2,577):strip.elements.append('%04d.png'%f)
    strip.frame_final_duration=576
    enum(s.render.image_settings,'media_type','VIDEO');enum(s.render.image_settings,'file_format','FFMPEG');enum(s.render.ffmpeg,'format','MPEG4');enum(s.render.ffmpeg,'codec','H264');enum(s.render.ffmpeg,'constant_rate_factor','HIGH');enum(s.render.ffmpeg,'ffmpeg_preset','GOOD')
    s.render.ffmpeg.gopsize=12;s.render.ffmpeg.use_max_b_frames=True;s.render.ffmpeg.max_b_frames=0;s.render.filepath=str(ROOT / 'videos/desktop/espresso-desktop.mp4')
    bpy.ops.render.render(animation=True,scene=s.name)
if wait_render:wait_file(ROOT / 'reports/integridad-espresso.json')
report={'width':W,'height':H,'fps':24,'frames':576,'durationSeconds':24,'derivative':'square source scaled to 864x864, feathered edges on espresso gradient; no change to equipment or timing','squareLeft':LEFT,'squareSide':H,'textMarginRight':W-LEFT-H,'sourceSHA256':hashlib.sha256((ROOT / 'videos/espresso-preview.mp4').read_bytes()).hexdigest(),'videoSHA256':hashlib.sha256((ROOT / 'videos/desktop/espresso-desktop.mp4').read_bytes()).hexdigest()}
(ROOT / 'reports/desktop/panoramica.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print('PANORAMA_COMPLETE',flush=True)
