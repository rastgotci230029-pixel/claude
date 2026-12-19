extends Control
## Illustrated story-atlas of Greater Kurdistan: original stylized relief, four cultural regions,
## invented villages and routes. Fast travel only along routes already walked.

signal travel(vid: String, hours: int)
signal closed

var map: Control
var info: Label
var go_btn: Button
var sel = ""
var t = 0.0
var zoom = 1.0
var pan = Vector2.ZERO
var _drag_from = null

const OX := 30.0
const OY := 40.0
const SX := 6.6
const SY := 8.6

# original stylized landmass (0-100 composition space), not a surveyed outline
const LAND := [
	Vector2(4, 30), Vector2(10, 18), Vector2(22, 12), Vector2(34, 8), Vector2(48, 6), Vector2(60, 5), Vector2(70, 10),
	Vector2(78, 18), Vector2(86, 26), Vector2(92, 38), Vector2(95, 50), Vector2(93, 62), Vector2(90, 74), Vector2(86, 84),
	Vector2(76, 92), Vector2(64, 96), Vector2(50, 95), Vector2(40, 92), Vector2(32, 84), Vector2(24, 72), Vector2(14, 64),
	Vector2(6, 56), Vector2(3, 44)]
const RIDGES := [
	[Vector2(20, 16), Vector2(36, 12), Vector2(52, 10), Vector2(66, 12)],
	[Vector2(70, 18), Vector2(78, 30), Vector2(84, 44), Vector2(86, 58), Vector2(84, 72)],
	[Vector2(58, 34), Vector2(64, 46), Vector2(70, 58), Vector2(74, 70)],
	[Vector2(30, 30), Vector2(40, 28), Vector2(50, 30)],
]
const RIVERS := [
	[Vector2(30, 14), Vector2(28, 26), Vector2(22, 40), Vector2(16, 52), Vector2(10, 62)],
	[Vector2(50, 12), Vector2(46, 28), Vector2(42, 44), Vector2(40, 60), Vector2(44, 78), Vector2(48, 94)],
	[Vector2(68, 40), Vector2(62, 54), Vector2(56, 70), Vector2(52, 86)],
	[Vector2(80, 50), Vector2(74, 64), Vector2(66, 80)],
]
const REGION_LABEL := {"N": Vector2(40, 20), "S": Vector2(60, 76), "E": Vector2(80, 40), "W": Vector2(20, 47)}

func _ready() -> void:
	UI.full(self)
	mouse_filter = MOUSE_FILTER_STOP
	var bg = ColorRect.new()
	bg.color = Color("#efe6d3")
	UI.full(bg)
	add_child(bg)
	map = Control.new()
	map.position = Vector2(0, 110)
	map.size = Vector2(720, 900)
	map.clip_contents = true
	map.draw.connect(_draw_map)
	map.gui_input.connect(_map_input)
	add_child(map)
	var head = UI.label("نەخشەی کوردستانی گەورە", 38, D.C_POME, true)
	head.position = Vector2(150, 24)
	head.size = Vector2(540, 60)
	add_child(head)
	var flag = Control.new()
	flag.position = Vector2(30, 30)
	flag.size = Vector2(100, 64)
	flag.draw.connect(func(): UI.draw_flag(flag, Rect2(Vector2.ZERO, Vector2(96, 62)), t * 2.0))
	flag.set_meta("anim", true)
	add_child(flag)
	var cap = UI.label("نەخشەیەکی چیرۆکیی کوردستانی گەورە، گوند و ڕێگاکان خەیاڵین.", 22, D.C_WALNUT)
	cap.position = Vector2(20, 1012)
	cap.size = Vector2(680, 40)
	cap.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	add_child(cap)
	info = UI.label("گوندێک هەڵبژێرە.", 26)
	info.position = Vector2(20, 1050)
	info.size = Vector2(680, 90)
	add_child(info)
	var row = UI.hbox(10)
	row.position = Vector2(20, 1160)
	row.size = Vector2(680, 90)
	add_child(row)
	var back = UI.button("گەڕانەوە", func():
		closed.emit()
		queue_free(), false, 28)
	go_btn = UI.button("گەشتی خێرا", _go, true, 28)
	go_btn.disabled = true
	var zin = UI.button("+", func(): _zoom(1.25), false, 34)
	var zout = UI.button("−", func(): _zoom(0.8), false, 34)
	var ctr = UI.button("ناوەند", func():
		zoom = 1.0
		pan = Vector2.ZERO, false, 26)
	for b in [back, go_btn, zin, zout, ctr]:
		b.size_flags_horizontal = SIZE_EXPAND_FILL
		row.add_child(b)
	G.pause()

