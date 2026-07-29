#!/usr/bin/env python3
"""
Diagonal Image Blending
1. Build a gradient mask along a line at a given angle through the image center.
2. Composite two images with Pillow using that mask.
3. Expose CLI, library, and byte-output helpers for the web API.
"""

from __future__ import annotations

import argparse
import io
import math
import sys
from typing import Literal

from PIL import Image

DirectionPreset = Literal["tl-br", "tr-bl"]

DIRECTION_PRESETS: dict[DirectionPreset, float] = {
    "tl-br": 45.0,
    "tr-bl": 135.0,
}


def log_step(message: str) -> None:
    """Write a progress line to stderr."""
    print(f"[*] {message}", file=sys.stderr)


def direction_to_angle(direction: DirectionPreset) -> float:
    """Map a legacy direction preset to angle_degrees."""
    return DIRECTION_PRESETS[direction]


def build_blend_mask(
    width: int,
    height: int,
    blend_width: int,
    angle_degrees: float,
    flip: bool = False,
) -> Image.Image:
    """
    Build a grayscale mask for blending two images.

    Inputs: image dimensions, blend band width, line angle, optional flip.
    Outputs: PIL 'L' mode mask (255 = img1, 0 = img2).
    """
    mask = Image.new("L", (width, height), 0)
    pixels = mask.load()

    cx = (width - 1) / 2
    cy = (height - 1) / 2
    theta = math.radians(angle_degrees)
    sin_theta = math.sin(theta)
    cos_theta = math.cos(theta)
    half_band = blend_width / 2

    for x in range(width):
        for y in range(height):
            distance = (x - cx) * sin_theta + (y - cy) * cos_theta
            if flip:
                distance = -distance

            if distance < -half_band:
                pixels[x, y] = 255
            elif distance > half_band:
                pixels[x, y] = 0
            else:
                alpha = int(255 * (0.5 - distance / blend_width))
                pixels[x, y] = max(0, min(255, alpha))

    return mask


def blend_images(
    img1: Image.Image,
    img2: Image.Image,
    blend_width: int = 100,
    angle_degrees: float = 45.0,
    flip: bool = False,
) -> Image.Image:
    """
    Blend two PIL images along a line at angle_degrees through the center.

    Inputs: two images and blend parameters.
    Outputs: blended RGBA image (img2 resized to match img1 if needed).
    """
    if img1.size != img2.size:
        img2 = img2.resize(img1.size, Image.Resampling.LANCZOS)

    if img1.mode != "RGBA":
        img1 = img1.convert("RGBA")
    if img2.mode != "RGBA":
        img2 = img2.convert("RGBA")

    width, height = img1.size
    mask = build_blend_mask(width, height, blend_width, angle_degrees, flip)
    return Image.composite(img1, img2, mask)


def blend_to_bytes(
    img1: Image.Image,
    img2: Image.Image,
    blend_width: int = 100,
    angle_degrees: float = 45.0,
    flip: bool = False,
    image_format: str = "PNG",
) -> bytes:
    """
    Blend two images and return encoded bytes.

    Inputs: same as blend_images plus output format (PNG or JPEG).
    Outputs: encoded image bytes.
    """
    result = blend_images(img1, img2, blend_width, angle_degrees, flip)
    buffer = io.BytesIO()

    if image_format.upper() in {"JPEG", "JPG"}:
        result.convert("RGB").save(buffer, format="JPEG", quality=95)
    else:
        result.save(buffer, format="PNG")

    return buffer.getvalue()


def diagonal_stitch_gradient(
    img1_path: str,
    img2_path: str,
    output_path: str,
    blend_width: int = 100,
    direction: DirectionPreset = "tl-br",
) -> Image.Image:
    """
    Legacy path-based wrapper using direction presets.

    Prefer blend_images() with angle_degrees directly for new code.
    """
    log_step("Loading images...")
    img1 = Image.open(img1_path)
    img2 = Image.open(img2_path)

    angle_degrees = direction_to_angle(direction)
    log_step(
        f"Blending at {angle_degrees}° with blend width {blend_width}px "
        f"(direction preset: {direction})"
    )

    result = blend_images(img1, img2, blend_width, angle_degrees, flip=False)

    if output_path.lower().endswith((".jpg", ".jpeg")):
        result = result.convert("RGB")

    log_step(f"Saving result to: {output_path}")
    if output_path.lower().endswith((".jpg", ".jpeg")):
        result.save(output_path, quality=95)
    else:
        result.save(output_path)

    log_step("Done.")
    return result


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments."""
    parser = argparse.ArgumentParser(
        description="Blend two images along an angled line with a soft gradient."
    )
    parser.add_argument(
        "image1", help="Path to first image (img1 side of blend line)")
    parser.add_argument(
        "image2", help="Path to second image (img2 side of blend line)")
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        help="Path to save the blended result",
    )
    parser.add_argument(
        "--angle",
        type=float,
        default=45.0,
        help="Blend line angle in degrees, 0–360 (default: 45)",
    )
    parser.add_argument(
        "--blend-width",
        type=int,
        default=100,
        help="Gradient transition width in pixels (default: 100)",
    )
    parser.add_argument(
        "--flip",
        action="store_true",
        help="Swap which image appears on each side of the blend line",
    )
    parser.add_argument(
        "--direction",
        choices=sorted(DIRECTION_PRESETS),
        help="Legacy preset that overrides --angle (tl-br=45°, tr-bl=135°)",
    )
    return parser.parse_args(argv)


def validate_blend_params(
    blend_width: int,
    angle_degrees: float,
) -> None:
    """Validate blend parameters; raises ValueError on invalid input."""
    if blend_width < 1 or blend_width > 2000:
        raise ValueError("blend_width must be between 1 and 2000")
    if angle_degrees < 0 or angle_degrees > 360:
        raise ValueError("angle_degrees must be between 0 and 360")


def main(argv: list[str] | None = None) -> None:
    """CLI entry: load images, blend, save."""
    args = parse_args(argv)

    angle_degrees = (
        direction_to_angle(args.direction) if args.direction else args.angle
    )

    try:
        validate_blend_params(args.blend_width, angle_degrees)
    except ValueError as exc:
        log_step(f"Error: {exc}")
        sys.exit(1)

    log_step("Loading images...")
    img1 = Image.open(args.image1)
    img2 = Image.open(args.image2)

    log_step(
        f"Blending at {angle_degrees}° with blend width {args.blend_width}px"
    )
    result = blend_images(
        img1,
        img2,
        blend_width=args.blend_width,
        angle_degrees=angle_degrees,
        flip=args.flip,
    )

    output_path = args.output
    if output_path.lower().endswith((".jpg", ".jpeg")):
        result = result.convert("RGB")
        result.save(output_path, quality=95)
    else:
        result.save(output_path)

    log_step(f"Saved blended image to {output_path}")


if __name__ == "__main__":
    main()
