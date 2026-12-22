#!/usr/bin/env python3
"""UmbraEdit - Screenshot Annotation Tool.

This file is a part of UmbraEdit.

Copyright (C) 2026 B.D. Murphy and UmbraEdit contributors.

Generates annotated screenshots for documentation. Given a source image
and an annotation specification (regions with labels), draws circles/
rectangles with numbered/lettered identifiers and produces the output
image. Keeps annotation consistent and reproducible.

Usage:
    .venv/bin/python utils/annotate_shot.py \
        --input docs/source/images/Main_screen1.png \
        --output docs/source/images/Main_screen1_annotated.png \
        --spec '{"regions": [{"x": 100, "y": 200, "r": 80, "label": "①", "color": "red"}, {"x": 500, "y": 300, "w": 200, "h": 150, "label": "②", "color": "blue"}]}'

    # Or load spec from JSON file:
    .venv/bin/python utils/annotate_shot.py \
        --input Images/Main_screen1.png \
        --output docs/source/images/Main_screen1_annotated.png \
        --spec-file annotations/main_screen1.json

Annotation spec format (JSON):
{
  "regions": [
    {
      "type": "circle",      # or "rect"
      "x": 100,              # center X for circle, top-left X for rect
      "y": 200,              # center Y for circle, top-left Y for rect
      "r": 80,               # radius (circle only)
      "w": 200, "h": 150,    # width/height (rect only)
      "label": "①",          # label text (emoji, number, letter)
      "color": "red",        # CSS color name or #RRGGBB
      "width": 3,            # line width
      "font_size": 24        # label font size
    }
  ],
  "label_offset": [10, -10], # (dx, dy) offset for label from region center
  "background": "rgba(255,255,255,0.9)"  # label background
}

The tool also supports a simple declarative format for common cases:
    --circle 100,200,80,①,red
    --rect 500,300,200,150,②,blue
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont


# CSS color names to RGB tuples (subset used in docs)
CSS_COLORS = {
    "red": (220, 38, 38),
    "blue": (30, 144, 255),
    "green": (34, 197, 94),
    "orange": (249, 115, 22),
    "purple": (168, 85, 247),
    "pink": (236, 72, 153),
    "yellow": (234, 179, 8),
    "cyan": (6, 182, 212),
    "white": (255, 255, 255),
    "black": (0, 0, 0),
    "gray": (128, 128, 128),
    "grey": (128, 128, 128),
}


def parse_color(color: str) -> tuple[int, int, int]:
    """Parse CSS color name or #RRGGBB/#RGB to RGB tuple."""
    color = color.strip().lower()
    if color in CSS_COLORS:
        return CSS_COLORS[color]
    if color.startswith("#"):
        hex_color = color[1:]
        if len(hex_color) == 3:
            return tuple(int(c * 2, 16) for c in hex_color)
        if len(hex_color) == 6:
            return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    raise ValueError(f"Unknown color format: {color}")


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Load a font with fallback."""
    # Try common system fonts
    font_paths = [
        "/System/Library/Fonts/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/TTF/DejaVuSans.ttf",
        "/Library/Fonts/Arial.ttf",
    ]
    for path in font_paths:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass
    # Fallback to default
    return ImageFont.load_default()


def draw_annotation(
    draw: ImageDraw.ImageDraw,
    region: dict[str, Any],
    label_offset: tuple[int, int],
    label_bg: tuple[int, int, int, int],
) -> None:
    """Draw one annotation region (circle or rect) with its label."""
    rtype = region.get("type", "circle")
    color = parse_color(region.get("color", "red"))
    width = region.get("width", 3)
    label = region.get("label", "")
    font_size = region.get("font_size", 24)

    font = load_font(font_size)

    if rtype == "circle":
        x, y = region["x"], region["y"]
        r = region["r"]
        bbox = [x - r, y - r, x + r, y + r]
        draw.ellipse(bbox, outline=color, width=width)
        label_pos = (x + label_offset[0], y + label_offset[1])

    elif rtype == "rect":
        x, y = region["x"], region["y"]
        w, h = region["w"], region["h"]
        bbox = [x, y, x + w, y + h]
        draw.rectangle(bbox, outline=color, width=width)
        label_pos = (x + w // 2 + label_offset[0], y + h // 2 + label_offset[1])

    else:
        raise ValueError(f"Unknown region type: {rtype}")

    # Draw label with background
    if label:
        # Measure text
        try:
            bbox_text = draw.textbbox(label_pos, label, font=font)
        except AttributeError:
            # PIL < 9.2
            w_text, h_text = draw.textsize(label, font=font)
            bbox_text = (label_pos[0], label_pos[1], label_pos[0] + w_text, label_pos[1] + h_text)

        # Add padding
        pad = 4
        bg_bbox = (
            bbox_text[0] - pad,
            bbox_text[1] - pad,
            bbox_text[2] + pad,
            bbox_text[3] + pad,
        )
        draw.rectangle(bg_bbox, fill=label_bg, outline=color, width=1)
        draw.text(label_pos, label, fill=color, font=font)


def annotate_image(
    input_path: Path,
    output_path: Path,
    spec: dict[str, Any],
) -> None:
    """Apply annotations to an image and save the result."""
    img = Image.open(input_path).convert("RGBA")
    draw = ImageDraw.Draw(img)

    label_offset = tuple(spec.get("label_offset", [10, -10]))
    bg_color = spec.get("background", "rgba(255,255,255,0.9)")

    # Parse background color (may include alpha)
    if bg_color.startswith("rgba"):
        # rgba(r,g,b,a)
        import re
        m = re.match(r"rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?\)", bg_color)
        if m:
            r, g, b = map(int, m.group(1, 2, 3))
            a = int(float(m.group(4) or "1") * 255)
            label_bg = (r, g, b, a)
        else:
            label_bg = (255, 255, 255, 230)
    else:
        # Solid color
        r, g, b = parse_color(bg_color)
        label_bg = (r, g, b, 230)

    for region in spec.get("regions", []):
        draw_annotation(draw, region, label_offset, label_bg)

    # Save
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.suffix.lower() in (".jpg", ".jpeg"):
        img = img.convert("RGB")
    img.save(output_path)
    print(f"[cg]Annotated image saved:[e] {output_path}")


def parse_cli_regions(args) -> list[dict]:
    """Parse --circle and --rect CLI args into region dicts."""
    regions = []
    for circle in args.circle or []:
        # x,y,r,label,color
        parts = circle.split(",")
        if len(parts) < 4:
            raise ValueError(f"--circle needs x,y,r,label[,color]: {circle}")
        x, y, r, label = map(str.strip, parts[:4])
        color = parts[4] if len(parts) > 4 else "red"
        regions.append({"type": "circle", "x": int(x), "y": int(y), "r": int(r), "label": label, "color": color})

    for rect in args.rect or []:
        # x,y,w,h,label,color
        parts = rect.split(",")
        if len(parts) < 5:
            raise ValueError(f"--rect needs x,y,w,h,label[,color]: {rect}")
        x, y, w, h, label = map(str.strip, parts[:5])
        color = parts[5] if len(parts) > 5 else "red"
        regions.append({"type": "rect", "x": int(x), "y": int(y), "w": int(w), "h": int(h), "label": label, "color": color})

    return regions


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Annotate screenshots for UmbraEdit documentation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # JSON spec file
  %(prog)s -i Images/Main_screen1.png -o docs/source/images/Main_screen1_ann.png --spec-file annotations/main.json

  # Inline JSON
  %(prog)s -i Images/Main_screen1.png -o docs/source/images/Main_screen1_ann.png \\
    --spec '{"regions":[{"type":"circle","x":200,"y":300,"r":80,"label":"①","color":"red"}]}'

  # CLI shorthand
  %(prog)s -i Images/Main_screen1.png -o docs/source/images/Main_screen1_ann.png \\
    --circle 200,300,80,①,red --circle 500,400,60,②,blue

  # Rectangles
  %(prog)s -i Images/Main_scrn_Scene1.png -o docs/source/images/Main_scrn_Scene1_ann.png \\
    --rect 100,100,400,300,①,red --rect 600,200,250,200,②,blue
""",
    )
    parser.add_argument("-i", "--input", required=True, type=Path, help="Input image path")
    parser.add_argument("-o", "--output", required=True, type=Path, help="Output image path")
    parser.add_argument("--spec", help="Inline JSON annotation spec")
    parser.add_argument("--spec-file", type=Path, help="Path to JSON annotation spec file")
    parser.add_argument("--circle", action="append", help="Circle region: x,y,radius,label[,color]")
    parser.add_argument("--rect", action="append", help="Rect region: x,y,width,height,label[,color]")
    parser.add_argument("--label-offset", default="10,-10", help="Label offset dx,dy (default: 10,-10)")
    parser.add_argument("--background", default="rgba(255,255,255,0.9)", help="Label background color")
    parser.add_argument("--list-colors", action="store_true", help="List supported color names")
    args = parser.parse_args()

    if args.list_colors:
        print("Supported color names:", ", ".join(sorted(CSS_COLORS.keys())))
        return 0

    # Build spec from inputs
    spec: dict[str, Any] = {
        "regions": [],
        "label_offset": tuple(map(int, args.label_offset.split(","))),
        "background": args.background,
    }

    if args.spec:
        spec.update(json.loads(args.spec))
    elif args.spec_file:
        spec.update(json.loads(args.spec_file.read_text(encoding="utf-8")))

    # Add CLI regions
    cli_regions = parse_cli_regions(args)
    spec["regions"].extend(cli_regions)

    if not spec["regions"]:
        parser.error("No annotation regions specified (use --spec, --spec-file, --circle, or --rect)")

    if not args.input.is_file():
        print(f"::error::Input file not found: {args.input}")
        return 1

    try:
        annotate_image(args.input, args.output, spec)
    except Exception as exc:
        print(f"::error::Annotation failed: {exc}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
