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

## Updating

After `git pull`, stop the running server with Ctrl+C and restart `bash start.sh` (add `--port 8766` if that is your port). Reload the page. A running Python process keeps the older export code even if its page files have changed; the page checks the export capabilities and reports the server address, reported version or HTTP error when the connected server does not support the update. Retry connection checks again without a full reload. If a port is already in use, stop that instance or choose a free port, then open the exact URL printed by the new server.

## Controls

- Choose the window or Doom silhouette scene. Each background plays forward and reverses with eased turns, without jumping back to its first frame. Countdown digits and audio always move forward. The preview stops at the selected export duration rather than restarting the composition.
- Change the headline, five unit labels, text colour, size and vertical position.
- Toggle months, days, hours, minutes and seconds independently. Remaining columns are centred, with no dangling separators. Hidden larger units accumulate into the next visible unit (hiding months and days shows total hours). Hide every column for a headline-only video.
- Include clock ticking extracted from your footage in the preview and export, with a volume slider or mute toggle. Audio defaults to on; old presets still load.
- Set a starting countdown or choose a local target date.
- Enable or disable rolling transitions.
- Play or scrub the preview; select 1–300 seconds, 24/30/60 fps and 720/1080/2160 square output.
- Export, follow rendering progress, cancel if needed and download the result.
- Save/load editable JSON presets. Exports are also kept in the local `exports/` folder.

Months are fixed 30-day units, including target-date formatting. Target dates are converted to a duration when export starts; the output is a rendered countdown, not a clock connected to the current time after export. The browser freezes its target duration when that date is selected. Starting an export resets the preview to the current target duration.

## Background quality

The source clips contain baked-in white lettering. Included clean plates use a white-text mask and classical inpainting, applied to each video frame. This approximates obscured pixels; it cannot recover the original hidden detail. Some smearing or variation remains, especially on the stained glass. Background loops ease forward and backward across the cleaned frames, so the end reconnects to the beginning without a cut. Slow sections use adjacent-frame blending; subtle blending artifacts are possible. New text in the original position covers much of this area. The source clips are retained in `originals/`; masks and a rebuilding tool are included for further refinement. This is an initial reconstruction, not a flawless clean master.

Backgrounds are processed at 1080×1080 / 24 fps. 2160p output upscales them; higher frame rates duplicate source frames. The custom typography approximates the reference with bundled DejaVu Sans. Clock ticking is enabled by default. Two consecutive recorded sounds from the window clip retain the original alternating tick–tock. They are placed in an exact two-second stereo cycle and scheduled once per second for either scene. Its impact lands at the middle of a rolling digit transition (120 ms after the second), or exactly on the second when rolling is off. Tick timing is independent of the scene-loop length. When the countdown reaches zero, ticking ends after the final sound decays; an already-zero countdown is silent. Disable Clock ticking for silent output. Preview scheduling and animation share a Web Audio clock; pause, seek and mute reschedule from the same timeline.

## Development

- `server.py`: standard-library HTTP server, settings validation, Pillow composition, FFmpeg export jobs.
- `web/index.html`, `web/app.mjs`, `web/timing.mjs`: dependency-free browser interface, Canvas preview and shared audio timeline.
- `assets/`: cleaned scenes, thumbnails, text-removal masks and bundled fonts.
- `tools/build_scene_loops.py`: rebuilds smooth forward/reverse background loops from the cleaned source scenes using Pillow and FFmpeg.
- `tools/rebuild_clock_audio.py`: optional NumPy/FFmpeg tool to rebuild the original alternating stereo tick/tock cycle.
- `tools/rebuild_backgrounds.py`: optional OpenCV plate reconstruction (`pip install opencv-python-headless numpy`). This is not needed to use the app.

The preview uses Canvas font metrics and the encoder uses Pillow, so small baseline/antialiasing differences are possible. The server binds only to localhost. Keep it local; it is not designed for public hosting. One export runs at a time. Closing a browser tab does not stop an active export; use Cancel or stop the server.

## Validation

Python syntax, browser JavaScript syntax and an end-to-end HTTP export were checked. Exports with AAC audio were checked for both scenes, including durations longer than their source loops, plus a silent export. Hidden-unit arithmetic and preview layout were also checked. Timing checks measure tick impacts in decoded MP4 audio, including scene-loop boundaries, and verify preview pause/resume, seeking and mute recovery against a deterministic audio clock. Scene-loop checks cover eased turns, frame continuity and a 14-second encoded export across a complete loop. Tests compare decoded audio with each original tick/tock waveform, check alternating phase after seeking, and check silence after reaching zero. Run `python tools/smoke_test.py`, `python tools/test_api.py`, `node tools/test_timing.mjs` , `node tools/test_preview.mjs` and `python tools/test_scene_loops.py` to repeat these checks (Node is only needed for development tests). Automated interactive browser testing could not run in the build environment because its Chromium binary was missing and browser downloads were blocked; please check the preview and preset controls on your machine.

Scene footage remains the property of its original rights holders. Bundled DejaVu font license is included separately.
