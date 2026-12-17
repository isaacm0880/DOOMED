# DOOMED

Doomsday Countdown Studio

A standalone local browser app for generating square countdown videos from the two supplied Doomsday scenes. Python renders frames and FFmpeg encodes H.264 MP4. No account, API key, Node installation or hosted service is needed.

## Start on CachyOS / Arch

Install Python and FFmpeg if necessary:

```sh
sudo pacman -S python ffmpeg
```

Extract this project, open a terminal inside its folder and run:

```sh
bash start.sh
```

Open **http://127.0.0.1:8765**. Leave the terminal running. Ctrl+C stops the app. The launcher creates a project-local virtual environment and installs Pillow; initial setup needs internet. Subsequent runs can use `.venv/bin/python server.py` without the package installation step. Use `bash start.sh --port 8766` if the default port is busy.

On Ubuntu/Debian, install `python3 python3-venv ffmpeg` first. Other operating systems can install Python 3.10+, Pillow and FFmpeg, then run `python server.py`.

## Controls

- Choose the window or Doom silhouette scene.
- Change the headline, five unit labels, text colour, size and vertical position.
- Set a starting countdown or choose a local target date.
- Enable or disable rolling transitions.
- Play or scrub the preview; select 1–300 seconds, 24/30/60 fps and 720/1080/2160 square output.
- Export, follow rendering progress, cancel if needed and download the result.
- Save/load editable JSON presets. Exports are also kept in the local `exports/` folder.

Months are fixed 30-day units, including target-date formatting. Target dates are converted to a duration when export starts; the output is a rendered countdown, not a clock connected to the current time after export. The browser freezes its target duration when that date is selected. Starting an export resets the preview to the current target duration.

## Background quality

The source clips contain baked-in white lettering. Included clean plates use a white-text mask and classical inpainting, applied to each video frame. This approximates obscured pixels; it cannot recover the original hidden detail. Some smearing or variation remains, especially on the stained glass and at scene-loop boundaries. New text in the original position covers much of this area. The source clips are retained in `originals/`; masks and a rebuilding tool are included for further refinement. This is an initial reconstruction, not a flawless clean master.

Backgrounds are processed at 1080×1080 / 24 fps. 2160p output upscales them; higher frame rates duplicate source frames. The custom typography approximates the reference with bundled DejaVu Sans. Output is currently silent; source audio is preserved in the originals but is not included in exports.

## Development

- `server.py`: standard-library HTTP server, settings validation, Pillow composition, FFmpeg export jobs.
- `web/index.html`: dependency-free browser interface and Canvas preview.
- `assets/`: cleaned scenes, thumbnails, text-removal masks and bundled fonts.
- `tools/rebuild_backgrounds.py`: optional OpenCV plate reconstruction (`pip install opencv-python-headless numpy`). This is not needed to use the app.

The preview uses Canvas font metrics and the encoder uses Pillow, so small baseline/antialiasing differences are possible. The server binds only to localhost. Keep it local; it is not designed for public hosting. One export runs at a time. Closing a browser tab does not stop an active export; use Cancel or stop the server.

## Validation

Python syntax, browser JavaScript syntax and an end-to-end HTTP export were checked. The exported file was successfully encoded. Automated interactive browser testing could not run in the build environment because its Chromium binary was missing and browser downloads were blocked; please check the preview and preset controls on your machine.

Scene footage remains the property of its original rights holders. Bundled DejaVu font license is included separately.
