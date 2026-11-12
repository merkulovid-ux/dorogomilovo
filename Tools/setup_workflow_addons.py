"""Install reviewed local sources; run with Blender, not system Python."""
import bpy, addon_utils, shutil, json, os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT/'Tools/ThirdParty/workflow'
addons = Path(bpy.utils.user_resource('SCRIPTS', create=True))/'addons'
addons.mkdir(exist_ok=True)
report = {'blender': bpy.app.version_string, 'addons': []}
for name, source in [('TexTools', SRC/'TexTools'), ('dcc_mcp_blender', SRC/'dcc-mcp-blender/src/dcc_mcp_blender')]:
    target = addons/name
    if target.exists():
        raise RuntimeError('Already exists: '+str(target))
    shutil.copytree(source, target, ignore=shutil.ignore_patterns('__pycache__','.git'))
    if name == 'dcc_mcp_blender':
        shutil.copy2(SRC/'dcc-mcp-blender/packaging/addon_entry/__init__.py', target/'__init__.py')
        # No secondary LAN listener; disable optional local metrics/workflows.
        p=target/'__init__.py'
        text=p.read_text(encoding='utf-8')
        text=text.replace('import os\n','import os\nos.environ["DCC_MCP_DISABLE_TELEMETRY"]="1"\nos.environ["DCC_MCP_GATEWAY_REMOTE_PORT"]="0"\n',1)
        needle='gateway_port=_env_port("DCC_MCP_GATEWAY_PORT", _DEFAULT_GATEWAY_PORT),'
        assert needle in text
        p.write_text(text.replace(needle, needle+'\n                gateway_remote_port=0, metrics_enabled=False, enable_workflows=False,'),encoding='utf-8')
    bpy.utils.refresh_script_paths()
    addon_utils.modules_refresh()
    module=addon_utils.enable(name,default_set=True,persistent=True)
    if module is None: raise RuntimeError('Enable failed: '+name)
    report['addons'].append({'name':name,'enabled':addon_utils.check(name),'version':module.bl_info['version']})
bpy.ops.wm.save_userpref()
(ROOT/'Evidence/ToolSetup/blender-install.json').write_text(json.dumps(report,indent=2))
print('WORKFLOW_ADDONS',report)
