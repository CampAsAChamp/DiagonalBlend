"""API tests for DiagonalBlend FastAPI app."""

from __future__ import annotations

import io

from fastapi.testclient import TestClient
from PIL import Image

from app import app

client = TestClient(app)


def make_png_bytes(size: tuple[int, int], color: tuple[int, int, int]) -> bytes:
    """Encode a solid-color PNG to bytes."""
    image = Image.new("RGB", size, color)
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def test_blend_endpoint_success() -> None:
    img1 = make_png_bytes((10, 10), (255, 0, 0))
    img2 = make_png_bytes((10, 10), (0, 0, 255))

    response = client.post(
        "/api/blend",
        files={
            "image1": ("img1.png", img1, "image/png"),
            "image2": ("img2.png", img2, "image/png"),
        },
        data={
            "blend_width": "4",
            "angle_degrees": "0",
            "flip": "false",
        },
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"
    assert len(response.content) > 0


def test_blend_endpoint_missing_image() -> None:
    img1 = make_png_bytes((10, 10), (255, 0, 0))

    response = client.post(
        "/api/blend",
        files={"image1": ("img1.png", img1, "image/png")},
        data={"blend_width": "4", "angle_degrees": "45"},
    )

    assert response.status_code == 422


def test_blend_endpoint_invalid_angle() -> None:
    img1 = make_png_bytes((10, 10), (255, 0, 0))
    img2 = make_png_bytes((10, 10), (0, 0, 255))

    response = client.post(
        "/api/blend",
        files={
            "image1": ("img1.png", img1, "image/png"),
            "image2": ("img2.png", img2, "image/png"),
        },
        data={
            "blend_width": "4",
            "angle_degrees": "-999",
            "flip": "false",
        },
    )

    assert response.status_code == 422


def test_index_served() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert "Diagonal Blend" in response.text
