# Live: TouchDesigner (CHOP-centered)

TouchDesigner isn’t a requirement, but CHOP workflows are often the *most direct* live path:
- channels everywhere
- smoothing/triggering is first-class
- export channels into SOP/TOP/GLSL params easily

Core CHOP chain:
Audio Device In → Audio Spectrum → Analyze/Math → Lag → Trigger/Logic → Export

Hybrid reliability tip:
Use offline-rendered HAP clips as the “backbone” and modulate them live with CHOP channels.
