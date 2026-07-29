"""
FastAPI server for DiagonalBlend web UI and blend API.
"""

from __future__ import annotations

import io
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from PIL import Image

from diagonal_blend import blend_to_bytes, validate_blend_params

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

app = FastAPI(title="DiagonalBlend")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
def index() -> FileResponse:
    """Serve the web UI."""
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/api/blend")
async def blend(
    image1: UploadFile = File(...),
    image2: UploadFile = File(...),
    blend_width: int = Form(150),
    angle_degrees: float = Form(45.0),
    flip: bool = Form(False),
) -> Response:
    """Blend two uploaded images and return a PNG."""
    try:
        validate_blend_params(blend_width, angle_degrees)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    try:
        img1_bytes = await image1.read()
        img2_bytes = await image2.read()
        img1 = Image.open(io.BytesIO(img1_bytes))
        img2 = Image.open(io.BytesIO(img2_bytes))
    except Exception as exc:
        raise HTTPException(
            status_code=422, detail=f"Invalid image file: {exc}"
        ) from exc

    result_bytes = blend_to_bytes(
        img1,
        img2,
        blend_width=blend_width,
        angle_degrees=angle_degrees,
        flip=flip,
        image_format="PNG",
    )

    return Response(content=result_bytes, media_type="image/png")
