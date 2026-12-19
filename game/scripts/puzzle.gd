extends Control
## Twelve hands-on case puzzles plus the final seam repair. Each is a distinct mechanic,
## drawn procedurally, with undo/restart, a hint after two wrong tries and a guided
## solution after four.

signal solved
signal closed

var kind = ""
var title_text = ""
var help_text = ""
var board: Control
var status: Label
var hint_lbl: Label
var fails = 0
var done = false
var t = 0.0
var st = {}          # puzzle state
var history: Array = []
var guide_btn: Button
var hint_btn: Button

const B := 640.0      # board size

func setup(k: String, ttl: String, helptxt: String) -> void:
	kind = k
	title_text = ttl
	help_text = helptxt

func _ready() -> void:
	UI.full(self)
	mouse_filter = MOUSE_FILTER_STOP
	var bg = ColorRect.new()
	bg.color = D.C_PAPER
	UI.full(bg)
	add_child(bg)
	var top = UI.vbox(8)
	top.position = Vector2(30, 40)
	top.size = Vector2(660, 200)
	add_child(top)
	top.add_child(UI.label(title_text, 40, D.C_POME, true))
	var h = UI.label(help_text, 26)
	h.custom_minimum_size = Vector2(660, 0)
	top.add_child(h)
	board = Control.new()
	board.position = Vector2(40, 290)
	board.size = Vector2(B, B)
	board.mouse_filter = MOUSE_FILTER_STOP
	board.draw.connect(_draw_board)
	board.gui_input.connect(_board_input)
	add_child(board)
	status = UI.label("", 28, D.C_WALNUT)
	status.position = Vector2(30, 950)
	status.size = Vector2(660, 60)
	add_child(status)
	hint_lbl = UI.label("", 26, D.C_SAGE.darkened(0.3))
	hint_lbl.position = Vector2(30, 1000)
	hint_lbl.size = Vector2(660, 70)
	add_child(hint_lbl)
	var row = UI.hbox(10)
	row.position = Vector2(24, 1150)
	row.size = Vector2(672, 90)
	add_child(row)
	var closeb = UI.button("داخستن", func(): _close(), false, 26)
	var undo = UI.button("گەڕانەوە", func(): _undo(), false, 26)
	var restart = UI.button("سەرلەنوێ", func(): _reset(), false, 26)
	hint_btn = UI.button("ڕێنمایی", func(): _show_hint(), false, 26)
	guide_btn = UI.button("یارمەتیی تەواو", func(): _guide(), false, 26)
	for b in [closeb, undo, restart, hint_btn, guide_btn]:
		b.size_flags_horizontal = SIZE_EXPAND_FILL
		row.add_child(b)
	guide_btn.visible = false
	_reset()
	G.pause()

func _exit_tree() -> void:
	G.unpause()

func _close() -> void:
	closed.emit()
	queue_free()

func _process(delta: float) -> void:
	t += delta
	if st.has("play"):
		_tick_playback(delta)
	board.queue_redraw()

func _push() -> void:
	history.append(st.duplicate(true))

func _undo() -> void:
	if history.size() > 0 and not done:
		st = history.pop_back()
		status.text = ""

func _wrong(msg: String) -> void:
	fails += 1
	status.text = msg
	Snd.play("wrong")
	if G.settings.vibrate:
		Input.vibrate_handheld(60)
	if fails >= 2 and hint_lbl.text == "":
		_show_hint()
	if fails >= 4 or (G.settings.difficulty == "story" and fails >= 2):
		guide_btn.visible = true

func _win() -> void:
	if done:
		return
	done = true
	status.text = "تەواو بوو!"
	Snd.play("chime")
	await get_tree().create_timer(1.1).timeout
	solved.emit()
	queue_free()

# ================================================================ setup per kind
func _reset() -> void:
	history.clear()
	done = false
	status.text = ""
	match kind:
		"spouts": st = {"open": []}
		"columns": st = {"h": [3, 1, 5, 2, 4], "sel": -1}
		"herd": st = {"p": Vector2i(4, 4), "rocks": [Vector2i(0, 2), Vector2i(1, 4), Vector2i(2, 1), Vector2i(3, 3), Vector2i(4, 0), Vector2i(1, 0)], "goal": Vector2i(0, 0), "moves": 0}
		"beams": st = {"b": [1, 1, 0, 1, 0, 0]}
		"rhythm": st = {"seq": [0, 1, 1, 0, 1], "input": [], "flash": -1, "flash_t": 0.0}
		"soles": st = {"pick": -1}
		"balance": st = {"w": [2, 3, 4, 5, 8], "side": [0, 0, 0, 0, 0]}
		"seating":
			st = {"seat": [2, 3, 0, 1], "sel": -1}
			status.text = "مامۆستا لە سەرەوە نزیک ئاگردان • منداڵ بەرامبەری مامۆستا • نانەوا لە چەپی سفرە"
		"reflect": st = {"m": {Vector2i(2, 2): 1, Vector2i(0, 2): 1, Vector2i(0, 4): 0, Vector2i(4, 2): 0}}
		"pegs": st = {"pegs": [Vector2i(0, 1)]}
		"knot": st = _knot_init()
		"echo": st = {"seq": [2, 0, 3, 1], "input": [], "flash": -1, "flash_t": 0.0}
		"seam": st = {"i": 0, "show_ref": false}
		"oven": st = {"x": 0.0, "dir": 1.0, "hits": 0, "need": 3}
		"apples": st = _apples_init()
	if kind in ["rhythm", "echo"]:
		_start_playback()

