extends Node2D
## Walkable isometric zones: villages, house interiors and trails between villages.
## Builds a grid from data, draws it, moves the knot marker with A*, reports interactions.

signal interacted(obj: Dictionary)
signal arrived_cell(cell: Vector2i)
signal near_changed(obj)        # Dictionary or null
signal trail_progress(frac: float)

const TW := 112.0
const TH := 56.0
const SPEED := 4.2   # cells per second

enum T { GRASS, PATH, WATER, STONE, ROCK, FLOOR, WALL, SNOW, SAND, BRIDGE }

var W = 20
var H = 20
var tiles: PackedInt32Array
var solid: PackedByteArray
var objs: Array = []          # interactables + decor
var astar = AStarGrid2D.new()
var zone: Dictionary = {}
var region = "S"
var rng = RandomNumberGenerator.new()

var player_cell = Vector2i(3, 3)
var player_pos = Vector2.ZERO   # screen-space
var path: Array = []
var target_obj = null
var facing = Vector2(1, 0.5)
var bob_t = 0.0
var prints: Array = []           # [pos, angle, life]
var t = 0.0
var near_obj = null
var cam: Camera2D
var tiles_node: Node2D
var input_enabled = true
var trail_len = 1
var trail_cells: Array = []

func _ready() -> void:
	add_to_group("world")
	tiles_node = Node2D.new()
	tiles_node.z_index = -10
	tiles_node.draw.connect(_draw_tiles)
	add_child(tiles_node)
	cam = Camera2D.new()
	cam.position_smoothing_enabled = true
	cam.position_smoothing_speed = 6.0
	cam.zoom = Vector2(1.0, 1.0)
	add_child(cam)
	cam.make_current()

func iso(c: Vector2) -> Vector2:
	return Vector2((c.x - c.y) * TW * 0.5, (c.x + c.y) * TH * 0.5)

func uniso(p: Vector2) -> Vector2:
	var a = p.x / (TW * 0.5)
	var b = p.y / (TH * 0.5)
	return Vector2((a + b) * 0.5, (b - a) * 0.5)

func cell_center(c: Vector2i) -> Vector2:
	return iso(Vector2(c.x + 0.5, c.y + 0.5))

func inb(c: Vector2i) -> bool:
	return c.x >= 0 and c.y >= 0 and c.x < W and c.y < H

func tile(c: Vector2i) -> int:
	return tiles[c.y * W + c.x] if inb(c) else T.ROCK

func set_tile(c: Vector2i, v: int) -> void:
	if inb(c):
		tiles[c.y * W + c.x] = v

func is_solid(c: Vector2i) -> bool:
	return (not inb(c)) or solid[c.y * W + c.x] == 1

func set_solid(c: Vector2i, v := true) -> void:
	if inb(c):
		solid[c.y * W + c.x] = 1 if v else 0

func _alloc(w: int, h: int, fill: int) -> void:
	W = w
	H = h
	tiles = PackedInt32Array()
	tiles.resize(W * H)
	tiles.fill(fill)
	solid = PackedByteArray()
	solid.resize(W * H)
	solid.fill(0)
	objs = []

# ================================================================== zone loading
func reload_zone() -> void:
	load_zone(G.s.zone, Vector2i(G.s.pos[0], G.s.pos[1]))

func load_zone(z: Dictionary, at := Vector2i(-1, -1), arrive_from := "") -> void:
	zone = z.duplicate()
	path = []
	target_obj = null
	prints = []
	rng.seed = hash(str(z.id) + str(z.get("sub", "")))
	match z.kind:
		"village":
			region = D.V[z.id].region
			_build_village(z.id)
		"interior":
			region = D.V[z.id].region
			_build_interior(z.id, z.sub)
		"trail":
			_build_trail(z)
	if arrive_from != "":
		for o in objs:
			if o.type == "exit" and o.get("to", "") == arrive_from:
				at = o.icell
	if at.x < 0 or not inb(at) or is_solid(at):
		at = _default_spawn()
	player_cell = at
	player_pos = cell_center(at)
	cam.position = player_pos
	cam.reset_smoothing()
	_setup_astar()
	G.s.zone = zone
	G.s.pos = [at.x, at.y]
	tiles_node.queue_redraw()
	_update_near()

func _default_spawn() -> Vector2i:
	for o in objs:
		if o.type == "spawn":
			return o.cell
	for y in H:
		for x in W:
			if not is_solid(Vector2i(x, y)):
				return Vector2i(x, y)
	return Vector2i.ZERO

func _setup_astar() -> void:
	astar.region = Rect2i(0, 0, W, H)
	astar.cell_size = Vector2(1, 1)
	astar.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	astar.default_compute_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	astar.update()
	for y in H:
		for x in W:
			var c = Vector2i(x, y)
			astar.set_point_solid(c, is_solid(c))
			var tt = tile(c)
			astar.set_point_weight_scale(c, 1.0 if tt in [T.PATH, T.STONE, T.FLOOR, T.BRIDGE] else 1.6)

# ------------------------------------------------------------------ village
func _carve(a: Vector2i, b: Vector2i, ttype := T.PATH) -> void:
	var c = a
	var guard = 0
	while c != b and guard < 400:
		guard += 1
		if tile(c) != T.WATER:
			set_tile(c, ttype if tile(c) != T.STONE else T.STONE)
		var dx = signi(b.x - c.x)
		var dy = signi(b.y - c.y)
		if dx != 0 and (dy == 0 or rng.randf() < 0.55):
			c.x += dx
		else:
			c.y += dy
	if tile(b) != T.STONE:
		set_tile(b, ttype)

## Carve a path that respects solid blocks already placed.
func _carve_safe(a: Vector2i, b: Vector2i) -> void:
	var ag = AStarGrid2D.new()
	ag.region = Rect2i(0, 0, W, H)
	ag.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_NEVER
	ag.update()
	for y in H:
		for x in W:
			var c = Vector2i(x, y)
			if is_solid(c) and c != a and c != b:
				ag.set_point_solid(c, true)
	var p = ag.get_id_path(a, b)
	if p.size() == 0:
		_carve(a, b)
		return
	for c in p:
		if tile(c) != T.STONE and tile(c) != T.WATER:
			set_tile(c, T.PATH)

func _free_rect(x: int, y: int, w: int, h: int, margin := 1) -> bool:
	for yy in range(y - margin, y + h + margin):
		for xx in range(x - margin, x + w + margin):
			var c = Vector2i(xx, yy)
			if not inb(c):
				return false
			if is_solid(c) or tile(c) in [T.PATH, T.STONE, T.WATER, T.BRIDGE]:
				return false
	return true

func _occupy(x: int, y: int, w: int, h: int) -> void:
	for yy in range(y, y + h):
		for xx in range(x, x + w):
			set_solid(Vector2i(xx, yy))

func _place_block(w: int, h: int, near: Vector2i, maxr := 9) -> Vector2i:
	for r in range(2, maxr):
		for _i in 40:
			var x = near.x + rng.randi_range(-r, r)
			var y = near.y + rng.randi_range(-r, r)
			if _free_rect(x, y, w, h):
				return Vector2i(x, y)
	return Vector2i(-1, -1)

