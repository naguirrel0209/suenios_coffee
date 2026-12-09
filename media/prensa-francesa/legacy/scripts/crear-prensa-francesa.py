"""Reproduce la escena aprobada y guarda prensa-francesa.blend junto a este script."""
import bpy
import bmesh
import math
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
from mathutils import Vector
from math import sin, cos, pi, sqrt

DEST = ROOT
scene = bpy.data.scenes.new('Prensa francesa | Estudio')
old_scene = bpy.context.scene
if bpy.context.window:
    bpy.context.window.scene = scene
for ob in list(old_scene.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
if old_scene.users == 0:
    bpy.data.scenes.remove(old_scene)


def enum_set(owner, prop, desired):
    available = [x.identifier for x in owner.bl_rna.properties[prop].enum_items]
    if desired in available:
        setattr(owner, prop, desired)
    else:
        try:
            setattr(owner, prop, desired)
        except (TypeError, ValueError):
            print('Enum fallback', prop, desired, available)


enum_set(scene.unit_settings, 'system', 'METRIC')
scene.unit_settings.scale_length = 1
try:
    scene.render.engine = 'CYCLES'
except TypeError as exc:
    raise RuntimeError('Cycles no disponible') from exc
enum_set(scene.cycles, 'device', 'GPU')
prefs = bpy.context.preferences.addons['cycles'].preferences
enum_set(prefs, 'compute_device_type', 'OPTIX')
prefs.get_devices()
for device in prefs.devices:
    device.use = device.type == 'OPTIX'
scene.cycles.samples = 256
scene.cycles.use_denoising = True
scene.cycles.adaptive_threshold = .012
scene.cycles.max_bounces = 16
scene.cycles.transmission_bounces = 12
scene.cycles.glossy_bounces = 8
scene.cycles.volume_bounces = 2
scene.render.resolution_x = 1500
scene.render.resolution_y = 1250
scene.render.resolution_percentage = 100
enum_set(scene.render.image_settings, 'file_format', 'PNG')
enum_set(scene.render.image_settings, 'color_mode', 'RGB')
enum_set(scene.view_settings, 'view_transform', 'AgX')
scene.view_settings.exposure = -.35
scene.render.film_transparent = False
scene.render.fps = 24
scene.frame_end = 240
scene.render.filepath = '//../images/prensa-francesa-preview.png'


def coll(name):
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)
    return collection


bodycol = coll('01 · PRENSA / Cuerpo')
plungcol = coll('02 · EMBOLO / Movimiento Z')
liquidcol = coll('03 · CAFE / Volumen independiente')
cupcol = coll('04 · TAZA / Vidrio')
studiocol = coll('05 · ESTUDIO / Camara y luz')
rigcol = coll('00 · CONTROLES')


def relocate(obj, collection):
    for previous in list(obj.users_collection):
        previous.objects.unlink(obj)
    collection.objects.link(obj)


def empty(name, loc, collection, parent=None):
    obj = bpy.data.objects.new(name, None)
    collection.objects.link(obj)
    obj.location = loc
    if parent:
        obj.parent = parent
    obj.empty_display_size = .035
    return obj


master = empty('CTRL_Prensa_Inclinacion', (-.072, .018, 0), rigcol)
master.rotation_euler.z = .22
master['Uso'] = 'Inclinar cuerpo completo alrededor de la base. Todo el conjunto sigue este control.'
plunger = empty('CTRL_Embolo_Deslizar_Z', (0, 0, 0), rigcol, master)
plunger['Recorrido_Z_m'] = '0 arriba; -0.153 abajo. Limite local Z.'
coffee_ctrl = empty('CTRL_Cafe_Nivel', (0, 0, .024), rigcol, master)
coffee_ctrl['Uso'] = 'Escalar Z conserva la base. Volumen cerrado independiente; reemplazable para vertido.'
cuproot = empty('CTRL_Taza', (.109, -.027, 0), rigcol)


