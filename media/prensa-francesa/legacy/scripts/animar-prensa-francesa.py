"""Animacion horneada de 8 s. Ejecutar sobre prensa-francesa.blend en Blender."""
import bpy
import bmesh
import math
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
from mathutils import Vector, Matrix
from math import pi, sin, cos, sqrt
import numpy as np

DEST = ROOT
s = bpy.context.scene
assert 'CTRL_Prensa_Inclinacion' in s.objects, 'Abrir primero la escena base.'
master = s.objects['CTRL_Prensa_Inclinacion']
plunger = s.objects['CTRL_Embolo_Deslizar_Z']
coffee_ctrl = s.objects['CTRL_Cafe_Nivel']
press_liquid = s.objects['Cafe_Volumen_Nivel_Ajustable']
cup = s.objects['CTRL_Taza']
cam = s.camera
coffee_material = bpy.data.materials['CAFE · transmision ambar + absorcion']
# El pomo debe permanecer por encima de la tapa al completar los 140 mm de recorrido.
rod = s.objects['Embolo_Varilla_Acero']
for vertex in rod.data.vertices:
    vertex.co.z = .181+(vertex.co.z-.181)*(.202/.112)
s.objects['Embolo_Pomo_Negro'].location.z += .090
rod['Ajuste_animacion'] = 'Varilla alargada 90 mm: pomo siempre por encima de la tapa fija.'
for obj in [master, plunger, coffee_ctrl, cup, cam]:
    obj.animation_data_clear()
s.frame_start = 1
s.frame_end = 192
s.render.fps = 24
s.render.resolution_x = 1280
s.render.resolution_y = 720
s.render.resolution_percentage = 100
s.cycles.samples = 48
s.cycles.adaptive_threshold = .035
s.cycles.use_denoising = True


def enum_set(owner, prop, desired):
    options = [i.identifier for i in owner.bl_rna.properties[prop].enum_items]
    if desired in options:
        setattr(owner, prop, desired)
    else:
        try:
            setattr(owner, prop, desired)
        except (ValueError, TypeError) as exc:
            raise RuntimeError((prop, desired, options)) from exc


def ease(a, b, frame):
    t = max(0., min(1., (frame-a)/(b-a)))
    return t*t*(3-2*t)


def lerp(a, b, t):
    return a+(b-a)*t


YAW = .22
CUP_CENTER = Vector((-.205, -.012, 0.))
cup.location = CUP_CENTER
cup.rotation_euler.z = pi
SPOUT = Vector((-.0675, 0., .206))
START = Vector((.025, .018, 0.))
INITIAL_VOLUME = .00086778
SERVED_VOLUME = .000145
FLOOR = .016
RADIUS = .0495
CEILING = .196


def tilt(frame):
    if frame <= 88:
        return math.radians(58.7)*ease(48, 88, frame)
    if frame <= 134:
        return math.radians(lerp(58.7, 63.5, ease(88, 134, frame)))
    return math.radians(63.5)*(1-ease(134, 169, frame))


def pose(frame):
    angle = tilt(frame)
    rotation = Matrix.Rotation(YAW, 3, 'Z') @ Matrix.Rotation(-angle, 3, 'Y')
    lip = rotation @ SPOUT
    desired_lip = CUP_CENTER + Vector((.036*cos(YAW), .036*sin(YAW), 0))
    alignment = desired_lip-lip
    blend = ease(48, 86, frame)*(1-ease(145, 170, frame))
    loc = START.lerp(Vector((alignment.x, alignment.y, 0)), blend)
    loc.z = .133*sin(angle)/sin(math.radians(63.5))
    return loc, rotation, angle


def drained(frame):
    return SERVED_VOLUME*ease(89, 135, frame)


def received(frame):
    return drained(frame-4)


def cup_height(frame):
    # 145 ml in the slightly tapered interior, leaving generous headroom.
    return .0045+.0435*received(frame)/SERVED_VOLUME


def make_mesh(name, verts, faces, collection, parent=None, material=coffee_material):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(float(v) for v in point) for point in verts], [], faces)
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    collection.objects.link(obj)
    obj.parent = parent
    me.materials.append(material)
    for face in me.polygons:
        face.use_smooth = True
    return obj


