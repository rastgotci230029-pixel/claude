extends SceneTree
## Builds low-poly 3D Kurdish villagers (and a few animals) from primitives,
## poses them for idle and walk cycles, and renders each look to a sprite
## sheet seen from the game's camera angle.
##
## Run (needs a real renderer, e.g. under xvfb):
##   godot --path . --audio-driver Dummy -s tools/bake_people.gd
## Output: assets/people/<look>.png and assets/people/people.json
##
## Sheet layout: 5 rows (S, SE, E, NE, N; the west side is mirrored at run
## time) x 12 columns (4 idle frames, then 8 walk frames).

const FW := 120
const FH := 168
const PITCH := 35.0          # camera degrees below the horizon
const ORTHO := 2.05          # vertical world units visible in a frame
const DIRS := [Vector2(0, 1), Vector2(1, 0.5), Vector2(1, 0), Vector2(1, -0.5), Vector2(0, -1)]
const OUT := "res://assets/people/"

var vp: SubViewport
var cam: Camera3D
var stage: Node3D
var outline_shader: Shader
var mats := {}

# ---------------------------------------------------------------- looks
# kind: man / woman / boy / girl / sheep / chicken / cat / dog
# c: main garment, c2: second garment (vest, jacket or trousers), sash, head
# (turban or scarf), skin, hair, age (0 young, 1 adult, 2 elder), prop
func looks() -> Dictionary:
	var L := {}
	# women
	L["w_red"] = {"kind": "woman", "c": "#b3262b", "c2": "#d9a441", "head": "#c8442f", "skin": "#e2b48c", "hair": "#2b1a12", "age": 0, "coins": true}
	L["w_green"] = {"kind": "woman", "c": "#1f7a4d", "c2": "#7a1f3d", "head": "#f2e3c4", "skin": "#d9a679", "hair": "#2b1a12", "age": 0, "coins": true}
	L["w_saffron"] = {"kind": "woman", "c": "#e0962a", "c2": "#2c3f7a", "head": "#9c2a2a", "skin": "#e8bd96", "hair": "#3a2416", "age": 1}
	L["w_blue"] = {"kind": "woman", "c": "#2f5fa8", "c2": "#e2b84a", "head": "#e9e2d0", "skin": "#d6a275", "hair": "#2b1a12", "age": 1}
	L["w_plum"] = {"kind": "woman", "c": "#6d2a5c", "c2": "#d59a3c", "head": "#d8573a", "skin": "#c9946a", "hair": "#2b1a12", "age": 1}
	L["w_teal"] = {"kind": "woman", "c": "#1f6f78", "c2": "#a8322d", "head": "#e5b13a", "skin": "#e2b48c", "hair": "#3a2416", "age": 1}
	L["w_elder"] = {"kind": "woman", "c": "#3b2f45", "c2": "#5c3a2e", "head": "#f1ece0", "skin": "#c9946a", "hair": "#d8d2c6", "age": 2, "prop": "cane"}
	L["w_elder2"] = {"kind": "woman", "c": "#5a2a22", "c2": "#2f2a3a", "head": "#e8dcc0", "skin": "#d6a275", "hair": "#cfc8bb", "age": 2}
	L["girl"] = {"kind": "girl", "c": "#d6457a", "c2": "#f0c24a", "head": "#f6d27a", "skin": "#e8bd96", "hair": "#2b1a12", "age": 0}
	# men
	L["m_olive"] = {"kind": "man", "c": "#6b6a3e", "c2": "#6b6a3e", "sash": "#a8322d", "head": "#262626", "skin": "#d6a275", "hair": "#20140d", "age": 0}
	L["m_grey"] = {"kind": "man", "c": "#7c7a74", "c2": "#7c7a74", "sash": "#d9a441", "head": "#7a1f1f", "skin": "#e2b48c", "hair": "#20140d", "age": 1}
	L["m_brown"] = {"kind": "man", "c": "#6e4b32", "c2": "#6e4b32", "sash": "#2f5f3a", "head": "#e9e2d0", "skin": "#c9946a", "hair": "#20140d", "age": 1}
	L["m_indigo"] = {"kind": "man", "c": "#2e3a5e", "c2": "#2e3a5e", "sash": "#c8442f", "head": "#262626", "skin": "#d9a679", "hair": "#20140d", "age": 1}
	L["m_khaki"] = {"kind": "man", "c": "#9a8a62", "c2": "#9a8a62", "sash": "#6d2a5c", "head": "#a8322d", "skin": "#e2b48c", "hair": "#3a2416", "age": 0}
	L["m_shepherd"] = {"kind": "man", "c": "#5c4a36", "c2": "#5c4a36", "sash": "#a8322d", "head": "#262626", "skin": "#c08a5e", "hair": "#20140d", "age": 1, "cloak": "#6e5838", "prop": "staff"}
	L["m_elder"] = {"kind": "man", "c": "#4d4a44", "c2": "#4d4a44", "sash": "#c9b48a", "head": "#f1ece0", "skin": "#c9946a", "hair": "#e6e1d6", "age": 2, "prop": "cane"}
	L["m_elder2"] = {"kind": "man", "c": "#5a4632", "c2": "#5a4632", "sash": "#7a1f1f", "head": "#262626", "skin": "#d6a275", "hair": "#cfc8bb", "age": 2}
	L["boy"] = {"kind": "boy", "c": "#3d6f9e", "c2": "#3d6f9e", "sash": "#e0962a", "head": "", "skin": "#e8bd96", "hair": "#20140d", "age": 0}
	# the player: an orange thread runs through both looks
	L["player_girl"] = {"kind": "woman", "c": "#2b3a67", "c2": "#f29a3d", "head": "#e8692a", "skin": "#e2b48c", "hair": "#2b1a12", "age": 0, "thread": true, "bag": true}
	L["player_boy"] = {"kind": "man", "c": "#2b3a67", "c2": "#2b3a67", "sash": "#f29a3d", "head": "#e8692a", "skin": "#d9a679", "hair": "#20140d", "age": 0, "thread": true, "bag": true}
	L["granny"] = {"kind": "woman", "c": "#6d2438", "c2": "#2b2433", "head": "#f6f0e4", "skin": "#d2a07a", "hair": "#e8e3da", "age": 2}
	# animals
	L["sheep"] = {"kind": "sheep"}
	L["chicken"] = {"kind": "chicken"}
	L["cat"] = {"kind": "cat"}
	L["dog"] = {"kind": "dog"}
	return L