func _nearest_path(from: Vector2i) -> Vector2i:
	var best = Vector2i(W / 2, H / 2)
	var bd = 1e9
	for y in H:
		for x in W:
			var c = Vector2i(x, y)
			if tile(c) in [T.PATH, T.STONE] and not is_solid(c):
				var d = (c - from).length_squared()
				if d < bd:
					bd = d
					best = c
	return best

func _add(o: Dictionary) -> Dictionary:
	objs.append(o)
	return o

func _build_village(vid: String) -> void:
	var v: Dictionary = D.V[vid]
	var core: bool = v.core
	_alloc(22 if core else 17, 22 if core else 17, T.GRASS)
	if region == "N" and G.season() != "هاوین":
		tiles.fill(T.SNOW) if G.season() == "زستان" else null
	var ctr = Vector2i(W / 2, H / 2)
	# plaza
	for yy in range(ctr.y - 2, ctr.y + 2):
		for xx in range(ctr.x - 2, ctr.x + 2):
			set_tile(Vector2i(xx, yy), T.STONE)
	# spring / well with Kurdistan flag beside it
	var fountain = Vector2i(ctr.x - 1, ctr.y - 1)
	set_solid(fountain)
	_add({"type": "spring", "cell": fountain, "icell": fountain + Vector2i(1, 1), "label": "کانی", "draw": "fountain"})
	_add({"type": "flag", "cell": ctr + Vector2i(1, -2), "draw": "flagpole", "label": "ئاڵای کوردستان"})
	set_solid(ctr + Vector2i(1, -2))
	# exits by atlas direction
	var used = {}
	for r in D.routes_of(vid):
		var other: String = D.other_end(r, vid)
		var ov: Dictionary = D.V[other]
		var sd = Vector2(ov.x - v.x, ov.y - v.y).normalized()
		var gd = Vector2(sd.x + sd.y, sd.y - sd.x).normalized()
		var e = Vector2(ctr) + Vector2(0.5, 0.5)
		var steps = 0
		while steps < 60:
			var nxt = e + gd * 0.5
			var nc = Vector2i(int(nxt.x), int(nxt.y))
			if nc.x <= 0 or nc.y <= 0 or nc.x >= W - 1 or nc.y >= H - 1:
				break
			e = nxt
			steps += 1
		var ec = Vector2i(clampi(int(e.x), 1, W - 2), clampi(int(e.y), 1, H - 2))
		var guard = 0
		while used.has(ec) and guard < 20:
			guard += 1
			if ec.x == 1 or ec.x == W - 2:
				ec.y = clampi(ec.y + 2, 1, H - 2)
			else:
				ec.x = clampi(ec.x + 2, 1, W - 2)
		for dx in range(-1, 2):
			for dy in range(-1, 2):
				used[ec + Vector2i(dx, dy)] = true
		_carve(ctr, ec)
		_add({"type": "exit", "cell": ec, "icell": ec, "to": other, "route": r.id, "label": "ڕێگای " + ov.name, "draw": "gate"})
	# landmarks
	var mi = 0
	for m in v.marks:
		var at = _place_block(3, 3, ctr + Vector2i(-5 if mi == 0 else 5, 4 if mi == 0 else -4), 10)
		if at.x < 0:
			continue
		_occupy(at.x, at.y, 3, 3)
		var front = Vector2i(at.x + 1, at.y + 3)
		_carve_safe(front, _nearest_path(front))
		var o = {"type": "mark", "cell": at, "size": Vector2i(3, 3), "icell": front, "label": m[1], "sprite": m[0], "idx": mi}
		if m[0] == "wayhouse":
			o.type = "door"
			o.draw = "wayhouse"
			o.sub = "wayhouse"
			o.label = "ماڵی دوو دەرگا"
			o.sprite = ""
		_add(o)
		mi += 1
	# homes
	var homes = ["A", "B", "C"] if core else ["A"]
	var hi = 0
	for hname in homes:
		var near = ctr + [Vector2i(4, 4), Vector2i(-5, -4), Vector2i(5, -1)][hi]
		var at = _place_block(3, 3, near, 10)
		if at.x < 0:
			continue
		_occupy(at.x, at.y, 3, 3)
		var door = Vector2i(at.x + 1, at.y + 3)
		_carve_safe(door, _nearest_path(door))
		var hl = "ماڵەکەی خۆت" if (vid == "V01" and hname == "A") else "ماڵی " + _home_owner(vid, hname)
		_add({"type": "door", "cell": at, "size": Vector2i(3, 3), "icell": door, "sub": "home" if (vid == "V01" and hname == "A") else "house_" + hname, "label": hl, "draw": "house", "home": hname, "flag": hi == 0})
		hi += 1
	# work/landmark items: pickups and hotspots
	_place_case_and_story_objects(vid)
	_place_daily_pickups(vid)
	# residents
	_place_residents(vid)
	# decor: trees and rocks
	for _i in (26 if core else 16):
		var c = Vector2i(rng.randi_range(0, W - 1), rng.randi_range(0, H - 1))
		if tile(c) in [T.GRASS, T.SNOW] and not is_solid(c) and not _is_icell(c):
			set_solid(c)
			_add({"type": "decor", "cell": c, "draw": "tree" if rng.randf() < 0.7 else "rock", "v": rng.randf()})
	# border hills
	for x in W:
		for y in [0, H - 1]:
			_edge_rock(Vector2i(x, y))
	for y in H:
		for x in [0, W - 1]:
			_edge_rock(Vector2i(x, y))
	# spawn: plaza
	_add({"type": "spawn", "cell": ctr + Vector2i(1, 1)})
	_fix_reach()

## Make sure every interactable can be reached from the spawn point.
func _fix_reach() -> void:
	var start = _default_spawn()
	var seen = {start: true}
	var q = [start]
	while q.size() > 0:
		var c: Vector2i = q.pop_front()
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var n = c + d
			if inb(n) and not is_solid(n) and not seen.has(n):
				seen[n] = true
				q.append(n)
	for o in objs:
		if not o.has("icell") or seen.has(o.icell):
			continue
		var sz: Vector2i = o.get("size", Vector2i(1, 1))
		var best = Vector2i(-1, -1)
		for yy in range(o.cell.y - 2, o.cell.y + sz.y + 2):
			for xx in range(o.cell.x - 2, o.cell.x + sz.x + 2):
				var c2 = Vector2i(xx, yy)
				if seen.has(c2) and (best.x < 0 or (c2 - o.cell).length_squared() < (best - o.cell).length_squared()):
					best = c2
		if best.x >= 0:
			o.icell = best
		elif o.type in ["res", "pick", "hot"]:
			set_solid(o.cell, false)
			for c3 in seen.keys():
				var n2: Vector2i = c3 + Vector2i(1, 0)
				if inb(n2) and not is_solid(n2) and tile(n2) in [T.GRASS, T.SNOW] and not _is_icell(n2) and seen.has(n2) and n2 != start:
					o.cell = n2
					o.icell = c3
					set_solid(n2)
					break

func _edge_rock(c: Vector2i) -> void:
	if tile(c) == T.PATH or _is_icell(c):
		return
	set_solid(c)

