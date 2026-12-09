"""Inspección numérica del editable, sin alterar ni guardar la escena."""
import bpy,bmesh,json,math
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
OUT=ROOT
s=bpy.context.scene
states=json.loads((ROOT / 'reports/estados.json').read_text(encoding='utf-8'))
def volume(o):
    dep=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dep);me=ev.to_mesh()
    bm=bmesh.new();bm.from_mesh(me);v=abs(bm.calc_volume())*abs(o.matrix_world.determinant())*1e6
    manifold=all(e.is_manifold for e in bm.edges);bm.free();ev.to_mesh_clear();return v,manifold
samples=[]
for f in [24,78,110,124,144,145,160,200,216,251,288,289,324,385,432,433,454,472,484,516,522,528,536,544,550,553,568,576]:
    s.frame_set(f);bpy.context.view_layer.update();st=states[f-1]
    p,pm=volume(s.objects['Cafe_Volumen_Nivel_Ajustable']);c,cm=volume(s.objects['Cafe_Taza_Nivel_y_Ondas'])
    report={'frame':f,'press_expected_ml':st['press_ml'],'press_mesh_ml':round(p,4),'cup_expected_ml':st['cup_ml'],'cup_mesh_ml':round(c,4),'press_manifold':pm,'cup_manifold':cm}
    samples.append(report)
errors=[]
for st in states:
    if st['press_ml']<-.001 or st['cup_ml']<-.001:errors.append(['negative',st['frame']])
    if st['frame']>=216 and abs(st['press_ml']+st['cup_ml']+st['in_flight_ml']-480)>.002:errors.append(['balance',st['frame']])
for sample in samples:
    if not(sample['press_manifold'] and sample['cup_manifold']):errors.append(['nonmanifold',sample['frame']])
    for label in ['press','cup']:
        expected=sample[label+'_expected_ml'];actual=sample[label+'_mesh_ml']
        if expected>10 and abs(actual-expected)/expected>.04:errors.append(['volume',sample['frame'],label,actual,expected])
boundary=[]
for a,b in [(144,145),(288,289),(432,433)]:
    pair=[]
    for f in [a,b]:
        s.frame_set(f);pair.append({n:list(s.objects[n].matrix_world.translation) for n in ['CTRL_Prensa_Inclinacion','CTRL_Tapa_Retirar_Colocar','CTRL_Embolo_Deslizar_Z','CTRL_Taza']})
    delta={n:(Vector(pair[1][n])-Vector(pair[0][n])).length for n in pair[0]};boundary.append({'frames':[a,b],'position_deltas_m':delta})
    if max(delta.values())>1e-6:errors.append(['boundary',a,b])
framing=[]
for f in [1,24,78,124,144,200,251,324,385,432,472,516,536,550,576]:
    s.frame_set(f)
    for name in ['Cuerpo_Vidrio_2.2mm_Pico_Integrado','Taza_Vidrio_Pared_2.4mm','Embolo_Pomo_Negro']:
        ob=s.objects[name];points=[world_to_camera_view(s,s.camera,ob.matrix_world@Vector(v)) for v in ob.bound_box]
        inside=all(.005<=v.x<=.995 and .005<=v.y<=.995 and v.z>0 for v in points)
        framing.append({'frame':f,'object':name,'inside':inside})
        if not inside:errors.append(['framing',f,name])
external=[i.filepath for i in bpy.data.images if i.source=='FILE' and not i.packed_file]
lid_checks=[]
for f in range(296,325):
    s.frame_set(f);bpy.context.view_layer.update()
    lid=s.objects['CTRL_Tapa_Retirar_Colocar'];root=s.objects['CTRL_Prensa_Inclinacion']
    delta=lid.matrix_world.translation-root.matrix_world.translation;offset=math.hypot(delta.x,delta.y)
    lowest=min((s.objects['Filtro_Aro_Cobre'].matrix_world@Vector(v)).z for v in s.objects['Filtro_Aro_Cobre'].bound_box)
    clear=offset>.086 or offset<.0003 or lowest>.172
    knob=s.objects['Embolo_Pomo_Negro'];pts=[world_to_camera_view(s,s.camera,knob.matrix_world@Vector(v)) for v in knob.bound_box]
    framed=all(0<=p.x<=1 and 0<=p.y<=1 and p.z>0 for p in pts)
    lid_checks.append({'frame':f,'centerOffsetM':offset,'filterBottomZ':lowest,'clearOfGlass':clear,'knobInCamera':framed})
    if not clear or not framed:errors.append(['lidPlacement',f,clear,framed])
stream_checks=[]
for f in range(517,551):
    s.frame_set(f);bpy.context.view_layer.update()
    ob=s.objects['Chorro_Cafe_Trayectoria_Horneada'];ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh()
    start=sum((ob.matrix_world@me.vertices[k].co for k in range(10)),Vector())/10
    end=sum((ob.matrix_world@me.vertices[-10+k].co for k in range(10)),Vector())/10
    cup=s.objects['CTRL_Taza'];opening=cup.matrix_world@Vector((0,0,.068))
    clearance=start.z-opening.z
    arrives=f>=520
    centered=math.hypot(end.x-opening.x,end.y-opening.y)<.040 if arrives else True
    stream_checks.append({'frame':f,'spoutAboveCupRimM':clearance,'headInsideCupXY':centered})
    if clearance<.025 or not centered:errors.append(['streamClearance',f,clearance,centered])
    ev.to_mesh_clear()
result={'passed':not errors,'errors':errors,'samples':samples,'boundaries':boundary,'framing':framing,'lidPlacement':lid_checks,'streamClearance':stream_checks,'external_images':external,'frames':576,'fps':24,'recipe':{'coffee_g':30,'water_g':480,'temperature_c':[92,96],'steep_minutes':4,'extra_rinse_ml':80,'served_ml':420,'retained_ml':60}}
(ROOT / 'reports/verificacion-escena.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps({'passed':not errors,'errors':errors,'sample_count':len(samples),'external_images':external}))
