extends Node2D
## Walkable isometric zones: villages, house interiors and trails between villages.
## Builds a grid from data, draws it, moves the knot marker with A*, reports interactions.

signal interacted(obj: Dictionary)
signal arrived_cell(cell: Vector2i)
signal near_changed(obj)        # Dictionary or null
signal trail_progress(frac: float)

const TW := 112.0
const TH := 56.0
const SPEED := 5.35   # cells per second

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
var tiles_node
var glow=UI.glow_tex()
var focus={}
var guiding=false
var free_camera=Vector2.ZERO
var drag_start=null
var moved=false
var _station=-1
var _day=-1
var zoom=1.04
var season=""
const ThreadPath=preload("res://scripts/thread.gd")
const People=preload("res://scripts/people.gd")
var critters: Array = []       # wandering animals: {key,pos,home,to,wait,face,speed,rad}
var res_face := {}             # resident id -> screen facing
var walk_t := 0.0
var fire_at := Vector2.INF     # Newroz bonfire in the plaza, when lit
var _newroz_told := ""
var birds: Array = []          # [pos, vel, flap]
var _bird_cd := 6.0
const ROOM={
"bed":Vector2(70,600),"chest":Vector2(190,465),"window":Vector2(155,307),"mirror":Vector2(312,267),
"kitchen":Vector2(472,350),"granny":Vector2(480,500),"kilim":Vector2(370,718),"hook":Vector2(596,337),"leave":Vector2(662,425)}
const INN={"satchel":Vector2(604,565),"bed":Vector2(110,546),"hearth":Vector2(395,480),"table":Vector2(414,609),"leave":Vector2(255,364)}
var sorted_objs=[]
var last_goal=""
var _goal_cd=0.0
var input_enabled = true
var trail_len = 1
var trail_cells: Array = []

func _ready() -> void:
	add_to_group("world")
	tiles_node=preload("res://scripts/terrain.gd").new()
	tiles_node.w=self
	tiles_node.z_index = -10
	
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
	if zone.get("kind","")=="interior":
		var ax=float(c.x-1)/float(W-2)
		var ay=float(c.y-1)/float(H-2)
		var a=Vector2(288,529).lerp(Vector2(602,601),ax)
		var b=Vector2(66,756).lerp(Vector2(505,947),ax)
		if zone.sub!="home":
			a=Vector2(207,599).lerp(Vector2(532,625),ax)
			b=Vector2(133,861).lerp(Vector2(575,943),ax)
		return a.lerp(b,ay)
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
	free_camera=Vector2.ZERO
	guiding=false
	drag_start=null
	moved=false
	season=G.season()
	_day=G.day()
	_station=_time_band()
	if z.kind=="village" and G.s.tracking==z.id:G.s.tracking=""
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
	cam.position = Vector2(360,640) if z.kind=="interior" else player_pos
	cam.zoom=Vector2.ONE if z.kind=="interior" else Vector2.ONE*zoom
	cam.position_smoothing_enabled=not G.settings.reduced_motion and z.kind!="interior"
	cam.reset_smoothing()
	cam.force_update_scroll()
	_setup_astar()
	G.s.zone = zone
	G.s.pos = [at.x, at.y]
	tiles_node.layout()
	_sorted()
	refresh_goal()
	near_obj=null
	near_changed.emit(null)
	_update_near()
	_spawn_critters()

