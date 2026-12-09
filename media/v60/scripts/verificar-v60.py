"""Verificación del .blend entregado: endpoints, niveles, receta, límites y encuadre."""
import bpy,bmesh,json,math
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
out=ROOT
s=next(sc for sc in bpy.data.scenes if sc.name.startswith('SUEÑOS'))
if bpy.context.window:bpy.context.window.scene=s
states=json.loads((ROOT / 'reports/estados-v60.json').read_text(encoding='utf-8'))
fail=[];checks={};max_endpoint_error=0
checks['one_scene']=len(bpy.data.scenes)==1
checks['frames_fps_resolution']=(s.frame_start,s.frame_end,s.render.fps,s.render.resolution_x,s.render.resolution_y)==(1,384,24,768,768)
names=['JARRA · equipo único','V60 + filtro + lecho · equipo único','HERVIDOR · pivote en boca','Filtro de papel · cono abierto','TAZA · servicio final']
checks['one_of_each_equipment']=all(sum(o.name==n for o in s.objects)==1 for n in names)
checks['four_step_markers']=all(any(m.frame==f and m.name.startswith(p) for m in s.timeline_markers) for f,p in [(1,'01'),(97,'02'),(193,'03'),(289,'04')])
for f,st in enumerate(states,1):
    s.frame_set(f)
    if st['stream']:
        a=Vector(s.objects['AGUA · chorro desde cuello a lecho'].data.splines[0].points[0].co[:3])
        b=s.objects['HERVIDOR · pivote en boca'].location
        err=(a-b).length;max_endpoint_error=max(max_endpoint_error,err)
        if err>1e-4:fail.append(['water_nozzle',f,err])
        end=Vector(s.objects['AGUA · chorro desde cuello a lecho'].data.splines[0].points[-1].co[:3])
        if f>=97 and math.hypot(end.x,end.y)>.435:fail.append(['water_outside_bed',f])
        if f<70:
            expected=.078+(end.z-s.objects['V60 + filtro + lecho · equipo único'].location.z-1.82)*.627
            if abs(expected-math.hypot(end.x,end.y))>.005:fail.append(['rinse_off_paper',f])
    for name,start,last,center,rim,radius in [('DESCARTE · agua a cuenco',42,54,(-1.88,-.15),.50,.61),('SERVICIO · jarra a taza',341,367,(1.72,-.58),.91,.555)]:
        if start<=f<=last:
            vessel=s.objects['DESCARTE · cuenco' if start==42 else 'TAZA · servicio final']
            rim=vessel.location.z+rim*vessel.scale.z;radius*=vessel.scale.x
            ob=s.objects[name];pts=ob.data.splines[0].points
            a=Vector(pts[0].co[:3]);end=Vector(pts[-1].co[:3])
            jar=s.objects['JARRA · equipo único']
            mouth=jar.location+jar.rotation_euler.to_matrix()@Vector((.60,0,1.62))
            err=(a-mouth).length;max_endpoint_error=max(max_endpoint_error,err)
            if err>1e-4:fail.append(['pour_not_at_spout',name,f,err])
            if a.z<rim+.08:fail.append(['spout_below_rim',name,f,a.z])
            if math.hypot(end.x-center[0],end.y-center[1])>radius:fail.append(['pour_misses_vessel',name,f])
            # Encontrar la intersección del chorro con el plano de la boca.
            for p,q in zip(pts,pts[1:]):
                if p.co.z>=rim>=q.co.z:
                    t=(p.co.z-rim)/max(1e-9,p.co.z-q.co.z)
                    hit=Vector(p.co[:3]).lerp(Vector(q.co[:3]),t)
                    if math.hypot(hit.x-center[0],hit.y-center[1])>radius:fail.append(['stream_hits_rim',name,f])
    if st['drip']:
        pts=s.objects['CAFÉ · hilo filtrado'].data.splines[0].points
        end=Vector(pts[-1].co[:3])
        expected=s.objects['JARRA · equipo único'].location.z+st['server_level']+.003
        if math.hypot(end.x,end.y)>.30 or abs(end.z-expected)>.005:fail.append(['drip_endpoint',f])
checks['all_streams_reach_vessel']=not fail
checks['max_endpoint_error_units']=max_endpoint_error
boundaries=[]
for a,b in [(96,97),(192,193),(288,289)]:
    x,y=states[a-1],states[b-1]
    boundaries.append({'frames':[a,b],'server_ml':[x['server_ml'],y['server_ml']],'cup_ml':[x['cup_ml'],y['cup_ml']],'level_delta':abs(x['server_level']-y['server_level'])})