def material(name, color, metal=0, rough=.3, trans=0, ior=1.45):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bs = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value = (*color, 1)
    bs.inputs['Metallic'].default_value = metal
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Transmission Weight'].default_value = trans
    bs.inputs['IOR'].default_value = ior
    mat.diffuse_color = (*color, 1)
    return mat


glass = material('VIDRIO · borosilicato / IOR 1.47', (.965, .985, 1), rough=.018, trans=1, ior=1.47)
copper = material('COBRE · satinado fino', (.62, .275, .125), metal=1, rough=.28)
steel = material('ACERO · varilla y malla', (.56, .60, .64), metal=1, rough=.23)
black = material('NEGRO · asa fenolica satinada', (.009, .011, .012), rough=.43)
black_bs = next(n for n in black.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
black_bs.inputs['Specular IOR Level'].default_value = .27
copper_bs = next(n for n in copper.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
copper_bs.inputs['Anisotropic'].default_value = .22
coffee = material('CAFE · transmision ambar + absorcion', (.88, .62, .31), rough=.045, trans=1, ior=1.333)
absorb = coffee.node_tree.nodes.new('ShaderNodeVolumeAbsorption')
absorb.inputs['Color'].default_value = (.63, .21, .035, 1)
absorb.inputs['Density'].default_value = 110
output = next(n for n in coffee.node_tree.nodes if n.type == 'OUTPUT_MATERIAL')
coffee.node_tree.links.new(absorb.outputs['Volume'], output.inputs['Volume'])


def mesh_obj(name, verts, faces, mat, collection, parent=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    if mat:
        mesh.materials.append(mat)
    if parent:
        obj.parent = parent
    for polygon in mesh.polygons:
        polygon.use_smooth = True
    return obj


def bevel(obj, width=.0007, segments=3):
    modifier = obj.modifiers.new('Microbiseles · reflejos', 'BEVEL')
    modifier.width = width
    modifier.segments = segments
    return obj


def lathe(name, profile, mat, collection, parent=None, N=160, deform=None):
    verts, rings, faces = [], [], []
    for radius, z in profile:
        if radius == 0:
            rings.append([len(verts)])
            verts.append((0, 0, z))
        else:
            ids = []
            for j in range(N):
                theta = 2*pi*j/N
                rr, zz = deform(radius, z, theta) if deform else (radius, z)
                ids.append(len(verts))
                verts.append((rr*cos(theta), rr*sin(theta), zz))
            rings.append(ids)
    for a, b in zip(rings, rings[1:]):
        for j in range(N):
            k = (j+1) % N
            if len(a) == 1:
                faces.append((a[0], b[j], b[k]))
            elif len(b) == 1:
                faces.append((a[j], b[0], a[k]))
            else:
                faces.append((a[j], b[j], b[k], a[k]))
    return mesh_obj(name, verts, faces, mat, collection, parent)


def solid_cyl(name, radius, z0, z1, mat, collection, parent, N=96):
    return bevel(lathe(name, [(0, z0), (radius, z0), (radius, z1), (0, z1)], mat, collection, parent, N), .00035, 3)


def ring(name, r0, r1, z0, z1, mat, collection, parent, N=160):
    return bevel(lathe(name, [(r0, z0), (r1, z0), (r1, z1), (r0, z1), (r0, z0)], mat, collection, parent, N), .00055, 3)


def box(name, loc, size, mat, collection, parent=None, r=.001):
    bpy.ops.mesh.primitive_cube_add(size=1)
    obj = bpy.context.object
    obj.name = name
    relocate(obj, collection)
    obj.location = loc
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if parent:
        obj.parent = parent
    obj.data.materials.append(mat)
    bevel(obj, r, 4)
    return obj


def tube(name, pts, radius, mat, collection, parent=None, sides=16, depth=None):
    verts, faces = [], []
    for i, point in enumerate(pts):
        point = Vector(point)
        tangent = (Vector(pts[min(i+1, len(pts)-1)])-Vector(pts[max(0, i-1)])).normalized()
        normal = Vector((0, 1, 0))
        side = tangent.cross(normal).normalized()
        for j in range(sides):
            theta = 2*pi*j/sides
            verts.append(point + normal*cos(theta)*(depth if depth else radius) + side*sin(theta)*radius)
    for i in range(len(pts)-1):
        for j in range(sides):
            faces.append((i*sides+j, i*sides+(j+1)%sides, (i+1)*sides+(j+1)%sides, (i+1)*sides+j))
    faces.extend([tuple(range(sides-1, -1, -1)), tuple((len(pts)-1)*sides+j for j in range(sides))])
    return mesh_obj(name, verts, faces, mat, collection, parent)


def bezpath(segments, n=16, y=0):
    pts = []
    for a, b, c, d in segments:
        for k in range(n):
            t = k/n
            u = 1-t
            x = u**3*a[0]+3*u*u*t*b[0]+3*u*t*t*c[0]+t**3*d[0]
            z = u**3*a[1]+3*u*u*t*b[1]+3*u*t*t*c[1]+t**3*d[1]
            pts.append((x, y, z))
    pts.append((segments[-1][-1][0], y, segments[-1][-1][1]))
    return pts


def spout(radius, z, theta):
    angle = abs((theta-pi+pi) % (2*pi)-pi)
    influence = max(0, 1-angle/.34)**2
    height = max(0, min(1, (z-.192)/.019))
    return radius+.016*influence*height*height, z+.0023*influence*height*height


vessel = lathe('Cuerpo_Vidrio_2.2mm_Pico_Integrado', [
    (0, .018), (.047, .018), (.050, .0185), (.0518, .020), (.052, .023),
    (.052, .188), (.052, .202), (.052, .211), (.0517, .2122),
    (.0508, .2126), (.0498, .212), (.0498, .205), (.0498, .191),
    (.0498, .025), (.0485, .023), (0, .023)], glass, bodycol, master, deform=spout)
bevel(vessel, .00035, 3)
vessel['Grosor_pared_m'] = .0022
ring('Marco_Cobre_Collar_Inferior', .05215, .0542, .025, .044, copper, bodycol, master)
ring('Marco_Cobre_Collar_Superior', .05215, .0541, .171, .184, copper, bodycol, master)
ring('Base_Cobre_Aro_Apoyo', .039, .0547, .008, .024, copper, bodycol, master)
for index, angle in enumerate([-.36*pi, .36*pi, pi]):
    rr = .0532
    obj = box('Marco_Montante_%02d' % index, (rr*cos(angle), rr*sin(angle), .099), (.006, .003, .143), copper, bodycol, master, r=.0008)
    obj.rotation_euler.z = angle-pi/2
for z in [.174, .058]:
    box('Asa_Anclaje_Cobre_'+str(z), (.059, 0, z), (.018, .017, .012), copper, bodycol, master, r=.002)
handle_pts = bezpath([
    ((.061, .177), (.080, .180), (.101, .175), (.103, .155)),
    ((.103, .155), (.107, .136), (.107, .103), (.098, .083)),
    ((.098, .083), (.092, .066), (.078, .057), (.061, .058))], n=24)
tube('Asa_Negra_Fenolica', handle_pts, .0063, black, bodycol, master, sides=24, depth=.008)
lid = lathe('Tapa_Cobre_Satinado', [
    (.0032, .211), (.0475, .211), (.0535, .213), (.055, .215), (.055, .217),
    (.0535, .219), (.047, .222), (.035, .225), (.018, .227), (.0032, .227),
    (.0032, .211)], copper, bodycol, master)
bevel(lid, .0006, 3)
ring('Tapa_Guia_Embolo', .0023, .005, .226, .230, black, bodycol, master, N=64)
solid_cyl('Embolo_Varilla_Acero', .0018, .181, .293, steel, plungcol, plunger, 64)
knob = lathe('Embolo_Pomo_Negro', [(0, .289), (.007, .289), (.010, .292), (.011, .298), (.010, .304), (.006, .307), (0, .308)], black, plungcol, plunger, 96)
bevel(knob, .0007, 3)
ring('Filtro_Aro_Cobre', .0458, .049, .181, .185, copper, plungcol, plunger)
ring('Filtro_Junta_Perimetral_Negra', .0487, .0495, .1814, .1834, black, plungcol, plunger)
solid_cyl('Filtro_Centro_Acero', .006, .1805, .186, steel, plungcol, plunger, 64)
wireverts, wirefaces = [], []


def wire(a, b, radius=.00014, sides=6):
    a, b = Vector(a), Vector(b)
    direction = (b-a).normalized()
    u = direction.cross(Vector((0, 0, 1))).normalized()
    v = direction.cross(u)
    start = len(wireverts)
    for point in [a, b]:
        for k in range(sides):
            wireverts.append(point+radius*(u*cos(2*pi*k/sides)+v*sin(2*pi*k/sides)))
    for k in range(sides):
        wirefaces.append((start+k, start+(k+1)%sides, start+sides+(k+1)%sides, start+sides+k))
    wirefaces.append(tuple(start+k for k in range(sides-1, -1, -1)))
    wirefaces.append(tuple(start+sides+k for k in range(sides)))


for i in range(-29, 30):
    pos = i*.00155
    extent = sqrt(max(0, .0467**2-pos*pos))
    wire((-extent, pos, .182), (extent, pos, .182))
    wire((pos, -extent, .18235), (pos, extent, .18235))
mesh_obj('Filtro_Malla_Tejida_Real', wireverts, wirefaces, steel, plungcol, plunger)
for angle in [0, 2*pi/3, 4*pi/3]:
    tube('Filtro_Soporte_Radial', [(.004*cos(angle), .004*sin(angle), .180), (.047*cos(angle), .047*sin(angle), .180)], .00065, steel, plungcol, plunger, 12)
lathe('Cafe_Volumen_Nivel_Ajustable', [(0, 0), (.0493, 0), (.04955, .002), (.04955, .1125), (.0493, .1135), (.0475, .1126), (0, .1123)], coffee, liquidcol, coffee_ctrl)
cup = lathe('Taza_Vidrio_Pared_2.4mm', [(0, .002), (.030, .002), (.033, .003), (.034, .006), (.036, .065), (.0358, .069), (.0352, .070), (.0337, .070), (.0334, .069), (.0336, .065), (.0316, .008), (.030, .0065), (0, .0065)], glass, cupcol, cuproot)
bevel(cup, .0003, 3)
cupts = bezpath([
    ((.034, .055), (.051, .065), (.063, .055), (.063, .041)),
    ((.063, .041), (.063, .025), (.051, .014), (.033, .022))], n=24)
tube('Taza_Asa_Vidrio_Macizo', cupts, .0038, glass, cupcol, cuproot, 24)
table = material('MESA · caliza crema mate', (.47, .412, .335), rough=.57)
table_bs = next(n for n in table.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
noise = table.node_tree.nodes.new('ShaderNodeTexNoise')
noise.inputs['Scale'].default_value = 1050
noise.inputs['Detail'].default_value = 2
bump = table.node_tree.nodes.new('ShaderNodeBump')
bump.inputs['Strength'].default_value = .10
bump.inputs['Distance'].default_value = .00012
table.node_tree.links.new(noise.outputs['Fac'], bump.inputs['Height'])
table.node_tree.links.new(bump.outputs['Normal'], table_bs.inputs['Normal'])
box('Mesa_Caliza', (0, 0, -.014), (200, 200, .028), table, studiocol, r=.001)
world = bpy.data.worlds.new('Estudio_Calido')
scene.world = world
world.use_nodes = True
background = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
background.inputs['Color'].default_value = (.68, .75, .84, 1)
background.inputs['Strength'].default_value = .24


def aim(obj, target):
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat('-Z', 'Y').to_euler()


def area(name, loc, target, power, size, size_y, color):
    light_type = next(i.identifier for i in bpy.types.Light.bl_rna.properties['type'].enum_items if i.identifier == 'AREA')
    light = bpy.data.lights.new(name, light_type)
    obj = bpy.data.objects.new(name, light)
    studiocol.objects.link(obj)
    obj.location = loc
    aim(obj, target)
    light.energy = power
    enum_set(light, 'shape', 'RECTANGLE')
    light.size = size
    light.size_y = size_y
    light.color = color
    return obj


area('Luz_Principal_Softbox_Grande', (-.35, -.16, .43), (-.05, 0, .13), 4.3, .19, .36, (1, .88, .74))
area('Luz_Contra_Transmision', (-.08, .24, .34), (-.04, 0, .13), 6.2, .27, .34, (1, .91, .80))
area('Luz_Relleno_Borde_Derecho', (.28, -.06, .30), (0, 0, .14), 1, .13, .32, (.84, .92, 1))
camdata = bpy.data.cameras.new('Camara_Producto_65mm')
cam = bpy.data.objects.new('Camara_Tres_Cuartos', camdata)
studiocol.objects.link(cam)
cam.location = (.295, -.72, .37)
aim(cam, (.013, 0, .148))
camdata.lens = 61
camdata.clip_start = .005
camdata.clip_end = 250
camdata.dof.use_dof = False
scene.camera = cam

# Contacto con la mesa sin desplazar el pivote de inclinacion de la base.
for obj in master.children:
    if obj.type == 'MESH':
        obj.location.z -= .008
for obj in plunger.children:
    obj.location.z -= .008
coffee_ctrl.location.z -= .008
for obj in cuproot.children:
    obj.location.z -= .002
constraint = plunger.constraints.new('LIMIT_LOCATION')
constraint.name = 'Recorrido vertical · embolo'
enum_set(constraint, 'owner_space', 'LOCAL')
constraint.use_min_x = constraint.use_max_x = True
constraint.use_min_y = constraint.use_max_y = True
constraint.use_min_z = constraint.use_max_z = True
constraint.min_z = -.153
constraint.max_z = 0
plunger.lock_location[0] = True
plunger.lock_location[1] = True
plunger.lock_rotation = (True, True, True)
plunger.lock_scale = (True, True, True)

scene['Estado'] = 'Modelo base y acabado aprobados. Preparado para animacion.'
scene['Archivo_previsto'] = 'prensa-francesa.blend'
scene['Organizacion'] = 'CTRL_Prensa_Inclinacion > Cuerpo + CTRL_Embolo_Deslizar_Z + CTRL_Cafe_Nivel'
scene['Referencia_visual'] = 'https://www.bodum.com/jp/ja/1928-18-chambord'
scene['Reconstruccion'] = 'Escena reproducida con los mismos parametros del render aprobado, tras el cierre de la sesion sin guardar.'
for obj in bpy.context.selected_objects:
    obj.select_set(False)
bpy.context.view_layer.objects.active = vessel
vessel.select_set(True)
for screen in bpy.data.screens:
    for area_ui in screen.areas:
        if area_ui.type == 'VIEW_3D':
            area_ui.spaces.active.region_3d.view_perspective = 'CAMERA'
bpy.context.view_layer.update()
assert len(scene.objects) == 33, len(scene.objects)
assert plunger.parent == master
assert coffee_ctrl.parent == master
assert plunger.location.z == 0
assert abs(master.rotation_euler.x) < 1e-8 and abs(master.rotation_euler.y) < 1e-8
for name in ['Cuerpo_Vidrio_2.2mm_Pico_Integrado', 'Cafe_Volumen_Nivel_Ajustable', 'Taza_Vidrio_Pared_2.4mm']:
    bm = bmesh.new()
    bm.from_mesh(bpy.data.objects[name].data)
    assert all(edge.is_manifold for edge in bm.edges), name
    bm.free()
target = (ROOT / 'blender/prensa-francesa.blend')
if target.exists():
    raise FileExistsError('El archivo de destino ya existe: '+str(target))
bpy.ops.wm.save_as_mainfile(filepath=str(target))
print('SAVED', bpy.data.filepath, target.stat().st_size, 'bytes')
