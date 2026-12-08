"""Segunda pasada aprobada de realismo. Aplicar una vez a la escena V60 existente.
Conserva cámara, cuatro tramos, receta e identidad del equipo. No modifica el sitio.
"""
import bpy,math,random,json,numpy as np
from pathlib import Path
from mathutils import Vector,Euler
from math import sin,cos,pi
OUT=Path(r'C:\Users\norma\OneDrive\Documentos\Norman\SueniosCoffee\videos\v60')
s=bpy.context.scene
assert s.name.startswith('SUEÑOS'), 'Seleccionar la escena V60'
assert s.get('realism_version',1)<2, 'Esta pasada ya está aplicada'
rng=random.Random(702)
states=json.loads((OUT/'estados-v60.json').read_text(encoding='utf-8'))
jar=s.objects['JARRA · equipo único'];dripper=s.objects['V60 + filtro + lecho · equipo único']
cup=s.objects['TAZA · servicio final'];waste=s.objects['DESCARTE · cuenco']
kettle=s.objects['HERVIDOR · pivote en boca'];bed=s.objects['Lecho de café · 20 g']
wet=s.objects['Frente de humectación radial'];grainroot=s.objects['Partículas visibles · molienda media']
filt=s.objects['Filtro de papel · cono abierto']
liquid=s.objects['JARRA · líquido y menisco'];cupfluid=s.objects['Taza · café servido'];wastefluid=s.objects['Cuenco · agua descartada']
stream=s.objects['AGUA · chorro desde cuello a lecho'];drip=s.objects['CAFÉ · hilo filtrado']
discard=s.objects['DESCARTE · agua a cuenco'];serve=s.objects['SERVICIO · jarra a taza']
def ez(a,b,f):
    t=max(0,min(1,(f-a)/(b-a)));return t*t*(3-2*t)
def key(o,f,loc=None,rot=None,scale=None):
    if loc is not None:o.location=loc;o.keyframe_insert('location',frame=f)
    if rot is not None:o.rotation_euler=rot;o.keyframe_insert('rotation_euler',frame=f)
    if scale is not None:o.scale=scale;o.keyframe_insert('scale',frame=f)
def principled(m):return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def material(name,color,rough=.4,metal=0,trans=0,ior=1.45):
    m=bpy.data.materials.new(name);m.use_nodes=True;p=principled(m)
    for k,v in [('Base Color',(*color,1)),('Roughness',rough),('Metallic',metal),('Transmission Weight',trans),('IOR',ior)]:p.inputs[k].default_value=v
    return m
def meshobj(name,verts,faces,mat,parent=None):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    o=bpy.data.objects.new(name,me);s.collection.objects.link(o);o.parent=parent;o.data.materials.append(mat)
    return o
def datareplace(o,verts,faces):
    mats=list(o.data.materials)
    if o.data.shape_keys:o.shape_key_clear()
    me=bpy.data.meshes.new(o.name+' · geometría realista');me.from_pydata(verts,[],faces);me.update();o.data=me
    for m in mats:me.materials.append(m)
    for p in me.polygons:p.use_smooth=True
def noise_shader(m,dark,light,rough=.65,bump=.006,scale=170):
    nt=m.node_tree;nt.nodes.clear();out=nt.nodes.new('ShaderNodeOutputMaterial');p=nt.nodes.new('ShaderNodeBsdfPrincipled');nt.links.new(p.outputs[0],out.inputs['Surface'])
    n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=4;n.inputs['Roughness'].default_value=.75
    ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.2;ramp.color_ramp.elements[0].color=(*dark,1);ramp.color_ramp.elements[1].position=.8;ramp.color_ramp.elements[1].color=(*light,1)
    nt.links.new(n.outputs['Fac'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],p.inputs['Base Color'])
    b=nt.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.55;b.inputs['Distance'].default_value=bump;nt.links.new(n.outputs['Fac'],b.inputs['Height']);nt.links.new(b.outputs[0],p.inputs['Normal'])
    p.inputs['Roughness'].default_value=rough
    return p,n