# ------------------------------------------------------------------ animals
func _spawn_critters() -> void:
	critters = []
	res_face = {}
	var r2 = RandomNumberGenerator.new()
	r2.seed = hash(str(zone.get("id", "")) + "critters" + str(G.day()))
	if zone.kind == "interior":
		if zone.get("sub", "") == "home" and int(G.s.get("cat_suppers", 0)) >= 3:
			critters.append({"key": "cat", "pos": Vector2(300, 790), "home": Vector2(330, 760), "to": Vector2(300, 790), "wait": 3.0, "face": Vector2(1, 0.5), "speed": 24.0, "rad": 70.0, "room": true, "walking": false})
		return
	fire_at = Vector2.INF
	birds = []
	if zone.kind == "village" and is_newroz():
		_light_newroz(r2)
	if zone.kind != "village":
		if zone.kind == "trail" and region == "N" and r2.randf() < 0.6:
			_flock("sheep", 3 + r2.randi() % 3, r2, 28.0)
		return
	var shepherd = false
	for rr in D.residents_of(zone.id):
		if str(rr.role).contains("شوان") or str(rr.role).contains("تەویلە"):
			shepherd = true
	if G.hour() >= 6.0 and G.hour() < 20.5:
		_flock("chicken", 2 + r2.randi() % 3, r2, 32.0)
		if shepherd or region == "N" or r2.randf() < 0.35:
			_flock("sheep", 3 + r2.randi() % 4, r2, 22.0)
			if shepherd or r2.randf() < 0.5:
				_flock("dog", 1, r2, 40.0)
	if zone.id == "V01" and int(G.s.get("cat_suppers", 0)) >= 3:
		_flock("cat", 1, r2, 24.0, _home_door())
	elif r2.randf() < 0.4:
		_flock("cat", 1, r2, 24.0)

## Newroz: the first day of every spring, from six in the evening into the night.
func is_newroz() -> bool:
	return (G.day() - 1) % 28 == 0 and G.hour() >= 18.0 and G.hour() < 23.75

func _light_newroz(r2: RandomNumberGenerator) -> void:
	var ctr = Vector2i(W / 2, H / 2)
	fire_at = cell_center(ctr + Vector2i(1, 0))
	var looks: Array = []
	for rr in D.residents_of(zone.id):
		looks.append(People.look_for(rr))
	for extra in ["w_red", "m_olive", "w_green", "m_indigo", "w_saffron", "m_grey", "girl", "boy", "w_plum", "m_khaki"]:
		looks.append(extra)
	var n = 10
	for i in n:
		var a = TAU * i / n
		critters.append({"key": looks[i % looks.size()], "dancer": true, "ang": a, "pos": fire_at + Vector2(cos(a) * 150.0, sin(a) * 74.0), "face": Vector2(-sin(a), cos(a) * 0.5), "walking": true, "home": fire_at, "to": fire_at, "wait": 0.0, "speed": 0.0, "rad": 0.0})
	var key = str(zone.id) + str(G.day())
	if _newroz_told != key:
		_newroz_told = key
		G.toast.emit("نەورۆزتان پیرۆز بێت! ئاگری نەورۆز لە گۆڕەپانەکە داگیرساوە و خەڵک هەڵدەپەڕن.")

func _home_door() -> Vector2i:
	for o in objs:
		if o.type == "door":
			return o.icell
	return Vector2i(W / 2, H / 2)

func _flock(key: String, n: int, r2: RandomNumberGenerator, speed: float, near := Vector2i(-1, -1)) -> void:
	var anchor := near
	if anchor.x < 0:
		for _try in 40:
			var c = Vector2i(r2.randi_range(2, W - 3), r2.randi_range(2, H - 3))
			if inb(c) and not is_solid(c) and tile(c) in [T.GRASS, T.SNOW, T.SAND] and Vector2(c).distance_to(Vector2(player_cell)) > 3:
				anchor = c
				break
	if anchor.x < 0:
		return
	for i in n:
		var c2 = _free_near(anchor + Vector2i(r2.randi_range(-1, 1), r2.randi_range(-1, 1)), 3, false)
		var p = cell_center(c2) + Vector2(r2.randf_range(-20, 20), r2.randf_range(-10, 10))
		critters.append({"key": key, "pos": p, "home": cell_center(anchor), "to": p, "wait": r2.randf_range(0.5, 4.0), "face": Vector2(1 if r2.randf() < 0.5 else -1, 0.5), "speed": speed, "rad": 150.0 if key != "chicken" else 110.0, "walking": false})

func _walkable_px(p: Vector2) -> bool:
	var g = uniso(p)
	var c = Vector2i(floori(g.x), floori(g.y))
	return inb(c) and not is_solid(c) and tile(c) != T.WATER and c.x > 0 and c.y > 0 and c.x < W - 1 and c.y < H - 1

