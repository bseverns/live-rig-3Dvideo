# Education Spine: Audio → Control Bus → 3D World (Offline + Live)

This is a 3-lesson arc designed to make the project **teachable**—not just runnable.
It treats audio visualization as **instrument design**: you build a control system, then decide what it means.

Assumed session length: **90 minutes** each (works at 60–120 minutes with pacing tweaks).

---

## Big Idea
A song is a moving body.  
We don’t “draw the waveform.” We build a **control bus**—a set of normalized channels (0..1)—and let that bus
conduct geometry, light, and motion.

**Control bus channels (shared across tools):**
- `rms` (loudness / mass)
- `low`, `mid`, `high` (band energies)
- `onset` (transient hits)
- `centroid` (brightness)
- `pulse` (onset with decay: “impact that lingers”)
- `beat` (optional impulses)

When these channels exist, you can:
- render offline in Blender
- perform live in Processing or TouchDesigner
- keep the *same musical logic* while changing the medium

---

## Learning Outcomes
Students will be able to:
1. Explain and compute a **control bus** from audio (and why smoothing matters).
2. Map control channels to **3D form + light** in a way that reads musically (not randomly).
3. Build a basic **live pipeline** that outputs visuals via Syphon, and articulate reliability tradeoffs.

---

## Materials & Setup
### Offline
- Python 3
- `librosa`, `numpy`, `soundfile` (see `scripts/audio_to_csv.py`)
- Blender

### Live (choose one)
- Processing + Minim + Syphon for Processing (starter sketch in `processing/AudioVizSyphon/`)
- TouchDesigner (optional; see `docs/live_touchdesigner.md`)

### Audio
- Provide at least two contrasting tracks:
  - boom-bap (pocket + punch)
  - punk (pressure + density)

---

# Lesson 1 — Building the Control Bus (Audio → Channels)

### Theme
**Make the invisible measurable.** Then make it playable.

### Objectives
- Understand what each channel represents musically.
- Generate a per-frame CSV control bus from an audio file.
- Compare raw vs smoothed signals and decide which should drive *mass* vs *light*.

### Warm-up (10 min)
Listen to a 30–60s excerpt. Ask:
- Where are the “hits”?
- Where is the “weight”?
- Where is the “brightness”?
Translate into channels:
- hits → `onset` / `pulse`
- weight → `low` / `rms`
- brightness → `centroid` / `high`

### Core Build (45–55 min)
1) Run the extractor:
```bash
python3 scripts/audio_to_csv.py your_track.wav -o out/controls.csv --fps 30 --preset boom
```

2) Inspect the CSV:
- Verify values are 0..1
- Spot-check a handful of frames around a big hit:
  - `pulse` should spike then decay
  - `rms` should feel slower

3) Mini-experiment:
- Generate both presets:
```bash
python3 scripts/audio_to_csv.py your_track.wav -o out/boom.csv --fps 30 --preset boom
python3 scripts/audio_to_csv.py your_track.wav -o out/punk.csv --fps 30 --preset punk
```
Discuss: how does smoothing change the “character” of a visualization?

### Studio Prompt (15 min)
Write a mapping plan (no software yet):
- What will `low` control? (shape? displacement? camera?)
- What will `pulse` control? (emission? strobe? filament bursts?)
- What will `centroid` control? (roughness? noise scale? color temperature?)

### Exit Ticket (5 min)
Students answer:
- Which channel should *never* be over-smoothed, and why?
- Which channel becomes useless if it isn’t smoothed, and why?

**Assessment (quick rubric)**
- Can name + explain at least 4 channels (✔/△/✘)
- CSV generated successfully (✔/△/✘)
- Mapping plan shows intention (✔/△/✘)

**Extensions**
- Add a “swing” channel (derived from beat intervals) for boom-bap.
- Add a “harshness” channel from upper-band energy ratios for punk.

---

# Lesson 2 — Offline Sculpture (CSV → Blender → Render)

### Theme
**Make a world you can still print as a still frame.**

### Objectives
- Import CSV into Blender as keyframed custom properties on `AUDIO_RIG`.
- Build a tiled ribbon/terrain mesh from the CSV excerpt.
- Construct the scrolling illusion: the world moves, the camera stays.

### Warm-up (5–10 min)
Show two 10s renders:
- one where everything jitters constantly
- one where mass moves slowly and light pops on hits
Discuss: what’s readable?