# Acero cepillado, porcelana con esmalte fino y vidrio con reflejos de estudio suaves.
steel=s.objects['Hervidor · acero satinado'].data.materials[0]
sp=principled(steel);sp.inputs['Roughness'].default_value=.34;sp.inputs['Metallic'].default_value=1;sp.inputs['Base Color'].default_value=(.25,.27,.29,1)
for inp in sp.inputs:
    if 'Anisotropic' in inp.name and 'Rotation' not in inp.name:inp.default_value=.38
nt=steel.node_tree
tc=nt.nodes.new('ShaderNodeTexCoord');wave=nt.nodes.new('ShaderNodeTexWave')
wave.inputs['Scale'].default_value=420;wave.inputs['Distortion'].default_value=3
nt.links.new(tc.outputs['Generated'],wave.inputs['Vector'])
br=nt.nodes.new('ShaderNodeBump');br.inputs['Strength'].default_value=.22;br.inputs['Distance'].default_value=.0007;nt.links.new(wave.outputs['Color'],br.inputs['Height']);nt.links.new(br.outputs[0],sp.inputs['Normal'])
ceramic=s.objects['Taza · porcelana crema'].data.materials[0];cp=principled(ceramic)
cp.inputs['Roughness'].default_value=.28;cp.inputs['Coat Weight'].default_value=.18;cp.inputs['Coat Roughness'].default_value=.23
for n in ceramic.node_tree.nodes:
    if n.type=='BUMP':n.inputs['Distance'].default_value=.0005;n.inputs['Strength'].default_value=.15
glass=s.objects['Jarra de borosilicato · pared y fondo'].data.materials[0];principled(glass).inputs['Roughness'].default_value=.045
for o in s.objects:
    if o.type!='LIGHT':continue
    if o.name.startswith('Softbox · principal'):o.data.energy=420;o.data.size=5.2
    elif o.name.startswith('Softbox · contraluz'):o.data.energy=380;o.data.size=4
    elif o.name.startswith('Strip · reflejo izquierdo'):o.data.energy=85;o.data.size=1.5;o.data.size_y=4.5
    elif o.name.startswith('Strip · reflejo derecho'):o.data.energy=120;o.data.size=1.4;o.data.size_y=4.5
    elif o.name.startswith('Relleno · lecho'):o.data.energy=150;o.data.size=3.8
principled(s.objects['Estudio · fondo espresso'].data.materials[0]).inputs['Roughness'].default_value=.58

# Filtro fino: pliegues menores y borde de papel irregular, sin aspecto de cerámica.
verts=[];faces=[];N=128;rows=25
for layer in [0,1]:
    for k in range(rows):
        t=k/(rows-1);z=1.82+t
        for j in range(N):
            a=2*pi*j/N
            fold=.005*t*sin(7*a+.7)+.002*t*sin(17*a+1.1)
            r=.078+.627*t+layer*.005+fold
            rim=.005*(t**8)*(sin(a*9+1.2)+.45*sin(a*23))
            verts.append((r*cos(a),r*sin(a),z+rim))
for layer in [0,1]:
    off=layer*rows*N
    for k in range(rows-1):
        for j in range(N):
            a=off+k*N+j;b=off+k*N+(j+1)%N;face=(a,b,b+N,a+N)
            faces.append(face if layer else tuple(reversed(face)))
for j in range(N):
    a=(rows-1)*N+j;b=(rows-1)*N+(j+1)%N;faces.append((a,b,b+rows*N,a+rows*N))
