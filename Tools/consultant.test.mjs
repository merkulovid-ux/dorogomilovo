import test from 'node:test';import assert from 'node:assert/strict';import{guard, checkRouter}from'./consultant.mjs';
const policy={primary:'aihorde/qwen',verifier:'aihorde/llama',allowed_models:['aihorde/qwen','aihorde/llama'],project_data_consent:'pending'};
const args={command:'ask',task:'Generic public mesh checks',files:[],sources:[]};
test('excluded and unpriced routes rejected before network',()=>{for(const model of ['ddgw/gpt','oc/free','unknown/paid'])assert.throws(()=>guard({...args,model},policy,{generic:true}),/allowlist/);});
test('pending receiver consent restricts files and project context',()=>{assert.throws(()=>guard(args,policy),/confirmation/);assert.throws(()=>guard({...args,task:'H4-003A details'},policy,{generic:true}),/confirmation/);assert.throws(()=>guard({...args,files:['source.py']},policy,{generic:true}),/confirmation/);guard(args,policy,{generic:true});});
test('dry-run does not require live receiver confirmation',()=>guard({...args,'dry-run':true},policy));
test('explicit receiver approval allows selected project files',()=>guard({...args,files:['source.py']},{...policy,project_data_consent:'explicit_AI_Horde_approved'}));
test('pair reviewer cannot escape the free allowlist',()=>assert.throws(()=>guard({...args,command:'pair',reviewer:'unknown/paid'},policy,{generic:true}),/allowlist/));

test('router readiness distinguishes transport and service failures', async () => {
  const base = 'http://127.0.0.1:20128/api/v1';
  await checkRouter(base, async (url, options) => {
    assert.equal(url.href, 'http://127.0.0.1:20128/api/health');
    assert.equal(options.redirect, 'error');
    return { status: 200 };
  });
  await assert.rejects(checkRouter(base, async () => ({ status: 503 })), /not ready: HTTP 503/);
  await assert.rejects(checkRouter(base, async () => { throw new Error('ECONNREFUSED'); }), /health check failed/);
});

test('router readiness rejects a remote URL before fetch', async () => {
  let fetched = false;
  await assert.rejects(checkRouter('http://example.com/api/v1', async () => { fetched = true; }), /local HTTP/);
  assert.equal(fetched, false);
});

test('guard enforces no_paid_fallback and free token cap <= 480', () => {
  assert.throws(() => guard(args, { ...policy, no_paid_fallback: false }, { generic: true }), /no_paid_fallback/);
  assert.throws(() => guard(args, { ...policy, max_output_tokens: 600 }, { generic: true }), /480/);
  assert.throws(() => guard({ ...args, model: 'openai/gpt-4o' }, { ...policy, allowed_models: [...policy.allowed_models, 'openai/gpt-4o'] }, { generic: true }), /aihorde\//);
  guard(args, { ...policy, no_paid_fallback: true, max_output_tokens: 480 }, { generic: true });
});

test('fetchLiveTextModels maps advertised status against discovery_url', async () => {
  const { fetchLiveTextModels } = await import('./consultant.mjs');
  const testPolicy = {
    discovery_url: 'https://oai.aihorde.net/v1/models',
    primary: 'aihorde/Qwen/Qwen3.8-Flash-Next',
    verifier: 'aihorde/koboldcpp/gemma-4-E4B-it',
    allowed_models: ['aihorde/Qwen/Qwen3.8-Flash-Next', 'aihorde/koboldcpp/gemma-4-E4B-it', 'aihorde/koboldcpp/Missing-Model'],
    inference_verified: ['aihorde/koboldcpp/gemma-4-E4B-it'],
  };
  const result = await fetchLiveTextModels(testPolicy, async () => ({
    ok: true,
    status: 200,
    json: async () => ({ data: [{ id: 'Qwen/Qwen3.8-Flash-Next' }, { id: 'koboldcpp/gemma-4-E4B-it' }] }),
  }));
  assert.equal(result.liveCatalogueCount, 2);
  assert.deepEqual(result.allowedModels.map(m => [m.model, m.advertised, m.role]), [
    ['aihorde/Qwen/Qwen3.8-Flash-Next', true, 'primary'],
    ['aihorde/koboldcpp/gemma-4-E4B-it', true, 'verifier'],
    ['aihorde/koboldcpp/Missing-Model', false, 'reserve'],
  ]);
});