func _update_critters(delta: float) -> void:
	for c in critters:
		if c.get("dancer", false):
			c.ang -= delta * 0.16
			var dip = 1.0 + 0.05 * sin(t * 5.0 + c.ang * 3.0)
			c.pos = fire_at + Vector2(cos(c.ang) * 150.0, sin(c.ang) * 74.0 * dip)
			c.face = Vector2(sin(c.ang), -cos(c.ang) * 0.5).normalized()
			c.walking = true
			continue
		if c.wait > 0.0:
			c.wait -= delta
			c.walking = false
			if c.wait <= 0.0:
				for _try in 6:
					var to = c.home + Vector2(randf_range(-c.rad, c.rad), randf_range(-c.rad * 0.5, c.rad * 0.5))
					if c.get("room", false) or _walkable_px(to):
						c.to = to
						break
			continue
		var d: Vector2 = c.to - c.pos
		# everyone steps aside from the traveller
		var away: Vector2 = c.pos - player_pos
		if away.length() < 46.0 and not c.get("room", false):
			c.to = c.pos + away.normalized() * 70.0
			d = c.to - c.pos
		var step = c.speed * delta * (1.6 if c.key == "chicken" and fmod(t, 0.6) < 0.3 else 1.0)
		if d.length() <= step:
			c.pos = c.to
			c.wait = randf_range(1.5, 6.0)
			c.walking = false
		else:
			c.face = d.normalized()
			c.pos += c.face * step
			c.walking = true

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
		if used.has(ec):
			var first=ec
			var closest=100000
			for xx in range(1,W-1):
				for yy in range(1,H-1):
					if not (xx==1 or yy==1 or xx==W-2 or yy==H-2):continue
					var cand=Vector2i(xx,yy)
					var dist=(cand-first).length_squared()
					if dist<closest and not used.has(cand):
						ec=cand
						closest=dist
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
		if c==Vector2i(W/2+1,H/2+1): continue
		if tile(c) in [T.GRASS,T.SNOW] and not is_solid(c) and not _is_icell(c):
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
		if G.case_state(c.id)!="solved" and not G.has(c.key):
			G.s.picked.erase("key_"+c.id)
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
		if c==Vector2i(W/2+1,H/2+1): continue
		if tile(c) in [T.GRASS,T.SNOW] and not is_solid(c) and not _is_icell(c):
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

func _time_band()->int:
	var h=G.hour()
	if h<6 or h>=21:return 0
	if h<8:return 1
	if h<12:return 2
	if h<14:return 3
	if h<18:return 4
	return 5

func _sorted()->void:
	sorted_objs=objs.filter(func(o):return o.type!="spawn")
	sorted_objs.sort_custom(func(a,b):return _position(a).y < _position(b).y)

func refresh_goal()->void:
	focus=ThreadPath.goal(self)
	last_goal=G.s.tracking

func focus_walk()->void:
	if G.paused_count>0:return
	refresh_goal()
	var next=focus.get("o")
	if next:
		guiding=true
		free_camera=Vector2.ZERO
		go_to_obj(next)
	else:
		G.toast.emit("دەست لە نەخشە بدە و ئامانجێک دیاری بکە.")

func _room_spot(o)->Vector2:
	if zone.sub=="home":return ROOM.get(o.type,Vector2(-900,-900))
	if o.get("draw","")=="door_out2":return Vector2(633,381)
	return INN.get(o.type,Vector2(-900,-900))

func _position(o)->Vector2:
	if zone.kind=="interior":return _room_spot(o)
	var sz:Vector2i=o.get("size",Vector2i(1,1))
	return iso(Vector2(o.cell)+Vector2(sz)*0.5)

func _hit_spot(o)->Vector2:
	var p=_position(o)
	if zone.kind=="interior":return p
	match o.type:
		"res":p.y-=49
		"door","mark","rest":p.y-=25 if o.get("small",false) else 78
		"hot","pick":p.y-=31
		"spring","exit":p.y-=44
	return p

