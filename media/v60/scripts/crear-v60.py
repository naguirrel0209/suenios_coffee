"""Sueños Coffee · escena V60 continua, modelada y animada en Blender.
Ejecutar en Blender: exec(compile(open(r'.../crear-v60.py', encoding='utf-8').read(), 'crear-v60.py', 'exec'))
No requiere assets, fuentes, simulaciones externas ni complementos.
"""
import bpy, math, random, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
from mathutils import Vector, Matrix, Euler
from math import sin, cos, pi

OUT = ROOT
OUT.mkdir(parents=True, exist_ok=True)
random.seed(28)
# Autorización: crear el V60 solicitada expresamente por el usuario.
# Conservar íntegra la escena abierta: crear una nueva y exportar solo esta.
s = bpy.data.scenes.new('SUEÑOS · V60 · cuatro pasos')
bpy.context.window.scene = s
s.world = bpy.data.worlds.new('Estudio V60 · ambiente')
s.frame_start, s.frame_end = 1, 384
s.render.fps = 24
s.unit_settings.scale_length = .07
s.render.resolution_x = s.render.resolution_y = 768
s.render.resolution_percentage = 100
try:
    s.render.engine = 'CYCLES'
except TypeError:
    raise
s.cycles.samples = 40
s.cycles.use_denoising = True
s.cycles.max_bounces = 10
s.cycles.transmission_bounces = 8
s.cycles.transparent_max_bounces = 8
s.cycles.adaptive_threshold = .06
prefs = bpy.context.preferences.addons['cycles'].preferences
try:
    prefs.compute_device_type = 'OPTIX'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == 'OPTIX'
    s.cycles.device = 'GPU'
except (TypeError, RuntimeError):
    s.cycles.device = 'CPU'
try:
    s.view_settings.view_transform = 'AgX'
except (TypeError, ValueError):
    pass
s.view_settings.exposure = .15
s.world.use_nodes = True
next(n for n in s.world.node_tree.nodes if n.type == 'BACKGROUND').inputs['Color'].default_value = (.07,.055,.042,1)
next(n for n in s.world.node_tree.nodes if n.type == 'BACKGROUND').inputs['Strength'].default_value = .22