datareplace(filt,verts,faces)
paper=material('Papel real · fibras y humedad progresiva',(.7,.61,.47),.86)
nt=paper.node_tree;p=principled(paper);tc=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(tc.outputs['Generated'],sep.inputs[0])
vec=nt.nodes.new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.inputs[1].default_value=(180,180,1300);nt.links.new(tc.outputs['Generated'],vec.inputs[0])
fiber=nt.nodes.new('ShaderNodeTexNoise');fiber.inputs['Scale'].default_value=1;fiber.inputs['Detail'].default_value=2;nt.links.new(vec.outputs[0],fiber.inputs[0])
bum=nt.nodes.new('ShaderNodeBump');bum.inputs['Strength'].default_value=.18;bum.inputs['Distance'].default_value=.0012;nt.links.new(fiber.outputs['Fac'],bum.inputs['Height']);nt.links.new(bum.outputs[0],p.inputs['Normal'])
wetvalue=nt.nodes.new('ShaderNodeValue');wetvalue.label='Frente de humedad desde el fondo'
for f,v in [(1,-.2),(8,-.2),(30,1.2),(384,1.2)]:wetvalue.outputs[0].default_value=v;wetvalue.outputs[0].keyframe_insert('default_value',frame=f)
sub=nt.nodes.new('ShaderNodeMath');sub.operation='SUBTRACT';nt.links.new(wetvalue.outputs[0],sub.inputs[0]);nt.links.new(sep.outputs['Z'],sub.inputs[1])
mask=nt.nodes.new('ShaderNodeMapRange');mask.inputs['From Min'].default_value=-.12;mask.inputs['From Max'].default_value=.12;nt.links.new(sub.outputs[0],mask.inputs['Value'])
col=nt.nodes.new('ShaderNodeMixRGB');col.inputs[1].default_value=(.70,.61,.47,1);col.inputs[2].default_value=(.39,.30,.19,1);nt.links.new(mask.outputs[0],col.inputs[0]);nt.links.new(col.outputs[0],p.inputs['Base Color'])
filt.data.materials.clear();filt.data.materials.append(paper)

# Molienda irregular y relieve real: reemplazar las esferas uniformes por fragmentos.
groundmat=material('Café · partículas tostadas',(.04,.016,.004),.78)
gp,gn=noise_shader(groundmat,(.014,.005,.0015),(.065,.027,.008),.78,.009,185)
for f,v in [(1,.78),(100,.78),(145,.46),(384,.46)]:gp.inputs['Roughness'].default_value=v;gp.inputs['Roughness'].keyframe_insert('default_value',frame=f)
bed.data.materials.clear();bed.data.materials.append(groundmat)
for o in s.objects:
    if o.name.startswith('Grano '):o.hide_render=True
verts=[];faces=[]
for i in range(1500):
    a=rng.random()*2*pi;r=.425*math.sqrt(rng.random());x=r*cos(a);y=r*sin(a)
    z=2.389+.007*sin(33*x+11*y)+.004*cos(49*y-5*x)+rng.uniform(-.003,.003)
    rx=rng.uniform(.005,.011);ry=rx*rng.uniform(.65,1.3);rz=rx*rng.uniform(.3,.8);phase=rng.random()*pi
    base=len(verts)
    for j in range(5):
        b=phase+j*2*pi/5;verts.append((x+rx*cos(b),y+ry*sin(b),z+rng.uniform(-.002,.002)))
    verts.extend([(x+rx*.15,y,z+rz),(x-rx*.1,y,z-rz*.35)])
    for j in range(5):faces.append((base+j,base+(j+1)%5,base+5));faces.append((base+(j+1)%5,base+j,base+6))
grains=meshobj('Molienda · 1500 fragmentos irregulares',verts,faces,groundmat,grainroot)
wetmat=material('Café mojado · poros y película fina',(.018,.006,.0018),.40)
wp,wn=noise_shader(wetmat,(.005,.0015,.0004),(.027,.009,.0025),.42,.009,190)
wp.inputs['Coat Roughness'].default_value=.13
for f,v in [(1,.18),(140,.28),(197,.3),(220,.58),(286,.58),(315,.14),(384,.14)]:wp.inputs['Coat Weight'].default_value=v;wp.inputs['Coat Weight'].keyframe_insert('default_value',frame=f)
wet.data.materials.clear();wet.data.materials.append(wetmat)
# Superficie densa: poros, menisco del lecho y ondas pequeñas de impacto.
wv=[(0,0,.002)];wf=[];RN=18;AN=96
for k in range(1,RN+1):
    r=.435*k/RN
    for j in range(AN):
        a=2*pi*j/AN;x=r*cos(a);y=r*sin(a)
        z=.004*sin(31*x+17*y)*cos(39*y-13*x)+.002*sin(81*x+7*y)
        wv.append((x,y,z))
for j in range(AN):wf.append((0,1+j,1+(j+1)%AN))
for k in range(RN-1):
    for j in range(AN):
        a=1+k*AN+j;b=1+k*AN+(j+1)%AN;wf.append((a,b,b+AN,a+AN))