func _unhandled_input(ev: InputEvent) -> void:
	if not input_enabled or G.paused_count>0:
		drag_start=null
		return
	if ev is InputEventMouseButton and ev.button_index==MOUSE_BUTTON_LEFT:
		if ev.pressed:
			drag_start=ev.position
			moved=false
		elif drag_start!=null:
			if not moved:tap_world(get_canvas_transform().affine_inverse()*ev.position)
			drag_start=null
		get_viewport().set_input_as_handled()
	elif ev is InputEventMouseMotion and drag_start!=null and ev.button_mask&MOUSE_BUTTON_MASK_LEFT and zone.kind!="interior":
		if moved or ev.position.distance_to(drag_start)>14:
			moved=true
			free_camera=(free_camera-ev.relative/zoom).limit_length(660)
			get_viewport().set_input_as_handled()
	elif ev is InputEventKey and ev.pressed and not ev.echo:
		var step={KEY_W:Vector2i(-1,-1),KEY_UP:Vector2i(-1,-1),KEY_D:Vector2i(1,-1),KEY_RIGHT:Vector2i(1,-1),KEY_A:Vector2i(-1,1),KEY_LEFT:Vector2i(-1,1),KEY_S:Vector2i(1,1),KEY_DOWN:Vector2i(1,1)}.get(ev.keycode)
		if step!=null:
			target_obj=null
			_walk_to(player_cell+step)
		if ev.keycode==KEY_SPACE:focus_walk()

func tap_world(wp:Vector2)->void:
	path=[]
	target_obj=null
	guiding=false
	var hit=null
	var best=999.0
	var interior=zone.kind=="interior"
	if not interior:
		for item in sorted_objs:
			if item.has("icell") and item.type=="door" and cell_center(item.icell).distance_to(wp)<15:
				go_to_obj(item)
				return
	for o in sorted_objs:
		if not o.has("icell"):continue
		var p=_hit_spot(o)
		var r=74.0 if interior else (51.0 if o.type in ["res","pick","hot","exit"] else (64.0 if o.type=="spring" else 98.0))
		var d=p.distance_to(wp)
		if d<r and d<best:
			best=d
			hit=o
	if hit!=null:
		go_to_obj(hit)
		return
	if interior:
		var closest=120.0
		var at=player_cell
		for x in W:
			for y in H:
				var cell=Vector2i(x,y)
				var d=wp.distance_to(cell_center(cell))
				if d<closest and not is_solid(cell):
					closest=d
					at=cell
		_walk_to(at)
		return
	var g=uniso(wp)
	var c=Vector2i(floori(g.x),floori(g.y))
	if not inb(c):
		free_camera=Vector2.ZERO
		return
	for o in sorted_objs:
		if not o.has("icell"):continue
		var rec=Rect2i(o.cell,o.get("size",Vector2i(1,1)))
		if rec.has_point(c) or o.icell==c:
			go_to_obj(o)
			return
	if is_solid(c):
		G.toast.emit("ڕێگاکە گیراوە. شوێنێکی نزیکتر هەڵبژێرە.")
		return
	_walk_to(c)

func go_to_obj(o:Dictionary)->void:
	if not o.has("icell"):return
	free_camera=Vector2.ZERO
	path=[]
	if o.icell==player_cell:
		_arrive_obj(o)
		return
	target_obj=o
	if not _walk_to(o.icell):
		target_obj=null
		G.toast.emit("ڕێگایەک بۆ ئەوێ نییە.")

func _walk_to(c: Vector2i) -> bool:
	free_camera=Vector2.ZERO
	if is_solid(c):return false
	var p=astar.get_id_path(player_cell,c)
	if p.is_empty():return false
	path=Array(p)
	path.pop_front()
	if path.is_empty():player_pos=cell_center(player_cell)
	return true

func _arrive_obj(o:Dictionary)->void:
	target_obj=null
	guiding=false
	interacted.emit(o)