func _exit_tree() -> void:
	G.unpause()

func _zoom(f: float) -> void:
	zoom = clampf(zoom * f, 0.8, 2.6)

func _process(delta: float) -> void:
	t += delta
	map.queue_redraw()
	for c in get_children():
		if c.has_meta("anim"):
			c.queue_redraw()

func P(v: Vector2) -> Vector2:
	var base = Vector2(OX + v.x * SX, OY + v.y * SY)
	var ctr = Vector2(360, 450)
	return (base - ctr) * zoom + ctr + pan

func here() -> String:
	var z: Dictionary = G.s.zone
	return z.id if z.kind != "trail" else ""

## Villages reachable by already-walked routes from the current village, with travel hours.
func reachable() -> Dictionary:
	var start = here()
	var out = {}
	if start == "":
		return out
	out[start] = 0
	var frontier = [start]
	while frontier.size() > 0:
		var v: String = frontier.pop_front()
		for r in D.routes_of(v):
			if not G.s.walked.has(r.id):
				continue
			var o = D.other_end(r, v)
			var h: int = out[v] + int(r.h)
			if not out.has(o) or out[o] > h:
				out[o] = h
				frontier.append(o)
	return out

func _map_input(ev: InputEvent) -> void:
	if ev is InputEventMouseButton:
		if ev.button_index == MOUSE_BUTTON_WHEEL_UP:
			_zoom(1.1)
		elif ev.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			_zoom(0.9)
		elif ev.button_index == MOUSE_BUTTON_LEFT:
			if ev.pressed:
				_drag_from = ev.position
			else:
				if _drag_from != null and ev.position.distance_to(_drag_from) < 14:
					_tap(ev.position)
				_drag_from = null
	elif ev is InputEventMouseMotion and _drag_from != null and (ev.button_mask & MOUSE_BUTTON_MASK_LEFT):
		pan += ev.relative
	elif ev is InputEventMagnifyGesture:
		_zoom(ev.factor)

func _tap(p: Vector2) -> void:
	var best = ""
	var bd = 40.0
	for v in D.villages:
		var d = P(Vector2(v.x, v.y)).distance_to(p)
		if d < bd:
			bd = d
			best = v.id
	if best == "":
		return
	sel = best
	Snd.play("page")
	var v: Dictionary = D.V[sel]
	var known: bool = G.s.discovered.has(sel)
	var txt = "%s — %s" % [v.name if known else "گوندێکی نەناسراو", D.regions[v.region]]
	var c = D.case_of(sel)
	if not c.is_empty() and known:
		txt += "\nدۆسیە: %s (%s)" % [c.title, {"unseen": "نەبینراو", "heard": "بیستراو", "investigating": "لە لێکۆڵینەوەدا", "solved": "چارەسەرکراو"}[G.case_state(c.id)]]
	var rr = reachable()
	if sel == here():
		txt += "\nتۆ لێرەیت."
		go_btn.disabled = true
	elif rr.has(sel):
		txt += "\nگەشتی خێرا: نزیکەی %s کاتژمێر بە ڕێگای ناسراودا." % D.kn(rr[sel])
		go_btn.disabled = false
	else:
		txt += "\nبۆ گەشتی خێرا، سەرەتا ڕێگاکە بە پێ بڕۆ."
		go_btn.disabled = true
	info.text = txt

func _go() -> void:
	var rr = reachable()
	if sel != "" and rr.has(sel):
		travel.emit(sel, rr[sel])
		queue_free()

func _poly(pts: Array) -> PackedVector2Array:
	var out = PackedVector2Array()
	for p in pts:
		out.append(P(p))
	return out