func _show_hint() -> void:
	var hints = {
		"spouts": "ئەڵقەکانی سەر هەر لوولەیەک بژمێرە. لەو لوولەیەوە دەست پێ بکە کە کەمترین ئەڵقەی هەیە.",
		"columns": "دوو ستوون هەڵبژێرە بۆ گۆڕینەوە. لە ڕاستەوە بۆ چەپ: کورتترین بۆ درێژترین.",
		"herd": "بەرخەکە تا بەردێک یان لێوار دەخلیسکێت. سەرەتا بەرەو سەرەوە بیبە.",
		"beams": "هەر داری بانێک دراوسێکانیشی دەجووڵێنێت. لە لای ڕاستەوە دەست پێ بکە.",
		"rhythm": "گوێ بگرە یان سەیری درەوشانەوەکە بکە: دووم (گەورە) و تەک (بچووک).",
		"soles": "شوێنپێ بە پێچەوانەوە لەسەر بەفر دەکەوێت: نەخشەکە لە کۆتاییەوە بخوێنەوە.",
		"balance": "کۆی کیسەکان ٢٢ـە. هەر لایەک دەبێت ١١ بێت.",
		"seating": "مامۆستا نزیک ئاگردانە (سەرەوە). منداڵ بەرامبەری دادەنیشێت.",
		"reflect": "ئاوێنەی یەکەم دەبێت تیشکەکە بەرەو سەرەوە بنێرێت.",
		"pegs": "هیچ دوو سنگێک نابێت لە هەمان ڕیز، ستوون یان هێڵی لار بن.",
		"knot": "دەزووەکە لە چەپەوە دێتە ژوورەوە و لە ڕیزی سێیەمەوە دەچێتە دەرەوە.",
		"echo": "دەنگدانەوە پێچەوانەیە: کۆتا بەرد یەکەمجار وەڵام دەداتەوە.",
		"seam": "پشتی دەفتەرەکە بکەرەوە: هەر نیشانەیەک جووڵەیەکی خۆی هەیە.",
		"oven": "کاتێک نیشانەکە دەگاتە ناوچە زێڕینەکە، دەست لێ بدە.",
		"apples": "سێوە ساغەکان سوورن و بێ پەڵەن. تەنها ئەوانە هەڵبژێرە.",
	}
	hint_lbl.text = hints.get(kind, "")

func _guide() -> void:
	match kind:
		"spouts": st.open = [1, 2, 0]
		"columns": st.h = [1, 2, 3, 4, 5]
		"herd": st.p = st.goal
		"beams": st.b = [0, 0, 0, 0, 0, 0]
		"rhythm", "echo": st.input = []; _win(); return
		"soles": st.pick = 2
		"balance": st.side = [2, 1, 2, 2, 1]
		"seating": st.seat = [0, 1, 2, 3]
		"reflect": st.m = {Vector2i(2, 2): 0, Vector2i(0, 2): 0, Vector2i(0, 4): 1, Vector2i(4, 2): 0}
		"pegs": st.pegs = [Vector2i(0, 1), Vector2i(1, 3), Vector2i(2, 0), Vector2i(3, 2)]
		"knot": st.rot = st.sol.duplicate()
		"seam": st.i = 12
		"oven": st.hits = st.need
		"apples": st.left = 0
	_check()

# ================================================================ input
func _board_input(ev: InputEvent) -> void:
	if done:
		return
	if not (ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT):
		return
	var p: Vector2 = ev.position
	match kind:
		"spouts": _in_spouts(p)
		"columns": _in_columns(p)
		"herd": _in_herd(p)
		"beams": _in_beams(p)
		"rhythm": _in_drums(p, 2)
		"soles": _in_soles(p)
		"balance": _in_balance(p)
		"seating": _in_seating(p)
		"reflect": _in_reflect(p)
		"pegs": _in_pegs(p)
		"knot": _in_knot(p)
		"echo": _in_drums(p, 4)
		"seam": _in_seam(p)
		"oven": _in_oven(p)
		"apples": _in_apples(p)
	_check()

func _check() -> void:
	if done:
		return
	var ok = false
	match kind:
		"spouts": ok = st.open == [1, 2, 0]
		"columns": ok = st.h == [1, 2, 3, 4, 5]
		"herd": ok = st.p == st.goal
		"beams": ok = not st.b.has(1)
		"soles": ok = st.pick == 2
		"balance":
			var l = 0
			var r = 0
			for i in 5:
				if st.side[i] == 1: l += st.w[i]
				elif st.side[i] == 2: r += st.w[i]
			ok = l == r and not st.side.has(0)
		"seating": ok = st.seat == [0, 1, 2, 3]
		"reflect": ok = _trace_beam().back() == Vector2i(4, 4)
		"pegs": ok = st.pegs.size() == 4 and _pegs_valid()
		"knot": ok = _knot_connected()
		"seam": ok = st.i >= 12
		"oven": ok = st.hits >= st.need
		"apples": ok = st.left == 0
	if ok:
		_win()