func _process(delta: float) -> void:
	if not G.settings.reduced_motion:t+=delta
	_goal_cd+=delta
	if _goal_cd>0.35 and G.paused_count==0:
		_goal_cd=0
		if (_day!=G.day() or _station!=_time_band()) and path.is_empty() and zone.kind=="village":
			reload_zone()
		else:refresh_goal()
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
	if not G.settings.reduced_motion:
		_update_critters(delta)
		_update_birds(delta)
		walk_t += delta * (1.0 if path.size() > 0 else 0.0)
	for p in prints:
		p[2] -= delta * 0.5
	prints = prints.filter(func(p): return p[2] > 0)
	if zone.kind!="interior":
		cam.position=player_pos+facing*18.0+free_camera
		cam.zoom=Vector2.ONE*zoom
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
		var then=G.rescues
		G.advance(maxi(1,int(round(per))), r.exposed, r.cold)
		if then!=G.rescues:
			trail_progress.emit(-1.0)
			return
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
	sorted_objs.erase(o)
	set_solid(o.cell, false)
	astar.set_point_solid(o.cell,false)
	refresh_goal()
	_update_near()

# ================================================================== drawing
func _diamond(c: Vector2) -> PackedVector2Array:
	var p = iso(c)
	return PackedVector2Array([p, p + Vector2(TW * 0.5, TH * 0.5), p + Vector2(0, TH), p + Vector2(-TW * 0.5, TH * 0.5)])

func _closed(p: PackedVector2Array) -> PackedVector2Array:
	var q = p.duplicate()
	q.append(p[0])
	return q

func _halo(p:Vector2,r:Vector2,col:Color)->void:
	draw_texture_rect(glow,Rect2(p-r,2*r),false,col)
func _sprite(key:String,p:Vector2,width:float,mod=Color.WHITE)->void:
	var tex=D.tex(key)
	if tex:
		var h=width*float(tex.get_height())/tex.get_width()
		draw_texture_rect(tex,Rect2(p-Vector2(width/2.0,h),Vector2(width,h)),false,mod)