func _is_icell(c: Vector2i) -> bool:
	for o in objs:
		if o.get("icell", Vector2i(-99, -99)) == c:
			return true
	return false

func _home_owner(vid: String, hname: String) -> String:
	for r in D.residents_of(vid):
		if r.home == hname:
			return r.name
	return ""

func _free_near(c: Vector2i, rad := 3, allow_path := false) -> Vector2i:
	for r in range(0, rad + 1):
		for dy in range(-r, r + 1):
			for dx in range(-r, r + 1):
				var n = c + Vector2i(dx, dy)
				if inb(n) and not is_solid(n) and not _is_icell(n) and n.x > 0 and n.y > 0 and n.x < W - 1 and n.y < H - 1:
					if allow_path or not (tile(n) in [T.PATH, T.STONE, T.BRIDGE]):
						return n
	if not allow_path:
		return _free_near(c, rad + 2, true)
	return c

func _mark_obj(idx: int) -> Dictionary:
	for o in objs:
		if (o.type == "mark" or o.get("draw", "") == "wayhouse") and o.get("idx", -1) == idx:
			return o
	return {}

func _place_case_and_story_objects(vid: String) -> void:
	var c = D.case_of(vid)
	if not c.is_empty():
		var m0 = _mark_obj(0)
		var m1 = _mark_obj(1)
		var base: Vector2i = m0.get("icell", Vector2i(W / 2, H / 2))
		var base2: Vector2i = m1.get("icell", base)
		# key object
		if not G.s.picked.has("key_" + c.id) and not G.has(c.key):
			var kc = _free_near(base + Vector2i(2, 1), 4)
			set_solid(kc)
			_add({"type": "pick", "cell": kc, "icell": _free_near(kc + Vector2i(0, 1), 2, true), "item": c.key, "uid": "key_" + c.id, "label": D.item(c.key).name, "case": c.id})
		# puzzle hotspot
		var hc = _free_near(base2 + Vector2i(-2, 1), 4)
		set_solid(hc)
		_add({"type": "hot", "cell": hc, "icell": _free_near(hc + Vector2i(1, 0), 2, true), "case": c.id, "label": c.hot, "draw": "hot_case"})
	var si = 0
	for st in D.stories_of(vid):
		var near = Vector2i(W / 2 + (3 if si == 0 else -3), H / 2 + (-3 if si == 0 else 3))
		var sc = _free_near(near, 5)
		set_solid(sc)
		_add({"type": "hot", "cell": sc, "icell": _free_near(sc + Vector2i(0, 1), 2, true), "story": st.id, "label": st.hot, "draw": "hot_story"})
		si += 1

func _place_daily_pickups(vid: String) -> void:
	var pool = {
		"V01": ["eggs", "walnuts"], "V02": ["pomegranate"], "V03": ["milk", "wool"], "V04": ["firewood"], "V05": ["tea_glass"],
		"V06": ["wool_socks"], "V07": ["seed_pouch", "lentils"], "V08": ["mulberries"], "V09": ["fishing_rod"], "V10": ["apple"],
		"V11": ["wool"], "V12": ["lamp_oil"], "V13": ["walnuts", "bulgur", "onion"], "V14": ["honey", "wax"], "V15": ["firewood", "tinder_box"],
		"V16": ["pegs"], "V17": ["compass"], "V18": ["blanket"], "V19": ["grapes", "olive_oil"], "V20": ["whetstone", "salt"],
		"V21": ["trowel", "fishing_net"], "V22": ["mint", "basket"], "V23": ["tea_leaves"], "V24": ["kettle", "tent_roll"],
	}
	var lst: Array = pool.get(vid, [])
	var i = 0
	for k in lst:
		var gear = D.item(k).group in ["gear", "tool"]
		var uid = "%s_%s_%s" % [vid, k, "once" if gear else str(G.day())]
		if G.s.picked.has(uid):
			continue
		var c = _free_near(Vector2i(rng.randi_range(3, W - 4), rng.randi_range(3, H - 4)), 4)
		set_solid(c)
		_add({"type": "pick", "cell": c, "icell": _free_near(c + Vector2i(1, 0), 2, true), "item": k, "uid": uid, "label": D.item(k).name})
		i += 1

func resident_station(r: Dictionary) -> String:
	var h = G.hour()
	if h < 6.0 or h >= 21.0:
		return "sleep"
	if r.n == 1 and h >= 8.0 and h < 18.0:
		return "work"
	if h >= 12.0 and h < 14.0:
		return "plaza"
	if h >= 18.0:
		return "home"
	if h < 8.0:
		return "home"
	return "work2" if int(r.n) % 2 == 0 else "plaza"

func _place_residents(vid: String) -> void:
	var homes = {}
	for o in objs:
		if o.type == "door" and o.has("home"):
			homes[o.home] = o
	for r in D.residents_of(vid):
		if vid == "V01" and r.n == 1:
			continue  # grandmother lives in the home interior
		var st = resident_station(r)
		var anchor = Vector2i(W / 2, H / 2)
		match st:
			"work":
				anchor = _mark_obj(0).get("icell", anchor)
			"work2":
				anchor = _mark_obj(1).get("icell", anchor)
			"home", "sleep":
				var ho = homes.get(r.home, null)
				if ho != null:
					anchor = ho.icell
		var c = _free_near(anchor + Vector2i(rng.randi_range(-1, 1), rng.randi_range(0, 1)), 4)
		set_solid(c)
		_add({"type": "res", "cell": c, "icell": _free_near(c + Vector2i(0, 1), 2, true), "rid": r.id, "label": r.name, "role": r.role, "sleep": st == "sleep"})

