const fs = require('node:fs/promises');
const validator = require('./ThirdParty/survey-20261123/node/node_modules/gltf-validator');

async function main() {
    const [source, destination] = process.argv.slice(2);
    if (!source || !destination || !/\.glb$/i.test(source)) {
        throw new Error('Usage: node Tools/validate_glb.cjs input.glb report.json');
    }
    const bytes = await fs.readFile(source);
    const report = await validator.validateBytes(bytes, { uri: source });
    await fs.writeFile(destination, JSON.stringify(report, null, 2) + '\n', { flag: 'wx' });
    const { numErrors, numWarnings } = report.issues;
    console.log(JSON.stringify({ source, numErrors, numWarnings }));
    process.exitCode = numErrors ? 1 : 0;
}

main().catch(error => {
    console.error(error.message);
    process.exitCode = 1;
});
