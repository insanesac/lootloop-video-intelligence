# LootLoop | Video intelligence demo

A standalone portfolio edition of selected LootLoop ideas: local media analysis, ranked highlight candidates, subject-aware vertical framing and verified delivery artifacts.

This example uses transparent CPU motion analysis and a controlled moving-subject fixture, not a trained detector or semantic AI model. The complete commercial product, model stack, creator data, analytics and deployment configuration remain private.

## Inspect the result

[Original synthetic landscape video](examples/source.mp4) · [Portrait output](examples/vertical.mp4) · [Measured run manifest](examples/report.json)

The included sample render is a two-second, 360×640 H.264 clip. It passed a full FFmpeg decode and format check. This verifies delivery integrity, not semantic highlight accuracy.

## Run

Requires Python 3.10+, NumPy, FFmpeg and ffprobe (FFmpeg with libx264 on PATH).

```sh
python -m pip install -r requirements.txt
python demo.py --output demo-output
python -m unittest discover -s tests -v
```

Open `demo-output/source.mp4` and `demo-output/vertical.mp4`. The JSON report includes candidate timestamps, motion scores, tracking centers, output dimensions and SHA-256. The source is generated locally and contains no third-party footage. See the recorded [sample manifest](examples/report.json) and [sample render](examples/vertical.mp4).

To try your own authorized video:
```sh
python demo.py --input my-video.mp4 --output demo-output
```

The demo analyzes up to 30 seconds from the beginning, at 12 fps and 640×360. The input is letterboxed; the output is a 360×640 silent H.264 preview. It is not suitable for production-quality audio, HDR or arbitrary multi-person tracking.

## Architecture

```mermaid
flowchart LR
    A[Video intake] --> B[Decode sampled frames]
    B --> C[Motion-based activity scores]
    C --> D[Rank highlight windows]
    B --> E[Motion centroid and smoothing]
    D --> F[Dynamic 9:16 crop]
    E --> F
    F --> G[FFmpeg encode]
    G --> H[Probe, full decode and artifact hash]
```

| File | Purpose |
| --- | --- |
| video.py | Motion analysis, candidate ranking, crop and render |
| demo.py | Sample generation and CLI |
| docs/architecture.md | Design choices and real model integration boundary |
| tests/test_video.py | Ranking, tracking and actual media output tests |

No API keys, GPU, remote services, account credentials or third-party assets required. Motion scoring is an illustrative baseline, not measured semantic highlight quality.