### Core Build (55–65 min)
1) In Blender, run:
- `blender/blender_import_csv.py` (set `CSV_PATH`)
- `blender/build_tiled_ribbon.py` (set `CSV_PATH`, choose `LOOP_FRAMES`, `TILE_COUNT`)

2) Confirm:
- `AUDIO_RIG` exists with properties (rms/low/mid/high…)
- `RIBBON_TERRAIN` exists with vertex attributes including `seam_mask`

3) Build the **scroll**
- Keep camera mostly fixed.
- Scroll via geometry nodes (preferred) or object X animation.

4) Add the portal fade
- Use `window_mask` in GN or the shader so the ribbon “enters” and “leaves” gracefully.

### Studio Prompt (15–20 min)
“Make it feel like the song has gravity.”
- Slow movement for mass (`rms`, `low`)
- Fast movement for light (`pulse`)

### Render Task (homework or in-class)
Render a 10–20 second loop:
- 1920×1080 @ 30 fps
- Optional alpha (Film → Transparent)

**Assessment**
- CSV imported + drives something real (✔/△/✘)
- One intentional mapping that reads musically (✔/△/✘)
- A render exists and loops (✔/△/✘)

**Extensions**
- Encode HAP (for performance playback).
- Create two mapping presets: boom-bap vs punk (same geometry, different response).

---

# Lesson 3 — Live Performance Pipeline (Audio → Visuals → Syphon)

### Theme
**The stage is not forgiving. Design for failure gracefully.**

### Objectives
- Build a minimal live system that outputs via Syphon.
- Compare live analysis vs offline analysis tradeoffs.
- Design a hybrid setup: offline backbone + live modulation.

### Warm-up (10 min)
Ask: “What can go wrong live?”
- CPU spikes
- audio input changes
- latency
- frame drops
- the room is louder than your source
- cables become narrative devices

Write three “fail-soft” strategies:
- clamp ranges
- limit complexity (filaments count caps)
- keep a stable fallback visual

### Core Build Option A (Processing) (45–60 min)
Open:
- `processing/AudioVizSyphon/AudioVizSyphon.pde`

Tasks:
- Confirm audio input works
- Confirm Syphon output appears in your receiving app
- Tune these live “knobs”:
  - band normalization thresholds
  - `pulseDecay`
  - filament count caps / step size

### Core Build Option B (TouchDesigner) (overview) (20–30 min)
If TD is available:
- Build the CHOP chain in `docs/live_touchdesigner.md`
- Export channels to geometry/shader parameters
- Send via Syphon Out TOP

### The Big Insight: Is TouchDesigner “required”?
No.
What’s required is **a channel-centered mindset**:
- you need stable signals (smoothed, normalized)
- you need triggers (gates, pulses)
- you need mapping discipline

TouchDesigner gives you this fast and visually.
Processing gives you this transparently and teachably.
Both can be stage-ready if you design for constraints.

### Final Project (30–60 min, can spill into a 4th session)
Build a hybrid performance patch:
- play your offline rendered loop as the “mass”
- use live audio channels to modulate:
  - color temperature
  - emission flashes
  - filament overlay density
  - feedback amount
  - masking / thresholding

Deliverables:
- 30–60s screen recording OR live demo
- 1-page “patch notes” explaining mappings + reliability choices

**Assessment**
- Live output is stable for 3 minutes (✔/△/✘)
- At least 3 channels mapped intentionally (✔/△/✘)
- Student can explain one tradeoff (accuracy vs stability vs latency) (✔/△/✘)

---

## Differentiation
- **Beginner:** use the provided Processing sketch; focus on tuning and mapping
- **Intermediate:** add a new channel (e.g. “harshness”), or implement beat pulse shaping
- **Advanced:** implement a proper onset detector; add a GUI control panel; add recording/playback of control bus

---

## Reflection Prompts (great for critique)
- When does a visualization become an *instrument* instead of an *illustration*?
- Which mappings felt honest to the music? Which felt decorative?
- What did you simplify for stability—and what did that simplification reveal?

---

## Instructor Notes: pacing + vibe
This work rewards calm iteration:
- one channel at a time
- one mapping at a time
- always keep one “home base” look you can return to

A good class motto:
**Make it readable. Then make it strange.**