checks['step_boundary_levels']=boundaries
checks['continuous_boundaries']=all(p['level_delta']<.002 for p in boundaries)
checks['rinse_discarded_before_coffee']=states[68]['server_ml']==0 and states[68]['waste_ml']==80
checks['brew_water_320_g']=states[-1]['brew_input_g']==320
checks['final_server_empty']=states[-1]['server_ml']==0
checks['final_cup_280_ml']=states[-1]['cup_ml']==280
checks['40_g_estimated_retention']=320-states[-1]['cup_ml']==40
checks['no_external_textures']=not any(i.source=='FILE' and not i.packed_file for i in bpy.data.images)
checks['no_rendered_titles_or_quantities']=not any(o.type=='FONT' for o in s.objects)
dripmaterial=s.objects['CAFÉ · hilo filtrado'].data.materials[0]
mix=next(n for n in dripmaterial.node_tree.nodes if n.type=='MIX_SHADER')
s.frame_set(23);rinse_mix=mix.inputs[0].default_value
s.frame_set(240);coffee_mix=mix.inputs[0].default_value
checks['rinse_is_clear_then_coffee']=rinse_mix==0 and coffee_mix==1
s.frame_set(1)
checks['v60_rests_on_server']=abs((s.objects['V60 + filtro + lecho · equipo único'].location.z+1.72)-(s.objects['JARRA · equipo único'].location.z+1.60))<.0001
checks['equipment_rests_on_table']=all(abs(s.objects[name].location.z+base*s.objects[name].scale.z)<.0001 for name,base in [('JARRA · equipo único',.09),('TAZA · servicio final',.07),('DESCARTE · cuenco',.06)])
volumes=[]
for f in [32,193,289,330,350,354,360,364,367,384]:
    s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
    for name,field in [('JARRA · líquido y menisco','server_ml'),('Taza · café servido','cup_ml'),('Cuenco · agua descartada','waste_ml')]:
        ob=s.objects[name].evaluated_get(dg);me=ob.to_mesh();bm=bmesh.new();bm.from_mesh(me)
        ml=abs(bm.calc_volume(signed=True))*abs(ob.matrix_world.determinant())*343
        bm.free();ob.to_mesh_clear();target=states[f-1][field]
        volumes.append({'frame':f,'liquid':field,'target_ml':target,'mesh_ml':round(ml,4),'passed':abs(ml-target)<max(1.5,target*.015)})
checks['mesh_volumes']=volumes
checks['volume_conserved_while_tilting']=all(x['passed'] for x in volumes)
# Cup and server remain in the square frame; small margin is accepted around glass highlights.
framing=[]
for f in [1,45,96,150,250,318,350,384]:
    s.frame_set(f)
    for name in ['Taza · porcelana crema','Jarra de borosilicato · pared y fondo']:
        o=s.objects[name]
        coords=[world_to_camera_view(s,s.camera,o.matrix_world@Vector(v)) for v in o.bound_box]
        good=all(.015<p.x<.985 and .015<p.y<.985 and p.z>0 for p in coords)
        framing.append({'frame':f,'object':name,'in_frame':good})
checks['framing']=framing
checks['cup_and_server_in_frame']=all(x['in_frame'] for x in framing)
removed=[]
for f in [342,354,384]:
    s.frame_set(f)
    parts=[o for o in s.objects['V60 + filtro + lecho · equipo único'].children_recursive if o.type in ('MESH','CURVE') and not o.hide_render]
    right=max(world_to_camera_view(s,s.camera,o.matrix_world@Vector(v)).x for o in parts for v in o.bound_box)
    removed.append({'frame':f,'rightmost_camera_x':right,'passed':right<0})
checks['removed_v60_bounds']=removed
checks['v60_completely_removed']=all(x['passed'] for x in removed)
checks['failures']=fail
critical=['one_scene','frames_fps_resolution','one_of_each_equipment','four_step_markers','all_streams_reach_vessel','continuous_boundaries','rinse_discarded_before_coffee','brew_water_320_g','final_server_empty','final_cup_280_ml','no_external_textures','no_rendered_titles_or_quantities','rinse_is_clear_then_coffee','cup_and_server_in_frame','v60_rests_on_server','equipment_rests_on_table','volume_conserved_while_tilting','v60_completely_removed']
checks['passed']=all(checks[k] for k in critical)
(ROOT / 'reports/verificacion-v60.json').write_text(json.dumps(checks,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps(checks,indent=2,ensure_ascii=False))
assert checks['passed'],'Revisar verificacion-v60.json'
