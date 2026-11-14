"""Headless source-only TriSync sender. Authored fixture harness; not a runtime receipt."""
from pathlib import Path
import argparse, importlib, importlib.util, json, os, sys, time, traceback
import bpy

p=argparse.ArgumentParser()
p.add_argument('--addon-parent',required=True)
p.add_argument('--fixture',required=True)
p.add_argument('--out',required=True)
p.add_argument('--port',type=int,default=19765)
p.add_argument('--timeout',type=float,default=180)
args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
out=Path(args.out).resolve();out.mkdir(parents=True,exist_ok=True)
temp=out/'Temp';temp.mkdir(exist_ok=True)
os.environ['TEMP']=os.environ['TMP']=str(temp)
import tempfile
tempfile.tempdir=str(temp)
addon=None;state_view=None
start=time.monotonic();report={'status':'running','blender_version':bpy.app.version_string,'native_profile':'python_only','auto_sync':'not_exercised_manual_import_update_only','source_fixture':str(Path(args.fixture).resolve())}
def write(name,value):(out/name).write_text(json.dumps(value,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
def pump():
    # Background script owns main thread; manually pump upstream timer functions.
    dispatcher._pump_main_thread_messages()
    for fn in [operators._bulk_import_pump,operators._bulk_update_pump,operators._bulk_object_state_pump]:fn()
    time.sleep(.05)
def wait_for(predicate,why):
    while not predicate():
        if (out/'unity-result.json').exists() and json.loads((out/'unity-result.json').read_text())['status']=='failed':
            raise RuntimeError('Unity verifier failed; inspect unity-result.json')
        if time.monotonic()-start>args.timeout:raise TimeoutError(why)
        pump()
def select_all_meshes():
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.context.scene.objects:
        if o.type=='MESH':o.select_set(True)
    bpy.context.view_layer.objects.active=bpy.data.objects['Frame_A']
try:
    assert bpy.app.background,'Use a dedicated Blender background process'
    assert importlib.util.find_spec('blendersync_native') is None,'Unexpected native helper on import path'
    bpy.ops.wm.open_mainfile(filepath=str(Path(args.fixture).resolve()))
    assert all(abs(v-(1 if r==c else 0))<1e-7 for r,row in enumerate(bpy.data.objects['AuditRoot'].matrix_world) for c,v in enumerate(row)), 'Fixture root must be identity for independent origin check'
    # Require the same initial variant as FBX/GLB, so the update is substantive.
    assert abs(bpy.data.objects['Brick_Right'].dimensions.y-.24)<.005,'Supply variant1 fixture (.24 thickness)'
    assert abs(bpy.data.objects['Frame_B'].location.x-.5)<.005,'Supply variant1 fixture (Frame_Bx=.5)'
    initial_metal=next(n for n in bpy.data.materials['AuditMetal'].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    assert abs(initial_metal.inputs['Roughness'].default_value-.3)<.005,'Supply variant1 fixture (roughness=.3)'
    sys.path.insert(0,str(Path(args.addon_parent).resolve()))
    addon=importlib.import_module('blendersync_vnext');addon.register()
    from blender.ui import state_view,operators
    from blender.session import main_thread_dispatcher as dispatcher
    from blender.native import mesh_extractor
    native=mesh_extractor.get_native_status()
    assert not native['available'],'Native profile must stay disabled'
    report['native_status']=native
    assert len([o for o in bpy.context.scene.objects if o.type=='MESH'])==11
    bpy.context.scene.blendersync_sync_enabled=False
    endpoint=f'ws://127.0.0.1:{args.port}/ws/'
    assert state_view.connect_minimal_ws_runtime(endpoint),'Loopback server failed'
    write('blender-listening.json',{'endpoint':endpoint,'pid':os.getpid()})
    wait_for(lambda:state_view.get_session().is_alive() and state_view.get_session().get_texture_export_root(),'Session/project-root handshake timeout')
    report['handshake']=state_view.get_session().get_truth_state()
    select_all_meshes();result=bpy.ops.blendersync.send_selected_resources()
    assert 'FINISHED' in result,str(result)
    wait_for(lambda:(out/'request-update.json').exists(),'Unity initial import timeout')
    # Same delta as common fixture variant2; source .blend stays unsaved.
    obj=bpy.data.objects['Brick_Right']
    for v in obj.data.vertices:v.co.y*=.30/.24
    obj.data.update();bpy.data.objects['Frame_B'].location.x=.6
    mat=bpy.data.materials['AuditMetal']
    bsdf=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bsdf.inputs['Roughness'].default_value=.6
    bpy.context.view_layer.update();select_all_meshes()
    result=bpy.ops.blendersync.sync_selected_objects();assert 'FINISHED' in result,str(result)
    bpy.context.view_layer.objects.active=bpy.data.objects['Metal']
    result=bpy.ops.blendersync.send_active_material_content_v1();assert 'FINISHED' in result,str(result)
    write('blender-update-sent.json',{'geometry':'Brick_Right thickness.24→.30','transform':'Frame_B localX.5→.6','material':'AuditMetal roughness.3→.6'})
    wait_for(lambda:(out/'unity-result.json').exists(),'Unity update validation timeout')
    report['status']='sender_completed';report['unity_result']=json.loads((out/'unity-result.json').read_text())
except Exception as exc:
    report.update(status='failed',error=str(exc),traceback=traceback.format_exc());raise
finally:
    if state_view:
        report['final_observability']=state_view.get_observability_snapshot()
        state_view.disconnect_minimal_ws_runtime()
    if addon:addon.unregister()
    report['elapsed_seconds']=time.monotonic()-start
    report['source_blend_saved']=False
    report['cleanup']='session disconnected; addon unregistered; dedicated process exits; no source file saved'
    write('blender-result.json',report)
