import bpy, bmesh, csv
from pathlib import Path

CSV_PATH   = r"/ABSOLUTE/PATH/TO/controls.csv"  # set this
OBJ_NAME   = "RIBBON_TERRAIN"

X_STEP     = 0.03
WIDTH      = 1.2
Z_SCALE    = 2.0
HEIGHT_COL = "low"

START_FRAME = 0
LOOP_FRAMES = 480
TILE_COUNT  = 3
SEAM_FADE_FRAC = 0.08
FRAME_STEP = 1

def smoothstep01(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return x*x*(3.0-2.0*x)

def seam_mask(tile_u: float, fade_frac: float) -> float:
    f = max(1e-6, min(0.49, fade_frac))
    a = smoothstep01(tile_u / f)
    b = smoothstep01((1.0 - tile_u) / f)
    return a*b

def f(row, key, default=0.0):
    try: return float(row.get(key, default))
    except: return float(default)

def run():
    p = Path(CSV_PATH)
    if not p.exists(): raise FileNotFoundError(p)
    with p.open("r", newline="") as fh:
        rows = list(csv.DictReader(fh))

    excerpt = rows[START_FRAME:START_FRAME+LOOP_FRAMES]
    if len(excerpt) < 2: raise ValueError("Excerpt too short.")
    excerpt = excerpt[::FRAME_STEP]
    loopN = len(excerpt)

    tiled = excerpt * TILE_COUNT
    total = len(tiled)

    mesh = bpy.data.meshes.new(OBJ_NAME)
    obj = bpy.data.objects.new(OBJ_NAME, mesh)
    bpy.context.scene.collection.objects.link(obj)

    bm = bmesh.new()
    layers = {name: bm.verts.layers.float.new(name) for name in [
        "amp","rms","low","mid","high","centroid","onset","pulse",
        "u","tile_u","tile_id","seam_mask"
    ]}

    half_w = WIDTH*0.5
    prevL = prevR = None

    for i, row in enumerate(tiled):
        x = i * X_STEP
        tile_id = int(i // loopN)
        within = int(i % loopN)
        tile_u = 0.0 if loopN <= 1 else (within / float(loopN-1))
        sm = seam_mask(tile_u, SEAM_FADE_FRAC)
        u = 0.0 if total <= 1 else (i / float(total-1))

        amp = f(row, HEIGHT_COL)
        z = amp * Z_SCALE

        vL = bm.verts.new((x, -half_w, z))
        vR = bm.verts.new((x,  half_w, z))

        for v in (vL, vR):
            v[layers["amp"]] = amp
            for k in ("rms","low","mid","high","centroid","onset","pulse"):
                v[layers[k]] = f(row, k)
            v[layers["u"]] = u
            v[layers["tile_u"]] = tile_u
            v[layers["tile_id"]] = float(tile_id)
            v[layers["seam_mask"]] = sm

        if prevL is not None:
            bm.faces.new((prevL, prevR, vR, vL))
        prevL, prevR = vL, vR

    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()

    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.shade_smooth()

    obj["X_STEP"] = X_STEP
    obj["LOOP_FRAMES"] = int(loopN)

    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = int(loopN)

    print(f"Built {OBJ_NAME}: tiles={TILE_COUNT}, tileFrames={loopN}, totalFrames={total}")

run()