func _draw_map() -> void:
	var m = map
	m.draw_rect(Rect2(Vector2.ZERO, map.size), Color("#cfdde0"))
	var land = _poly(LAND)
	m.draw_colored_polygon(land, Color("#d9c9a3"))
	# seasonal tint
	var se = G.season()
	var tint = {"بەهار": Color("#a9c27a"), "هاوین": Color("#c9b878"), "پاییز": Color("#c99a5c"), "زستان": Color("#e3e8ea")}[se]
	var inner = []
	for p in LAND:
		inner.append(Vector2(50, 50).lerp(p, 0.86))
	m.draw_colored_polygon(_poly(inner), Color(tint, 0.55))
	var closed_land = land.duplicate()
	closed_land.append(land[0])
	m.draw_polyline(closed_land, Color("#8a6a45"), 3)
	# soft region washes
	var rc = {"N": Color(1, 1, 1, 0.18), "S": Color(0.66, 0.2, 0.18, 0.08), "E": Color(0.15, 0.54, 0.28, 0.08), "W": Color(1, 0.75, 0.1, 0.08)}
	for k in REGION_LABEL:
		m.draw_circle(P(REGION_LABEL[k]), 140 * zoom, rc[k])
	for rv in RIVERS:
		m.draw_polyline(_poly(rv), Color("#5fa3b8"), 3 * zoom)
	for rg in RIDGES:
		var pts = _poly(rg)
		for i in pts.size() - 1:
			for k in 4:
				var p = pts[i].lerp(pts[i + 1], k / 4.0)
				m.draw_colored_polygon(PackedVector2Array([p + Vector2(-12, 8) * zoom, p + Vector2(0, -14) * zoom, p + Vector2(12, 8) * zoom]), Color("#9c8463"))
				m.draw_line(p + Vector2(0, -14) * zoom, p + Vector2(4, -6) * zoom, Color("#f2efe6"), 2)
	for k in REGION_LABEL:
		var lp = P(REGION_LABEL[k])
		m.draw_string(D.font_head, lp - Vector2(80, 0), D.regions[k], HORIZONTAL_ALIGNMENT_CENTER, 160, int(34 * zoom), Color(0.35, 0.23, 0.15, 0.55))
	# routes
	for r in D.routes:
		var a = P(Vector2(D.V[r.a].x, D.V[r.a].y))
		var b = P(Vector2(D.V[r.b].x, D.V[r.b].y))
		var walked: bool = G.s.walked.has(r.id)
		var known: bool = G.s.discovered.has(r.a) or G.s.discovered.has(r.b)
		if walked:
			var n = int(a.distance_to(b) / 14.0)
			for i in n:
				if i % 2 == 0:
					m.draw_line(a.lerp(b, float(i) / n), a.lerp(b, float(i + 1) / n), D.C_THREAD, 4)
		elif known:
			var n2 = int(a.distance_to(b) / 10.0)
			for i in n2:
				if i % 3 == 0:
					m.draw_line(a.lerp(b, float(i) / n2), a.lerp(b, float(i + 1) / n2), Color(0.35, 0.23, 0.15, 0.45), 2)
	# pins
	for v in D.villages:
		var p = P(Vector2(v.x, v.y))
		var known: bool = G.s.discovered.has(v.id)
		var core: bool = v.core
		var solved = false
		var c = D.case_of(v.id)
		if not c.is_empty():
			solved = G.case_state(c.id) == "solved"
		m.draw_circle(p, (13 if core else 9) * zoom, D.C_INK)
		m.draw_circle(p, (11 if core else 7) * zoom, D.C_PAPER if known else Color("#bcae94"))
		if solved:
			UI.draw_pole_flag(m, p - Vector2(0, 4), 46 * zoom, t * 3.0 + v.x)
		if sel == v.id:
			m.draw_arc(p, 22 * zoom, 0, TAU, 24, D.C_THREAD, 4)
		if known:
			m.draw_string(D.font_body, p + Vector2(-80, 34 * zoom), v.name, HORIZONTAL_ALIGNMENT_CENTER, 160, int(20 * clampf(zoom, 1.0, 1.6)), D.C_INK)
	var h = here()
	if h != "":
		var hp = P(Vector2(D.V[h].x, D.V[h].y))
		UI.draw_knot(m, hp - Vector2(0, 6), Vector2(1, 0.4), abs(sin(t * 3)) * 3, 0.9)
	# compass with a 21-ray sun
	var cp = Vector2(660, 70)
	UI.draw_sun(m, cp, 34, D.K_SUN, t * 0.1)
	m.draw_string(D.font_head, cp + Vector2(-30, -42), "باکوور", HORIZONTAL_ALIGNMENT_CENTER, 60, 20, D.C_WALNUT)
