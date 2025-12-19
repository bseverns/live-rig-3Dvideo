# Audio→3D Visualization Pipelines (Offline + Live)

This repo is a **working notebook** for turning audio into **3D visuals** you can render offline (repeatable)
and/or run live (stage-ready).

A key idea: keep a stable “control bus” across tools:
- channel names: `rms`, `low`, `mid`, `high`, `onset`, `centroid`, `pulse`, `beat`
- values: normalized 0..1
- timing: per-frame for offline; per-tick for live

So you can prototype in Blender, then reuse the same musical logic live in Processing or TouchDesigner.

## Pipelines

### A) Offline (recommended first)
`audio file → Python features → CSV → Blender (AUDIO_RIG) → render → (optional) HAP`

- Python: `scripts/audio_to_csv.py`
- Blender CSV import: `blender/blender_import_csv.py`
- Ribbon/terrain builder: `blender/build_tiled_ribbon.py`
- Geometry Nodes blueprint: `docs/geometry_nodes_blueprint.md`

### B) Live (code-first)
`live audio → Processing features → 3D → Syphon out`

Starter sketch:
- `processing/AudioVizSyphon/AudioVizSyphon.pde`

### C) Live (channel-first)
`live audio → TouchDesigner CHOPs → SOP/GLSL → Syphon out`

Notes:
- `docs/live_touchdesigner.md`

## Quick start

1) Generate a CSV:
```bash
python3 scripts/audio_to_csv.py your_track.wav -o out/controls.csv --fps 30 --preset boom
```

2) In Blender:
- Run `blender/blender_import_csv.py` (set CSV path)
- Run `blender/build_tiled_ribbon.py` (set CSV path)
- Build GN using `docs/geometry_nodes_blueprint.md`

## License
MIT. See `LICENSE`.
