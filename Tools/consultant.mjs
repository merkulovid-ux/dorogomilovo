import {readFile,mkdir,writeFile} from 'node:fs/promises';
import {pathToFileURL,fileURLToPath} from 'node:url';
import path from 'node:path';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const shared=path.resolve(process.env.USERPROFILE,'Documents/AI workplace/tools/omniroute-development');
export function guard(args,policy,{generic=false}={}) {
  if (!['ask','pair'].includes(args.command)) return;
  for (const model of [args.model||policy.primary,...(args.command==='pair'?[args.reviewer||policy.verifier]:[])]) {
    if (!policy.allowed_models.includes(model)) throw new Error('Model is outside the verified free-route allowlist: '+model);
  }
  if (args['dry-run']) return;
  if (policy.project_data_consent!=='explicit_AI_Horde_approved') {
    if (!generic||args.files.length||args.sources.length||args['task-file']||/(?:H4-|Dorogomilovo|Бережков|[A-Z]:[\\/]|Evidence[\\/])/i.test(args.task||'')) throw new Error('Destination-specific project-data confirmation is pending. Only explicit --generic tasks without files are enabled.');
  }
}
export async function checkRouter(baseUrl, fetchFn = fetch) {
  const base = new URL(baseUrl);
  if (base.protocol !== 'http:' || !['127.0.0.1', 'localhost', '[::1]'].includes(base.hostname) ||
      base.username || base.password) {
    throw new Error('OmniRoute health check requires a local HTTP endpoint.');
  }

  const healthUrl = new URL('/api/health', base.origin);
  let response;
  try {
    response = await fetchFn(healthUrl, { signal: AbortSignal.timeout(5000), redirect: 'error' });
  } catch (error) {
    throw new Error('Local OmniRoute health check failed at ' + healthUrl.href, { cause: error });
  }
  if (response.status !== 200) {
    throw new Error('Local OmniRoute is not ready: HTTP ' + response.status);
  }
}

export async function main(argv) {
  const api=await import(pathToFileURL(shared+'/omni-dev.mjs'));
  const generic=argv.includes('--generic');const args=api.parseArgs(argv.filter(x=>x!=='--generic'));
  const policy=JSON.parse(await readFile(root+'/00_Admin/OMNI_ROUTE_POLICY.json','utf8'));
  guard(args,policy,{generic});
  const raw=JSON.parse(await readFile(shared+'/config.json','utf8'));
  const config={...raw,baseUrl:policy.base_url,timeoutMs:120000,maxOutputTokens:600,profiles:Object.fromEntries(Object.keys(raw.profiles).map(k=>[k,k==='verifier'?[policy.verifier]:[policy.primary]])),pricingUsdPerMillion:{}};
  for(const model of policy.allowed_models){config.pricingUsdPerMillion[model]={input:0,output:0};config.pricingUsdPerMillion[model.slice('aihorde/'.length)]={input:0,output:0};}
  const prompts=JSON.parse(await readFile(shared+'/prompts.json','utf8'));
  if (['ask', 'pair'].includes(args.command)) {
    const sourceRule = args.files.length || args.sources.length
      ? 'Cite only file labels present in the supplied evidence.'
      : 'No source files accompany this task. Attribute facts to the task text. Do not invent file labels or claim to have inspected files.';
    prompts.common += '\n' + sourceRule +
      ' Treat provisional dimensions as estimates. Only call a dimension measured or accurate when explicit measurement evidence supports it.';
  }
  if(['ask','pair'].includes(args.command)&&!args['dry-run']) {
    await checkRouter(policy.base_url);
    const response=await fetch(policy.discovery_url,{signal:AbortSignal.timeout(15000),redirect:'error'});
    if(!response.ok)throw new Error('Free-model discovery failed: HTTP'+response.status);
    const ids=new Set((await response.json()).data.map(x=>x.id));
    for(const model of [args.model||policy.primary,...(args.command==='pair'?[args.reviewer||policy.verifier]:[])])if(!ids.has(model.slice('aihorde/'.length)))throw new Error('Model no longer exists in live provider catalogue: '+model);
  }
  return api.run(args,config,prompts,{outputDir:root+'/Evidence/OmniDebug20261117/consultations'});
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url))main(process.argv.slice(2)).catch(async e=>{console.error(e.message);try{const out=root+'/Evidence/OmniDebug20261117';await mkdir(out,{recursive:true});await writeFile(out+'/last-cli-failure.json',JSON.stringify({at:new Date().toISOString(),status:'failed',message:e.message},null,2));}catch{}process.exitCode=1;});