# ------------------------------------------------------------------ interiors
func _build_interior(vid: String, sub: String) -> void:
	if sub == "home":
		_alloc(11, 8, T.FLOOR)
		for x in W:
			set_tile(Vector2i(x, 0), T.WALL)
			set_solid(Vector2i(x, 0))
		for y in H:
			set_tile(Vector2i(0, y), T.WALL)
			set_solid(Vector2i(0, y))
		# wall between bedroom (x<5) and kitchen, doorway at y=4
		for y in range(1, H):
			if y != 4:
				set_tile(Vector2i(5, y), T.WALL)
				set_solid(Vector2i(5, y))
		_add({"type": "bed", "cell": Vector2i(1, 1), "icell": Vector2i(2, 2), "label": "جێگاکەت", "draw": "bed", "own": true})
		set_solid(Vector2i(1, 1))
		set_solid(Vector2i(1, 2))
		_add({"type": "chest", "cell": Vector2i(3, 1), "icell": Vector2i(3, 2), "label": "سندووقی گوێز", "draw": "chest"})
		set_solid(Vector2i(3, 1))
		_add({"type": "window", "cell": Vector2i(1, 5), "icell": Vector2i(2, 5), "label": "پەنجەرە", "draw": "window"})
		set_solid(Vector2i(1, 5))
		_add({"type": "mirror", "cell": Vector2i(4, 1), "icell": Vector2i(4, 2), "label": "ئاوێنەی خێزان", "draw": "mirror"})
		set_solid(Vector2i(4, 1))
		_add({"type": "kitchen", "cell": Vector2i(8, 1), "icell": Vector2i(8, 2), "label": "کتری و پیاڵەکە", "draw": "hearth"})
		set_solid(Vector2i(8, 1))
		set_solid(Vector2i(9, 1))
		_add({"type": "granny", "cell": Vector2i(7, 3), "icell": Vector2i(7, 4), "label": "پیرۆزە", "draw": "rug"})
		set_solid(Vector2i(7, 3))
		_add({"type": "kilim", "cell": Vector2i(8, 5), "icell": Vector2i(8, 4), "label": "بەڕەی خێزان", "draw": "kilim"})
		set_solid(Vector2i(8, 5))
		set_solid(Vector2i(9, 5))
		_add({"type": "hook", "cell": Vector2i(10, 2), "icell": Vector2i(9, 3), "label": "قولاپی نامەکان", "draw": "hook"})
		set_solid(Vector2i(10, 2))
		_add({"type": "flag", "cell": Vector2i(6, 0), "draw": "wallflag", "label": "ئاڵای کوردستان"})
		_add({"type": "leave", "cell": Vector2i(10, 6), "icell": Vector2i(9, 6), "label": "دەرگا شینەکە", "draw": "door_out"})
		set_solid(Vector2i(10, 6))
		_add({"type": "spawn", "cell": Vector2i(2, 4) if not G.fact("left_home") else Vector2i(9, 6)})
		return
	_alloc(8, 7, T.FLOOR)
	for x in W:
		set_tile(Vector2i(x, 0), T.WALL)
		set_solid(Vector2i(x, 0))
	for y in H:
		set_tile(Vector2i(0, y), T.WALL)
		set_solid(Vector2i(0, y))
	if sub == "wayhouse":
		_add({"type": "satchel", "cell": Vector2i(3, 1), "icell": Vector2i(3, 2), "label": "کورسی و جانتا هەڵواسراوەکە", "draw": "bench"})
		set_solid(Vector2i(3, 1))
		set_solid(Vector2i(4, 1))
		_add({"type": "bed", "cell": Vector2i(1, 3), "icell": Vector2i(2, 3), "label": "دۆشەکی ڕێبواران", "draw": "mat", "public": true})
		set_solid(Vector2i(1, 3))
		_add({"type": "leave", "cell": Vector2i(7, 5), "icell": Vector2i(6, 5), "label": "دەرگای یەکەم", "draw": "door_out"})
		_add({"type": "leave", "cell": Vector2i(4, 6), "icell": Vector2i(4, 5), "label": "دەرگای دووەم", "draw": "door_out2"})
		set_solid(Vector2i(7, 5))
		set_solid(Vector2i(4, 6))
		_add({"type": "flag", "cell": Vector2i(5, 0), "draw": "wallflag", "label": "ئاڵای کوردستان"})
		_add({"type": "spawn", "cell": Vector2i(6, 5)})
		return
	var hname = sub.replace("house_", "")
	_add({"type": "bed", "cell": Vector2i(1, 1), "icell": Vector2i(2, 2), "label": "دۆشەکی میوان", "draw": "mat", "host": _home_owner(vid, hname), "home": hname})
	set_solid(Vector2i(1, 1))
	_add({"type": "hearth", "cell": Vector2i(4, 1), "icell": Vector2i(4, 2), "label": "ئاگردان", "draw": "hearth"})
	set_solid(Vector2i(4, 1))
	set_solid(Vector2i(5, 1))
	_add({"type": "table", "cell": Vector2i(3, 4), "icell": Vector2i(3, 3), "label": "سفرەی خێزان", "draw": "table", "home": hname})
	set_solid(Vector2i(3, 4))
	_add({"type": "flag", "cell": Vector2i(2, 0), "draw": "wallflag", "label": "ئاڵای کوردستان"})
	_add({"type": "leave", "cell": Vector2i(7, 5), "icell": Vector2i(6, 5), "label": "دەرچوون", "draw": "door_out"})
	set_solid(Vector2i(7, 5))
	_add({"type": "spawn", "cell": Vector2i(6, 5)})

# ------------------------------------------------------------------ trails
func _build_trail(z: Dictionary) -> void:
	var r: Dictionary = D.route_between(z.from, z.to)
	var h: int = r.get("h", 2)
	var cold: bool = r.get("cold", false)
	region = D.V[z.to].region
	_alloc(13, 10 + h * 8, T.GRASS)
	if cold:
		tiles.fill(T.SNOW)
	trail_cells = []
	var x = 6
	for y in range(1, H - 1):
		if y % 3 == 0:
			x = clampi(x + rng.randi_range(-2, 2), 2, W - 3)
		var c = Vector2i(x, y)
		if trail_cells.size() > 0:
			var last: Vector2i = trail_cells[-1]
			while last.x != x:
				last.x += signi(x - last.x)
				set_tile(Vector2i(last.x, y - 1), T.PATH)
				trail_cells.append(Vector2i(last.x, y - 1))
		set_tile(c, T.PATH)
		trail_cells.append(c)
	trail_len = trail_cells.size()
	# a stream crossing with a bridge
	var sy = H / 2 + 3
	for xx in W:
		var c = Vector2i(xx, sy)
		if tile(c) == T.PATH:
			set_tile(c, T.BRIDGE)
		else:
			set_tile(c, T.WATER)
			set_solid(c)
	# rest point halfway
	var mid: Vector2i = trail_cells[trail_len / 2 - 2]
	var rc = Vector2i(mid.x + (2 if mid.x < W / 2 else -4), mid.y)
	rc.x = clampi(rc.x, 1, W - 4)
	if _free_rect(rc.x, rc.y, 2, 2, 0):
		_occupy(rc.x, rc.y, 2, 2)
		_add({"type": "rest", "cell": rc, "size": Vector2i(2, 2), "icell": mid, "label": "شوێنی پشوو", "sprite": "oak_camp" if not cold else "snow_hut"})
	# landmark visible on the way: crossroads sign + flag
	var q: Vector2i = trail_cells[trail_len / 4]
	var fc = Vector2i(clampi(q.x - 2, 1, W - 2), q.y)
	if not is_solid(fc) and tile(fc) != T.PATH:
		set_solid(fc)
		_add({"type": "flag", "cell": fc, "draw": "flagpole", "label": "ئاڵای کوردستان"})
	var q3: Vector2i = trail_cells[trail_len * 3 / 4]
	var sc = Vector2i(clampi(q3.x + 2, 1, W - 3), q3.y)
	if _free_rect(sc.x, sc.y, 1, 1, 0):
		set_solid(sc)
		_add({"type": "mark", "cell": sc, "size": Vector2i(1, 1), "icell": q3, "label": "نیشانەی ڕێگا", "sprite": "crossroads", "small": true})
	# trail-side forage
	var fk = "walnuts" if not cold else "firewood"
	var uid = "trail_%s_%d" % [r.id, G.day()]
	if not G.s.picked.has(uid):
		var p: Vector2i = trail_cells[trail_len / 3]
		var pc = Vector2i(clampi(p.x + 1, 1, W - 2), p.y)
		if not is_solid(pc) and tile(pc) != T.PATH:
			set_solid(pc)
			_add({"type": "pick", "cell": pc, "icell": p, "item": fk, "uid": uid, "label": D.item(fk).name})
	for _i in 30:
		var c = Vector2i(rng.randi_range(0, W - 1), rng.randi_range(0, H - 1))
		if tile(c) in [T.GRASS, T.SNOW] and not is_solid(c) and not _is_icell(c):
			set_solid(c)
			_add({"type": "decor", "cell": c, "draw": "tree" if rng.randf() < 0.6 else "rock", "v": rng.randf()})
	var st: Vector2i = trail_cells[0]
	var en: Vector2i = trail_cells[-1]
	_add({"type": "exit", "cell": st, "icell": st, "to": z.from, "label": "گەڕانەوە بۆ " + D.V[z.from].name, "draw": "gate", "trail_end": "from"})
	_add({"type": "exit", "cell": en, "icell": en, "to": z.to, "label": D.V[z.to].name, "draw": "gate", "trail_end": "to"})
	_add({"type": "spawn", "cell": st if z.get("dir", 1) == 1 else en})