# ---------------------------------------------------------------- setup
func _initialize() -> void:
	outline_shader = Shader.new()
	outline_shader.code = """
shader_type spatial;
render_mode unshaded, cull_front, depth_draw_opaque;
uniform vec4 col : source_color = vec4(0.12, 0.07, 0.04, 1.0);
uniform float w = 0.018;
void vertex() { VERTEX += NORMAL * w; }
void fragment() { ALBEDO = col.rgb; }
"""
	vp = SubViewport.new()
	vp.size = Vector2i(FW, FH)
	vp.transparent_bg = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	vp.own_world_3d = true
	root.add_child(vp)
	var env := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_CLEAR_COLOR
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("#b9a993")
	e.ambient_light_energy = 0.62
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.environment = e
	vp.add_child(env)
	var sun := DirectionalLight3D.new()
	sun.light_color = Color("#fff0d6")
	sun.light_energy = 1.25
	sun.rotation_degrees = Vector3(-48, -38, 0)
	vp.add_child(sun)
	var rim := DirectionalLight3D.new()
	rim.light_color = Color("#9fc4e8")
	rim.light_energy = 0.55
	rim.rotation_degrees = Vector3(-20, 150, 0)
	vp.add_child(rim)
	cam = Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = ORTHO
	var look := Vector3(0, 0.82, 0)
	var back := Vector3(0, sin(deg_to_rad(PITCH)), cos(deg_to_rad(PITCH))) * 10.0
	vp.add_child(cam)
	cam.transform = Transform3D(Basis.looking_at(-back, Vector3.UP), look + back)
	stage = Node3D.new()
	vp.add_child(stage)
	_run.call_deferred()