datareplace(wet,wv,wf);wet.shape_key_add(name='Base · relieve de molienda')
wbase=np.array(wv,dtype=np.float32)
for f in range(1,385):
    st=states[f-1];xy=np.array(st['impact'][:2]);dist=np.sqrt(((wbase[:,:2]-xy)**2).sum(axis=1))
    amp=.004 if st['stream'] and f>=103 else .001
    arr=wbase.copy();arr[:,2]+=amp*np.sin(dist*72-f*.8)*np.exp(-dist*5)
    sh=wet.shape_key_add(name='Ondas %03d'%f);sh.data.foreach_set('co',arr.ravel())
    for ff,v in [(max(1,f-1),0),(f,1)]+([(f+1,0)] if f<384 else []):sh.value=v;sh.keyframe_insert('value',frame=ff)

# CO2: cúpulas pequeñas, tamaños variados y estallidos escalonados.
bubmat=material('CO2 · película de café',(.07,.045,.025),.22,trans=.20,ior=1.333)
bubbles=[o for o in s.objects if o.name.startswith('Floración · burbuja ')]
bubbleinfo=[]
for i,o in enumerate(bubbles):
    o.data.materials.clear();o.data.materials.append(bubmat)
    r=.012+.022*((i*13)%23)/22
    birth=114+int(math.hypot(o.location.x,o.location.y)/.37*15)+i%4;peak=birth+8;death=160+(i*7)%28
    bubbleinfo.append((o,r,birth,peak,death))

# Líquidos transparentes con absorción cálida: el grosor determina el tono del café.
water=stream.data.materials[0]
coffeemat=material('Bebida · ámbar por absorción',(.28,.10,.025),.07,trans=1,ior=1.333)
nt=coffeemat.node_tree;va=nt.nodes.new('ShaderNodeVolumeAbsorption');va.inputs['Color'].default_value=(.31,.09,.018,1);va.inputs['Density'].default_value=3.2;nt.links.new(va.outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs['Volume'])
dynamic=coffeemat.copy();dynamic.name='Enjuague claro / bebida ámbar'
nt=dynamic.node_tree;dc=principled(dynamic);do=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL');dw=nt.nodes.new('ShaderNodeBsdfPrincipled');src=principled(water)
for name in ['Base Color','Roughness','Transmission Weight','IOR']:dw.inputs[name].default_value=src.inputs[name].default_value
mix=nt.nodes.new('ShaderNodeMixShader');nt.links.new(dw.outputs[0],mix.inputs[1]);nt.links.new(dc.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],do.inputs['Surface']);da=next(n for n in nt.nodes if n.type=='VOLUME_ABSORPTION')
for f,v in [(1,0),(67,0),(68,1),(384,1)]:
    mix.inputs[0].default_value=v;mix.inputs[0].keyframe_insert('default_value',frame=f);da.inputs['Density'].default_value=3.2*v;da.inputs['Density'].keyframe_insert('default_value',frame=f)
for o,m in [(liquid,dynamic),(drip,dynamic),(serve,coffeemat),(cupfluid,coffeemat),(wastefluid,water)]:o.data.materials.clear();o.data.materials.append(m)
for o in s.objects:
    if o.name.startswith('Gota residual'):o.data.materials.clear();o.data.materials.append(coffeemat)

# Volumen recortado por una superficie horizontal: malla esférica de topología fija.
# Mantiene el volumen al inclinar la jarra; no requiere caché ni simulación externa.
dirs=[(0,0,1)];sf=[];LAT=40;LON=80
for k in range(1,LAT+1):
    mu=cos(pi*k/(LAT+1));mu=math.copysign(abs(mu)**2.8,mu);a=math.acos(mu)
    for j in range(LON):
        b=2*pi*j/LON;dirs.append((sin(a)*cos(b),sin(a)*sin(b),cos(a)))
bottom=len(dirs);dirs.append((0,0,-1))
for j in range(LON):sf.append((0,1+j,1+(j+1)%LON))
for k in range(LAT-1):
    for j in range(LON):
        a=1+k*LON+j;b=1+k*LON+(j+1)%LON;sf.extend([(a,a+LON,b),(b,a+LON,b+LON)])