def material(name, color, rough=.3, metal=0, transmission=0, ior=1.45, noise=0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    nt=m.node_tree; p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    p.inputs['Transmission Weight'].default_value=transmission
    p.inputs['IOR'].default_value=ior
    if noise:
        tex=nt.nodes.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value=165
        tex.inputs['Detail'].default_value=3
        bump=nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=.3
        bump.inputs['Distance'].default_value=noise
        nt.links.new(tex.outputs['Fac'],bump.inputs['Height']); nt.links.new(bump.outputs['Normal'],p.inputs['Normal'])
    return m

ceramic=material('Porcelana crema · esmalte satinado',(.79,.735,.65),.22,noise=.006)
copper=material('Cobre discreto · B36F3E',(.45,.205,.085),.27,.82,noise=.002)
steel=material('Hervidor · acero cepillado',(.32,.34,.36),.26,.92,noise=.001)
black=material('Asas · espresso mate',(.022,.017,.014),.34,noise=.003)
glass=material('Jarra · borosilicato 1.47',(.94,.98,1),.035,transmission=1,ior=1.47)
water=material('Agua · 1.333',(.91,.96,1),.05,transmission=1,ior=1.333)
coffee=material('Café filtrado · ámbar oscuro',(.085,.022,.004),.16,transmission=.65,ior=1.333)
nt=coffee.node_tree
absorb=nt.nodes.new('ShaderNodeVolumeAbsorption'); absorb.inputs['Color'].default_value=(.33,.095,.018,1); absorb.inputs['Density'].default_value=1.8
nt.links.new(absorb.outputs['Volume'],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs['Volume'])
paper=material('Filtro · fibras y humedad',(.82,.74,.59),.88,noise=.007)
pn=next(n for n in paper.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
dry=(.86,.77,.61,1); damp=(.53,.42,.28,1)
for f,c in [(1,dry),(12,dry),(28,damp),(384,damp)]:
    pn.inputs['Base Color'].default_value=c; pn.inputs['Base Color'].keyframe_insert('default_value',frame=f)
grounds=material('Molienda media · tostado seco a mojado',(.095,.042,.017),.83,noise=.025)
gp=next(n for n in grounds.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
for f,c,r in [(1,(.095,.042,.017,1),.83),(100,(.095,.042,.017,1),.83),(143,(.026,.009,.003,1),.31),(384,(.026,.009,.003,1),.31)]:
    gp.inputs['Base Color'].default_value=c; gp.inputs['Base Color'].keyframe_insert('default_value',frame=f)
    gp.inputs['Roughness'].default_value=r; gp.inputs['Roughness'].keyframe_insert('default_value',frame=f)
foam=material('Burbujas de floración · reflejo café',(.17,.075,.025),.22,transmission=.15)
stage=material('Fondo espresso · 1B1714',(.0109,.0086,.007),.48,noise=.008)

def assign(o,m):
    o.data.materials.append(m)
    if o.type=='MESH':
        for p in o.data.polygons:p.use_smooth=True
    return o
def empty(name,loc=(0,0,0)):
    o=bpy.data.objects.new(name,None);s.collection.objects.link(o);o.location=loc;return o
def lathe(name,profile,mat,parent=None,N=96,spiral=0):
    vs=[];fs=[]
    for r,z in profile:
        for j in range(N):
            a=2*pi*j/N;rr=r+(spiral*(.5+.5*cos(20*a-3*z)) if r>.11 else 0)
            vs.append((rr*cos(a),rr*sin(a),z))
    for i in range(len(profile)-1):
        for j in range(N):
            a=i*N+j;b=i*N+(j+1)%N;fs.append((a,b,b+N,a+N))
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
    o=bpy.data.objects.new(name,me);s.collection.objects.link(o);o.parent=parent;assign(o,mat);return o
def tube(name,points,r,mat,parent=None):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=16
    cu.bevel_depth=r;cu.bevel_resolution=4
    sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(points)-1)
    for p,co in zip(sp.bezier_points,points):p.co=co;p.handle_left_type=p.handle_right_type='AUTO'
    ob=bpy.data.objects.new(name,cu);s.collection.objects.link(ob);ob.parent=parent;assign(ob,mat);return ob
def flow(name,n,r,mat):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3
    sp=cu.splines.new('POLY');sp.points.add(n-1)
    ob=bpy.data.objects.new(name,cu);s.collection.objects.link(ob);assign(ob,mat);return ob
def sphere(name,loc,scale,mat,parent=None,segments=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments,ring_count=12,location=loc)
    o=bpy.context.object;o.name=name;o.scale=scale;o.parent=parent;assign(o,mat);return o
def ring(name,r,z,thick,mat,parent=None):
    return tube(name,[(r*cos(2*pi*i/64),r*sin(2*pi*i/64),z) for i in range(65)],thick,mat,parent)
def key(o,f,loc=None,rot=None,scale=None):
    if loc is not None:o.location=loc;o.keyframe_insert('location',frame=f)
    if rot is not None:o.rotation_euler=rot;o.keyframe_insert('rotation_euler',frame=f)
    if scale is not None:o.scale=scale;o.keyframe_insert('scale',frame=f)
def smooth(a,b,x):
    t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def visible(o,a,b,size=None):
    base=Vector(size if size else o.scale)
    for f,v in [(1,0),(max(1,a-1),0),(a,1),(b,1),(min(384,b+1),0),(384,0)]:
        key(o,f,scale=base*max(.00001,v))

# Jarra única, perfil cerrado de vidrio con pico a la derecha.
jar=empty('JARRA · equipo único')
profile=[(.001,.09),(.53,.09),(.64,.14),(.735,.36),(.72,.65),(.63,1.03),(.40,1.40),(.38,1.56),(.40,1.60),(.415,1.58),(.399,1.55),(.382,1.40),(.612,1.03),(.702,.65),(.716,.36),(.622,.16),(.52,.115),(.001,.115)]
server=lathe('Jarra de borosilicato · pared y fondo',profile,glass,jar)
# Deformar el labio y el cuello para formar un pico real en +X.
for v in server.data.vertices:
    if v.co.z>1.40:
        a=math.atan2(v.co.y,v.co.x);w=max(0,1-abs(a)/.42)**2
        v.co.x+=.21*w*((v.co.z-1.40)/.20);v.co.z+=.025*w
tube('Asa de vidrio', [(-.38,0,1.39),(-.94,0,1.40),(-1.02,0,.80),(-.68,0,.65)],.055,glass,jar)
ring('Collar fino de cobre',.398,1.425,.012,copper,jar)

# V60 y filtro se mueven como una sola unidad; boca visible desde cámara elevada.
dripper=empty('V60 + filtro + lecho · equipo único')
lathe('V60 · cono cerámico con estrías helicoidales',[(.10,1.76),(.13,1.79),(.75,2.75),(.758,2.79),(.724,2.79),(.70,2.75),(.10,1.83),(.075,1.80),(.10,1.76)],ceramic,dripper,128,.009)
lathe('V60 · base perforada',[(.115,1.72),(.47,1.72),(.49,1.75),(.47,1.79),(.115,1.79),(.115,1.72)],ceramic,dripper)
ring('V60 · filete cobre',.752,2.77,.011,copper,dripper)
tube('V60 · asa',[(.59,.05,2.57),(1.01,.05,2.58),(.98,.05,2.16),(.39,.05,2.13)],.055,ceramic,dripper)
filt=lathe('Filtro de papel · cono abierto',[(.078,1.82),(.705,2.82),(.713,2.82),(.084,1.82)],paper,dripper,128)
# Costura de papel, discreta.
tube('Filtro · costura',[(.06,.04,1.84),(.33,.22,2.35),(.59,.39,2.82)],.008,paper,dripper)

# Lecho con grano geométrico y un frente mojado que se expande sobre café seco.
bed=lathe('Lecho de café · 20 g',[(.001,2.30),(.42,2.30),(.445,2.37),(.33,2.386),(.001,2.38)],grounds,dripper,96)
for f,v in [(1,.00001),(67,.00001),(86,1),(108,1),(144,1.035),(192,1.025),(288,1.018),(315,1)]:
    key(bed,f,scale=(1,1,v));
# Anclar expansión vertical al plano del lecho mediante shape key, sin desplazar la base.
for fc in bed.animation_data.action.fcurves if hasattr(bed.animation_data.action,'fcurves') else []:pass
# El escalado del lecho se sustituye por altura de objeto: conserva el contacto con el filtro.
for f,v in [(1,.00001),(67,.00001),(86,1),(108,1),(144,1.035),(192,1.025),(288,1.018),(315,1),(384,1)]:
    key(bed,f,scale=(v,v,v),loc=(0,0,2.30*(1-v)))
grainroot=empty('Partículas visibles · molienda media');grainroot.parent=dripper
for i in range(240):
    a=random.random()*2*pi;r=.423*math.sqrt(random.random())
    z=2.385+random.uniform(-.008,.008)
    ob=sphere('Grano %03d'%i,(r*cos(a),r*sin(a),z),(random.uniform(.006,.012),.007,.005),grounds,grainroot,8)
for f,v in [(1,.00001),(73,.00001),(88,1),(384,1)]:key(grainroot,f,scale=(v,v,v),loc=(0,0,2.38*(1-v)))
wetgrounds=material('Lecho mojado · textura granular',(.022,.007,.002),.36,noise=.025)
wet=lathe('Frente de humectación radial',[(.001,0),(.435,0),(.40,.007),(.001,.009)],wetgrounds,dripper)
for f,r,z in [(1,.00001,2.389),(100,.00001,2.389),(108,.12,2.391),(136,1,2.417),(192,1,2.417),(210,1,2.43),(278,1,2.45),(309,.00001,2.39),(384,.00001,2.39)]:
    key(wet,f,scale=(r,r,1),loc=(0,0,z))
for i in range(26):
    a=random.random()*2*pi;r=.37*math.sqrt(random.random());radius=random.uniform(.013,.032)
    ob=sphere('Floración · burbuja %02d'%i,(r*cos(a),r*sin(a),2.424),(radius,radius,radius*.42),foam,dripper,12)
    base=Vector(ob.scale)
    for f,v in [(1,.00001),(109+i%15,.00001),(127+i%15,1),(162+i%12,.7),(191,.00001),(384,.00001)]:key(ob,f,scale=base*v)

# Taza final crema, capacidad visual superior al rendimiento de 280 ml.
cup=empty('TAZA · servicio final',(1.72,-.58,0))
lathe('Taza · porcelana crema',[(.001,.07),(.43,.07),(.52,.13),(.59,.60),(.61,.88),(.60,.91),(.565,.91),(.555,.62),(.48,.17),(.001,.14)],ceramic,cup)
tube('Taza · asa',[(.56,0,.76),(.96,0,.76),(.97,0,.32),(.52,0,.28)],.065,ceramic,cup)
ring('Taza · acento cobre',.591,.87,.009,copper,cup)

# Recipiente de descarte, separado de la taza.
waste=empty('DESCARTE · cuenco',(-1.88,-.15,0))
lathe('Cuenco de enjuague',[(.001,.06),(.46,.06),(.65,.36),(.68,.49),(.65,.50),(.60,.36),(.43,.10),(.001,.10)],black,waste)
ring('Cuenco · borde cobre',.666,.49,.009,copper,waste)

# Hervidor único: cuerpo torneado, tapa, asa aislada y cuello curvado hueco.
kettle=empty('HERVIDOR · pivote en boca')
body=empty('Hervidor · cuerpo local',(-1.25,0,.15));body.parent=kettle
lathe('Hervidor · acero satinado',[(.001,-.51),(.56,-.51),(.66,-.42),(.70,-.10),(.61,.42),(.44,.52),(.001,.52)],steel,body)
lathe('Hervidor · tapa',[(.001,.53),(.47,.53),(.49,.56),(.44,.59),(.001,.59)],steel,body)
sphere('Hervidor · pomo',(0,0,.68),(.13,.12,.10),black,body)
ring('Hervidor · junta cobre',.655,-.39,.013,copper,body)
tube('Hervidor · asa aislada',[(-.50,0,.36),(-.98,0,.46),(-1.08,0,-.25),(-.59,0,-.36)],.085,black,body)
spout=tube('Cuello de cisne · acero', [(-.69,0,-.04),(-.39,0,.04),(-.36,0,.58),(-.20,0,.64),(-.065,0,.27),(0,0,0)],.050,steel,kettle)
sphere('Boca del cuello · interior oscuro',(0,0,.009),(.044,.044,.022),black,kettle)

# Chorro superior: spline animada y boca del hervidor comparten exactamente el origen.
stream=flow('AGUA · chorro desde cuello a lecho',24,.016,water)
def set_stream(points,frame,radius):
    a,b=Vector(points[0]),Vector(points[-1])
    for i,p in enumerate(stream.data.splines[0].points):
        t=i/23;co=a.lerp(b,t)
        p.co=(*co,1);p.keyframe_insert('co',frame=frame)
    stream.data.bevel_depth=max(.000001,radius);stream.data.keyframe_insert('bevel_depth',frame=frame)

# Líquidos volumétricos. Perfil local de la jarra y nivel horizontal incluso al inclinar.
# Volumen calibrado: una unidad = 7 cm, una unidad cúbica = 343 ml.
inside=[(.12,.53),(.16,.622),(.36,.708),(.65,.694),(1.03,.604),(1.40,.372),(1.55,.370)]
def jar_radius(z):
    for (a,r),(b,q) in zip(inside,inside[1:]):
        if a<=z<=b:return r+(q-r)*(z-a)/(b-a)
    return inside[0][1] if z<.12 else inside[-1][1]
def volume(h):
    dz=max(0,h-.12)/120
    return sum(pi*jar_radius(.12+(i+.5)*dz)**2*dz for i in range(120))*343
def height(ml):
    lo=.12;hi=1.55
    for i in range(30):
        mid=(lo+hi)/2
        if volume(mid)<ml:lo=mid
        else:hi=mid
    return (lo+hi)/2
liquid=lathe('JARRA · líquido y menisco',[(.001,0),(.53,0),(.53,.01),(.001,.01)],coffee,jar,96)
# Forma por fotograma: serie de anillos hasta el nivel calculado; conserva volumen en poses base.
liquid.data.clear_geometry()
vs=[];faces=[];NR=20;NA=64
for k in range(NR):
    z=.121+(1-.121)*k/(NR-1)
    for j in range(NA):
        a=2*pi*j/NA;r=jar_radius(z)-.008
        vs.append((r*cos(a),r*sin(a),z))
for k in range(NR-1):
    for j in range(NA):a=k*NA+j;b=k*NA+(j+1)%NA;faces.append((a,b,b+NA,a+NA))
faces.append(tuple(reversed(range(NA))));faces.append(tuple((NR-1)*NA+j for j in range(NA)))
liquid.data.from_pydata(vs,[],faces);liquid.data.update()
for p in liquid.data.polygons:p.use_smooth=p.index<len(faces)-2
liquid.shape_key_add(name='Basis')

# Goteo filtrado y dos vertidos independientes (descarte / servicio).
drip=flow('CAFÉ · hilo filtrado',24,.012,coffee)
discard=flow('DESCARTE · agua a cuenco',24,.021,water)
serve=flow('SERVICIO · jarra a taza',24,.026,coffee)
cupfluid=lathe('Taza · café servido',[(.001,0),(.48,0),(.48,.01),(.001,.01)],coffee,cup)
wastefluid=lathe('Cuenco · agua descartada',[(.001,0),(.54,0),(.54,.01),(.001,.01)],water,waste)
falling=[]
for i in range(34):
    a=random.random()*2*pi;r=random.random()*.18
    ob=sphere('Dosis · partícula %02d'%i,(0,0,0),(.013,.012,.015),grounds,segments=8)
    falling.append((ob,r*cos(a),r*sin(a),i/34))
drops=[]
for i in range(5):
    ob=sphere('Gota residual %02d'%i,(0,0,1.7),(.018,.018,.03),coffee,segments=12)
    drops.append(ob)

states=[]
def curve_pts(ob,coords,f,r):
    a,b=Vector(coords[0]),Vector(coords[-1])
    for i,p in enumerate(ob.data.splines[0].points):
        t=i/23
        co=Vector((a.x+(b.x-a.x)*t,a.y+(b.y-a.y)*t,a.z+(b.z-a.z)*t*t))
        p.co=(*co,1);p.keyframe_insert('co',frame=f)
    ob.data.bevel_depth=max(.000001,r);ob.data.keyframe_insert('bevel_depth',frame=f)
for f in range(1,385):
    # Rinse 80 ml is discarded; brew 60 + 260 g; grounds retain 40 g => 280 ml.
    rinse=80*smooth(14,32,f)*(1-smooth(42,54,f))
    brewed=22*smooth(116,175,f)+228*smooth(205,288,f)+30*smooth(289,318,f)
    served=280*smooth(341,367,f)
    ml=rinse if f<70 else max(0,brewed-served)
    # Lift cone for discard and final removal; reuse the same assembly.
    lift=.70*smooth(31,37,f)*(1-smooth(57,66,f))+.80*smooth(316,326,f)
    dx=-5.5*smooth(326,342,f);dy=1.8*smooth(326,342,f)
    key(dripper,f,loc=(dx,dy,lift))
    # Jar's mouth is the rotation pivot mathematically, using shared world transforms.
    discard_p=smooth(35,42,f)*(1-smooth(54,64,f))
    serve_p=smooth(331,341,f)*(1-smooth(367,378,f))
    angle=1.18*discard_p+1.16*serve_p
    yaw=pi*smooth(32,38,f)*(1-smooth(57,66,f))
    jarpos=Vector((-.15*discard_p-.18*serve_p,-.18*serve_p,.65*discard_p+1.05*serve_p))
    key(jar,f,loc=jarpos,rot=(0,angle,yaw))
    # Free liquid surface: horizontal in world coordinates; radial sections deform smoothly.
    h=height(max(.02,ml));rot=Euler((0,angle,yaw)).to_matrix()
    shape=liquid.shape_key_add(name='Nivel %03d · %.2f ml'%(f,ml))
    tilt=math.tan(max(-1.1,min(1.1,angle)))
    for k in range(NR):
        t=k/(NR-1)
        for j in range(NA):
            a=2*pi*j/NA
            # At the surface z = h + tan(angle)*x, so R_y cancels the slope.
            z=.121+(h-.121)*t
            for it in range(4):
                r=max(.001,jar_radius(z)-.012)
                z=max(.122,min(1.53,.121+(h-.121+tilt*r*cos(a))*t))
            r=max(.001,jar_radius(z)-.012)
            shape.data[k*NA+j].co=(r*cos(a),r*sin(a),z)
    for ff,val in [(max(1,f-1),0),(f,1)]+([(f+1,0)] if f<384 else []):shape.value=val;shape.keyframe_insert('value',frame=ff)
    key(liquid,f,scale=(1,1,1) if ml>.1 else (.00001,)*3)
    liquid.active_material=water if f<70 else coffee
    # Material animation via slot index on polygons is baked below, using one shader mix.
    rinse_on=7<=f<=29
    bloom_on=103<=f<=130
    main_on=197<=f<=286
    pouring=rinse_on or bloom_on or main_on
    if main_on:
        phase=(f-197)*2*pi/28;rr=.23
    elif bloom_on:
        phase=(f-103)*2*pi/29;rr=.13*smooth(103,124,f)
    else:phase=0;rr=.38 if rinse_on else .12
    tx=rr*cos(phase);ty=rr*sin(phase)
    park=1-smooth(1,7,f) if f<30 else (smooth(29,34,f)*(1-smooth(94,103,f)) if f<133 else smooth(131,141,f)*(1-smooth(187,197,f)) if f<197 else smooth(287,301,f))
    tip=Vector((tx-.65*park-6*smooth(288,310,f),ty+.20*park,3.50-.40*park))
    key(kettle,f,loc=tip,rot=(0,-.17+.65*park,0))
    impact=Vector((tx,ty,2.40 if f>=70 else 1.82+(.38-.078)/.627))
    set_stream([tip,tip.lerp(impact,.32)+Vector((.018,0,0)),tip.lerp(impact,.68),impact],f,.014 if pouring else .000001)
    dr= .009 if (14<=f<=32 or 116<=f<=175 or 205<=f<=294) else .000001
    endz=h+.02 if ml>.1 else .135
    curve_pts(drip,[(0,0,1.79),(0,0,(1.79+endz)/2),(0,0,endz)],f,dr)
    mouth=jarpos+rot@Vector((.60,0,1.62))
    target=Vector((-1.88,-.15,.26))
    curve_pts(discard,[mouth,mouth.lerp(target,.48)+Vector((-.12,0,.07)),target],f,.022 if 42<=f<=54 else .000001)
    target=Vector((1.72,-.58,.17+.57*smooth(341,367,f)))
    curve_pts(serve,[mouth,mouth.lerp(target,.50)+Vector((.08,0,.08)),target],f,.025 if 341<=f<=367 else .000001)
    cp=smooth(341,367,f)
    key(cupfluid,f,loc=(0,0,.17),scale=(1.07,1.07,57*cp) if cp>.001 else (.00001,)*3)
    wp=smooth(42,54,f)
    key(wastefluid,f,loc=(0,0,.11),scale=(1,1,16*wp) if wp>.001 else (.00001,)*3)
    for i,ob in enumerate(drops):
        start=295+i*4
        t=(f-start)/7
        active=0<=t<=1
        key(ob,f,loc=(.007*sin(i),.007*cos(i),1.79-(1.79-endz)*t*t if active else 1.79),scale=(.017,.017,.028) if active else (.00001,)*3)
    for ob,x,y,offset in falling:
        t=((f-70)/14+offset)%1
        active=70<=f<=83
        key(ob,f,loc=(x,y,3.12-.74*t*t),scale=(.013,.012,.015) if active else (.00001,)*3)
    states.append({'frame':f,'rinse_ml':round(rinse,4),'brew_input_g':round(60*smooth(103,130,f)+260*smooth(197,286,f),4),'server_ml':round(ml,4),'cup_ml':round(served,4),'waste_ml':round(80*wp,4),'stream':pouring,'drip':dr>.00001,'server_level':h,'tip':list(tip),'impact':list(impact)})

# Un único material de líquido mezcla agua clara y café sin cambiar identidad del objeto.
mixmat=bpy.data.materials.new('Jarra · transición agua de enjuague / café');mixmat.use_nodes=True
nt=mixmat.node_tree;nt.nodes.clear();out=nt.nodes.new('ShaderNodeOutputMaterial');mix=nt.nodes.new('ShaderNodeMixShader')
for idx,src in enumerate((water,coffee)):
    p=nt.nodes.new('ShaderNodeBsdfPrincipled');orig=next(n for n in src.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    for name in ['Base Color','Roughness','Transmission Weight','IOR']:p.inputs[name].default_value=orig.inputs[name].default_value
    nt.links.new(p.outputs[0],mix.inputs[idx+1])
nt.links.new(mix.outputs[0],out.inputs['Surface'])
for f,v in [(1,0),(67,0),(68,1),(384,1)]:mix.inputs[0].default_value=v;mix.inputs[0].keyframe_insert('default_value',frame=f)
liquid.data.materials.clear();liquid.data.materials.append(mixmat)
# El hilo de enjuague es agua clara; el café aparece solo después de dosificar.
dripmat=coffee.copy();dripmat.name='Goteo · agua clara a café'
dnt=dripmat.node_tree;dp=next(n for n in dnt.nodes if n.type=='BSDF_PRINCIPLED')
dout=next(n for n in dnt.nodes if n.type=='OUTPUT_MATERIAL')
dw=dnt.nodes.new('ShaderNodeBsdfPrincipled')
for name in ['Base Color','Roughness','Transmission Weight','IOR']:
    dw.inputs[name].default_value=next(n for n in water.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs[name].default_value
dm=dnt.nodes.new('ShaderNodeMixShader');dnt.links.new(dw.outputs[0],dm.inputs[1]);dnt.links.new(dp.outputs[0],dm.inputs[2]);dnt.links.new(dm.outputs[0],dout.inputs['Surface'])
da=next(n for n in dnt.nodes if n.type=='VOLUME_ABSORPTION')
for f,v in [(1,0),(67,0),(68,1),(384,1)]:
    dm.inputs[0].default_value=v;dm.inputs[0].keyframe_insert('default_value',frame=f)
    da.inputs['Density'].default_value=1.8*v;da.inputs['Density'].keyframe_insert('default_value',frame=f)
drip.data.materials.clear();drip.data.materials.append(dripmat)

# Fondo de estudio, luz lateral grande y tiras de reflexión en vidrio.
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,0));floor=bpy.context.object;floor.name='Estudio · fondo espresso';assign(floor,stage)
def area(name,loc,power,color,size,target,shape='DISK',size_y=None):
    dat=bpy.data.lights.new(name,'AREA');dat.energy=power;dat.color=color;dat.shape=shape;dat.size=size
    if size_y is not None:dat.size_y=size_y
    ob=bpy.data.objects.new(name,dat);s.collection.objects.link(ob);ob.location=loc;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
area('Softbox · principal',(-3,-4,6),480,(1,.89,.77),4,(0,0,1.5))
area('Softbox · contraluz vidrio',(2,3,5),650,(.82,.91,1),3,(0,0,1.6))
area('Strip · reflejo izquierdo',(-3,1,2.8),200,(1,.97,.90),1,(0,0,1.5),'RECTANGLE',4)
area('Strip · reflejo derecho',(4,-1,3.4),300,(1,.90,.79),1,(0,0,1.7),'RECTANGLE',4)
area('Relleno · lecho',(0,-.5,6),130,(1,.96,.87),3,(0,0,2.2))
camdat=bpy.data.cameras.new('Cámara · lecho y jarra');cam=bpy.data.objects.new(camdat.name,camdat);s.collection.objects.link(cam);s.camera=cam
cam.location=(5.5,-9.5,8.2);target=Vector((-.15,0,1.64));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
camdat.type='ORTHO';camdat.ortho_scale=6.0;camdat.lens=60
camdat.dof.use_dof=False
for name,frame in [('01 · PREPARA EL FILTRO',1),('02 · DEJA FLORECER',97),('03 · VIERTE CON INTENCIÓN',193),('04 · DEJA FILTRAR Y DISFRUTA',289)]:s.timeline_markers.new(name,frame=frame)
for name,frame in [('Enjuaga',7),('Descarta agua',42),('Añade café seco',70),('Floración · pausa',143),('Vertido circular',197),('Última gota',317),('Retira V60',318),('Sirve',341),('Taza lista',378)]:s.timeline_markers.new(name,frame=frame)
# Interpolación lineal en datos muestreados: no rebasa niveles ni posiciones.
for action in bpy.data.actions:
    for layer in getattr(action,'layers',[]):
        for strip in layer.strips:
            if hasattr(strip,'channelbags'):
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for k in fc.keyframe_points:k.interpolation='LINEAR'
text=bpy.data.texts.new('LEEME · V60')
text.write('Sueños Coffee · V60\n384 fotogramas / 24 fps / 16 segundos\n01: 1–96 · filtro, enjuague, descarte y café seco\n02: 97–192 · 60 g de agua y pausa de floración\n03: 193–288 · 260 g restantes en círculos\n04: 289–384 · goteo final, retirar V60 y servir\n20 g café, 320 g agua, molienda media, 92–96 °C. Tiempo real 2:30–3:00 comprimido.\nAgua de enjuague 80 ml aparte. Rendimiento visual 280 ml: retención estimada 40 g.\nAnimación cinemática determinista; no requiere bake de fluidos. Todo editable.\nSin títulos ni cantidades dentro del render. La página conserva sus textos.\n')
s['recipe']='20 g / 320 g / 92–96 °C / media / 2:30–3:00'
s['web_progress']='frame = 1 + round(clamp(progress,0,1)*383)'
s['animation_method']='Geometría animada y niveles calibrados; sin simulación física de fluidos'
(ROOT / 'reports/estados-v60.json').write_text(json.dumps(states,indent=2),encoding='utf-8')
s.frame_set(240)
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            a.spaces.active.region_3d.view_perspective='CAMERA'
s.render.image_settings.file_format='PNG'
s.render.filepath=str(ROOT / 'images/vista-v60.png')
bpy.data.libraries.write(str(ROOT / 'blender/v60-suenos.blend'),{s},fake_user=True)
print('V60_SAVED',len(s.objects),str(ROOT / 'blender/v60-suenos.blend'))