# ================================================================ spouts (M01)
const SPOUT_RINGS := [3, 1, 2]
func _spout_x(i: int) -> float:
	return 130.0 + i * 190.0
func _in_spouts(p: Vector2) -> void:
	for i in 3:
		if abs(p.x - _spout_x(i)) < 80 and p.y > 80 and p.y < 420:
			if st.open.has(i):
				return
			_push()
			var order = [1, 2, 0]
			if order[st.open.size()] == i:
				st.open.append(i)
				Snd.play("water", 0.8 + st.open.size() * 0.15)
				status.text = "ئاو دەڕژێت..."
			else:
				if st.open.size() > 0:
					st.open.pop_back()
				_wrong("لوولەکە قوڕ دەکات و کەناڵی کۆتایی وشک دەبێتەوە.")
func _draw_spouts() -> void:
	board.draw_rect(Rect2(20, 40, 600, 240), Color("#b9a68a"))
	for row in 4:
		for col in 6:
			board.draw_rect(Rect2(20 + col * 100 + (50 if row % 2 else 0), 40 + row * 60, 98, 58), Color("#a8957a"), false, 2)
	for i in 3:
		var x = _spout_x(i)
		board.draw_rect(Rect2(x - 22, 250, 44, 70), Color("#8c7a62"))
		for r in SPOUT_RINGS[i]:
			board.draw_rect(Rect2(x - 28, 262 + r * 16, 56, 8), Color("#c26a2e"))
		if st.open.has(i):
			for k in 6:
				var yy = 330.0 + fmod(t * 200 + k * 40, 220)
				board.draw_circle(Vector2(x + sin(yy * 0.05) * 3, yy), 9, Color("#6fb6c9"))
	board.draw_rect(Rect2(30, 540, 580, 70), Color("#6fb6c9") if st.open.size() == 3 else Color("#8e7b62"))
	board.draw_rect(Rect2(30, 540, 580, 70), D.C_WALNUT, false, 3)

# ================================================================ columns (M02)
func _col_rect(i: int) -> Rect2:
	var x = B - 110.0 - i * 120.0
	return Rect2(x, 60, 90, 540)
func _in_columns(p: Vector2) -> void:
	for i in 5:
		if _col_rect(i).has_point(p):
			if st.sel < 0:
				st.sel = i
			elif st.sel == i:
				st.sel = -1
			else:
				_push()
				var a: int = st.h[st.sel]
				st.h[st.sel] = st.h[i]
				st.h[i] = a
				st.sel = -1
				Snd.play("pick")
				if history.size() > 10 and history.size() % 5 == 0:
					_wrong("هێشتا ڕیزبەندییەکە ڕێک نییە.")
			return
func _draw_columns() -> void:
	for i in 5:
		var r = _col_rect(i)
		board.draw_rect(r, Color("#efe2c9"))
		board.draw_rect(r, D.C_THREAD if st.sel == i else D.C_WALNUT, false, 4 if st.sel == i else 2)
		for k in st.h[i]:
			var y = r.end.y - 30 - k * 100
			board.draw_circle(Vector2(r.get_center().x, y), 34, D.C_POME)
			board.draw_arc(Vector2(r.get_center().x, y), 22, 0, TAU, 20, Color("#e07a6e"), 3)
	board.draw_line(Vector2(B - 60, 625), Vector2(60, 625), D.C_SAGE, 4)
	board.draw_colored_polygon(PackedVector2Array([Vector2(50, 625), Vector2(70, 612), Vector2(70, 638)]), D.C_SAGE)

# ================================================================ herd (M03)
func _cell5(c: Vector2i) -> Rect2:
	return Rect2(20 + c.y * 120, 20 + c.x * 120, 116, 116)
func _in_herd(p: Vector2) -> void:
	var lamb = _cell5(st.p).get_center()
	var d = p - lamb
	if d.length() < 40:
		return
	var dir = Vector2i(0, signi(int(d.x))) if abs(d.x) > abs(d.y) else Vector2i(signi(int(d.y)), 0)
	_push()
	var c: Vector2i = st.p
	while true:
		var n = c + dir
		if n.x < 0 or n.y < 0 or n.x > 4 or n.y > 4 or st.rocks.has(n):
			break
		c = n
		if c == st.goal:
			break
	st.p = c
	st.moves += 1
	Snd.play("bell", 1.0 + st.moves * 0.05)
	if st.moves > 10 and st.p != st.goal:
		_wrong("بەرخەکە ماندوو بوو. دووبارە هەوڵ بدە.")
		_reset()
func _draw_herd() -> void:
	for x in 5:
		for y in 5:
			var r = _cell5(Vector2i(x, y))
			board.draw_rect(r, Color("#a9bf7a") if (x + y) % 2 else Color("#9db36a"))
	for rk in st.rocks:
		var c = _cell5(rk).get_center()
		board.draw_circle(c, 46, Color("#8c7e6a"))
		board.draw_circle(c - Vector2(10, 10), 20, Color("#a89a84"))
	var g = _cell5(st.goal)
	board.draw_rect(g.grow(-8), Color("#7b5a3c"), false, 6)
	board.draw_line(g.position + Vector2(10, 58), g.end - Vector2(10, 58), Color("#7b5a3c"), 4)
	var lc = _cell5(st.p).get_center()
	board.draw_circle(lc, 38, Color("#f4efe4"))
	board.draw_circle(lc + Vector2(26, -10), 16, Color("#3b2f27"))
	board.draw_circle(lc + Vector2(0, 30), 8, D.K_SUN)