fluid_collection = bpy.data.collections.new('06 · VERTIDO / Liquidos horneados')
s.collection.children.link(fluid_collection)
cup_ctrl = bpy.data.objects.new('CTRL_Cafe_Taza', None)
fluid_collection.objects.link(cup_ctrl)
cup_ctrl.parent = cup
cup_ctrl['Uso'] = 'Nivel servido sincronizado con el chorro. Animacion horneada sin simulacion externa.'

# A disk surface plus a closed bottom. Constant topology supports baked shape keys.
N = 96
RINGS = 12
xy = [(0., 0.)]
for j in range(1, RINGS+1):
    for k in range(N):
        rr = RADIUS*j/RINGS
        theta = 2*pi*k/N
        xy.append((rr*cos(theta), rr*sin(theta)))
TOP_COUNT = len(xy)
bottom_start = TOP_COUNT
faces = []
for k in range(N):
    faces.append((0, 1+k, 1+(k+1)%N))
for j in range(1, RINGS):
    aa, bb = 1+(j-1)*N, 1+j*N
    for k in range(N):
        kk = (k+1)%N
        faces.append((aa+k, bb+k, bb+kk, aa+kk))
outer_start = 1+(RINGS-1)*N
for k in range(N):
    kk = (k+1)%N
    faces.append((outer_start+k, bottom_start+k, bottom_start+kk, outer_start+kk))
    faces.append((bottom_start+N, bottom_start+kk, bottom_start+k))
xy_np = np.asarray(xy)
# Area-weighted quadrature for a horizontal free surface inside a tilted cylinder.
sample_x, sample_weight = [], []
for j in range(48):
    rr = RADIUS*(j+.5)/48
    area = pi*RADIUS**2*((j+1)**2-j*j)/(48**2)/96
    for k in range(96):
        sample_x.append(rr*cos(2*pi*(k+.5)/96))
        sample_weight.append(area)
sample_x = np.asarray(sample_x)
sample_weight = np.asarray(sample_weight)


def vessel_coords(frame):
    angle = tilt(frame)
    ratio = (INITIAL_VOLUME-drained(frame))/INITIAL_VOLUME
    gradient = -math.tan(angle)
    desired_volume = INITIAL_VOLUME-drained(frame)
    lo, hi = -.3, .5
    for _ in range(42):
        h = (lo+hi)*.5
        heights = np.clip(h+gradient*sample_x-FLOOR, .00001, CEILING-FLOOR)
        volume = float(np.dot(heights, sample_weight))
        if volume < desired_volume:
            lo = h
        else:
            hi = h
    center = (lo+hi)*.5
    top_z = np.clip(center+gradient*xy_np[:, 0]-FLOOR, .00001, CEILING-FLOOR)
    coords = [(x, y, float(z)/ratio) for (x, y), z in zip(xy, top_z)]
    coords.extend((RADIUS*cos(2*pi*k/N), RADIUS*sin(2*pi*k/N), 0.) for k in range(N))
    coords.append((0., 0., 0.))
    return coords


old_mesh = press_liquid.data
temporary = make_mesh('Cafe_Prensa_Superficie_Horizontal', vessel_coords(1), faces, fluid_collection)
press_liquid.data = temporary.data
bpy.data.objects.remove(temporary, do_unlink=True)
press_liquid.location = (0, 0, 0)
press_liquid['Liquido'] = 'Superficie libre horizontal con volumen decreciente y geometria horneada.'


def cup_coords(frame):
    h = cup_height(frame)
    ratio = max(.0001, (h-.0045)/.0435)
    rr_top = .0313+.0016*(h-.0045)/.06
    phase = (frame-93)*.72
    amplitude = .00055*ease(93, 102, frame)*(1-ease(136, 168, frame))
    coords = []
    for x, y in xy:
        unit_r = sqrt(x*x+y*y)/RADIUS
        xx, yy = x/RADIUS*rr_top, y/RADIUS*rr_top
        wave = amplitude*sin(unit_r*20-phase)*max(0., 1-unit_r)**.7
        meniscus = .0005*unit_r**14*min(1, ratio*10)
        coords.append((xx, yy, (h-.0045+wave+meniscus)/ratio))
    coords.extend((.0313*cos(2*pi*k/N), .0313*sin(2*pi*k/N), 0.) for k in range(N))
    coords.append((0., 0., 0.))
    return coords


cup_liquid = make_mesh('Cafe_Taza_Nivel_y_Ondas', cup_coords(1), faces, fluid_collection, cup_ctrl)
cup_ctrl.location.z = .0045