for j in range(LON):sf.append((bottom,1+(LAT-1)*LON+(j+1)%LON,1+(LAT-1)*LON+j))
D=np.array(dirs,dtype=np.float64)
TRI=np.array(sf,dtype=np.int32)
class FillModel:
    def __init__(self,profile,scale=1):
        self.z=np.array([x[0] for x in profile]);self.r=np.array([x[1] for x in profile]);self.scale=scale
        self.lo=self.z[0];self.hi=self.z[-1];self.Z=np.linspace(self.lo,self.hi,257);self.R=np.interp(self.Z,self.z,self.r)
        self.dz=(self.hi-self.lo)/256;self.Z=(self.Z[:-1]+self.Z[1:])/2;self.R=np.interp(self.Z,self.z,self.r)
    def properties(self,c,n):
        xy=math.hypot(n[0],n[1]);nz=n[2]
        if xy<1e-8:
            A=np.where(nz*self.Z<=c,pi*self.R**2,0);mx=np.zeros_like(A)
        else:
            cut=(c-nz*self.Z)/xy;q=np.clip(cut/self.R,-1,1)
            A=self.R**2*(np.arcsin(q)+pi/2)+cut*np.sqrt(np.maximum(0,self.R**2-cut**2))
            A=np.where(cut>=self.R,pi*self.R**2,np.where(cut<=-self.R,0,A))
            mx=-2/3*np.maximum(0,self.R**2-cut**2)**1.5
        total=max(1e-10,float(A.sum()));cent=np.array([0.,0.,float((A*self.Z).sum()/total)])
        if xy>1e-8:cent[:2]=np.array(n[:2])/xy*float(mx.sum()/total)
        return total*self.dz*343*self.scale**3,cent
    def surface(self,ml,rot,f,activity=0):
        n=np.array(rot.transposed()@Vector((0,0,1)),dtype=np.float64);target=max(.03,ml)
        low=-2.;high=2.
        # Interpolación de área para superficies verticales: integración de resolución fina.
        for _ in range(27):
            c=(low+high)/2;v,cent=self.properties(c,n)
            if v<target:low=c
            else:high=c
        c=(low+high)/2;v,cent=self.properties(c,n)
        # Usar altura analítica en posición vertical para evitar escalones de integración.
        if abs(n[2]-1)<1e-6:
            cum=np.cumsum(pi*self.R**2)*self.dz*343*self.scale**3
            h=float(np.interp(target,cum,self.Z+self.dz/2));c=h
            zs=np.linspace(self.lo,h,129);rs=np.interp(zs,self.z,self.r)
            weights=pi*rs**2;cent=np.array([0.,0.,np.trapezoid(zs*weights,zs)/max(1e-9,np.trapezoid(weights,zs))])
        u=np.cross(np.array([0.,1.,0.]),n);u/=np.linalg.norm(u);basis_v=np.cross(n,u)
        rays=D@np.column_stack((u,basis_v,n)).T
        def trace(plane):
            lo=np.zeros(len(D));hi=np.full(len(D),3.)
            for _ in range(26):
                mid=(lo+hi)/2;P=cent+rays*mid[:,None];r=np.interp(P[:,2],self.z,self.r)
                inside=(P[:,2]>=self.lo)&(P[:,2]<=self.hi)&((P[:,:2]**2).sum(axis=1)<=r*r)&(P@n<=plane)
                lo=np.where(inside,mid,lo);hi=np.where(inside,hi,mid)
            P=cent+rays*lo[:,None];cap=np.abs(P@n-plane)<.0002
            radial=np.sqrt((P[:,:2]**2).sum(axis=1));wall=np.interp(P[:,2],self.z,self.r)-radial
            edge=.003*np.exp(-np.maximum(0,wall)*90)
            wave=activity*.005*np.sin(radial*48-f*.85)*np.exp(-radial*3)
            P[cap]+=n[None,:]*(edge[cap]+wave[cap])[:,None]
            return P
        # Corregir la pérdida por triangulación mediante el volumen de la propia malla.
        P=trace(c)
        for iteration in range(3):
            Q=P[TRI];v=abs(float(np.einsum('ij,ij->i',Q[:,0],np.cross(Q[:,1],Q[:,2])).sum()/6))*343*self.scale**3
            if abs(v-target)<max(.04,target*.0008):break
            delta=self.dz*2
            slope=(self.properties(c+delta,n)[0]-self.properties(c-delta,n)[0])/(2*delta)
            c+=float(np.clip((target-v)/max(1e-5,slope),-.02,.02))
            P=trace(c)
        Q=P[TRI];v=abs(float(np.einsum('ij,ij->i',Q[:,0],np.cross(Q[:,1],Q[:,2])).sum()/6))*343*self.scale**3
        return P.astype(np.float32),float(c),float(v)