func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	await process_frame
	var anchor := cam.unproject_position(Vector3.ZERO)
	var meta := {"fw": FW, "fh": FH, "ax": anchor.x, "ay": anchor.y, "cols": 12, "rows": 5, "idle": 4, "walk": 8, "looks": {}}
	var L := looks()
	var only := OS.get_environment("BAKE_ONLY")
	for key in L:
		if only != "" and key != only:
			continue
		var spec: Dictionary = L[key]
		var sheet := Image.create(FW * 12, FH * 5, false, Image.FORMAT_RGBA8)
		var rig := _build(spec)
		stage.add_child(rig.root)
		for d in 5:
			rig.root.rotation.y = _yaw(DIRS[d])
			for f in 12:
				_pose(rig, spec, f)
				await process_frame
				await process_frame
				var img := vp.get_texture().get_image()
				img.convert(Image.FORMAT_RGBA8)
				sheet.blit_rect(img, Rect2i(0, 0, FW, FH), Vector2i(f * FW, d * FH))
		# a large portrait for dialogue, turned a little towards the viewer
		if not spec.kind in ["sheep", "chicken", "cat", "dog"]:
			vp.size = Vector2i(FW * 4, FH * 4)
			rig.root.rotation.y = deg_to_rad(18)
			_pose(rig, spec, 0)
			for _i in 3:
				await process_frame
			var pimg := vp.get_texture().get_image()
			pimg.convert(Image.FORMAT_RGBA8)
			pimg.save_webp(ProjectSettings.globalize_path(OUT + "portrait_" + key + ".webp"), false)
			vp.size = Vector2i(FW, FH)
			await process_frame
		rig.root.queue_free()
		await process_frame
		sheet.save_webp(ProjectSettings.globalize_path(OUT + key + ".webp"), false)
		meta.looks[key] = spec.kind
		print("baked ", key)
	if only == "":
		var fa := FileAccess.open(ProjectSettings.globalize_path(OUT + "people.json"), FileAccess.WRITE)
		fa.store_string(JSON.stringify(meta, "\t"))
		fa.close()
	quit()

func _yaw(screen: Vector2) -> float:
	# screen y is foreshortened ground depth; turn it back into world z
	var dz := screen.y / sin(deg_to_rad(PITCH))
	return atan2(screen.x, dz)

# ---------------------------------------------------------------- materials
func mat(hex: String, rough := 0.9, outline := true) -> StandardMaterial3D:
	var k := hex + str(outline)
	if mats.has(k):
		return mats[k]
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(hex)
	m.roughness = rough
	m.metallic_specular = 0.2
	if outline:
		var o := ShaderMaterial.new()
		o.shader = outline_shader
		m.next_pass = o
	mats[k] = m
	return m

func patterned(base: String, accent: String) -> StandardMaterial3D:
	var k := "pat" + base + accent
	if mats.has(k):
		return mats[k]
	var img := Image.create(64, 64, false, Image.FORMAT_RGBA8)
	var b := Color(base)
	var a := Color(accent)
	img.fill(b)
	for y in 64:
		for x in 64:
			var dx: int = abs((x % 16) - 8)
			var dy: int = abs((y % 16) - 8)
			if dx + dy == 5:
				img.set_pixel(x, y, b.lerp(a, 0.55))
			if y > 54 and y < 59:
				img.set_pixel(x, y, a)
	var tex := ImageTexture.create_from_image(img)
	var m := mat(base).duplicate() as StandardMaterial3D
	m.albedo_color = Color.WHITE
	m.albedo_texture = tex
	m.uv1_scale = Vector3(3, 2, 1)
	mats[k] = m
	return m

# ---------------------------------------------------------------- mesh helpers
func part(parent: Node3D, mesh: Mesh, m: Material, pos := Vector3.ZERO, rot := Vector3.ZERO, scl := Vector3.ONE) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = m
	mi.position = pos
	mi.rotation_degrees = rot
	mi.scale = scl
	parent.add_child(mi)
	return mi

func pivot(parent: Node3D, pos: Vector3) -> Node3D:
	var n := Node3D.new()
	n.position = pos
	parent.add_child(n)
	return n

func capsule(r: float, h: float) -> CapsuleMesh:
	var c := CapsuleMesh.new()
	c.radius = r
	c.height = max(h, r * 2.0)
	c.radial_segments = 12
	c.rings = 4
	return c

func sphere(r: float) -> SphereMesh:
	var s := SphereMesh.new()
	s.radius = r
	s.height = r * 2.0
	s.radial_segments = 16
	s.rings = 8
	return s

func cyl(top: float, bottom: float, h: float, seg := 14) -> CylinderMesh:
	var c := CylinderMesh.new()
	c.top_radius = top
	c.bottom_radius = bottom
	c.height = h
	c.radial_segments = seg
	c.rings = 1
	return c

func box(x: float, y: float, z: float) -> BoxMesh:
	var b := BoxMesh.new()
	b.size = Vector3(x, y, z)
	return b