func _draw()->void:
	if zone.is_empty():return
	var ir=zone.kind=="interior"
	if ir:
		var fire=Vector2(466,358) if zone.sub=="home" else Vector2(406,490)
		_halo(fire,Vector2(104,73),Color(1,0.47,0.12,0.23+0.065*sin(t*8)))
		if zone.sub=="home" and G.s.ending!="":
			_sprite("kilim_piece",Vector2(372,812),189)
		for i in 18:
			var p=Vector2(56+fposmod(83*i+sin(i+t*0.5)*12,546),fposmod(i*51-t*(2+i%4),410)+209)
			draw_circle(p,1.5,Color(1,0.88,0.65,0.44+0.3*sin(t+i)))
	else:
		for o in sorted_objs:
			if o.type in ["decor","door","mark","rest","spring","exit","flag"]:_environment(o)
	for p in prints:UI.draw_klash_print(self,p[0],p[1],p[2])
	if not path.is_empty():
		var prev=player_pos
		for node in path:
			var pt=cell_center(node)
			if pt.distance_to(prev)>2:
				draw_line(prev,pt,Color(0.21,0.10,0.02,0.5),5,true)
				draw_dashed_line(prev,pt,Color("#ffd693"),3.0,9.0,true,true)
			prev=pt
		draw_arc(prev,16,0,TAU,24,D.HONEY,3,true)
	var crowd=critters.duplicate()
	crowd.sort_custom(func(a,b):return a.pos.y<b.pos.y)
	var fire_drawn=fire_at==Vector2.INF
	for c in crowd:
		if not fire_drawn and c.pos.y>fire_at.y:
			_draw_fire(fire_at)
			fire_drawn=true
		People.draw(self,c.key,c.pos,c.face,c.walking,(t*0.55 if c.get("dancer",false) else t)+c.home.x*0.01,1.15 if c.get("room",false) else 0.74)
	if not fire_drawn:_draw_fire(fire_at)
	for o in sorted_objs:
		if not o.has("icell"):continue
		var p=_hit_spot(o)
		var current=focus.get("o")==o and G.settings.guide
		var dist=player_pos.distance_to(p)
		if ir:
			if current:
				_target(p,o.label,true)
			elif o.type=="granny":
				var gf=player_pos-p
				People.draw(self,"granny",p+Vector2(0,52),gf.normalized() if gf.length()>10 else Vector2(0,1),false,t,1.15)
				UI.draw_speech_mark(self,p-Vector2(0,120),t)
			else:
				UI.gem(self,p,10 if o.type!="leave" else 14,Color("#071e24cd"),Color("#ffe2ac"))
				draw_circle(p,2.5,D.HONEY)
			continue
		if o.type=="res":
			var feet=_position(o)+Vector2(0,10)
			var look=People.look_for(D.RES[o.rid])
			var face:Vector2=res_face.get(o.rid,Vector2(-1 if int(D.RES[o.rid].n)%2==0 else 1,0.5).normalized())
			var to_player=player_pos-feet
			var sleepy:bool=o.get("sleep",false)
			if to_player.length()<300 and not sleepy:
				face=face.lerp(to_player.normalized(),0.12).normalized()
			res_face[o.rid]=face
			People.draw(self,look,feet,face,false,t+o.cell.x*0.37,0.74,Color(0.78,0.78,0.86) if sleepy else Color.WHITE)
			var top=feet-Vector2(0,People.head_height()+16)
			if sleepy:
				for i in 3:
					draw_string(D.font_head,top+Vector2(8+i*9,-i*12-fposmod(t*8,10)),"z",HORIZONTAL_ALIGNMENT_LEFT,-1,16+i*4,Color(1,1,1,0.75-i*0.18))
			else:
				UI.draw_speech_mark(self,top,t+o.cell.x)
			if dist<130 and not current:_tag(top-Vector2(0,40),o.label)
		elif o.type=="pick":
			_halo(p,Vector2(48,39),Color(1,0.83,0.42,0.43))
			_sprite(D.item(o.item).art,p+Vector2(0,34+sin(t*2)*2),72)
			if not current:UI.gem(self,p-Vector2(0,36),7,D.C_THREAD)
		elif o.type=="hot":
			var story=o.has("story")
			var finished=G.story_state(o.story)=="done" if story else G.case_state(o.case)=="solved"
			if not finished:
				var key="letter" if story else D.item(D.CASE[o.case].key).art
				if not story and not G.has(D.CASE[o.case].key):key="journal"
				_halo(p,Vector2(31,29),Color(0,0,0,0.74))
				UI.gem(self,p,28,D.NIGHT,D.SILVER if story else D.HONEY)
				_sprite(key,p+Vector2(0,18),36)
			else:
				UI.gem(self,p,8,D.C_SAGE)
		elif o.type=="exit":
			_tag(p-Vector2(0,72),D.V[o.to].name)
		elif o.type=="door" and o.get("sub","")=="home":
			_tag(p+Vector2(0,68),"ماڵەکەت")
		elif o.type=="mark" and dist<170:_tag(p+Vector2(0,70),o.label)
		if current:_target(p,"",false)
	if not ir and G.is_night():
		_halo(player_pos,Vector2(155,135) if G.has("lantern") else Vector2(70,58),Color(1.0,0.6,0.18,0.43))
	if free_camera.length()>80:draw_dashed_line(player_pos,cam.position,Color(D.HONEY,0.45),2.0,9.0)
	_draw_player(ir)
	if not ir:_draw_ambient()

func _draw_fire(p:Vector2)->void:
	_halo(p-Vector2(0,30),Vector2(260,170),Color(1,0.5,0.12,0.30+0.06*sin(t*9)))
	# logs
	for i in 3:
		var a=i*PI/3.0+0.3
		var d=Vector2(cos(a),sin(a)*0.5)*34
		draw_line(p-d,p+d,Color("#4a2e1a"),9,true)
	# flames: three tongues that lick upward
	for k in 3:
		var w=30.0-k*8
		var h=(78.0-k*18)*(1.0+0.12*sin(t*11+k*2))
		var sway=sin(t*7+k)*6
		var col=[Color("#e8481c"),Color("#ff9a2e"),Color("#ffe08a")][k]
		draw_colored_polygon(PackedVector2Array([p+Vector2(-w,-4),p+Vector2(-w*0.5,-h*0.45),p+Vector2(sway,-h),p+Vector2(w*0.5,-h*0.5),p+Vector2(w,-4)]),col)
	for i in 10:
		var life=fposmod(t*0.9+i*0.137,1.0)
		var sp=p+Vector2(sin(i*7.3+t)*26*life,-40-life*170)
		draw_circle(sp,2.2*(1.0-life)+0.6,Color(1,0.8,0.35,1.0-life))