# ================================================================ beams (M04)
func _beam_rect(i: int) -> Rect2:
	return Rect2(B - 120 - i * 100, 120, 80, 420)
func _in_beams(p: Vector2) -> void:
	for i in 6:
		if _beam_rect(i).has_point(p):
			_push()
			for j in [i - 1, i, i + 1]:
				if j >= 0 and j < 6:
					st.b[j] = 1 - st.b[j]
			Snd.play("drum_hi", 0.7)
			if history.size() > 12:
				_wrong("دارەکان هێشتا ڕێک نین.")
			return
func _draw_beams() -> void:
	board.draw_rect(Rect2(10, 300, 620, 20), Color("#7a5a3a"))
	for i in 6:
		var r = _beam_rect(i)
		var off = -60.0 if st.b[i] == 1 else 0.0
		board.draw_rect(Rect2(r.position + Vector2(0, off + 150), Vector2(r.size.x, 160)), Color("#8a5a35"))
		board.draw_rect(Rect2(r.position + Vector2(0, off + 150), Vector2(r.size.x, 160)), D.C_WALNUT, false, 3)
		board.draw_circle(r.position + Vector2(40, off + 230), 10, D.C_THREAD if st.b[i] == 0 else D.C_POME)

# ================================================================ rhythm (M05) & echo (M12)
func _start_playback() -> void:
	st.play = 0
	st.play_t = 0.6
	st.input = []
func _tick_playback(delta: float) -> void:
	st.play_t -= delta
	if st.flash_t > 0:
		st.flash_t -= delta
		if st.flash_t <= 0:
			st.flash = -1
	if st.play_t <= 0:
		if st.play >= st.seq.size():
			st.erase("play")
			status.text = "ئێستا تۆ لێی بدە." if kind == "rhythm" else "ئێستا دەنگدانەوەکە بە پێچەوانەوە لێ بدە."
			return
		var v: int = st.seq[st.play]
		_hit(v)
		st.play += 1
		st.play_t = 0.7
func _hit(v: int) -> void:
	st.flash = v
	st.flash_t = 0.35
	if kind == "rhythm":
		Snd.play("drum" if v == 0 else "drum_hi")
	else:
		Snd.play("echo", [0.8, 1.0, 1.2, 1.5][v])
func _drum_center(i: int, n: int) -> Vector2:
	if n == 2:
		return Vector2(B - 180 - i * 280, 320)
	return Vector2(B - 170 - (i % 2) * 300, 150 + (i / 2) * 290)
func _in_drums(p: Vector2, n: int) -> void:
	if st.has("play"):
		return
	if p.y > 560:
		_start_playback()
		return
	for i in n:
		if p.distance_to(_drum_center(i, n)) < 120:
			_hit(i)
			st.input.append(i)
			var target: Array = st.seq if kind == "rhythm" else _rev(st.seq)
			var k: int = st.input.size() - 1
			if target[k] != i:
				_wrong("لێدانەکە هاوتا نەبوو. دووبارە گوێ بگرە.")
				_start_playback()
			elif st.input.size() == target.size():
				st.input = []
				_win()
			return
func _rev(a: Array) -> Array:
	var b = a.duplicate()
	b.reverse()
	return b
func _draw_drums(n: int) -> void:
	for i in n:
		var c = _drum_center(i, n)
		var rad = 120.0 if (n == 2 and i == 0) else (90.0 if n == 2 else 100.0)
		var lit: bool = st.flash == i
		board.draw_circle(c, rad + 8, D.C_WALNUT)
		board.draw_circle(c, rad, Color("#f3d79a") if lit else Color("#e8cf9a"))
		if kind == "rhythm":
			for k in 21:
				var a = k * TAU / 21.0
				board.draw_circle(c + Vector2(cos(a), sin(a)) * (rad + 1), 4, Color("#b58a3c"))
			board.draw_string(D.font_head, c + Vector2(-40, 12), "دووم" if i == 0 else "تەک", HORIZONTAL_ALIGNMENT_CENTER, 80, 30, D.C_WALNUT)
		else:
			board.draw_colored_polygon(_stone(c, rad), Color("#c9bfae") if not lit else Color("#fff3c4"))
		if lit:
			board.draw_arc(c, rad + 24, 0, TAU, 40, D.C_THREAD, 6)
	var inp: Array = st.get("input", [])
	for k in inp.size():
		board.draw_circle(Vector2(B - 40 - k * 40, 600), 12, D.C_THREAD)
	board.draw_string(D.font_body, Vector2(20, 620), "دووبارە گوێ بگرە (لێرە دەست لێ بدە)", HORIZONTAL_ALIGNMENT_LEFT, 400, 24, D.C_SAGE.darkened(0.3))
