import fs from "node:fs/promises";
import path from "node:path";
import { execFile } from "node:child_process";
import { promisify } from "node:util";

const exec = promisify(execFile);
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const audioRoot = path.join(root, "output", "audio");
const scenes = [
  ["title", 1], ["reactive-burst", 1], ["independent-policies", 1],
  ["resilient-failover", 1], ["soft-token-limits", 1], ["demonstration-scope", 1],
];
const liveStarts = [0, 4, 12, 35, 44, 82, 140, 155, 185];
const duration = async (file) => Number((await exec("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", file])).stdout.trim());
const text = async (file) => (await fs.readFile(file, "utf8")).replace(/\s+/g, " ").trim();
const stamp = (seconds) => {
  const ms = Math.round(seconds * 1000);
  const h = Math.floor(ms / 3600000); const m = Math.floor((ms % 3600000) / 60000);
  const s = Math.floor((ms % 60000) / 1000); const rest = ms % 1000;
  return `${String(h).padStart(2, "0")}:${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")},${String(rest).padStart(3, "0")}`;
};
let cursor = 1;
const entries = [];
for (const [scene, leading] of scenes) {
  const file = path.join(audioRoot, `${scene}.wav`); const length = await duration(file);
  const start = cursor === 1 ? 1 : cursor;
  entries.push({ start, end: start + length, text: await text(path.join(root, "narration", `${scene}.txt`)) });
  cursor = start + length;
}
cursor += 0;
const liveBase = cursor;
for (let i = 0; i < 9; i++) {
  const length = await duration(path.join(audioRoot, `live-${String(i + 1).padStart(2, "0")}.wav`));
  entries.push({ start: liveBase + liveStarts[i], end: liveBase + liveStarts[i] + length, text: await text(path.join(root, "narration", `live-${String(i + 1).padStart(2, "0")}.txt`)) });
}
cursor = liveBase + 213.233;
const outroLength = await duration(path.join(audioRoot, "outro.wav"));
entries.push({ start: cursor + 1, end: cursor + 1 + outroLength, text: await text(path.join(root, "narration", "outro.txt")) });
const srt = entries.map((entry, index) => `${index + 1}\n${stamp(entry.start)} --> ${stamp(entry.end)}\n${entry.text}\n`).join("\n");
await fs.mkdir(path.join(root, "output"), { recursive: true });
await fs.writeFile(path.join(root, "output", "grid-cloud-burst-narrated.srt"), srt);
console.log(JSON.stringify({ entries: entries.length, output: path.join(root, "output", "grid-cloud-burst-narrated.srt") }, null, 2));