func trail_frac(c: Vector2i) -> float:
	var i = trail_cells.find(c)
	if i < 0:
		var best = 0
		var bd = 1e9
		for k in trail_cells.size():
			var d = (trail_cells[k] - c).length_squared()
			if d < bd:
				bd = d
				best = k
		i = best
	return float(i) / max(1, trail_len - 1)

# ================================================================== movement & input
func _unhandled_input(ev: InputEvent) -> void:
	if not input_enabled or G.paused_count > 0:
		return
	var press = false
	var pos = Vector2.ZERO
	if ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT:
		press = true
		pos = ev.position
	if not press:
		return
	var wp = get_canvas_transform().affine_inverse() * pos
	tap_world(wp)
	get_viewport().set_input_as_handled()

func tap_world(wp: Vector2) -> void:
	if path.size() > 0:
		path = []
		target_obj = null
		return
	# object hit: a tap on an object's own cell (or its standing cell) wins
	var hit = null
	var best = 1e9
	var tg = uniso(wp)
	var tc = Vector2i(floori(tg.x), floori(tg.y))
	for o in objs:
		if not o.has("icell") or o.type == "spawn":
			continue
		var osz: Vector2i = o.get("size", Vector2i(1, 1))
		var inside = tc.x >= o.cell.x and tc.y >= o.cell.y and tc.x < o.cell.x + osz.x and tc.y < o.cell.y + osz.y
		if inside or o.icell == tc:
			hit = o
			if inside:
				break
	if hit != null:
		go_to_obj(hit)
		return
	# otherwise the nearest sprite (sprites extend upward from their cell)
	for o in objs:
		if not o.has("icell") or o.type == "spawn":
			continue
		var sz: Vector2i = o.get("size", Vector2i(1, 1))
		var base = iso(Vector2(o.cell.x + sz.x * 0.5, o.cell.y + sz.y * 0.5))
		var r = 46.0 + sz.x * 22.0
		var top = base - Vector2(0, 36 + sz.x * 22)
		var d: float = min(wp.distance_to(base), wp.distance_to(top))
		if d < r and d < best:
			best = d
			hit = o
	if hit != null:
		go_to_obj(hit)
		return
	var g = uniso(wp)
	var c = Vector2i(floori(g.x), floori(g.y))
	if not inb(c):
		return
	if is_solid(c):
		G.toast.emit("ناتوانیت بە ناو ئەوەدا بڕۆیت.")
		return
	_walk_to(c)

func go_to_obj(o: Dictionary) -> void:
	if o.icell == player_cell:
		_arrive_obj(o)
		return
	target_obj = o
	if not _walk_to(o.icell):
		target_obj = null
		G.toast.emit("ڕێگایەک بۆ ئەوێ نییە.")

func _walk_to(c: Vector2i) -> bool:
	if is_solid(c):
		return false
	var p = astar.get_id_path(player_cell, c)
	if p.size() == 0:
		return false
	path = Array(p)
	path.pop_front()
	if path.is_empty() and target_obj != null:
		_arrive_obj(target_obj)
	return true

func _arrive_obj(o: Dictionary) -> void:
	target_obj = null
	if o.type == "exit" and zone.kind == "trail":
		pass
	interacted.emit(o)

func _process(delta: float) -> void:
	t += delta
	if G.paused_count == 0 and path.size() > 0:
		var nxt: Vector2i = path[0]
		var tp = cell_center(nxt)
		var d = tp - player_pos
		var step = SPEED * delta * TW * 0.55
		if d.length() <= step:
			player_pos = tp
			var prev = player_cell
			player_cell = nxt
			path.pop_front()
			G.s.pos = [nxt.x, nxt.y]
			_on_step(prev, nxt)
			if path.is_empty() and target_obj != null:
				_arrive_obj(target_obj)
		else:
			facing = d.normalized()
			player_pos += facing * step
			bob_t += delta * 10.0
	for p in prints:
		p[2] -= delta * 0.5
	prints = prints.filter(func(p): return p[2] > 0)
	cam.position = player_pos + facing * 20.0
	queue_redraw()

func _on_step(prev: Vector2i, now: Vector2i) -> void:
	var a = (cell_center(now) - cell_center(prev)).angle()
	prints.append([cell_center(prev), a, 1.0])
	if prints.size() > 14:
		prints.pop_front()
	Snd.play("step", 0.8 + randf() * 0.4)
	if zone.kind == "trail":
		var r: Dictionary = D.route_between(zone.from, zone.to)
		var per = float(r.h * 60) / max(1, trail_len - 1)
		G.advance(int(round(per)), r.exposed, r.cold)
		trail_progress.emit(trail_frac(now))
	_update_near()
	arrived_cell.emit(now)

func _update_near() -> void:
	var best = null
	var bd = 2.3
	for o in objs:
		if not o.has("icell") or o.type in ["spawn", "decor"] or (o.type == "flag" and zone.kind != "interior"):
			continue
		var d = Vector2(o.icell - player_cell).length()
		if d < bd:
			bd = d
			best = o
	if best != near_obj:
		near_obj = best
		near_changed.emit(best)

func remove_obj(o: Dictionary) -> void:
	objs.erase(o)
	set_solid(o.cell, false)
	astar.set_point_solid(o.cell, false)
	_update_near()

# ================================================================== drawing
func _ground_color(tt: int) -> Color:
	var grass = {"S": Color("#9db36a"), "N": Color("#8fa77a"), "W": Color("#b3ad6a"), "E": Color("#8aa483")}[region]
	match tt:
		T.GRASS: return grass
		T.PATH: return Color("#d9bf8f")
		T.WATER: return Color("#5fa3b8")
		T.STONE: return Color("#cdbfa8")
		T.ROCK: return Color("#8c7e6a")
		T.FLOOR: return Color("#c79a6b")
		T.WALL: return Color("#e3d3b6")
		T.SNOW: return Color("#eef2f3")
		T.BRIDGE: return Color("#8a5a35")
	return grass

func _diamond(c: Vector2) -> PackedVector2Array:
	var p = iso(c)
	return PackedVector2Array([p, p + Vector2(TW * 0.5, TH * 0.5), p + Vector2(0, TH), p + Vector2(-TW * 0.5, TH * 0.5)])

