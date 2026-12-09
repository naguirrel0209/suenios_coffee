"""Render Cycles de fotogramas reanudable y codificacion MP4 con Blender."""
import bpy
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

dest = ROOT
s = bpy.context.scene
prefs = bpy.context.preferences.addons['cycles'].preferences
options = [i.identifier for i in prefs.bl_rna.properties['compute_device_type'].enum_items]
if 'OPTIX' in options:
    prefs.compute_device_type = 'OPTIX'
prefs.get_devices()
for device in prefs.devices:
    device.use = device.type == 'OPTIX'
s.cycles.device = next(i.identifier for i in s.cycles.bl_rna.properties['device'].enum_items if i.identifier == 'GPU')
frames = (ROOT / 'images/preview-frames')
frames.mkdir(exist_ok=True)
s.render.image_settings.media_type = next(i.identifier for i in s.render.image_settings.bl_rna.properties['media_type'].enum_items if i.identifier == 'IMAGE')
s.render.image_settings.file_format = next(i.identifier for i in s.render.image_settings.bl_rna.properties['file_format'].enum_items if i.identifier == 'PNG')
s.render.image_settings.color_mode = next(i.identifier for i in s.render.image_settings.bl_rna.properties['color_mode'].enum_items if i.identifier == 'RGB')
s.render.use_file_extension = True
for frame in range(s.frame_start, s.frame_end+1):
    target = (ROOT / 'images/preview-frames') / ('%04d.png' % frame)
    if target.exists() and target.stat().st_size > 1000:
        continue
    s.frame_set(frame)
    s.render.filepath = str(target)
    bpy.ops.render.render(write_still=True)
    print('FRAME_COMPLETE', frame, flush=True)

# VSE converts rendered PNGs without changing the product scene or its color grading.
encode = bpy.data.scenes.new('Codificar preview MP4')
encode.render.resolution_x = s.render.resolution_x
encode.render.resolution_y = s.render.resolution_y
encode.render.resolution_percentage = 100
encode.render.fps = 24
encode.frame_start = 1
encode.frame_end = 192
encode.render.image_settings.media_type = next(i.identifier for i in encode.render.image_settings.bl_rna.properties['media_type'].enum_items if i.identifier == 'VIDEO')
encode.render.image_settings.file_format = next(i.identifier for i in encode.render.image_settings.bl_rna.properties['file_format'].enum_items if i.identifier == 'FFMPEG')
encode.render.ffmpeg.format = next(i.identifier for i in encode.render.ffmpeg.bl_rna.properties['format'].enum_items if i.identifier == 'MPEG4')
encode.render.ffmpeg.codec = next(i.identifier for i in encode.render.ffmpeg.bl_rna.properties['codec'].enum_items if i.identifier == 'H264')
encode.render.ffmpeg.constant_rate_factor = next(i.identifier for i in encode.render.ffmpeg.bl_rna.properties['constant_rate_factor'].enum_items if i.identifier == 'HIGH')
encode.render.ffmpeg.ffmpeg_preset = next(i.identifier for i in encode.render.ffmpeg.bl_rna.properties['ffmpeg_preset'].enum_items if i.identifier == 'GOOD')
try:
    encode.view_settings.view_transform = 'Standard'
except (ValueError, TypeError):
    pass
encode.view_settings.exposure = 0
encode.view_settings.gamma = 1
editor = encode.sequence_editor_create()
strips = editor.strips if hasattr(editor, 'strips') else editor.sequences
strip = strips.new_image('Cycles · PNG aprobados', str(ROOT / 'images/preview-frames/0001.png'), channel=1, frame_start=1)
for frame in range(2, 193):
    strip.elements.append('%04d.png' % frame)
strip.frame_final_duration = 192
encode.render.filepath = str(ROOT / 'videos/prensa-francesa-preview.mp4')
bpy.ops.render.render(animation=True, scene=encode.name)
print('MP4_COMPLETE', encode.render.filepath, flush=True)