jarModel=FillModel([(.122,.527),(.16,.618),(.36,.704),(.65,.690),(1.03,.600),(1.40,.368),(1.55,.366)])
CUP_SCALE=1.16
cupModel=FillModel([(.172,.477),(.62,.552),(.91,.562)],CUP_SCALE)
wasteModel=FillModel([(.102,.427),(.36,.597),(.495,.644)])
for o in [liquid,cupfluid,wastefluid]:
    datareplace(o,D*.01,sf);o.shape_key_add(name='Base · volumen cerrado')

drops=sorted([o for o in s.objects if o.name.startswith('Gota residual')],key=lambda o:o.name)
starts=[295,298,303,309,315]
cup.scale=(CUP_SCALE,)*3;cup.location.z=-.07*CUP_SCALE
waste.location.z=-.06
metrics=[]
for f in range(1,385):
    s.frame_set(f);st=states[f-1]
    # Apoyo real sobre mesa y sobre la boca de la jarra.
    dp=ez(35,42,f)*(1-ez(54,64,f));sp=ez(331,341,f)*(1-ez(367,378,f))
    angle=1.18*dp+(1.12+.56*ez(341,364,f))*sp
    yaw=pi*ez(32,38,f)*(1-ez(57,66,f));rot=Euler((0,angle,yaw)).to_matrix()
    jarpos=Vector((-.15*dp,0,.65*dp-.09))
    if sp>0:
        mouthgoal=Vector((.60,0,1.53)).lerp(Vector((1.52,-.35,1.25)),sp)
        jarpos=mouthgoal-rot@Vector((.60,0,1.62))
    key(jar,f,loc=jarpos,rot=(0,angle,yaw))
    lift=.7*ez(31,37,f)*(1-ez(57,66,f))+.8*ez(316,326,f)
    key(dripper,f,loc=(-7.0*ez(326,342,f),1.8*ez(326,342,f),lift-.21))
    rise=.035*ez(109,145,f)*(1-ez(195,230,f))
    bed.location.z=2.30*(1-bed.scale.z)+rise;bed.keyframe_insert('location',frame=f)
    grainroot.location.z=2.38*(1-grainroot.scale.z)+rise;grainroot.keyframe_insert('location',frame=f)
    # Reducir el recorte del asa del hervidor durante las pausas.
    park=1-ez(1,7,f) if f<30 else ez(29,34,f)*(1-ez(94,103,f)) if f<133 else ez(131,141,f)*(1-ez(187,197,f)) if f<197 else ez(287,301,f)
    kettle.location.z=3.5-.80*park;kettle.keyframe_insert('location',frame=f)
    for o,r,birth,peak,death in bubbleinfo:
        life=ez(birth,peak,f)*(1-ez(death-2,death,f))
        x,y=o.location.x,o.location.y
        relief=.004*sin(31*x+17*y)*cos(39*y-13*x)+.002*sin(81*x+7*y)
        o.location.z=wet.location.z+relief+r*.22;o.keyframe_insert('location',frame=f)
        key(o,f,scale=(max(.00001,r*life),max(.00001,r*(.88+.18*sin(bubbles.index(o)))*life),max(.00001,r*.58*life)))
    rate=max(0,st['cup_ml']-(states[f-2]['cup_ml'] if f>1 else 0))
    activity=1 if st['drip'] else max([max(0,1-(f-(start+3))/8) if f>=start+3 else 0 for start in starts])
    meshes=[]
    for o,model,ml,R,act in [(liquid,jarModel,st['server_ml'],rot,activity),(cupfluid,cupModel,st['cup_ml'],Euler((0,0,0)).to_matrix(),min(1,rate/8)),(wastefluid,wasteModel,st['waste_ml'],Euler((0,0,0)).to_matrix(),1 if 42<=f<=54 else 0)]:
        arr,c,v=model.surface(ml,R,f,act)
        sh=o.shape_key_add(name='Volumen %03d · %.2f ml'%(f,ml));sh.data.foreach_set('co',arr.ravel())
        for ff,value in [(max(1,f-1),0),(f,1)]+([(f+1,0)] if f<384 else []):sh.value=value;sh.keyframe_insert('value',frame=ff)
        key(o,f,loc=(0,0,0),scale=(1,1,1) if ml>.1 else (.00001,)*3)
        meshes.append((c,v))
    jarH=meshes[0][0];cupH=meshes[1][0];wasteH=meshes[2][0]
    st['server_level']=jarH if abs(angle)<.001 else None
    st['cup_level']=cupH;st['waste_level']=wasteH
    st['server_root_z']=jarpos.z;st['cup_scale']=CUP_SCALE
    def flowkey(o,a,b,r,straight=False):
        for i,p in enumerate(o.data.splines[0].points):
            t=i/23;co=a.lerp(b,t)
            if not straight:co.z=a.z+(b.z-a.z)*t*t
            offset=.0015*sin(pi*t)*sin(f*.33+t*11)
            co.x+=offset;co.y+=offset*.5
            p.co=(*co,1);p.keyframe_insert('co',frame=f)
            p.radius=.94+.06*sin(f*.25+t*13);p.keyframe_insert('radius',frame=f)
        o.data.bevel_depth=max(.000001,r);o.data.keyframe_insert('bevel_depth',frame=f)
    impact=Vector(st['impact']);impact.z-=.21
    flowkey(stream,kettle.location.copy(),impact,.013 if st['stream'] else .000001,True)
    origin=dripper.location+Vector((0,0,1.79))
    end=Vector((0,0,jarpos.z+jarH+.003))
    radius=.0085*(1-.6*ez(287,295,f)) if st['drip'] else .000001
    flowkey(drip,origin,end,radius,True)
    mouth=jarpos+rot@Vector((.60,0,1.62))
    flowkey(discard,mouth,Vector((-1.88,-.15,waste.location.z+wasteH+.003)),.021 if 42<=f<=54 else .000001)
    cupTarget=Vector((cup.location.x,cup.location.y,cup.location.z+CUP_SCALE*cupH+.003))
    flowkey(serve,mouth,cupTarget,.025*math.sqrt(max(.001,rate)/16) if 341<=f<=367 else .000001)
    for i,o in enumerate(drops):
        t=(f-starts[i])/3;active=0<=t<=1
        z=origin.z-(origin.z-end.z)*t*t if active else origin.z
        r=.017-i*.0013
        key(o,f,loc=(.003*sin(i),.003*cos(i),z),scale=(r,r,r*(1.15+.65*max(0,t))) if active else (.00001,)*3)
    st['tip']=list(kettle.location);st['impact']=list(impact)
    metrics.append({'frame':f,'server_target_ml':st['server_ml'],'cup_target_ml':st['cup_ml'],'waste_target_ml':st['waste_ml'],'jar_plane_local':jarH,'cup_height_local':cupH,'jar_angle_degrees':math.degrees(angle)})
    if f%96==0:print('REALISMO_TRAMO',f,flush=True)

# Interpolación determinista y sin sobrepasos en el recorrido reversible.
for action in bpy.data.actions:
    for layer in getattr(action,'layers',[]):
        for strip in layer.strips:
            if hasattr(strip,'channelbags'):
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for k in fc.keyframe_points:k.interpolation='LINEAR'
s.cycles.samples=48;s.cycles.adaptive_threshold=.045;s.render.use_persistent_data=False
s['realism_version']=2
s['realism_notes']='Molienda fragmentada, papel plegado, acero cepillado y volúmenes recortados por nivel horizontal; apoyos corregidos.'
OUT.joinpath('estados-v60.json').write_text(json.dumps(states,indent=2),encoding='utf-8')
OUT.joinpath('volumenes-realismo.json').write_text(json.dumps(metrics,indent=2),encoding='utf-8')
s.frame_set(150)
bpy.data.libraries.write(str(OUT/'v60-suenos.blend'),{s},fake_user=True)
print('REALISMO_GUARDADO',len(s.objects),flush=True)
