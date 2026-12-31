# small-automation

Three small scripts for everyday jobs. Each is one file.

| Script | What it does |
|---|---|
| `multicam_offset.py` | finds where every camera file starts in a clean recording of the same concert |
| `loudness_map.py` | prints the loudness of a long recording minute by minute, to see songs and pauses |
| `apple_health_summary.py` | turns an Apple Health export into a short table, without sending it anywhere |

## Quick start

The first two need [uv](https://docs.astral.sh/uv/) and `ffmpeg`, the third one only Python 3.10 or newer.

```bash
uv run multicam_offset.py mix.wav camera1.mp4 camera2.mp4
uv run loudness_map.py mix.wav
python3 apple_health_summary.py export.xml
```

To get `export.xml`, open the Health app on the iPhone, tap your picture and choose Export All Health Data.

## How it works

`multicam_offset.py` takes several pieces of the camera sound and looks for each in the whole recording by cross-correlation. If the pieces agree, the offset is right. If the offsets drift, the clocks of the devices differ.

## Limits

- The camera must have recorded the sound of the event. Very loud, distorted sound may not match.
- `apple_health_summary.py` was tested on an invented export only.

## Tests

`uv run tests/test_scripts.py`

## Licence

[MIT](LICENSE). Much of the code was written by AI coding agents (Claude Code and Codex) under my direction.

## See also

[agent-housekeeping](https://github.com/dimaetoeto/agent-housekeeping), [russian-math-voice](https://github.com/dimaetoeto/russian-math-voice), [tts-extra-speech](https://github.com/dimaetoeto/tts-extra-speech).