func _draw_ambient()->void:
	var view=Vector2(720,1280)/maxf(cam.zoom.x,0.01)
	var o=cam.get_screen_center_position()-view*0.5
	var night=G.is_night()
	var se=G.season()
	if night and se=="هاوین":
		for i in 26:
			var p=o+Vector2(fposmod(i*197.3+sin(t*0.4+i)*40,view.x),fposmod(i*311.7+cos(t*0.3+i*1.7)*50,view.y))
			var a=0.35+0.45*sin(t*2.3+i*1.9)
			_halo(p,Vector2(12,12),Color(0.85,1,0.45,a*0.5))
			draw_circle(p,2.0,Color(0.95,1,0.6,a))
	elif not night and se=="پاییز":
		for i in 16:
			var p=o+Vector2(fposmod(i*151.0+t*(22+i%5*4),view.x),fposmod(i*263.0+t*(38+i%3*9),view.y))
			var r=t*2.0+i
			var col=[Color("#c8642a"),Color("#d9a441"),Color("#8a3a1a")][i%3]
			draw_set_transform(p,r,Vector2(1.0,0.55+0.4*sin(r)))
			draw_colored_polygon(PackedVector2Array([Vector2(-7,0),Vector2(0,-4),Vector2(7,0),Vector2(0,4)]),col)
			draw_set_transform_matrix(Transform2D.IDENTITY)
	elif not night and se=="بەهار":
		for i in 6:
			var base=o+Vector2(fposmod(i*233.0+t*14,view.x),fposmod(i*389.0+sin(t*0.5+i)*60,view.y))
			var p=base+Vector2(sin(t*1.7+i)*30,cos(t*2.3+i)*18)
			var flap=absf(sin(t*14+i))
			var col=[Color("#f6d27a"),Color("#ffffff"),Color("#f29a3d")][i%3]
			draw_set_transform(p,0.0,Vector2(flap*0.8+0.2,1.0))
			draw_circle(Vector2(-4,0),4,col)
			draw_circle(Vector2(4,0),4,col)
			draw_set_transform_matrix(Transform2D.IDENTITY)
	if not night:
		for b in birds:
			var f=sin(t*9+b[2])
			for k in 5:
				var q=b[0]+Vector2(-k*18*signf(b[1].x),(abs(k-2)*-10)+k%2*3)
				draw_polyline(PackedVector2Array([q+Vector2(-8,-4*f),q,q+Vector2(8,-4*f)]),Color(0.1,0.1,0.1,0.75),2.0,true)

func _update_birds(delta:float)->void:
	_bird_cd-=delta
	var view=Vector2(720,1280)/maxf(cam.zoom.x,0.01)
	var c=cam.get_screen_center_position()
	if _bird_cd<=0.0 and zone.kind!="interior" and not G.is_night():
		_bird_cd=randf_range(14.0,30.0)
		var dir=1.0 if randf()<0.5 else -1.0
		birds.append([c+Vector2(-dir*(view.x*0.5+80),randf_range(-view.y*0.4,view.y*0.1)),Vector2(dir*randf_range(60,90),randf_range(-12,6)),randf()*6.0])
	for b in birds:
		b[0]+=b[1]*delta
	birds=birds.filter(func(b):return absf(b[0].x-c.x)<view.x)

func _draw_player(ir:bool)->void:
	var sc=1.15 if ir else 0.78
	# a small orange knot ring at the feet keeps the traveller easy to find
	draw_set_transform(player_pos,0.0,Vector2(1.0,0.45))
	draw_arc(Vector2.ZERO,30.0*sc,0,TAU,36,Color(D.C_THREAD,0.85),3.0,true)
	draw_set_transform_matrix(Transform2D.IDENTITY)
	var moving=path.size()>0 and G.paused_count==0
	People.draw(self,People.player_look(),player_pos,facing,moving,walk_t if moving else t,sc)
	# the orange knot that leads the journey floats above the traveller
	var bob=sin(t*2.6)*4.0
	UI.draw_knot(self,player_pos-Vector2(0,People.head_height(sc)+34+bob),facing,0.0,0.46)

