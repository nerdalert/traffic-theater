#!/usr/bin/env python3
"""Generate offline Flite narration, measured sentence captions, and click cues."""

from __future__ import annotations

import argparse
import array
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
NARRATION = ROOT / "narration"
MARKER = re.compile(r"^\[\[CLICK:\s*(.*?)\s*\]\]$")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def timestamp(frame: int, rate: int) -> str:
    millis = round(frame * 1000 / rate)
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    seconds, millis = divmod(millis, 1000)
    return f"{hours:02}:{minutes:02}:{seconds:02},{millis:03}"


def read_script(path: Path) -> list[tuple[str, str]]:
    items = []
    for line in path.read_text(encoding="utf-8").splitlines():
        value = line.strip()
        if not value:
            continue
        marker = MARKER.fullmatch(value)
        if marker:
            items.append(("click", marker.group(1)))
        else:
            items.append(("speech", value))
    if not any(kind == "speech" for kind, _ in items):
        raise ValueError(f"narration script has no speech: {path.name}")
    return items


def tts_clip(text: str, voice: str, rate: int, directory: Path, index: int) -> bytes:
    text_path = directory / f"sentence-{index:04}.txt"
    wav_path = directory / f"sentence-{index:04}.wav"
    text_path.write_text(text + "\n", encoding="utf-8")
    result = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-loglevel", "error",
            "-f", "lavfi", "-i", f"flite=textfile={text_path}:voice={voice}",
            "-ar", str(rate), "-ac", "1", "-c:a", "pcm_s16le", "-y", str(wav_path),
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode:
        raise RuntimeError(f"Flite failed for narration sentence {index}")
    with wave.open(str(wav_path), "rb") as wav:
        if (wav.getframerate(), wav.getnchannels(), wav.getsampwidth()) != (rate, 1, 2):
            raise ValueError("Flite output format changed")
        frames = array.array("h", wav.readframes(wav.getnframes()))
    first = next((i for i, sample in enumerate(frames) if sample != 0), None)
    last = next((i for i in range(len(frames) - 1, -1, -1) if frames[i] != 0), None)
    if first is None or last is None or last < first:
        raise ValueError("Flite returned an empty or silent narration sentence")
    frames = frames[first : last + 1]
    if sys.byteorder != "little":
        frames.byteswap()
    return frames.tobytes()


def make_segment(items: list[tuple[str, str]], voice: str, rate: int, lead_tail: int, gap: int, click_hold: int, temp: Path) -> tuple[bytes, list[dict[str, Any]], list[dict[str, Any]]]:
    pcm = bytearray(b"\0\0" * lead_tail)
    cursor = lead_tail
    captions: list[dict[str, Any]] = []
    clicks: list[dict[str, Any]] = []
    sentence_index = 0
    for position, (kind, value) in enumerate(items):
        if kind == "click":
            clicks.append({"action": value, "seconds": round((cursor + int(rate * 0.25)) / rate, 3), "frame": cursor + int(rate * 0.25)})
            pcm.extend(b"\0\0" * click_hold)
            cursor += click_hold
            continue
        sentence_index += 1
        speech = tts_clip(value, voice, rate, temp, sentence_index)
        start = cursor
        speech_frames = len(speech) // 2
        pcm.extend(speech)
        cursor += speech_frames
        captions.append({"startFrame": start, "endFrame": cursor, "text": value})
        next_is_marker = position + 1 < len(items) and items[position + 1][0] == "click"
        later_speech = any(next_kind == "speech" for next_kind, _ in items[position + 1 :])
        if later_speech and not next_is_marker:
            pcm.extend(b"\0\0" * gap)
            cursor += gap
    pcm.extend(b"\0\0" * lead_tail)
    return bytes(pcm), captions, clicks


