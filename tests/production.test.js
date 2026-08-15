import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import YAML from 'yaml';

test('production template is parseable and declares proof gates', () => {
  const document = YAML.parse(fs.readFileSync('templates/production/production.yaml', 'utf8'));
  assert.equal(document.production.id, 'example-routing-demo');
  assert.ok(document.evidence.required.includes('exact_trace'));
});
