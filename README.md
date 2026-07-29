# DiagonalBlend

Blend two images along an angled line with a soft gradient transition. Originally built for comparing light and dark mode screenshots of the same page, but works for any pair of same-scene images.

The tool builds a grayscale mask along a line through the image center, then composites the two images with Pillow.

## Example

Two screenshots of the same dashboard — light mode and dark mode — blended at a 45° angle:

| Image 1 (light)                                     | Image 2 (dark)                                    |
| --------------------------------------------------- | ------------------------------------------------- |
| ![Light mode dashboard](docs/images/light-mode.png) | ![Dark mode dashboard](docs/images/dark-mode.png) |

**Blended result** (`--angle 45 --blend-width 80`):

![Blended light and dark mode](docs/images/blended.png)

## Features

- **Web UI** — drag-and-drop upload, live preview, PNG download
- **Custom angle** — rotate the blend line from 0° to 360°
- **Blend width** — control how soft or sharp the transition is
- **Flip sides** — swap which image appears on each side of the line
- **CLI** — blend images from the command line
- **Python API** — import and call `blend_images()` directly

## Requirements

- Python 3.10+
- [pipx](https://pipx.pypa.io/) (for CLI install — `./install.sh` will guide you if it is missing)

## Installation

Recommended — installs `diag_blend` on your PATH (no venv activation needed):

```bash
git clone https://github.com/CampAsAChamp/DiagonalBlend.git
cd DiagonalBlend
./install.sh
diag_blend image1.png image2.png -o blended.png
```

If `./install.sh` reports pipx is missing, install it once then re-run:

```bash
brew install pipx && pipx ensurepath   # macOS
# restart your shell, then ./install.sh again
```

### Development install

For running tests and the web UI locally:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

## Web UI

Start the server:

```bash
uvicorn app:app --app-dir src --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000).

1. Drop or browse for **Image 1** and **Image 2**
2. Adjust **Angle**, **Blend width**, and **Flip sides**
3. Preview updates automatically after each change
4. Click **Download PNG** to save the result

## CLI

```bash
diag_blend image1.png image2.png -o blended.png --angle 45 --blend-width 150
diag_blend image1.png image2.png -o out.jpg --direction tl-br
```

### Flags

| Flag             | Default      | Description                                                         |
| ---------------- | ------------ | ------------------------------------------------------------------- |
| `-o`, `--output` | *(required)* | Output file path                                                    |
| `--angle`        | 45           | Blend line angle in degrees (0–360)                                 |
| `--blend-width`  | 100          | Gradient transition width in pixels                                 |
| `--flip`         | off          | Swap img1/img2 sides                                                |
| `--direction`    | —            | Legacy preset: `tl-br` (45°) or `tr-bl` (135°); overrides `--angle` |

## Python library

```python
from PIL import Image
from diagonal_blend import blend_images

img1 = Image.open("dark.png")
img2 = Image.open("light.png")
result = blend_images(img1, img2, blend_width=150, angle_degrees=45, flip=False)
result.save("blended.png")
```

After `pip install -e .` or `./install.sh`, import directly: `from diagonal_blend import blend_images`.

## API

`POST /api/blend` — multipart form upload.

| Field           | Type  | Default | Description             |
| --------------- | ----- | ------- | ----------------------- |
| `image1`        | file  | —       | First image             |
| `image2`        | file  | —       | Second image            |
| `blend_width`   | int   | 150     | Gradient width (1–2000) |
| `angle_degrees` | float | 45      | Blend angle (0–360)     |
| `flip`          | bool  | false   | Swap sides              |

Returns a PNG image.

Example:

```bash
curl -X POST http://127.0.0.1:8000/api/blend \
  -F "image1=@dark.png" \
  -F "image2=@light.png" \
  -F "blend_width=150" \
  -F "angle_degrees=45" \
  -F "flip=false" \
  -o blended.png
```

## Parameters

| Parameter       | Default | Description                                                                 |
| --------------- | ------- | --------------------------------------------------------------------------- |
| `angle_degrees` | 45      | Angle of the blend line from horizontal (0° = horizontal, 90° = vertical)   |
| `blend_width`   | 100     | Width of the gradient band in pixels; smaller values produce a sharper edge |
| `flip`          | false   | Reverses which image appears on each side of the blend line                 |

## Development

```bash
pytest                            # run tests
uvicorn app:app --app-dir src --reload   # local dev server
```

### VS Code / Cursor

Use **Terminal → Run Task** or the Command Palette (`Tasks: Run Task`):

| Task                     | What it does                                 |
| ------------------------ | -------------------------------------------- |
| **Install dependencies** | `pip install -e ".[dev]"`                      |
| **Dev: Start Web UI**    | uvicorn with reload at http://127.0.0.1:8000 |
| **Test: pytest**         | run the test suite (default test task)       |

Use **Run and Debug** (`F5`) for launch configs:

| Configuration            | What it does                                                              |
| ------------------------ | ------------------------------------------------------------------------- |
| **Web UI**               | debug the FastAPI server (breakpoints in `src/app.py`)                    |
| **Tests: all**           | debug all pytest tests                                                    |
| **Tests: current file**  | debug tests in the open file                                              |
| **CLI: diag_blend**      | debug the CLI (edit `args` in `.vscode/launch.json` for your image paths) |
| **Python: current file** | run/debug the open Python file with `src` on `PYTHONPATH`                 |

## Project layout

```
DiagonalBlend/
├── src/
│   ├── diagonal_blend.py   # core blend logic and CLI
│   └── app.py              # FastAPI server
├── ui/                 # web UI (HTML, CSS, JS)
├── tests/              # pytest suite
├── install.sh          # pipx install script (puts diag_blend on PATH)
├── pyproject.toml
├── pytest.ini
├── requirements.txt    # convenience alias for pip install -e ".[dev]"
└── .vscode/            # tasks, launch configs, workspace settings
```