func torus(inner: float, outer: float) -> TorusMesh:
	var t := TorusMesh.new()
	t.inner_radius = inner
	t.outer_radius = outer
	t.rings = 16
	t.ring_segments = 8
	return t

# ---------------------------------------------------------------- people
class Rig:
	var root: Node3D
	var body: Node3D
	var torso: Node3D
	var head: Node3D
	var legs := []     # [hip, knee]
	var arms := []     # [shoulder, elbow]
	var skirt: Node3D
	var tail: Node3D
	var extra := {}

func _build(spec: Dictionary) -> Rig:
	match spec.kind:
		"sheep", "dog", "cat":
			return _quadruped(spec)
		"chicken":
			return _chicken(spec)
	return _person(spec)

func _person(spec: Dictionary) -> Rig:
	var r := Rig.new()
	var child: bool = spec.kind in ["boy", "girl"]
	var female: bool = spec.kind in ["woman", "girl"]
	var s := 0.78 if child else 1.0
	var age: int = spec.get("age", 1)
	r.root = Node3D.new()
	r.root.scale = Vector3.ONE * s
	r.body = pivot(r.root, Vector3(0, 0.9, 0))
	var skin := mat(spec.skin, 0.75)
	var c := mat(spec.c)
	var c2 := mat(spec.c2)
	var klash := mat("#f3ede0", 0.95)
	# legs: wide shal trousers for men, hidden under the dress for women
	for side in [-1, 1]:
		var hip := pivot(r.body, Vector3(0.095 * side, 0, 0))
		var tm := c2 if not female else mat("#3a2a24")
		part(hip, capsule(0.1 if not female else 0.07, 0.5), tm, Vector3(0, -0.22, 0))
		var knee := pivot(hip, Vector3(0, -0.44, 0))
		part(knee, capsule(0.085 if not female else 0.06, 0.46), tm, Vector3(0, -0.2, 0))
		# klash: the white cotton shoe that leaves the prints
		part(knee, box(0.11, 0.07, 0.25), klash, Vector3(0, -0.44, 0.05))
		r.legs.append([hip, knee])
	r.torso = pivot(r.body, Vector3(0, 0.0, 0))
	if female:
		# long dress (kras) flaring from the waist, patterned
		r.skirt = pivot(r.body, Vector3(0, 0.02, 0))
		part(r.skirt, cyl(0.16, 0.36, 0.9, 16), patterned(spec.c, spec.c2), Vector3(0, -0.43, 0))
		part(r.torso, cyl(0.15, 0.16, 0.52), c, Vector3(0, 0.27, 0))
		# vest (salta) over the dress
		part(r.torso, cyl(0.163, 0.172, 0.34), c2, Vector3(0, 0.33, -0.004), Vector3.ZERO, Vector3(1, 1, 0.92))
		part(r.torso, cyl(0.172, 0.172, 0.07), mat("#d9a441", 0.5), Vector3(0, 0.05, 0))
	else:
		# jacket of shal u shapik with the wide waist sash (pshtwen)
		part(r.torso, cyl(0.17, 0.16, 0.56), c, Vector3(0, 0.29, 0))
		part(r.torso, cyl(0.175, 0.175, 0.17), mat(spec.sash), Vector3(0, 0.06, 0))
		part(r.torso, torus(0.15, 0.19), mat(spec.sash), Vector3(0, 0.13, 0), Vector3.ZERO, Vector3(1, 0.5, 1))
		if spec.has("cloak"):
			# kapanak: the stiff felt shepherd's cloak with square shoulders
			var cm := mat(spec.cloak)
			part(r.torso, box(0.58, 0.74, 0.07), cm, Vector3(0, 0.22, -0.17))
			for side in [-1, 1]:
				part(r.torso, box(0.08, 0.74, 0.3), cm, Vector3(0.26 * side, 0.22, -0.03))
				part(r.torso, box(0.2, 0.07, 0.34), cm, Vector3(0.2 * side, 0.6, -0.02))
	if spec.get("thread", false):
		# a loop of orange thread across the chest: the knot that leads the journey
		part(r.torso, torus(0.15, 0.175), mat("#f29a3d", 0.6), Vector3(0, 0.34, 0), Vector3(0, 0, 38), Vector3(1.05, 1, 1.15))
	if spec.get("bag", false):
		part(r.torso, box(0.2, 0.22, 0.09), mat("#8a5a35"), Vector3(0.12, 0.1, -0.17), Vector3(0, 0, -8))
	# arms
	for side in [-1, 1]:
		var sh := pivot(r.torso, Vector3(0.215 * side, 0.52, 0))
		part(sh, capsule(0.058, 0.34), c if not female else c, Vector3(0, -0.15, 0))
		var el := pivot(sh, Vector3(0, -0.3, 0))
		part(el, capsule(0.05, 0.3), c, Vector3(0, -0.13, 0))
		part(el, sphere(0.05), skin, Vector3(0, -0.3, 0.01))
		r.arms.append([sh, el])
	if spec.get("prop", "") in ["cane", "staff"]:
		var tall: bool = spec.prop == "staff"
		var stick := part(r.arms[1][1], cyl(0.018, 0.02, 1.35 if tall else 0.95, 6), mat("#6b4428"), Vector3(0, -0.3 + (0.25 if tall else -0.05), 0.04))
		r.extra["stick"] = stick
	# head
	r.head = pivot(r.torso, Vector3(0, 0.6, 0))
	part(r.head, cyl(0.05, 0.06, 0.1, 8), skin, Vector3(0, 0.02, 0))
	part(r.head, sphere(0.135), skin, Vector3(0, 0.17, 0), Vector3.ZERO, Vector3(0.95, 1.05, 1))
	var eye := mat("#1a120c", 0.4, false)
	for side in [-1, 1]:
		part(r.head, sphere(0.018), eye, Vector3(0.046 * side, 0.185, 0.128 if not female else 0.14))
		part(r.head, box(0.05, 0.012, 0.01), mat(spec.hair, 0.9, false), Vector3(0.05 * side, 0.222, 0.124 if not female else 0.138))
	part(r.head, sphere(0.022), skin, Vector3(0, 0.15, 0.137 if not female else 0.15))
	if not female:
		# moustache
		part(r.head, box(0.1, 0.022, 0.03), mat(spec.hair, 0.9, false), Vector3(0, 0.125, 0.128))
		part(r.head, sphere(0.128), mat(spec.hair), Vector3(0, 0.2, -0.015), Vector3.ZERO, Vector3(1, 0.85, 1))
		if spec.head != "":
			# jamana turban: a wrapped cloth ring and a crown
			part(r.head, torus(0.11, 0.16), mat(spec.head), Vector3(0, 0.275, -0.005), Vector3(-8, 0, 0), Vector3(1, 1.6, 1))
			part(r.head, sphere(0.12), mat(spec.head), Vector3(0, 0.29, -0.01), Vector3.ZERO, Vector3(1, 0.55, 1))
			if spec.head == "#262626":
				# the fringe of a black jamana
				for i in 7:
					var a := deg_to_rad(-60 + i * 20)
					part(r.head, sphere(0.016), mat("#e9e2d0", 0.9, false), Vector3(sin(a) * 0.155, 0.235, cos(a) * 0.155))
	else:
		# headscarf over hair, falling behind the shoulders
		part(r.head, sphere(0.142), mat(spec.head), Vector3(0, 0.205, -0.04), Vector3.ZERO, Vector3(1.04, 1.02, 1.0))
		part(r.head, box(0.27, 0.36, 0.05), mat(spec.head), Vector3(0, 0.05, -0.13), Vector3(12, 0, 0))
		part(r.head, sphere(0.118), skin, Vector3(0, 0.16, 0.045), Vector3.ZERO, Vector3(0.88, 0.95, 0.85))
		part(r.head, torus(0.1, 0.125), mat(spec.head), Vector3(0, 0.17, 0.025), Vector3(70, 0, 0), Vector3(0.95, 1, 1.2))
		if spec.get("coins", false):
			for i in 9:
				var a2 := deg_to_rad(-64 + i * 16)
				part(r.head, cyl(0.016, 0.016, 0.006, 8), mat("#e8c25a", 0.3, false), Vector3(sin(a2) * 0.135, 0.255, cos(a2) * 0.135), Vector3(90, 0, -rad_to_deg(a2)))
	if age == 2:
		r.torso.rotation.x = deg_to_rad(10)
		r.head.rotation.x = deg_to_rad(-6)
	return r