func _draw_tiles() -> void:
	var ci = tiles_node
	# backdrop mountains (atmospheric silhouettes behind the map)
	var top = iso(Vector2(0, 0))
	var far = Color("#b9c4c9") if region != "W" else Color("#cbbfa2")
	var pts = PackedVector2Array()
	for i in 13:
		var x = top.x - W * TW * 0.7 + i * W * TW * 0.12
		pts.append(Vector2(x, top.y - 140 - (sin(i * 1.7) * 0.5 + 0.5) * 220))
	pts.append(Vector2(top.x + W * TW, top.y + 40))
	pts.append(Vector2(top.x - W * TW, top.y + 40))
	ci.draw_colored_polygon(pts, far)
	for y in H:
		for x in W:
			var c = Vector2i(x, y)
			var tt = tile(c)
			var col = _ground_color(tt)
			var n = float(((x * 73856093) ^ (y * 19349663)) & 15) / 15.0
			col = col.lightened(n * 0.06) if tt != T.WATER else col
			if tt == T.WALL:
				continue
			ci.draw_colored_polygon(_diamond(Vector2(x, y)), col)
			if tt == T.PATH:
				var cc = cell_center(c)
				ci.draw_circle(cc + Vector2(n * 20 - 10, 4), 3, Color("#bfa173"))
			elif tt == T.STONE:
				ci.draw_polyline(_closed(_diamond(Vector2(x, y))), Color("#b3a58d"), 1.0)
			elif tt == T.FLOOR and zone.kind == "interior":
				ci.draw_polyline(_closed(_diamond(Vector2(x, y))), Color("#ae835a"), 1.0)
	# raised edge for the whole board (diorama base)
	var a = iso(Vector2(0, H))
	var b = iso(Vector2(W, H))
	var cc2 = iso(Vector2(W, 0))
	ci.draw_colored_polygon(PackedVector2Array([a, b, b + Vector2(0, 40), a + Vector2(0, 40)]), Color("#7b5a3c"))
	ci.draw_colored_polygon(PackedVector2Array([b, cc2, cc2 + Vector2(0, 40), b + Vector2(0, 40)]), Color("#5a3b26"))
	# interior back walls
	if zone.kind == "interior":
		for x in W:
			_draw_wall_x(ci, x)
		for y in H:
			_draw_wall_y(ci, y)
		for y in range(1, H):
			if tile(Vector2i(5, y)) == T.WALL:
				_draw_block(ci, Vector2(5, y), Vector2(1, 1), 70, Color("#eadcc1"), Color("#d6c4a3"), Color("#f3e8d4"))

func _closed(p: PackedVector2Array) -> PackedVector2Array:
	var q = p.duplicate()
	q.append(p[0])
	return q

func _draw_wall_x(ci: CanvasItem, x: int) -> void:
	var p0 = iso(Vector2(x, 0))
	var p1 = iso(Vector2(x + 1, 0))
	var hgt = 150.0
	ci.draw_colored_polygon(PackedVector2Array([p0, p1, p1 - Vector2(0, hgt), p0 - Vector2(0, hgt)]), Color("#e8d8bb"))
	ci.draw_line(p0 - Vector2(0, hgt), p1 - Vector2(0, hgt), Color("#c9b28c"), 3)
	if x % 3 == 1:
		var m = (p0 + p1) / 2.0 - Vector2(0, 80)
		ci.draw_line(m - Vector2(20, 10), m + Vector2(20, 10), Color("#d7c39f"), 2)

func _draw_wall_y(ci: CanvasItem, y: int) -> void:
	var p0 = iso(Vector2(0, y))
	var p1 = iso(Vector2(0, y + 1))
	var hgt = 150.0
	ci.draw_colored_polygon(PackedVector2Array([p0, p1, p1 - Vector2(0, hgt), p0 - Vector2(0, hgt)]), Color("#dccaa9"))
	ci.draw_line(p0 - Vector2(0, hgt), p1 - Vector2(0, hgt), Color("#c9b28c"), 3)

## Isometric box: footprint at cell c with size s and height h.
func _draw_block(ci: CanvasItem, c: Vector2, s: Vector2, h: float, top: Color, left: Color, right: Color) -> void:
	var a = iso(c)
	var b = iso(c + Vector2(s.x, 0))
	var cc = iso(c + s)
	var d = iso(c + Vector2(0, s.y))
	var up = Vector2(0, h)
	ci.draw_colored_polygon(PackedVector2Array([d, cc, cc - up, d - up]), left)
	ci.draw_colored_polygon(PackedVector2Array([cc, b, b - up, cc - up]), right)
	ci.draw_colored_polygon(PackedVector2Array([a - up, b - up, cc - up, d - up]), top)

func _draw() -> void:
	var dl: Array = []
	for o in objs:
		if o.type == "spawn":
			continue
		var sz: Vector2i = o.get("size", Vector2i(1, 1))
		dl.append([o.cell.x + sz.x + o.cell.y + sz.y - 1.0, o])
	dl.append([player_pos.y / (TH * 0.5) + 0.6, null])
	dl.sort_custom(func(a, b): return a[0] < b[0])
	for p in prints:
		UI.draw_klash_print(self, p[0], p[1], p[2])
	if path.size() > 0:
		var lastp = cell_center(path[-1])
		draw_arc(lastp, 14, 0, TAU, 20, Color(D.C_THREAD, 0.7), 3)
	for e in dl:
		if e[1] == null:
			UI.draw_knot(self, player_pos, facing, abs(sin(bob_t)) * 4.0 if path.size() > 0 else 0.0)
		else:
			_draw_obj(e[1])
	if near_obj != null and near_obj.has("icell"):
		var sz2: Vector2i = near_obj.get("size", Vector2i(1, 1))
		var c = iso(Vector2(near_obj.cell.x + sz2.x * 0.5, near_obj.cell.y + sz2.y * 0.5))
		draw_arc(c + Vector2(0, -4), 26 + sz2.x * 10, 0, TAU, 28, Color(D.C_THREAD, 0.55 + 0.3 * sin(t * 4)), 3)