func _stone(c: Vector2, r: float) -> PackedVector2Array:
	var pts = PackedVector2Array()
	for k in 9:
		var a = k * TAU / 9.0
		pts.append(c + Vector2(cos(a), sin(a) * 0.8) * r * (0.85 + 0.15 * sin(k * 2.3)))
	return pts

# ================================================================ soles (M06)
const PRINT := [1, 0, 1, 1, 0, 0]
const SOLES := [[1, 0, 1, 1, 0, 0], [0, 1, 1, 0, 1, 0], [0, 0, 1, 1, 0, 1], [1, 1, 0, 0, 1, 1]]
func _sole_rect(i: int) -> Rect2:
	return Rect2(B - 160 - (i % 2) * 300 - 30, 280 + (i / 2) * 180, 220, 160)
func _in_soles(p: Vector2) -> void:
	for i in 4:
		if _sole_rect(i).has_point(p):
			_push()
			st.pick = i
			if i != 2:
				_wrong("ئەم کڵاشە لەگەڵ شوێنپێکە ناگونجێت." if i != 0 else "ئەمە نەخشی ڕێک وەک خۆیە، بەڵام شوێنپێ پێچەوانە دەکەوێت.")
			return
func _draw_sole(r: Rect2, pat: Array, col: Color) -> void:
	board.draw_rect(r, col)
	board.draw_rect(r, D.C_WALNUT, false, 2)
	for k in 6:
		var c = Vector2(r.position.x + 20 + k * 36, r.get_center().y)
		if pat[k] == 1:
			board.draw_circle(c, 12, D.C_WALNUT)
		else:
			board.draw_line(c - Vector2(10, 0), c + Vector2(10, 0), D.C_WALNUT, 4)
func _draw_soles() -> void:
	board.draw_rect(Rect2(20, 20, 600, 220), Color("#eef2f3"))
	board.draw_string(D.font_body, Vector2(30, 60), "شوێنپێی سێیەم لە بەفردا:", HORIZONTAL_ALIGNMENT_LEFT, 580, 26, D.C_WALNUT)
	_draw_sole(Rect2(200, 90, 240, 120), PRINT, Color("#dfe6e8"))
	board.draw_line(Vector2(460, 150), Vector2(560, 150), D.C_SAGE, 3)
	board.draw_colored_polygon(PackedVector2Array([Vector2(575, 150), Vector2(555, 138), Vector2(555, 162)]), D.C_SAGE)
	for i in 4:
		_draw_sole(_sole_rect(i), SOLES[i], Color("#f0eadc") if st.pick != i else Color("#ffd8a8"))

# ================================================================ balance (M07)
func _sack_rect(i: int) -> Rect2:
	var d = _tilt()
	match int(st.side[i]):
		1: return Rect2(B - 255 + _idx_on(i, 1) * 48, 170 + d, 100, 110)
		2: return Rect2(35 + _idx_on(i, 2) * 48, 170 - d, 100, 110)
	return Rect2(B - 120 - i * 120.0, 470, 100, 110)
func _idx_on(i: int, side: int) -> int:
	var n = 0
	for j in i:
		if st.side[j] == side:
			n += 1
	return n
func _weights() -> Vector2i:
	var l = 0
	var r = 0
	for i in 5:
		if st.side[i] == 1: l += st.w[i]
		elif st.side[i] == 2: r += st.w[i]
	return Vector2i(l, r)
func _tilt() -> float:
	var w = _weights()
	return clampf((w.x - w.y) * 6.0, -60, 60)
func _in_balance(p: Vector2) -> void:
	for i in 5:
		if _sack_rect(i).has_point(p):
			_push()
			st.side[i] = (st.side[i] + 1) % 3
			Snd.play("pick")
			if not st.side.has(0):
				var w = _weights()
				if w.x != w.y:
					_wrong("تەرازووەکە لار دەبێتەوە: %s بەرامبەر %s." % [D.kn(w.x), D.kn(w.y)])
			return
func _draw_balance() -> void:
	var d = _tilt()
	board.draw_line(Vector2(320, 120), Vector2(320, 420), D.C_WALNUT, 10)
	board.draw_line(Vector2(60, 120 - d), Vector2(580, 120 + d), D.C_WALNUT, 8)
	board.draw_rect(Rect2(B - 260, 280 + d, 230, 14), Color("#c26a2e"))
	board.draw_rect(Rect2(30, 280 - d, 230, 14), Color("#c26a2e"))
	for i in 5:
		var r = _sack_rect(i)
		board.draw_rect(r, Color("#e9dcc0"))
		board.draw_rect(r, D.C_WALNUT, false, 3)
		board.draw_string(D.font_head, r.position + Vector2(0, 70), D.kn(st.w[i]), HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 36, D.C_WALNUT)

# ================================================================ seating (M08)
const GUESTS := ["مامۆستا", "شوان", "منداڵ", "نانەوا"]
func _seat_pos(i: int) -> Vector2:
	return [Vector2(320, 110), Vector2(540, 320), Vector2(320, 530), Vector2(100, 320)][i]