func _quadruped(spec: Dictionary) -> Rig:
	var r := Rig.new()
	r.root = Node3D.new()
	var k: String = spec.kind
	var bodyc := "#efe8da" if k == "sheep" else ("#8f8b87" if k == "cat" else "#c9a46c")
	var legc := "#3a332c" if k == "sheep" else bodyc
	var size: Vector3 = {"sheep": Vector3(0.36, 0.3, 0.55), "cat": Vector3(0.12, 0.12, 0.26), "dog": Vector3(0.2, 0.22, 0.44)}[k]
	var high: float = {"sheep": 0.5, "cat": 0.22, "dog": 0.36}[k]
	r.root.scale = Vector3.ONE * (1.0 if k != "cat" else 1.15)
	r.body = pivot(r.root, Vector3(0, high, 0))
	var bm := mat(bodyc)
	if k == "sheep":
		# a woolly body from overlapping puffs
		for i in 9:
			var a := i * 0.7
			part(r.body, sphere(0.2), bm, Vector3(sin(a) * 0.12, 0.05 + cos(a * 1.3) * 0.05, -0.25 + i * 0.06))
	part(r.body, sphere(1.0), bm, Vector3.ZERO, Vector3.ZERO, size)
	var lh: float = high - 0.04
	var spread := Vector2(size.x * 0.55, size.z * 0.62)
	for corner in [Vector2(-1, 1), Vector2(1, 1), Vector2(-1, -1), Vector2(1, -1)]:
		var hip := pivot(r.body, Vector3(corner.x * spread.x, -0.05, corner.y * spread.y))
		part(hip, capsule(0.035 if k != "cat" else 0.022, lh), mat(legc), Vector3(0, -lh * 0.5, 0))
		r.legs.append([hip, hip])
	r.head = pivot(r.body, Vector3(0, size.y * 0.55, size.z * 0.95))
	var hc := "#3a332c" if k == "sheep" else bodyc
	var hr: float = {"sheep": 0.12, "cat": 0.09, "dog": 0.12}[k]
	part(r.head, sphere(hr), mat(hc), Vector3(0, 0.05, 0.03), Vector3.ZERO, Vector3(0.9, 0.95, 1.2 if k == "dog" else 1.05))
	if k == "dog":
		part(r.head, box(0.09, 0.08, 0.12), mat("#a07d4c"), Vector3(0, 0.02, 0.15))
		part(r.head, sphere(0.025), mat("#1a120c", 0.4, false), Vector3(0, 0.05, 0.21))
	for side in [-1, 1]:
		part(r.head, sphere(0.016), mat("#14100c", 0.3, false), Vector3(side * hr * 0.45, hr * 0.55, hr * 0.92))
		if k == "cat":
			part(r.head, cyl(0.0, 0.04, 0.08, 4), mat(bodyc), Vector3(side * 0.05, 0.13, 0.0))
		elif k == "dog":
			part(r.head, box(0.05, 0.1, 0.03), mat("#8a6a40"), Vector3(side * 0.09, 0.07, -0.02), Vector3(0, 0, side * 25))
		else:
			part(r.head, box(0.11, 0.035, 0.05), mat(hc), Vector3(side * 0.13, 0.08, 0), Vector3(0, 0, side * -20))
	r.tail = pivot(r.body, Vector3(0, size.y * 0.3, -size.z * 0.95))
	var tl: float = {"sheep": 0.12, "cat": 0.3, "dog": 0.26}[k]
	part(r.tail, capsule(0.03 if k != "sheep" else 0.06, tl), mat(bodyc), Vector3(0, tl * 0.45, -0.02), Vector3(-30, 0, 0))
	if k == "cat":
		# tabby stripes
		for i in 4:
			part(r.body, torus(0.11, 0.125), mat("#5c5854", 0.9, false), Vector3(0, 0.01, -0.15 + i * 0.09), Vector3(0, 0, 90), Vector3(1, 1.08, 0.3))
	return r

