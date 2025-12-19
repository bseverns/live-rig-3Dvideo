# Geometry Nodes Blueprint: Scrolling Terrain → Glitch Mass → Filaments

Attach a GN modifier to `RIBBON_TERRAIN` and build a single node group that:
- scrolls the ribbon through a window
- computes/stores `window_mask`
- displaces by loop-safe noise
- generates a mass (mesh→volume→mesh)
- generates filaments (curves)

## Named attributes available on the mesh
From the ribbon builder:
- rms, low, mid, high, centroid, onset, pulse
- seam_mask (0 at tile seams → 1 in tile middle)

## Node group inputs (suggested)
Scroll, WindowLen, WindowFade, LoopFrames, Orbit,
TerrainWarp, GlitchAmp, GlitchScale,
VoxelSize, MassSmooth,
FilDensity, FilLength, FilRadius, FilJitter

## Build order
1) **Scroll** in GN: Set Position offset (-Scroll,0,0)
2) **Window mask**:
   - d = abs(Position.x)
   - Map Range d from (half-WindowFade..half) to (1..0), clamp
   - Store Named Attribute: window_mask
3) **Loop-safe time**:
   - phase = 2π * frac(Frame / LoopFrames)
   - Tloop = (sin(phase), cos(phase), 0) * Orbit
4) **Displacement** along Normal:
   - noiseVec = Position*GlitchScale + Tloop
   - warpStrength   = TerrainWarp*(0.35 + rms)
   - glitchStrength = GlitchAmp*(0.15 + 0.85*pulse + 0.35*centroid)
   - Offset = Normal * NoiseValue * (warpStrength + glitchStrength) * seam_mask * window_mask
5) **Mass branch**:
   - Mesh to Volume (VoxelSize) → Volume to Mesh → optional smooth
6) **Filaments**:
   - Distribute Points density ≈ FilDensity*(0.25 + rms)*window_mask*seam_mask + FilDensity*2*pulse
   - Curve Line along (Normal + jitter) with length FilLength*(0.35 + high + 1.2*pulse)
   - Curve to Mesh with radius FilRadius
7) Join geometry and output.

## Driver for Scroll (looped)
Driver expression for GN input `Scroll`:
`((frame-1) % LOOP_FRAMES) * X_STEP`

Store `X_STEP` and `LOOP_FRAMES` on the object (builder script does this).
