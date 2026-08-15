import fs from 'node:fs';

const [input, output] = process.argv.slice(2);
const transcript = JSON.parse(fs.readFileSync(input, 'utf8'));
const stamp = seconds => {
  const ms = Math.round(seconds * 1000);
  return `${String(Math.floor(ms / 3600000)).padStart(2, '0')}:${String(Math.floor(ms / 60000) % 60).padStart(2, '0')}:${String(Math.floor(ms / 1000) % 60).padStart(2, '0')},${String(ms % 1000).padStart(3, '0')}`;
};
const cues = (transcript.segments || []).map((segment, index) => `${index + 1}\n${stamp(segment.start)} --> ${stamp(segment.end)}\n${String(segment.text || '').trim()}\n`).join('\n');
fs.writeFileSync(output, cues);