func _chicken(spec: Dictionary) -> Rig:
	var r := Rig.new()
	r.root = Node3D.new()
	r.body = pivot(r.root, Vector3(0, 0.2, 0))
	part(r.body, sphere(0.13), mat("#c96a2a"), Vector3.ZERO, Vector3.ZERO, Vector3(0.9, 0.85, 1.15))
	part(r.body, sphere(0.08), mat("#8a3a1a"), Vector3(0, 0.07, -0.13), Vector3(-35, 0, 0), Vector3(0.7, 1.2, 0.5))
	for side in [-1, 1]:
		var hip := pivot(r.body, Vector3(side * 0.05, -0.08, 0))
		part(hip, cyl(0.012, 0.012, 0.12, 6), mat("#e0a83a"), Vector3(0, -0.06, 0))
		r.legs.append([hip, hip])
	r.head = pivot(r.body, Vector3(0, 0.12, 0.11))
	part(r.head, sphere(0.06), mat("#c96a2a"), Vector3(0, 0.03, 0))
	part(r.head, box(0.015, 0.05, 0.06), mat("#d62a2a", 0.6), Vector3(0, 0.09, 0))
	part(r.head, cyl(0.0, 0.02, 0.05, 6), mat("#e8b23a"), Vector3(0, 0.02, 0.07), Vector3(90, 0, 0))
	part(r.head, box(0.02, 0.04, 0.02), mat("#d62a2a", 0.6), Vector3(0, -0.02, 0.05))
	return r

