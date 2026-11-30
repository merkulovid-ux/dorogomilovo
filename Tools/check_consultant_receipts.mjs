import { readdir, readFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const receiptDir = fileURLToPath(new URL('../Evidence/OmniDebug20261117/consultations/', import.meta.url));

function checkReceipt(receipt) {
  const findings = [];
  const calls = Object.entries({ first: receipt.first, second: receipt.second }).filter(([, call]) => call);
  if (receipt.status === 'partial' || receipt.verifierError) findings.push('verification_incomplete');
  for (const [role, call] of calls) {
    if (call.finishReason === 'length') {
      findings.push(role + ':truncated');
    } else if (call.finishReason !== 'stop') {
      findings.push(role + ':completion_unconfirmed');
    }
    if (!/\S/u.test(call.text ?? '')) findings.push(role + ':empty_answer');
    if (receipt.sources.length === 0 && /\bsource-file-\d+\b/iu.test(call.text ?? '')) {
      findings.push(role + ':file_label_without_files');
    }
  }
  return { runId: receipt.runId, models: calls.map(([, call]) => call.actualModel), findings };
}

const reports = [];
for (const name of (await readdir(receiptDir)).sort()) {
  if (!/^[0-9a-f-]{36}\.json$/iu.test(name)) continue;
  const receipt = JSON.parse(await readFile(path.join(receiptDir, name), 'utf8'));
  if (!receipt.first || !Array.isArray(receipt.sources)) throw new Error('Invalid receipt: ' + name);
  reports.push(checkReceipt(receipt));
}
console.log(JSON.stringify({
  auditedReceipts: reports.length,
  flaggedReceipts: reports.filter(row => row.findings.length),
  scope: 'Checks saved response metadata and unsupported source-file labels. Content and human acceptance need separate review.',
}, null, 2));
