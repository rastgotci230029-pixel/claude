"""Rechelek logo intro. Usage: python make.py {wide|tall} [frame ...]  (needs bpy, numpy, opencv)."""
import sys, os, math, numpy as np, cv2, bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
mode = sys.argv[1]; only = [int(a) for a in sys.argv[2:]]
FPS, END, WIPE = 30, 255, 165

# ---------- trace the logo into shapes ----------
img = cv2.imread(f"{HERE}/assets/logo.png")
img = cv2.resize(img, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
img = cv2.GaussianBlur(img, (7, 7), 0)
b, g, r = [c.astype(int) for c in cv2.split(img)]
orange = ((r > 150) & (r - b > 90)).astype(np.uint8) * 255
black = ((r < 128) & (g < 128) & (b < 128)).astype(np.uint8) * 255

def shapes(mask):
    cs, h = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    out = []
    for i, c in enumerate(cs):
        if h[0][i][3] != -1 or cv2.contourArea(c) < 900: continue
        rings = [c] + [cs[j] for j in range(len(cs)) if h[0][j][3] == i and cv2.contourArea(cs[j]) > 200]
        out.append([cv2.approxPolyDP(x, 1.6, True)[:, 0, :].astype(float) for x in rings])
    return out

blk, org = shapes(black), shapes(orange)
allp = np.vstack([s[0] for s in blk + org])
mn, mx = allp.min(0), allp.max(0)
cen = (mn + mx) / 2; SC = 10.0 / (mx[0] - mn[0])

# ---------- scene ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = 24; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.render.resolution_x, sc.render.resolution_y = (1920, 1080) if mode == "wide" else (1080, 1920)
sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, END
sc.render.use_persistent_data = True
sc.view_settings.view_transform = "Standard"

def lin(h):
    return tuple(((int(h[i:i+2], 16) / 255 + 0.055) / 1.055) ** 2.4 for i in (0, 2, 4)) + (1,)

def mat(name, col, emit=0.0, rough=0.35):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = lin(col)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Emission Color"].default_value = lin(col)
    p.inputs["Emission Strength"].default_value = emit
    p.inputs["Specular IOR Level"].default_value = 0.25
    return m

def flat(name, col):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission"); o = nt.nodes.new("ShaderNodeOutputMaterial")
    e.inputs["Color"].default_value = lin(col); nt.links.new(e.outputs[0], o.inputs[0])
    return m

ORANGE = "E86A0A"
m_white = mat("white", "F4F1EC", 0.35)
m_orange = mat("orange", ORANGE, 0.55)
m_black = flat("black", "111111")
m_orange_flat = flat("oflat", ORANGE)

def make(name, rings, depth, m):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"
    cu.extrude = depth; cu.bevel_depth = 0.012; cu.bevel_resolution = 2; cu.offset = -0.012
    o0 = (rings[0].min(0) + rings[0].max(0)) / 2
    for ring in rings:
        sp = cu.splines.new("POLY"); sp.points.add(len(ring) - 1)
        for i, p in enumerate(ring):
            sp.points[i].co = ((p[0]-o0[0])*SC, -(p[1]-o0[1])*SC, 0, 1)
        sp.use_cyclic_u = True
    cu.materials.append(m)
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o)
    o.rotation_euler = (math.pi/2, 0, 0)
    home = Vector(((o0[0]-cen[0])*SC, 0, -(o0[1]-cen[1])*SC))
    o.location = home
    return o, home

def ease(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def back(t):
    t = min(max(t, 0), 1); c = 1.9
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
def bounce(t):
    t = min(max(t, 0), 1); n, d = 7.5625, 2.75
    if t < 1/d: return n*t*t
    if t < 2/d: t -= 1.5/d; return n*t*t + .75
    if t < 2.5/d: t -= 2.25/d; return n*t*t + .9375
    t -= 2.625/d; return n*t*t + .984375

# letters: right to left (Kurdish reading order)
blk.sort(key=lambda s: -s[0][:, 0].mean())
letters = [make(f"L{i}", s, 0.22, m_white) for i, s in enumerate(blk)]
dots, chevs = [], []
for i, s in enumerate(sorted(org, key=lambda s: -s[0][:, 0].mean())):
    w, h = s[0].max(0) - s[0].min(0)
    fill = cv2.contourArea(s[0].astype(np.float32)) / (w * h)
    (dots if fill > 0.68 else chevs).append(make(f"O{i}", s, 0.24, m_orange))
print("letters", len(letters), "dots", len(dots), "chevrons", len(chevs), flush=True)

def key(o, f):
    o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f); o.keyframe_insert("scale", frame=f)