func _target(p:Vector2,label:String,indoor:bool)->void:
	_halo(p,Vector2(64,60),Color(1,0.65,0.12,0.35))
	var r=(22 if indoor else 44)+sin(t*3)*3
	draw_arc(p,r,0,TAU,48,Color("#ffebba"),2.5,true)
	draw_arc(p,r+5,t*0.75,t*0.75+2.2,24,Color("#ffab4c"),3.2,true)
	if indoor:
		UI.gem(self,p,11,D.C_THREAD)
		if label!="":_tag(p+Vector2(0,57),label)
	else:
		UI.gem(self,p-Vector2(0,r+14),8,D.C_THREAD)

func _tag(p:Vector2,txt:String)->void:
	var width=clampf(D.font_body.get_string_size(txt,HORIZONTAL_ALIGNMENT_LEFT,-1,23).x+30.0,82.0,280)
	if zone.kind=="interior":p.x=clampf(p.x,width/2+8,712-width/2)
	draw_style_box(UI.box(Color("#0b2226ea"),Color("#748578"),1,11,0),Rect2(p-Vector2(width/2,21),Vector2(width,42)))
	draw_string(D.font_body,p+Vector2(-width/2,8),txt,HORIZONTAL_ALIGNMENT_CENTER,width,23,Color("#ffe5bc"))

func _environment(o)->void:
	var p=_position(o)
	var delta=(p-cam.position).abs()
	if delta.x>830 or delta.y>1300:return
	if o.type=="decor":
		var variant=3
		if o.draw=="tree":
			var ix=int(o.v*6)%5
			var trees={"N":[1,0,5,0,1],"E":[0,0,2,1,5],"W":[5,6,0,5,1],"S":[0,2,1,0,5]}
			variant=trees[region][ix]
			if season=="پاییز" and variant in [0,2]:variant=6
		var height=58+o.v*57 if variant in [3,5] else 136+o.v*100
		var fade=0.46 if absf(player_pos.x-p.x)<64 and player_pos.y<p.y and player_pos.y>p.y-height else 1.0
		tiles_node.plant(self,p,variant,height,Color(1,1,1,fade))
		return
	if o.type=="flag":
		UI.draw_pole_flag(self,p,145,t*2.7)
		return
	if o.type=="exit":
		tiles_node.plant(self,p,8,105)
		return
	var key=o.get("sprite","")
	var sz=255.0
	if o.type=="door":
		key={"home":"family_home","house_A":"teahouse","house_B":"bakery","house_C":"loom_house","wayhouse":"wayhouse"}.get(o.sub,"family_home")
		sz=232.0
	if o.type=="spring":
		key="spring"
		sz=125
	if o.type=="rest":sz=197
	if o.get("small",false):sz=99
	var anchor=p+Vector2(0,sz*0.28)
	var faded=player_pos.y<anchor.y-23 and player_pos.y>anchor.y-sz and absf(player_pos.x-anchor.x)<0.38*sz
	_halo(anchor-Vector2(-sz*0.05,sz*0.16),Vector2(sz*0.72,sz*0.27),Color(0.022,0.04,0.04,0.72))
	var col=Color(0.95,0.93,0.85,0.66 if faded else 1.0)
	_sprite(key,anchor,sz,col)
	if o.type=="door" and o.get("flag",false):
		UI.draw_pole_flag(self,p-Vector2(54,sz*0.56),83,t*2.8)
	if o.type=="door" and G.is_night():
		_halo(p-Vector2(19,38),Vector2(72,71),Color(1,0.76,0.26,0.65))
	if o.type=="spring" and (zone.id!="V01" or G.case_state("M01")=="solved"):
		for i in 3:
			draw_circle(p+Vector2(-5,-24+fposmod(t*64+i*9,27)),2,Color(0.7,0.9,1,0.83))
