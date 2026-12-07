import { createHash } from 'node:crypto';
import { mkdir, readFile, writeFile, rename } from 'node:fs/promises';

const root = new URL('../', import.meta.url);
const output = new URL('generated/narration/', root);
const scenes = ['01', '02', '03', '04', '05', '06', '07', 'dashboard'];
const model = process.env.VOICE_MODEL || 'gpt-4o-mini-tts';
const voice = process.env.VOICE_NAME || 'marin';
const instructions = 'Use one calm technical presenter voice and a clear conversational pace. '
  + 'Read the script verbatim. Pronounce Praxis as PRAK-sis, and read L L M D, Mini L M, and S S E as letters. '
  + 'Say Kind as the ordinary English word. Do not add sound effects or music.';
const hash = (bytes) => createHash('sha256').update(bytes).digest('hex');
const inputs = await Promise.all(scenes.map(async (id) => {
  const text = (await readFile(new URL(`narration/${id}.txt`, root), 'utf8')).trim();
  if (!text || text.length > 4000) throw new Error(`Invalid narration length for ${id}`);
  return { id, text, sourceSha256: hash(text) };
}));

if (process.argv.length === 2) {
  console.log(JSON.stringify({ model, voice, scenes: inputs.map(({ id, sourceSha256 }) => ({ id, sourceSha256 })) }, null, 2));
} else {
  if (process.argv.length !== 3 || process.argv[2] !== '--generate') throw new Error('Usage: generate-tts.mjs [--generate]');
  const key = process.env.OPENAI_API_KEY;
  if (!key) throw new Error('OPENAI_API_KEY is required for --generate');
  await mkdir(output, { recursive: true, mode: 0o700 });
  const manifest = [];
  for (const { id, text, sourceSha256 } of inputs) {
    const response = await fetch('https://api.openai.com/v1/audio/speech', {
      method: 'POST',
      headers: { Authorization: `Bearer ${key}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ model, voice, input: text, instructions, response_format: 'wav' }),
      signal: AbortSignal.timeout(120_000),
    });
    if (!response.ok) throw new Error(`TTS scene ${id} failed with HTTP ${response.status}`);
    const wav = Buffer.from(await response.arrayBuffer());
    if (wav.length <= 44 || wav.toString('ascii', 0, 4) !== 'RIFF' || wav.toString('ascii', 8, 12) !== 'WAVE') {
      throw new Error(`Invalid WAV for ${id}`);
    }
    const temp = new URL(`${id}.wav.part`, output);
    await writeFile(temp, wav, { mode: 0o600 });
    await rename(temp, new URL(`${id}.wav`, output));
    manifest.push({ id, sourceSha256, audioSha256: hash(wav) });
  }
  await writeFile(new URL('manifest.json', output), JSON.stringify({ model, voice, manifest }, null, 2) + '\n', { mode: 0o600 });
}
