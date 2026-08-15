import fs from 'node:fs';
import path from 'node:path';
import YAML from 'yaml';

const file = process.argv[2] || 'templates/production/production.yaml';
const document = YAML.parse(fs.readFileSync(file, 'utf8'));
for (const field of ['production', 'browser', 'scenes', 'evidence']) {
  if (document[field] == null) throw new Error(`missing production field: ${field}`);
}
const output = document.production.output || {};
if (!Number.isInteger(output.width) || !Number.isInteger(output.height)) throw new Error('output width and height must be integers');
if (!Array.isArray(document.scenes) || document.scenes.length === 0) throw new Error('at least one scene is required');
for (const scene of document.scenes) if (!scene.id || !scene.kind) throw new Error('every scene requires id and kind');
console.log(`valid production: ${path.resolve(file)}`);