def stream_info(frame):
    # Detached tail follows its last emitted ballistic path as the press moves away.
    emitted_frame = min(frame, 135)
    loc, rotation, angle = pose(emitted_frame)
    start = loc+rotation@SPOUT
    h = cup_height(frame)
    end = CUP_CENTER+Vector((.002, -.001, h-.0005))
    vz, gravity = -.08, 9.81
    duration = (vz+sqrt(vz*vz+2*gravity*max(.005, start.z-end.z)))/gravity
    velocity = Vector(((end.x-start.x)/duration, (end.y-start.y)/duration, vz))
    head = min(duration, max(0., (frame-89)/24))
    tail = min(duration, max(0., (frame-135)/24))
    active = frame > 89 and head > tail+.00001
    rate = max(.015, (drained(emitted_frame+.5)-drained(emitted_frame-.5))/SERVED_VOLUME*46)
    return start, end, velocity, duration, head, tail, active, rate


STREAM_N, STREAM_SIDES = 40, 12
stream_faces = []
for j in range(STREAM_N):
    for k in range(STREAM_SIDES):
        kk = (k+1)%STREAM_SIDES
        stream_faces.append((j*STREAM_SIDES+k, (j+1)*STREAM_SIDES+k, (j+1)*STREAM_SIDES+kk, j*STREAM_SIDES+kk))
stream_faces.append(tuple(range(STREAM_SIDES-1, -1, -1)))
stream_faces.append(tuple(STREAM_N*STREAM_SIDES+k for k in range(STREAM_SIDES)))


def stream_coords(frame):
    start, end, velocity, duration, head, tail, active, rate = stream_info(frame)
    if not active:
        head, tail = .000001, 0.
    coords = []
    for j in range(STREAM_N+1):
        u = j/STREAM_N
        tt = lerp(tail, max(head, tail+.000001), u)
        p = start+velocity*tt+Vector((0, 0, -.5*9.81*tt*tt))
        tangent = (velocity+Vector((0, 0, -9.81*tt))).normalized()
        normal = tangent.cross(Vector((0, 1, 0))).normalized()
        side = tangent.cross(normal).normalized()
        radius = .0043*sqrt(rate)*(1-.40*tt/duration)
        radius *= 1+.045*sin(j*.9-frame*.8)
        if not active:
            radius = .000001
        for k in range(STREAM_SIDES):
            theta = 2*pi*k/STREAM_SIDES
            coords.append(p+radius*(normal*cos(theta)+side*sin(theta)))
    return coords


stream = make_mesh('Chorro_Cafe_Trayectoria_Horneada', stream_coords(1), stream_faces, fluid_collection)
stream['Uso'] = 'Chorro desde el pico a la taza; cabeza y cola en vuelo, sin corte instantaneo.'


def bake_shape_keys(obj, coordinate_function):
    obj.shape_key_add(name='Basis')
    keys = obj.data.shape_keys
    keys.use_relative = False
    for frame in range(2, 193):
        key = obj.shape_key_add(name='F%03d' % frame)
        enum_set(key, 'interpolation', 'KEY_LINEAR')
        coords = np.asarray(coordinate_function(frame), dtype=np.float32).ravel()
        key.data.foreach_set('co', coords)
    for frame, time in [(1, 0.), (192, 1910.)]:
        keys.eval_time = time
        keys.keyframe_insert('eval_time', frame=frame)
    # Blender stores the absolute keys at successive 10-unit times.
    assert abs(keys.key_blocks[-1].frame-1910.) < .1
    return keys


bake_shape_keys(press_liquid, vessel_coords)
bake_shape_keys(cup_liquid, cup_coords)
bake_shape_keys(stream, stream_coords)