func _in_seating(p: Vector2) -> void:
	for i in 4:
		if p.distance_to(_seat_pos(i)) < 80:
			if st.sel < 0:
				st.sel = i
			elif st.sel == i:
				st.sel = -1
			else:
				_push()
				var a: int = st.seat[st.sel]
				st.seat[st.sel] = st.seat[i]
				st.seat[i] = a
				st.sel = -1
				Snd.play("pick")
				if history.size() > 6 and st.seat != [0, 1, 2, 3]:
					_wrong("یەکێک لە مەرجەکان هێشتا جێبەجێ نەبووە.")
			return
func _draw_seating() -> void:
	board.draw_circle(Vector2(320, 320), 150, Color("#a8322d"))
	board.draw_arc(Vector2(320, 320), 130, 0, TAU, 48, Color("#e0c27a"), 4)
	board.draw_rect(Rect2(270, 0, 100, 30), Color("#ff9a2e"))
	for i in 4:
		var c = _seat_pos(i)
		board.draw_circle(c, 70, Color("#e9dcc0") if st.sel != i else Color("#ffd8a8"))
		board.draw_arc(c, 70, 0, TAU, 32, D.C_WALNUT, 3)
		board.draw_string(D.font_head, c + Vector2(-70, 10), GUESTS[st.seat[i]], HORIZONTAL_ALIGNMENT_CENTER, 140, 26, D.C_INK)

# ================================================================ reflect (M09)
func _rc(c: Vector2i) -> Rect2:
	return Rect2(20 + c.y * 120, 20 + c.x * 120, 116, 116)
func _trace_beam() -> Array:
	var pos = Vector2i(2, -1)
	var d = Vector2i(0, 1)   # (row, col) step: moving east
	var path = []
	for _i in 30:
		pos += d
		if pos.x < 0 or pos.y < 0 or pos.x > 4 or pos.y > 4:
			path.append(Vector2i(-9, -9))
			return path
		path.append(pos)
		if pos == Vector2i(4, 4):
			return path
		if st.m.has(pos):
			# convert to (dx, dy) screen
			var dx = d.y
			var dy = d.x
			var nd: Vector2i
			if st.m[pos] == 0:   # '/'
				nd = Vector2i(-dy, -dx)
			else:                # '\'
				nd = Vector2i(dy, dx)
			d = Vector2i(nd.y, nd.x)
	return path
func _in_reflect(p: Vector2) -> void:
	for c in st.m.keys():
		if _rc(c).has_point(p):
			_push()
			st.m[c] = 1 - st.m[c]
			Snd.play("chime", 1.6)
			if history.size() > 8:
				_wrong("تیشکەکە هێشتا ناگاتە مانگەکە.")
			return
func _draw_reflect() -> void:
	board.draw_rect(Rect2(10, 10, 620, 620), Color("#2c4a5e"))
	for x in 5:
		for y in 5:
			board.draw_rect(_rc(Vector2i(x, y)), Color(1, 1, 1, 0.06), false, 1)
	var tgt = _rc(Vector2i(4, 4)).get_center()
	board.draw_circle(tgt, 40, Color("#f4efd0"))
	board.draw_circle(tgt + Vector2(14, -8), 34, Color("#2c4a5e"))
	var lamp = Vector2(10, _rc(Vector2i(2, 0)).get_center().y)
	board.draw_circle(lamp, 22, D.K_SUN)
	var prev = lamp
	for c in _trace_beam():
		if c == Vector2i(-9, -9):
			break
		var cc = _rc(c).get_center()
		board.draw_line(prev, cc, Color(1, 0.85, 0.4, 0.9), 6)
		prev = cc
	for c in st.m.keys():
		var cc = _rc(c).get_center()
		var a = Vector2(40, -40) if st.m[c] == 0 else Vector2(40, 40)
		board.draw_line(cc - a, cc + a, Color("#cfe3ea"), 10)
		board.draw_line(cc - a, cc + a, D.C_WALNUT, 2)

# ================================================================ pegs (M10)
func _pc(c: Vector2i) -> Rect2:
	return Rect2(40 + c.y * 140, 40 + c.x * 140, 136, 136)
func _pegs_valid() -> bool:
	for i in st.pegs.size():
		for j in range(i + 1, st.pegs.size()):
			var a: Vector2i = st.pegs[i]
			var b: Vector2i = st.pegs[j]
			if a.x == b.x or a.y == b.y or abs(a.x - b.x) == abs(a.y - b.y):
				return false
	return true
func _in_pegs(p: Vector2) -> void:
	for x in 4:
		for y in 4:
			var c = Vector2i(x, y)
			if _pc(c).has_point(p):
				if c == Vector2i(0, 1):
					status.text = "ئەم سنگە لە کۆنەوە لێرە چەقێنراوە."
					return
				_push()
				if st.pegs.has(c):
					st.pegs.erase(c)
				else:
					st.pegs.append(c)
					Snd.play("drum_hi", 1.4)
					if not _pegs_valid():
						_wrong("ئەم دوو نەمامە سێبەر دەخەنە سەر یەکتر.")
				return
func _draw_pegs() -> void:
	for x in 4:
		for y in 4:
			var r = _pc(Vector2i(x, y))
			board.draw_rect(r, Color("#9db36a") if (x + y) % 2 else Color("#8fa75e"))
	for c in st.pegs:
		var cc = _pc(c).get_center()
		board.draw_line(cc + Vector2(0, 40), cc - Vector2(0, 30), D.C_WALNUT, 10)
		board.draw_circle(cc - Vector2(0, 40), 26, D.K_RED)
		board.draw_circle(cc - Vector2(8, 48), 6, Color(1, 1, 1, 0.6))

