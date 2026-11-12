import asyncio,json
from pathlib import Path
from fastmcp import Client
ROOT=Path(__file__).resolve().parents[1]
async def main():
    report={}
    for name,url in [('blender','http://127.0.0.1:9765/mcp'),('unity','http://127.0.0.1:8080/mcp')]:
        try:
            async with Client(url,timeout=30) as c:
                tools=await c.list_tools()
                resources=await c.list_resources()
                report[name]={'tools':[{'name':t.name,'description':t.description,'inputSchema':t.inputSchema} for t in tools], 'resources':[str(r) for r in resources]}
                print(name, [t.name for t in tools],flush=True)
        except Exception as e:
            report[name]={'error':str(e)};print(name,str(e),flush=True)
    (ROOT/'Evidence/ToolSetup/mcp-catalog.json').write_text(json.dumps(report,indent=2,default=str),encoding='utf-8')
asyncio.run(main())