# ---------------------------------------------------------------- poses
func _pose(r: Rig, spec: Dictionary, f: int) -> void:
	var walking := f >= 4
	var ph := (f - 4) / 8.0 * TAU if walking else f / 4.0 * TAU
	match spec.kind:
		"sheep", "dog", "cat":
			_pose_quad(r, walking, ph)
			return
		"chicken":
			_pose_chicken(r, walking, ph)
			return
	var age: int = spec.get("age", 1)
	var stride := 0.5 if age < 2 else 0.32
	var female: bool = spec.kind in ["woman", "girl"]
	var leg_stride := stride * (0.38 if female else 1.0)
	if walking:
		for i in 2:
			var p := ph + PI * i
			r.legs[i][0].rotation.x = sin(p) * leg_stride
			r.legs[i][1].rotation.x = -max(0.0, -cos(p)) * leg_stride * 1.4
			r.arms[i][0].rotation.x = -sin(p) * stride * 0.8
			r.arms[i][0].rotation.z = (0.08 if i == 1 else -0.08)
			r.arms[i][1].rotation.x = -0.25 - max(0.0, sin(p)) * 0.3
		r.body.position.y = 0.9 + abs(sin(ph)) * 0.035 - 0.02
		r.torso.rotation.y = sin(ph) * 0.12
		if r.skirt:
			r.skirt.rotation.z = sin(ph) * 0.04
			r.skirt.rotation.x = -0.03
	else:
		var br := sin(ph)
		for i in 2:
			r.legs[i][0].rotation.x = 0.0
			r.legs[i][1].rotation.x = 0.0
			r.arms[i][0].rotation.x = 0.05 + br * 0.03
			r.arms[i][0].rotation.z = (0.1 if i == 1 else -0.1) + br * 0.015 * (1 if i == 1 else -1)
			r.arms[i][1].rotation.x = -0.35
		r.body.position.y = 0.9 + br * 0.006
		r.torso.rotation.y = 0.0
		r.head.rotation.z = sin(ph) * 0.03
		if r.skirt:
			r.skirt.rotation.z = br * 0.01
	if spec.get("prop", "") in ["cane", "staff"]:
		# the hand holding the stick stays forward
		r.arms[1][0].rotation.x = -0.35 + (sin(ph) * 0.15 if walking else 0.0)
		r.arms[1][1].rotation.x = -0.4
	if age == 2:
		r.torso.rotation.x = deg_to_rad(10)

func _pose_quad(r: Rig, walking: bool, ph: float) -> void:
	for i in 4:
		var off: float = [0.0, PI, PI, 0.0][i]
		r.legs[i][0].rotation.x = sin(ph + off) * 0.5 if walking else 0.0
	r.body.rotation.z = sin(ph) * 0.03 if walking else 0.0
	r.head.rotation.x = (sin(ph * 2) * 0.08) if walking else (sin(ph) * 0.12 - 0.05)
	r.tail.rotation.y = sin(ph * (2.0 if walking else 1.0)) * 0.5

func _pose_chicken(r: Rig, walking: bool, ph: float) -> void:
	for i in 2:
		r.legs[i][0].rotation.x = sin(ph + PI * i) * 0.6 if walking else 0.0
	r.head.position.z = 0.11 + (sin(ph * 2) * 0.04 if walking else 0.0)
	r.head.rotation.x = 0.0 if walking else max(0.0, sin(ph)) * 0.9