func _draw_obj(o: Dictionary) -> void:
	var sz: Vector2i = o.get("size", Vector2i(1, 1))
	var base = iso(Vector2(o.cell.x + sz.x * 0.5, o.cell.y + sz.y * 0.5))
	var dr: String = o.get("draw", "")
	if o.has("sprite") and o.sprite != "":
		var tx = D.tex(o.sprite)
		if tx:
			var wdt = TW * sz.x * (0.62 if o.get("small", false) else 1.05)
			var hgt = wdt * tx.get_height() / tx.get_width()
			draw_texture_rect(tx, Rect2(base - Vector2(wdt / 2, hgt - TH * sz.y * 0.32), Vector2(wdt, hgt)), false)
		return
	match o.type:
		"res":
			_draw_resident(o, base)
			return
		"pick":
			var tx = D.tex(D.item(o.item).art)
			draw_circle(base, 26 + sin(t * 3) * 3, Color(1, 0.85, 0.5, 0.35))
			if tx:
				draw_texture_rect(tx, Rect2(base - Vector2(30, 52), Vector2(60, 60)), false)
			else:
				_draw_generic_item(base, o.item)
			return
	match dr:
		"house":
			_draw_house(o)
		"wayhouse":
			_draw_wayhouse(o)
		"fountain":
			_draw_fountain(base)
		"flagpole":
			UI.draw_pole_flag(self, base, 150, t * 3.0)
		"wallflag":
			var p = iso(Vector2(o.cell.x + 0.5, 0)) - Vector2(40, 130)
			UI.draw_flag(self, Rect2(p, Vector2(84, 54)), t * 2.0)
		"gate":
			_draw_gate(o, base)
		"tree":
			_draw_tree(base, o.v)
		"rock":
			draw_colored_polygon(PackedVector2Array([base + Vector2(-26, 6), base + Vector2(-14, -22), base + Vector2(10, -28), base + Vector2(28, 4), base + Vector2(4, 14)]), Color("#9b8f7d"))
			draw_colored_polygon(PackedVector2Array([base + Vector2(-14, -22), base + Vector2(10, -28), base + Vector2(4, -8)]), Color("#b5aa98"))
		"hot_case", "hot_story":
			_draw_hotspot(o, base)
		"bed", "mat":
			_draw_block(self, Vector2(o.cell), Vector2(1, 2) if dr == "bed" else Vector2(1, 1), 18 if dr == "bed" else 8, Color("#a8322d"), Color("#7c2420"), Color("#8f2a25"))
			if dr == "bed":
				draw_circle(iso(Vector2(o.cell.x + 0.5, o.cell.y + 0.4)) - Vector2(0, 22), 12, D.C_PAPER)
		"chest":
			_draw_block(self, Vector2(o.cell), Vector2(1, 1), 40, Color("#7a4e2c"), Color("#5a3b26"), Color("#6b4428"))
			draw_rect(Rect2(base - Vector2(6, 34), Vector2(12, 10)), Color("#d9a441"))
		"window":
			var wp = iso(Vector2(0, o.cell.y + 0.5)) - Vector2(10, 110)
			draw_colored_polygon(PackedVector2Array([wp, wp + Vector2(30, 15), wp + Vector2(30, 75), wp + Vector2(0, 60)]), Color("#ffe9a8"))
			draw_polyline(PackedVector2Array([wp, wp + Vector2(30, 15), wp + Vector2(30, 75), wp + Vector2(0, 60), wp]), D.C_WALNUT, 4)
			if not G.fact("got_key"):
				draw_circle(base + Vector2(0, -30), 8 + sin(t * 4) * 2, Color(D.K_SUN, 0.9))
		"mirror":
			draw_rect(Rect2(base - Vector2(14, 90), Vector2(28, 50)), Color("#cfe3ea"))
			draw_rect(Rect2(base - Vector2(14, 90), Vector2(28, 50)), D.C_WALNUT, false, 3)
		"hearth":
			_draw_block(self, Vector2(o.cell), Vector2(2 if o.cell.x == 8 else 2, 1), 50, Color("#b9a68a"), Color("#8c7a62"), Color("#a08c70"))
			var fire = iso(Vector2(o.cell.x + 1, o.cell.y + 1)) - Vector2(0, 20)
			draw_circle(fire, 10 + sin(t * 9) * 2, Color("#ff9a2e"))
			draw_circle(fire - Vector2(0, 6), 6, Color("#ffd15c"))
			# kettle steam
			for i in 3:
				var sp = fire - Vector2(-8 + i * 8, 40 + fmod(t * 30 + i * 13, 40))
				draw_circle(sp, 5, Color(1, 1, 1, 0.35))
		"rug":
			_draw_block(self, Vector2(o.cell), Vector2(1, 1), 4, Color("#7e8c69"), Color("#5f6a4f"), Color("#6c785a"))
			UI.draw_speech_mark(self, base - Vector2(0, 70), t)
		"kilim":
			_draw_kilim(o)
		"hook":
			draw_line(base - Vector2(0, 100), base - Vector2(0, 70), D.C_WALNUT, 4)
			if G.s.notes.size() > 0:
				draw_rect(Rect2(base - Vector2(12, 72), Vector2(24, 30)), D.C_PAPER)
		"door_out", "door_out2":
			_draw_block(self, Vector2(o.cell), Vector2(1, 1), 110, Color("#2f6fae"), Color("#245a8f"), Color("#2f6fae"))
		"bench":
			_draw_block(self, Vector2(o.cell), Vector2(2, 1), 30, Color("#7a4e2c"), Color("#5a3b26"), Color("#6b4428"))
			var bp = iso(Vector2(o.cell.x + 1, o.cell.y + 0.2)) - Vector2(0, 80)
			draw_colored_polygon(PackedVector2Array([bp + Vector2(-26, 0), bp + Vector2(26, 0), bp + Vector2(22, 46), bp + Vector2(-22, 46)]), Color("#8f5b33"))
			draw_line(bp + Vector2(-22, 40), bp + Vector2(22, 40), D.C_THREAD, 3)
		"table":
			_draw_block(self, Vector2(o.cell), Vector2(1, 1), 26, Color("#8a5a35"), Color("#5a3b26"), Color("#6b4428"))

func _draw_generic_item(p: Vector2, key: String) -> void:
	var col = D.C_THREAD
	match key:
		"copper_bowl": col = Color("#c26a2e")
		"bell": col = Color("#d9a441")
		"spindle": col = Color("#8a5a35")
		"letter": col = D.C_PAPER
		"daf": col = Color("#e8cf9a")
		"klash": col = Color("#f0eadc")
		"coin_purse": col = Color("#7a4e2c")
		"clay_jug": col = Color("#b8613a")
		"lantern": col = Color("#ffcf5c")
		"apple": col = D.K_RED
		"sewing_kit": col = Color("#6d7fa8")
		"old_photo": col = Color("#e9e1cf")
	draw_circle(p - Vector2(0, 22), 20, D.C_INK)
	draw_circle(p - Vector2(0, 22), 17, col)
	draw_arc(p - Vector2(0, 22), 10, 0.5, 4.0, 10, Color(1, 1, 1, 0.6), 3)

func _draw_resident(o: Dictionary, base: Vector2) -> void:
	# No human figures: a station mark with the person's work emblem and a speech knot.
	draw_circle(base + Vector2(0, 4), 22, Color(0, 0, 0, 0.15))
	_draw_block(self, Vector2(o.cell) + Vector2(0.2, 0.2), Vector2(0.6, 0.6), 18, Color("#c9a77a"), Color("#8a5a35"), Color("#a06a40"))
	if o.get("sleep", false):
		for i in 3:
			draw_circle(base - Vector2(-10 + i * 10, 46 + i * 12 + sin(t * 2 + i) * 2), 4 + i, Color(1, 1, 1, 0.6))
	else:
		UI.draw_speech_mark(self, base - Vector2(0, 58), t + o.cell.x)