# ================================================================ knot (M11)
func _knot_init() -> Dictionary:
	var base = {}
	var sol = {}
	# masks N=1 E=2 S=4 W=8
	var layout = {Vector2i(1, 0): 10, Vector2i(1, 1): 12, Vector2i(2, 1): 3, Vector2i(2, 2): 10, Vector2i(2, 3): 10}
	var deco = [5, 6, 3, 9, 12, 10, 6, 5, 9, 3, 12]
	var k = 0
	for r in 4:
		for c in 4:
			var cell = Vector2i(r, c)
			base[cell] = layout.get(cell, deco[k % deco.size()])
			k += 1
			sol[cell] = 0
	var rot = {}
	var j = 0
	for cell in base:
		rot[cell] = (j * 7 + 1) % 4 if layout.has(cell) else j % 4
		if layout.has(cell) and _rot_mask(base[cell], rot[cell]) == base[cell]:
			rot[cell] = (rot[cell] + 1) % 4
		j += 1
	return {"base": base, "rot": rot, "sol": sol}
func _rot_mask(m: int, n: int) -> int:
	for _i in n:
		m = ((m << 1) | (m >> 3)) & 15
	return m
func _kc(c: Vector2i) -> Rect2:
	return Rect2(40 + c.y * 140, 40 + c.x * 140, 136, 136)
func _knot_connected() -> bool:
	var cur = Vector2i(1, 0)
	var came = 8   # entering from west
	for _i in 20:
		var m = _rot_mask(st.base[cur], st.rot[cur])
		if m & came == 0:
			return false
		var out = m & ~came
		var nd = Vector2i.ZERO
		var nc = 0
		match out:
			1: nd = Vector2i(-1, 0); nc = 4
			2: nd = Vector2i(0, 1); nc = 8
			4: nd = Vector2i(1, 0); nc = 1
			8: nd = Vector2i(0, -1); nc = 2
			_: return false
		var nxt = cur + nd
		if cur == Vector2i(2, 3) and out == 2:
			return true
		if not st.base.has(nxt):
			return false
		cur = nxt
		came = nc
	return false
func _in_knot(p: Vector2) -> void:
	for c in st.base:
		if _kc(c).has_point(p):
			_push()
			st.rot[c] = (st.rot[c] + 1) % 4
			Snd.play("tap", 1.3)
			return
func _draw_knot() -> void:
	board.draw_rect(Rect2(30, 30, 580, 580), Color("#e9dcc0"))
	board.draw_line(Vector2(0, _kc(Vector2i(1, 0)).get_center().y), Vector2(40, _kc(Vector2i(1, 0)).get_center().y), D.C_THREAD, 10)
	board.draw_line(Vector2(600, _kc(Vector2i(2, 3)).get_center().y), Vector2(640, _kc(Vector2i(2, 3)).get_center().y), D.C_THREAD, 10)
	for c in st.base:
		var r = _kc(c)
		board.draw_rect(r, Color("#f4ecdc"))
		board.draw_rect(r, Color("#d6c4a3"), false, 2)
		var m = _rot_mask(st.base[c], st.rot[c])
		var cc = r.get_center()
		for bit in [[1, Vector2(0, -68)], [2, Vector2(68, 0)], [4, Vector2(0, 68)], [8, Vector2(-68, 0)]]:
			if m & bit[0]:
				board.draw_line(cc, cc + bit[1], D.C_POME, 12)
		board.draw_circle(cc, 10, D.C_POME)

# ================================================================ seam (finale)
func _in_seam(p: Vector2) -> void:
	if p.y > 520:
		var mv = -1
		for k in 3:
			if Rect2(B - 210 - k * 210, 540, 200, 90).has_point(p):
				mv = k
		if mv < 0:
			return
		var c: Dictionary = _case_at(st.i + 1)
		var need = ["lift", "under", "turn"].find(c.seam[2])
		if mv == need:
			st.i += 1
			Snd.play("chime", 0.8 + st.i * 0.05)
			if st.i % 3 == 0:
				G.set_fact("seam_side", st.i / 3)
				G.save_game()
		else:
			_wrong("ئەو جووڵەیە دەزووەکە ڕاست ناکاتەوە. تەنها ئەم هەنگاوە دەگەڕێتەوە.")
func _case_at(pos: int) -> Dictionary:
	for c in D.cases:
		if int(c.seam[0]) == pos:
			return c
	return D.cases[0]