for f in range(1, END + 1):
    for i, (o, h) in enumerate(letters):
        t = (f - 18 - i*7) / 34; e = back(t)
        o.location = h + Vector((0, (1-e)*2.5, -(1-e)*4.5))
        o.rotation_euler = (math.pi/2 - (1-e)*1.5, 0, 0)
        o.scale = (ease(t*2.2),) * 3; key(o, f)
    for i, (o, h) in enumerate(dots):
        t = (f - 66 - i*7) / 36
        o.location = h + Vector((0, 0, (1-bounce(t))*7))
        sq = max(0, 1 - abs(t - 0.364)*14) * 0.22
        o.scale = (1+sq, 1-sq, 1) if t > 0 else (0, 0, 0); key(o, f)
    for i, (o, h) in enumerate(chevs):
        t = (f - 108 - i*10) / 22; e = back(t)
        o.location = h + Vector((0, -(1-e)*9, (1-e)*(2.5 if h.z > 0 else -2.5)))
        o.rotation_euler = (math.pi/2, (1-ease(t))*2*math.pi, 0)
        o.scale = (1,1,1) if t > 0 else (0, 0, 0); key(o, f)

def plane(name, size, m, y):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, y, 0), rotation=(math.pi/2, 0, 0))
    o = bpy.context.object; o.name = name; o.data.materials.append(m); return o

plane("wall", 200, mat("bg", "121010", rough=0.8), 0.9)

# floating orange motes for depth
rng = np.random.default_rng(7)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
proto = bpy.context.object; proto.data.materials.append(mat("mote", ORANGE, 2.2)); proto.hide_render = True
motes = []
for i in range(46):
    o = proto.copy(); sc.collection.objects.link(o); o.hide_render = False
    x, z = rng.uniform(-9, 9), rng.uniform(-9, 9)
    if abs(x) < 6.2 and abs(z) < 2.6: z += 5 if z >= 0 else -5
    s = rng.uniform(0.012, 0.045); o.scale = (s, s, s)
    motes.append((o, x, rng.uniform(-2.5, 0.5), z, rng.uniform(0.2, 0.7)))
    for f in (1, END):
        o.location = (x, motes[-1][2], z + motes[-1][4]*f/FPS*0.5); o.keyframe_insert("location", frame=f)

# wipe: an orange disc, then a white disc that carries the black logo
def disc(name, m, y, start, dur):
    bpy.ops.mesh.primitive_circle_add(vertices=256, radius=1, fill_type="NGON", location=(0, y, 0), rotation=(math.pi/2, 0, 0))
    o = bpy.context.object; o.name = name; o.data.materials.append(m)
    for f in range(1, END + 1):
        t = min(max((f - start)/dur, 0), 1); s = 30 * t * t * (3 - 2*t)
        o.scale = (s, s, s); o.keyframe_insert("scale", frame=f)
        o.hide_render = s == 0; o.keyframe_insert("hide_render", frame=f)
    return o

# during the wipe the whole 3D logo is replaced by the flat brand version
disc("d_orange", m_orange_flat, -0.9, WIPE, 20)
disc("d_white", flat("paper", "FFFFFF"), -0.91, WIPE + 9, 22)
for i, s in enumerate(blk + org):
    o, h = make(f"F{i}", s, 0.001, m_black if i < len(blk) else m_orange_flat)
    o.location = h + Vector((0, -0.93, 0))
    for f, hid in ((1, True), (WIPE + 24, False)):
        o.hide_render = hid; o.keyframe_insert("hide_render", frame=f)
    for f in range(WIPE + 24, END + 1):
        t = ease((f - WIPE - 24)/18); k = 0.93 + 0.07*t + 0.025*(f - WIPE - 24)/(END - WIPE - 24)
        o.location = h*k + Vector((0, -0.93, 0)); o.scale = (k, k, k); key(o, f)

def light(name, loc, energy, col, size):
    l = bpy.data.lights.new(name, "AREA"); l.energy = energy; l.color = col; l.size = size
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
light("key", (-5, -7, 5), 500, (1, 0.95, 0.9), 4)
light("rim", (7, -2.5, -1), 220, (1, 0.45, 0.1), 2)
light("top", (1, -1.5, 5), 180, (1, 0.6, 0.25), 3)

w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = lin("0A0808")

cam = bpy.data.cameras.new("cam"); cam.lens = 60
co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co
fill = 0.62 if mode == "wide" else 0.82          # logo width as a share of frame width
hfov_w = 36 if mode == "wide" else 36 * 1080/1920  # sensor fit AUTO uses the long side
base = 10 / fill * cam.lens / hfov_w
for f in range(1, END + 1):
    t = ease((f - 1) / (WIPE + 20))
    d = base * (1.22 - 0.22*t); a = math.radians(-17) * (1 - t)
    el = math.radians(7) * (1 - t)
    pos = Vector((math.sin(a)*math.cos(el)*d, -math.cos(a)*math.cos(el)*d, math.sin(el)*d))
    co.location = pos; co.rotation_euler = (-pos).to_track_quat("-Z", "Y").to_euler()
    co.keyframe_insert("location", frame=f); co.keyframe_insert("rotation_euler", frame=f)

out = f"{HERE}/frames/{mode}"; os.makedirs(out, exist_ok=True)
for f in (only or range(1, END + 1)):
    p = f"{out}/{f:04d}.png"
    if not only and os.path.exists(p): continue   # resume where a stopped run left off
    sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
    print("done", f, flush=True)