func _draw_house(o: Dictionary) -> void:
	var c = Vector2(o.cell)
	var wall = Color("#e6cfa8") if region != "N" else Color("#d9cdb8")
	_draw_block(self, c, Vector2(3, 3), 96, wall.darkened(0.05), wall.darkened(0.22), wall.darkened(0.1))
	# flat earthen roof with a parapet and beams
	var up = Vector2(0, 96)
	var a = iso(c) - up
	var b = iso(c + Vector2(3, 0)) - up
	var cc = iso(c + Vector2(3, 3)) - up
	var d = iso(c + Vector2(0, 3)) - up
	draw_colored_polygon(PackedVector2Array([a, b, cc, d]), Color("#b99a6e"))
	draw_polyline(PackedVector2Array([a, b, cc, d, a]), Color("#8a6a45"), 4)
	for i in 4:
		var bp = iso(c + Vector2(i * 0.9 + 0.3, 3)) - Vector2(0, 88)
		draw_circle(bp, 5, D.C_WALNUT)
	# blue door on the front-left face
	var dc = iso(c + Vector2(1.5, 3))
	var door_col = Color("#2f6fae") if o.get("sub", "") == "home" else Color("#3c7f8c")
	draw_colored_polygon(PackedVector2Array([dc + Vector2(-16, -8), dc + Vector2(16, 8), dc + Vector2(16, -50), dc + Vector2(-16, -66)]), door_col)
	draw_circle(dc + Vector2(8, -24), 3, D.K_SUN)
	# window with light at night
	var wc = iso(c + Vector2(3, 1.5))
	var lit = Color("#ffd779") if G.is_night() else Color("#5b6f7a")
	draw_colored_polygon(PackedVector2Array([wc + Vector2(-14, -50), wc + Vector2(8, -61), wc + Vector2(8, -35), wc + Vector2(-14, -24)]), lit)
	if o.get("flag", false):
		UI.draw_pole_flag(self, iso(c + Vector2(0.4, 0.4)) - up, 90, t * 3.0 + c.x)

func _draw_wayhouse(o: Dictionary) -> void:
	var c = Vector2(o.cell)
	_draw_block(self, c, Vector2(3, 3), 110, Color("#d8c3a0"), Color("#b39a75"), Color("#c8b089"))
	for side in 2:
		var dc = iso(c + Vector2(1.5, 3)) if side == 0 else iso(c + Vector2(3, 1.5))
		var shut = G.case_state("M12") != "solved"
		var col = Color("#7a5a3a") if shut else Color("#2f6fae")
		draw_colored_polygon(PackedVector2Array([dc + Vector2(-16, -8 if side == 0 else 8), dc + Vector2(16, 8 if side == 0 else -8), dc + Vector2(16, -50 if side == 0 else -66), dc + Vector2(-16, -66 if side == 0 else -50)]), col)
	UI.draw_pole_flag(self, iso(c + Vector2(0.4, 0.4)) - Vector2(0, 110), 90, t * 3.0)

func _draw_fountain(base: Vector2) -> void:
	_draw_block(self, Vector2(G.s.pos[0], G.s.pos[1]) * 0 + uniso(base) - Vector2(0.5, 0.5), Vector2(1, 1), 22, Color("#cbbfa8"), Color("#a69881"), Color("#b8ab93"))
	var flowing = G.case_state("M01") == "solved" or zone.id != "V01"
	var wc = base - Vector2(0, 22)
	draw_colored_polygon(PackedVector2Array([wc + Vector2(-34, 0), wc + Vector2(0, -17), wc + Vector2(34, 0), wc + Vector2(0, 17)]), Color("#6fb6c9") if flowing else Color("#8e7b62"))
	if flowing:
		for i in 4:
			var ph = fmod(t * 1.5 + i * 0.25, 1.0)
			draw_arc(wc, 6 + ph * 26, 0, TAU, 18, Color(1, 1, 1, 0.5 * (1.0 - ph)), 2)
		draw_line(wc - Vector2(0, 40), wc, Color("#a7dbe8"), 4)
	draw_rect(Rect2(wc - Vector2(4, 46), Vector2(8, 26)), Color("#9b8f7d"))

func _draw_gate(o: Dictionary, base: Vector2) -> void:
	draw_line(base + Vector2(-26, 0), base + Vector2(-26, -70), D.C_WALNUT, 6)
	draw_line(base + Vector2(26, 0), base + Vector2(26, -70), D.C_WALNUT, 6)
	draw_line(base + Vector2(-32, -64), base + Vector2(32, -64), D.C_WALNUT, 6)
	draw_rect(Rect2(base + Vector2(-34, -96), Vector2(68, 28)), D.C_PAPER)
	draw_rect(Rect2(base + Vector2(-34, -96), Vector2(68, 28)), D.C_WALNUT, false, 2)
	var known: bool = G.s.walked.has(o.get("route", ""))
	draw_circle(base + Vector2(0, -82), 7, D.C_THREAD if known else D.C_SAGE)

func _draw_tree(base: Vector2, v: float) -> void:
	draw_line(base, base - Vector2(0, 40), Color("#6b4a2f"), 8)
	var snow = region == "N" and G.season() == "زستان"
	var leaf = Color("#6f8f4e").lerp(Color("#8ea55c"), v) if not snow else Color("#e9eef0")
	if G.season() == "پاییز":
		leaf = Color("#c98a3c").lerp(Color("#a8582d"), v)
	draw_circle(base - Vector2(0, 66), 30 + v * 8, leaf.darkened(0.15))
	draw_circle(base - Vector2(10, 74), 22 + v * 5, leaf)
	draw_circle(base - Vector2(-12, 60), 18, leaf.lightened(0.08))

func _draw_hotspot(o: Dictionary, base: Vector2) -> void:
	var done = false
	if o.has("case"):
		done = G.case_state(o.case) == "solved"
	elif o.has("story"):
		done = G.story_state(o.story) == "done"
	_draw_block(self, Vector2(o.cell) + Vector2(0.15, 0.15), Vector2(0.7, 0.7), 30, Color("#c9a77a"), Color("#8a5a35"), Color("#a06a40"))
	if not done:
		var p = base - Vector2(0, 54)
		draw_circle(p, 12 + sin(t * 3) * 2, Color(D.C_THREAD, 0.35))
		draw_circle(p, 7, D.C_THREAD)
		draw_line(p + Vector2(0, 7), p + Vector2(-8, 22), D.C_THREAD, 3)
	else:
		draw_circle(base - Vector2(0, 46), 8, D.C_SAGE)

func _draw_kilim(o: Dictionary) -> void:
	var c = Vector2(o.cell)
	var a = iso(c)
	var b = iso(c + Vector2(2, 0))
	var cc = iso(c + Vector2(2, 1))
	var d = iso(c + Vector2(0, 1))
	draw_colored_polygon(PackedVector2Array([a, b, cc, d]), Color("#a8322d"))
	draw_polyline(PackedVector2Array([a, b, cc, d, a]), Color("#e0c27a"), 3)
	var m = (a + cc) / 2.0
	var fixed = G.s.ending == "home"
	if fixed:
		UI.draw_sun(self, m, 14, D.K_SUN)
	else:
		draw_colored_polygon(PackedVector2Array([m + Vector2(-16, 0), m + Vector2(0, -8), m + Vector2(16, 0), m + Vector2(0, 8)]), Color("#ffe9a8"))