def write_wav(path: Path, pcm: bytes, rate: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        wav.writeframes(pcm)


def verify_padding(pcm: bytes, lead_tail: int, expected_speech_frames: int | None = None) -> dict[str, int]:
    frames = array.array("h", pcm)
    if sys.byteorder != "little":
        frames.byteswap()
    if len(frames) < lead_tail * 2:
        raise ValueError("narration is shorter than the requested silence pads")
    if any(frames[:lead_tail]) or any(frames[-lead_tail:]):
        raise ValueError("narration does not have full digital silence at both ends")
    first = next((i for i, sample in enumerate(frames) if sample != 0), None)
    last = next((i for i in range(len(frames) - 1, -1, -1) if frames[i] != 0), None)
    if first != lead_tail or last != len(frames) - lead_tail - 1:
        raise ValueError("narration silence is not exactly one second at the segment boundaries")
    if expected_speech_frames is not None and len(frames) != expected_speech_frames:
        raise ValueError("audio frame count differs from generated segment timing")
    return {"frames": len(frames), "firstSpeechFrame": first, "lastSpeechFrame": last, "leadSilenceFrames": lead_tail, "tailSilenceFrames": lead_tail}


def write_srt(path: Path, captions: list[dict[str, Any]], rate: int, offset: int = 0) -> None:
    lines = []
    for index, cue in enumerate(captions, 1):
        start = cue["startFrame"] + offset
        end = cue["endFrame"] + offset
        lines.extend((str(index), f"{timestamp(start, rate)} --> {timestamp(end, rate)}", cue["text"], ""))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--voice", default="kal")
    parser.add_argument("--sample-rate", type=int, default=24000)
    args = parser.parse_args()
    try:
        if args.sample_rate != 24000:
            raise ValueError("the qualified media profile uses 24 kHz mono PCM")
        slides = [NARRATION / f"{index:02}.txt" for index in range(1, 13)]
        dashboard = NARRATION / "dashboard.txt"
        if any(not path.is_file() for path in [*slides, dashboard]):
            raise ValueError("one or more narration scripts are missing")
        output = args.output_dir.resolve()
        audio_dir = output / "audio"
        caption_dir = output / "captions"
        lead_tail = args.sample_rate
        gap = int(args.sample_rate * 0.18)
        click_hold = int(args.sample_rate * 1.2)
        segments = []
        utterance_index = 0
        with tempfile.TemporaryDirectory(prefix="native-narration-") as temporary:
            temp = Path(temporary)
            for path in [*slides, dashboard]:
                segment_id = "dashboard" if path.stem == "dashboard" else f"slide-{path.stem}"
                items = read_script(path)
                pcm, captions, clicks = make_segment(items, args.voice, args.sample_rate, lead_tail, gap, click_hold, temp)
                padding = verify_padding(pcm, lead_tail)
                wav_path = audio_dir / f"{segment_id}.wav"
                write_wav(wav_path, pcm, args.sample_rate)
                srt_path = caption_dir / "per-segment" / f"{segment_id}.srt"
                write_srt(srt_path, captions, args.sample_rate)
                duration_frames = len(pcm) // 2
                segments.append({
                    "id": segment_id,
                    "wav": wav_path,
                    "srt": srt_path,
                    "frames": duration_frames,
                    "durationSeconds": round(duration_frames / args.sample_rate, 3),
                    "sha256": sha256(wav_path.read_bytes()),
                    "padding": padding,
                    "captions": captions,
                    "clicks": clicks,
                    "scriptSha256": sha256(path.read_bytes()),
                })

        # Human-friendly aliases for the first, dashboard, and closing caption tracks.
        for source, target in ((segments[0], "intro.srt"), (segments[11], "closing.srt"), (segments[-1], "dashboard.srt")):
            (caption_dir / target).write_bytes(source["srt"].read_bytes())

        combined_pcm = bytearray()
        combined_captions: list[dict[str, Any]] = []
        combined_clicks: list[dict[str, Any]] = []
        segment_offsets: dict[str, int] = {}
        cursor = 0
        ordered = [*segments[:11], segments[-1], segments[11]]
        for segment in ordered:
            segment_offsets[segment["id"]] = cursor
            combined_pcm.extend(segment["wav"].read_bytes()[44:])
            combined_captions.extend({**cue, "segment": segment["id"]} for cue in segment["captions"])
            combined_clicks.extend({**cue, "segment": segment["id"], "seconds": round(cursor / args.sample_rate + cue["seconds"], 3)} for cue in segment["clicks"])
            cursor += segment["frames"]
        combined_path = audio_dir / "full-walkthrough.wav"
        write_wav(combined_path, bytes(combined_pcm), args.sample_rate)
        combined_srt: list[dict[str, Any]] = []
        for segment in ordered:
            combined_srt.extend({**cue, "segment": segment["id"]} for cue in segment["captions"])
        caption_lines = []
        cue_index = 0
        offset_frames = 0
        for segment in ordered:
            for cue in segment["captions"]:
                cue_index += 1
                caption_lines.extend((str(cue_index), f"{timestamp(cue['startFrame'] + offset_frames, args.sample_rate)} --> {timestamp(cue['endFrame'] + offset_frames, args.sample_rate)}", cue["text"], ""))
            offset_frames += segment["frames"]
        (caption_dir / "full-walkthrough.srt").write_text("\n".join(caption_lines), encoding="utf-8")

        dashboard_clicks = []
        dashboard_segment = segments[-1]
        walkthrough_base = sum(segment["frames"] for segment in ordered[:11])
        for cue in dashboard_segment["clicks"]:
            dashboard_clicks.append({
                "action": cue["action"],
                "dashboardSeconds": cue["seconds"],
                "walkthroughSeconds": round(walkthrough_base / args.sample_rate + cue["seconds"], 3),
            })
        if len(dashboard_clicks) != 5:
            raise ValueError("dashboard narration must contain four scene clicks and one reset click")
        (output / "dashboard-click-cues.json").write_text(json.dumps({"audio": "audio/dashboard.wav", "cues": dashboard_clicks}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

        manifest = {
            "voice": f"Flite {args.voice} (offline synthetic speech)",
            "sampleRateHz": args.sample_rate,
            "channels": 1,
            "format": "PCM signed 16-bit little-endian WAV",
            "requiredSilenceSecondsAtEachSegmentBoundary": 1,
            "silenceVerification": "exact one-second digital zero pad before first nonzero narration sample and after last nonzero sample",
            "order": [segment["id"] for segment in ordered],
            "segments": [
                {key: segment[key] for key in ("id", "durationSeconds", "sha256", "scriptSha256", "padding")}
                for segment in segments
            ],
            "fullWalkthrough": {"durationSeconds": round(cursor / args.sample_rate, 3), "sha256": sha256(combined_path.read_bytes())},
            "dashboardClickCues": "dashboard-click-cues.json",
        }
        (output / "audio-manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"PASS generated {len(segments)} narrated segments and full walkthrough; exact silence and measured sentence captions verified")
        print(f"PASS full walkthrough duration {manifest['fullWalkthrough']['durationSeconds']:.2f} seconds; dashboard click cues {len(dashboard_clicks)}")
        return 0
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError):
        print("FAIL offline narration generation or silence/caption validation", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
