import asyncio,json
from pathlib import Path
from fastmcp import Client
ROOT=Path(__file__).resolve().parents[1]
async def main():
    async with Client('http://127.0.0.1:8080/mcp',timeout=40) as c:
        selected=await c.call_tool('set_active_instance',{'instance':'DorogomilovoUnity@8f23a225a49c1f6a'})
        print('INSTANCE',str(selected)[:600],flush=True)
        scene=await c.call_tool('manage_scene',{'action':'get_active'})
        console=await c.call_tool('read_console',{'types':['error'],'count':10,'format':'json'})
        def data(r):
            return r.structured_content or json.loads(r.content[0].text)
        result={'scene':data(scene),'console_errors':data(console)}
        (ROOT/'Evidence/ToolSetup/unity-live-mcp.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
        print(json.dumps(result,ensure_ascii=False)[:3000])
asyncio.run(main())
