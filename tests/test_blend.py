"""Unit tests for diagonal_blend core."""

from __future__ import annotations

import io

import pytest
from PIL import Image

from diagonal_blend import (
    blend_images,
    build_blend_mask,
    direction_to_angle,
    validate_blend_params,
)


def solid_image(size: tuple[int, int], color: tuple[int, int, int]) -> Image.Image:
    """Create a solid RGBA image."""
    image = Image.new("RGBA", size, (*color, 255))
    return image


def dominant_channel(pixel: tuple[int, ...]) -> str:
    """Return the dominant RGB channel name for a pixel."""
    r, g, b = pixel[:3]
    if r >= g and r >= b:
        return "red"
    if b >= r and b >= g:
        return "blue"
    return "green"


class TestBuildBlendMask:
    def test_mask_extremes(self) -> None:
        mask = build_blend_mask(20, 20, blend_width=4,
                                angle_degrees=0, flip=False)
        assert mask.getpixel((10, 0)) == 255
        assert mask.getpixel((10, 19)) == 0

    def test_mask_gradient_center(self) -> None:
        mask = build_blend_mask(21, 21, blend_width=10,
                                angle_degrees=0, flip=False)
        center = mask.getpixel((10, 10))
        assert 120 <= center <= 136

    def test_build_blend_mask_dimensions(self) -> None:
        mask = build_blend_mask(30, 40, blend_width=8, angle_degrees=45)
        assert mask.size == (30, 40)


class TestBlendImages:
    def test_angle_0_horizontal(self) -> None:
        img1 = solid_image((20, 20), (255, 0, 0))
        img2 = solid_image((20, 20), (0, 0, 255))
        result = blend_images(
            img1, img2, blend_width=2, angle_degrees=0, flip=False
        )
        assert dominant_channel(result.getpixel((10, 2))) == "red"
        assert dominant_channel(result.getpixel((10, 18))) == "blue"

    def test_angle_90_vertical(self) -> None:
        img1 = solid_image((20, 20), (255, 0, 0))
        img2 = solid_image((20, 20), (0, 0, 255))
        result = blend_images(
            img1, img2, blend_width=2, angle_degrees=90, flip=False
        )
        assert dominant_channel(result.getpixel((2, 10))) == "red"
        assert dominant_channel(result.getpixel((18, 10))) == "blue"

    def test_flip_swaps_sides(self) -> None:
        img1 = solid_image((20, 20), (255, 0, 0))
        img2 = solid_image((20, 20), (0, 0, 255))
        normal = blend_images(
            img1, img2, blend_width=2, angle_degrees=0, flip=False
        )
        flipped = blend_images(
            img1, img2, blend_width=2, angle_degrees=0, flip=True
        )
        assert dominant_channel(normal.getpixel((10, 2))) == "red"
        assert dominant_channel(flipped.getpixel((10, 2))) == "blue"

    def test_blend_width_small(self) -> None:
        img1 = solid_image((20, 20), (255, 0, 0))
        img2 = solid_image((20, 20), (0, 0, 255))
        result = blend_images(
            img1, img2, blend_width=1, angle_degrees=0, flip=False
        )
        assert dominant_channel(result.getpixel((10, 8))) == "red"
        assert dominant_channel(result.getpixel((10, 12))) == "blue"

    def test_resize_mismatch(self) -> None:
        img1 = solid_image((20, 20), (255, 0, 0))
        img2 = solid_image((10, 10), (0, 0, 255))
        result = blend_images(
            img1, img2, blend_width=2, angle_degrees=0, flip=False
        )
        assert result.size == (20, 20)
        assert dominant_channel(result.getpixel((10, 18))) == "blue"


class TestHelpers:
    def test_direction_to_angle(self) -> None:
        assert direction_to_angle("tl-br") == 45.0
        assert direction_to_angle("tr-bl") == 135.0

    def test_validate_blend_params_rejects_invalid(self) -> None:
        with pytest.raises(ValueError):
            validate_blend_params(0, 45)
        with pytest.raises(ValueError):
            validate_blend_params(100, -1)
        with pytest.raises(ValueError):
            validate_blend_params(100, 361)

    def test_validate_blend_params_accepts_valid(self) -> None:
        validate_blend_params(100, 45)
        validate_blend_params(1, 360)
