#!/usr/bin/env python3
"""Prepare credential-free narration, captions, and cue timings for recording."""
import hashlib
import json
import re
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[1]
out = root / "generated" / "offline-narration"
out.mkdir(parents=True, exist_ok=True)
scenes = [f"{number:02}" for number in range(1, 8)] + ["dashboard"]
voice = "slt"


def write_audio(text: str, target: Path) -> int:
    textfile = target.with_suffix(".txt")
    textfile.write_text(text + "\n")
    subprocess.run(
        ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
         "-f", "lavfi", "-i", f"flite=textfile={textfile.name}:voice={voice}",
         "-ar", "24000", "-ac", "1", "-c:a", "pcm_s16le", target.name],
        cwd=out, check=True,
    )
    duration = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
         "default=noprint_wrappers=1:nokey=1", target],
        text=True,
    )
    return round(float(duration) * 1000)


def timestamp(milliseconds: int) -> str:
    seconds, rest = divmod(milliseconds, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02},{rest:03}"


def captions(cues: list[tuple[int, int, str]]) -> str:
    return "\n".join(
        f"{index}\n{timestamp(start)} --> {timestamp(end)}\n{text}\n"
        for index, (start, end, text) in enumerate(cues, 1)
    )


manifest = []
intro_cues = []
intro_elapsed = 0
for scene in scenes:
    source = (root / "narration" / f"{scene}.txt").read_text().strip()
    if not source:
        raise ValueError(f"Narration is empty for {scene}")
    elapsed = 0
    cues = []
    timings = []
    files = []
    for paragraph_number, paragraph in enumerate(source.split("\n\n"), 1):
        start = elapsed
        for sentence_number, sentence in enumerate(re.split(r"(?<=[.!?])\s+", paragraph), 1):
            target = out / f"{scene}-{paragraph_number}-{sentence_number}.wav"
            duration = write_audio(sentence, target)
            if duration <= 0:
                raise ValueError(f"Empty narration for {scene}")
            cues.append((elapsed, elapsed + duration, sentence.strip()))
            elapsed += duration
            files.append(target)
        timings.append({"startMs": start, "endMs": elapsed})
    playlist = out / f"{scene}.ffconcat"
    playlist.write_text("".join(f"file '{file.name}'\n" for file in files))
    wav = out / f"{scene}.wav"
    subprocess.run(
        ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
         "-f", "concat", "-i", playlist, "-c:a", "pcm_s16le", wav],
        check=True,
    )
    (out / f"{scene}.srt").write_text(captions(cues))
    if scene != "dashboard":
        intro_cues.extend((intro_elapsed + start, intro_elapsed + end, text) for start, end, text in cues)
        intro_elapsed += elapsed
    manifest.append({
        "scene": scene, "audio": wav.name, "durationMs": elapsed, "paragraphs": timings,
        "sourceSha256": hashlib.sha256(source.encode()).hexdigest(),
        "wavSha256": hashlib.sha256(wav.read_bytes()).hexdigest(),
    })
    for file in files:
        file.unlink()
        file.with_suffix(".txt").unlink()
    playlist.unlink()

(out / "intro.srt").write_text(captions(intro_cues))
(out / "manifest.json").write_text(json.dumps({"engine": "flite", "voice": voice, "scenes": manifest}, indent=2) + "\n")
