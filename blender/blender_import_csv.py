import bpy, csv
from pathlib import Path

CSV_PATH = r"/ABSOLUTE/PATH/TO/controls.csv"  # set this
RIG_NAME = "AUDIO_RIG"
START_FRAME = 1

def ensure_rig(name: str):
    obj = bpy.data.objects.get(name)
    if obj: return obj
    empty = bpy.data.objects.new(name, None)
    empty.empty_display_type = 'PLAIN_AXES'
    bpy.context.scene.collection.objects.link(empty)
    return empty

def set_linear(action):
    if not action: return
    for fcu in action.fcurves:
        for kp in fcu.keyframe_points:
            kp.interpolation = 'LINEAR'

def run():
    p = Path(CSV_PATH)
    if not p.exists(): raise FileNotFoundError(p)
    rig = ensure_rig(RIG_NAME)
    scene = bpy.context.scene

    with p.open("r", newline="") as f:
        r = csv.DictReader(f)
        fields = r.fieldnames or []
        if "frame" not in fields: raise ValueError("CSV must include 'frame'")
        chans = [k for k in fields if k not in ("frame","time")]
        for ch in chans:
            if ch not in rig.keys():
                rig[ch] = 0.0

        last = START_FRAME
        for row in r:
            fr = int(float(row["frame"])) + START_FRAME
            last = max(last, fr)
            for ch in chans:
                try: val = float(row[ch])
                except: val = 0.0
                rig[ch] = val
                rig.keyframe_insert(data_path=f'["{ch}"]', frame=fr)

        scene.frame_start = START_FRAME
        scene.frame_end = last
        if rig.animation_data and rig.animation_data.action:
            set_linear(rig.animation_data.action)

    print(f"Imported {p} -> {RIG_NAME} ({len(chans)} channels)")
    print(f"Scene range: {scene.frame_start}..{scene.frame_end}")

run()
