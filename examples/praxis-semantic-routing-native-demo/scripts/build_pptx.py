#!/usr/bin/env python3
"""Create the reviewed slide-image PowerPoint with updated speaker notes."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.util import Inches

from validate_native_evidence import validate


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--slides-dir", type=Path, required=True)
    parser.add_argument("--narration-dir", type=Path, default=Path(__file__).resolve().parents[1] / "narration")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--run-dir", type=Path)
    args = parser.parse_args()
    try:
        evidence = json.loads(args.evidence.read_text(encoding="utf-8"))
        validate(evidence, args.run_dir)
        narration = [args.narration_dir / f"{index:02}.txt" for index in range(1, 13)]
        if any(not path.is_file() for path in narration):
            raise ValueError("slide narration script is missing")
        slide_images = [args.slides_dir / f"{index:02}.png" for index in range(1, 13)]
        for path in slide_images:
            if not path.is_file():
                raise ValueError("rendered slide image is missing")
            with Image.open(path) as image:
                if image.size != (1920, 1080):
                    raise ValueError("rendered slide resolution differs from 1920x1080")

        presentation = Presentation()
        presentation.slide_width = Inches(13.333333)
        presentation.slide_height = Inches(7.5)
        blank = presentation.slide_layouts[6]
        expected_notes = []
        for index, (image_path, notes_path) in enumerate(zip(slide_images, narration, strict=True), start=1):
            slide = presentation.slides.add_slide(blank)
            slide.shapes.add_picture(str(image_path), 0, 0, width=presentation.slide_width, height=presentation.slide_height)
            notes = notes_path.read_text(encoding="utf-8").strip()
            if index == 11:
                notes += "\n\nAfter slide 11, switch to the dashboard and follow the click-by-click walkthrough. Present slide 12 after the dashboard."
            if index == 12:
                notes = "Present after the dashboard walkthrough.\n\n" + notes
            slide.notes_slide.notes_text_frame.text = notes
            expected_notes.append(notes)

        args.output.parent.mkdir(parents=True, exist_ok=True)
        presentation.save(args.output)
        reopened = Presentation(args.output)
        if len(reopened.slides) != 12:
            raise ValueError("PowerPoint slide count changed")
        for index, (slide, notes) in enumerate(zip(reopened.slides, expected_notes, strict=True), start=1):
            if slide.notes_slide.notes_text_frame.text != notes:
                raise ValueError(f"speaker notes were not preserved on slide {index}")
        manifest = {
            "result": "passed",
            "slideCount": len(reopened.slides),
            "slideResolution": "1920x1080",
            "presentationSizeInches": {"width": round(reopened.slide_width / 914400, 4), "height": round(reopened.slide_height / 914400, 4)},
            "speakerNotesVerified": True,
            "sourceRunId": evidence["source"]["runId"],
            "powerPointSha256": digest(args.output),
            "slideImagesSha256": [digest(path) for path in slide_images],
            "speakerNotesSha256": [hashlib.sha256(notes.encode()).hexdigest() for notes in expected_notes],
        }
        args.output.with_suffix(".manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    except (OSError, KeyError, TypeError, ValueError, json.JSONDecodeError):
        print("FAIL PowerPoint build rejected missing, mismatched, or unqualified inputs", file=sys.stderr)
        return 1
    print("PASS built 12-slide PowerPoint and verified updated speaker notes on every slide")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