for frame in range(1, 193):
    loc, rotation, angle = pose(frame)
    master.location = loc
    master.rotation_euler = (0., -angle, YAW)
    master.keyframe_insert('location', frame=frame, group='Inclinacion y elevacion')
    master.keyframe_insert('rotation_euler', frame=frame, group='Inclinacion y elevacion')
    plunger.location.z = -.140*ease(7, 44, frame)
    plunger.keyframe_insert('location', index=2, frame=frame, group='Prensado vertical')
    ratio = (INITIAL_VOLUME-drained(frame))/INITIAL_VOLUME
    coffee_ctrl.scale.z = ratio
    coffee_ctrl['Volumen_ml'] = 1000000*(INITIAL_VOLUME-drained(frame))
    coffee_ctrl.keyframe_insert('scale', index=2, frame=frame, group='Cafe restante')
    coffee_ctrl.keyframe_insert('["Volumen_ml"]', frame=frame, group='Cafe restante')
    cup_ctrl.scale.z = max(.0001, (cup_height(frame)-.0045)/.0435)
    cup_ctrl['Volumen_ml'] = 1000000*received(frame)
    cup_ctrl.keyframe_insert('scale', index=2, frame=frame, group='Llenado de taza')
    cup_ctrl.keyframe_insert('["Volumen_ml"]', frame=frame, group='Llenado de taza')
    active = stream_info(frame)[6]
    stream.hide_render = not active
    stream.hide_viewport = not active
    stream.keyframe_insert('hide_render', frame=frame)
    stream.keyframe_insert('hide_viewport', frame=frame)
    cup_liquid.hide_render = frame < 94
    cup_liquid.hide_viewport = frame < 94
    cup_liquid.keyframe_insert('hide_render', frame=frame)
    cup_liquid.keyframe_insert('hide_viewport', frame=frame)
    final = ease(158, 187, frame)
    introduction = ease(30, 68, frame)
    target = Vector((lerp(-.050, -.084, final), -.002, lerp(lerp(.194, .153, introduction), .133, final)))
    cam.location = (lerp(.23, .17, final), lerp(lerp(-1.13, -.89, introduction), -.85, final), lerp(lerp(.44, .365, introduction), .337, final))
    cam.rotation_euler = (target-cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lerp(54, 55, final)
    cam.keyframe_insert('location', frame=frame, group='Camara final taza servida')
    cam.keyframe_insert('rotation_euler', frame=frame, group='Camara final taza servida')
    cam.data.keyframe_insert('lens', frame=frame)

# Dense baked keys must interpolate linearly, including absolute shape-key time.
for action in bpy.data.actions:
    curves = []
    if hasattr(action, 'fcurves'):
        curves.extend(action.fcurves)
    for layer in action.layers:
        for strip in layer.strips:
            if hasattr(strip, 'channelbags'):
                for bag in strip.channelbags:
                    curves.extend(bag.fcurves)
    for curve in curves:
        for point in curve.keyframe_points:
            enum_set(point, 'interpolation', 'CONSTANT' if curve.data_path in ['hide_render', 'hide_viewport'] else 'LINEAR')
for marker in list(s.timeline_markers):
    s.timeline_markers.remove(marker)
for frame, label in [(1, '01 · PRENSA VERTICAL'), (7, '02 · BAJAR EMBOLO'), (44, '03 · PRENSADO COMPLETO'), (72, '04 · INCLINAR'), (90, '05 · VERTIDO'), (139, '06 · CORTAR CHORRO'), (170, '07 · TAZA SERVIDA'), (192, 'FIN · 8 SEGUNDOS')]:
    s.timeline_markers.new(label, frame=frame)
enum_set(s.render.image_settings, 'media_type', 'VIDEO')
enum_set(s.render.image_settings, 'file_format', 'FFMPEG')
enum_set(s.render.ffmpeg, 'format', 'MPEG4')
enum_set(s.render.ffmpeg, 'codec', 'H264')
enum_set(s.render.ffmpeg, 'constant_rate_factor', 'HIGH')
enum_set(s.render.ffmpeg, 'ffmpeg_preset', 'GOOD')
s.render.filepath = '//../videos/prensa-francesa-preview.mp4'
s['Estado'] = 'Animacion completa de revision · 8 segundos · 24 fps'
s['Animacion_liquidos'] = 'Geometria horneada en claves de forma. Abre y reproduce sin scripts externos.'
s['Contenido'] = 'Prensado; elevacion e inclinacion; chorro balistico; llenado; retorno; taza servida.'
s['Volumen_servido_ml'] = 145.
s['Base_original'] = '//prensa-francesa.blend'
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            area.spaces.active.region_3d.view_perspective = 'CAMERA'
            area.spaces.active.region_3d.view_camera_zoom = 0
s.frame_set(1)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / 'blender/prensa-francesa-animada.blend'))
print('ANIMATION_SAVED', bpy.data.filepath, 'frames', s.frame_end, 'objects', len(s.objects))