func _draw_seam() -> void:
	var r = Rect2(120, 40, 400, 400)
	board.draw_rect(r, Color("#8f5b33"))
	board.draw_rect(r.grow(-30), Color("#a8322d"))
	# 12 knots clockwise from top-right (loose tail)
	for k in 12:
		var side = k / 3
		var f = (k % 3 + 1) / 4.0
		var p: Vector2
		match side:
			0: p = r.position + Vector2(r.size.x, 0).lerp(r.size, f)
			1: p = r.position + r.size.lerp(Vector2(0, r.size.y), f)
			2: p = r.position + Vector2(0, r.size.y).lerp(Vector2.ZERO, f)
			_: p = r.position + Vector2.ZERO.lerp(Vector2(r.size.x, 0), f)
		var col = D.C_THREAD if k < st.i else (D.K_SUN if k == st.i else Color("#d9c7a5"))
		board.draw_circle(p, 18 if k == st.i else 13, col)
		board.draw_arc(p, 18, 0, TAU, 16, D.C_INK, 2)
	board.draw_line(r.position + Vector2(r.size.x, 0), r.position + Vector2(r.size.x + 40, -30), D.C_THREAD, 6)
	if st.i >= 12:
		UI.draw_sun(board, r.get_center(), 90, D.K_SUN, t * 0.2)
		return
	var c = _case_at(st.i + 1)
	var mot: String = D.motif[c.seam[1]]
	board.draw_string(D.font_head, Vector2(0, 490), "گرێی %s: %s" % [D.kn(st.i + 1), mot], HORIZONTAL_ALIGNMENT_CENTER, B, 34, D.C_INK)
	var labels = ["بەرزکردنەوە", "لە ژێرەوە", "سووڕاندن"]
	for k in 3:
		var br = Rect2(B - 210 - k * 210, 540, 200, 90)
		board.draw_rect(br, Color("#efe6d6"))
		board.draw_rect(br, D.C_WALNUT, false, 2)
		board.draw_string(D.font_body, br.position + Vector2(0, 58), labels[k], HORIZONTAL_ALIGNMENT_CENTER, br.size.x, 28, D.C_INK)
	if st.i + 1 < 12:
		var nx = _case_at(st.i + 2)
		status.text = "دواتر: %s" % D.motif[nx.seam[1]]

# ================================================================ jobs: oven & apples
func _in_oven(p: Vector2) -> void:
	var zone = absf(st.x - 0.7) < 0.08
	if zone:
		st.hits += 1
		Snd.play("coin")
		status.text = "نانی %s ئامادەیە." % D.kn(st.hits)
	else:
		_wrong("نانەکە %s." % ("هێشتا خاوە" if st.x < 0.7 else "سووتا"))
func _draw_oven() -> void:
	st.x += st.dir * get_process_delta_time() * 0.6
	if st.x > 1.0 or st.x < 0.0:
		st.dir = -st.dir
		st.x = clampf(st.x, 0.0, 1.0)
	board.draw_circle(Vector2(320, 260), 220, Color("#b8613a"))
	board.draw_circle(Vector2(320, 260), 160, Color("#3a1d12"))
	board.draw_circle(Vector2(320, 300), 90, Color("#ff9a2e").lerp(Color("#5a2a12"), st.x))
	var bar = Rect2(40, 520, 560, 40)
	board.draw_rect(bar, Color("#efe2c9"))
	board.draw_rect(Rect2(bar.position.x + bar.size.x * 0.62, 520, bar.size.x * 0.16, 40), D.K_SUN)
	board.draw_rect(Rect2(bar.position.x + bar.size.x * st.x - 4, 510, 8, 60), D.C_INK)
func _apples_init() -> Dictionary:
	var a = []
	var bad = 0
	for i in 12:
		var good = (i * 5 + 3) % 3 != 0
		a.append({"good": good, "gone": false})
		if good:
			bad += 0
	var left = 0
	for x in a:
		if x.good:
			left += 1
	return {"a": a, "left": left}
func _ac(i: int) -> Vector2:
	return Vector2(B - 90 - (i % 4) * 150, 100 + (i / 4) * 170)
func _in_apples(p: Vector2) -> void:
	for i in st.a.size():
		var ap: Dictionary = st.a[i]
		if not ap.gone and p.distance_to(_ac(i)) < 60:
			ap.gone = true
			if ap.good:
				st.left -= 1
				Snd.play("pick")
			else:
				_wrong("ئەو سێوە پەڵەی هەیە؛ بۆ سرکە دەبێت، نەک بۆ فرۆشتن.")
			return
func _draw_apples() -> void:
	board.draw_rect(Rect2(20, 20, 600, 560), Color("#c79a6b"))
	for i in st.a.size():
		var ap: Dictionary = st.a[i]
		if ap.gone:
			continue
		var c = _ac(i)
		board.draw_circle(c, 52, D.K_RED if ap.good else Color("#9b6b3a"))
		if not ap.good:
			board.draw_circle(c + Vector2(14, 10), 14, Color("#4a3320"))
		board.draw_line(c - Vector2(0, 50), c - Vector2(-6, 70), D.C_WALNUT, 5)
		board.draw_circle(c - Vector2(16, 18), 10, Color(1, 1, 1, 0.45))

# ================================================================ draw dispatch
func _draw_board() -> void:
	match kind:
		"spouts": _draw_spouts()
		"columns": _draw_columns()
		"herd": _draw_herd()
		"beams": _draw_beams()
		"rhythm": _draw_drums(2)
		"soles": _draw_soles()
		"balance": _draw_balance()
		"seating": _draw_seating()
		"reflect": _draw_reflect()
		"pegs": _draw_pegs()
		"knot": _draw_knot()
		"echo": _draw_drums(4)
		"seam": _draw_seam()
		"oven": _draw_oven()
		"apples": _draw_apples()
