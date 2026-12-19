extends Control
## One quiet HUD: clock with a 21-ray sun, needs, coins, the action button and four menus.

var main
var top: Control
var clock_lbl: Label
var coin_lbl: Label
var place_lbl: Label
var action_btn: Button
var near = null
var trail_bar: ProgressBar
var banner_box: Control
var t = 0.0
var fade: ColorRect

func _ready() -> void:
	UI.full(self)
	mouse_filter = MOUSE_FILTER_IGNORE
	top = Control.new()
	top.position = Vector2(16, 16)
	top.size = Vector2(688, 150)
	top.mouse_filter = MOUSE_FILTER_STOP
	top.draw.connect(_draw_top)
	top.gui_input.connect(func(ev):
		if ev is InputEventMouseButton and ev.pressed:
			_status_sheet())
	add_child(top)
	clock_lbl = UI.label("", 30, D.C_INK, true)
	clock_lbl.position = Vector2(300, 10)
	clock_lbl.size = Vector2(290, 50)
	clock_lbl.mouse_filter = MOUSE_FILTER_IGNORE
	top.add_child(clock_lbl)
	coin_lbl = UI.label("", 28, D.C_WALNUT, true)
	coin_lbl.position = Vector2(70, 12)
	coin_lbl.size = Vector2(160, 50)
	coin_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	coin_lbl.mouse_filter = MOUSE_FILTER_IGNORE
	top.add_child(coin_lbl)
	place_lbl = UI.label("", 22, D.C_WALNUT)
	place_lbl.position = Vector2(20, 112)
	place_lbl.size = Vector2(650, 36)
	place_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	place_lbl.mouse_filter = MOUSE_FILTER_IGNORE
	top.add_child(place_lbl)
	trail_bar = ProgressBar.new()
	trail_bar.position = Vector2(60, 176)
	trail_bar.size = Vector2(600, 18)
	trail_bar.show_percentage = false
	trail_bar.max_value = 1.0
	trail_bar.visible = false
	trail_bar.add_theme_stylebox_override("fill", UI.box(D.C_THREAD, D.C_THREAD, 0, 8, 0))
	trail_bar.add_theme_stylebox_override("background", UI.box(Color(1, 1, 1, 0.6), D.C_WALNUT, 1, 8, 0))
	add_child(trail_bar)
	action_btn = UI.button("", _act, true, 30)
	action_btn.position = Vector2(110, 1030)
	action_btn.size = Vector2(500, 96)
	action_btn.visible = false
	add_child(action_btn)
	var row = UI.hbox(10)
	row.position = Vector2(16, 1150)
	row.size = Vector2(688, 110)
	add_child(row)
	for spec in [["جانتا", func(): main.open_bag()], ["دەفتەر", func(): main.open_journal()], ["نەخشە", func(): main.open_atlas()], ["☰", func(): main.open_menu()]]:
		var b = UI.button(spec[0], spec[1], false, 28)
		b.size_flags_horizontal = SIZE_EXPAND_FILL
		b.custom_minimum_size = Vector2(0, 100)
		row.add_child(b)
	banner_box = Control.new()
	banner_box.position = Vector2(60, 260)
	banner_box.size = Vector2(600, 170)
	banner_box.mouse_filter = MOUSE_FILTER_IGNORE
	banner_box.modulate.a = 0.0
	banner_box.draw.connect(_draw_banner)
	add_child(banner_box)
	fade = ColorRect.new()
	fade.color = Color(0.05, 0.05, 0.08, 0.0)
	UI.full(fade)
	fade.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(fade)
	G.changed.connect(_refresh)
	_refresh()

var _banner_title = ""
var _banner_sub = ""
func banner(title: String, sub: String) -> void:
	_banner_title = title
	_banner_sub = sub
	var tw = create_tween()
	banner_box.modulate.a = 0.0
	tw.tween_property(banner_box, "modulate:a", 1.0, 0.5)
	tw.tween_interval(2.0)
	tw.tween_property(banner_box, "modulate:a", 0.0, 0.8)

func fade_sleep() -> void:
	fade.color.a = 1.0
	var tw = create_tween()
	tw.tween_property(fade, "color:a", 0.0, 1.4)

func set_trail(f: float) -> void:
	trail_bar.visible = f >= 0.0
	trail_bar.value = max(0.0, f)

func set_near(o) -> void:
	near = o
	if o == null:
		action_btn.visible = false
		return
	var verb = {
		"door": "بچۆ ژوورەوە", "leave": "بچۆ دەرەوە", "exit": "ڕێگا", "res": "قسە بکە", "pick": "هەڵیبگرە",
		"hot": "سەیر بکە", "mark": "سەیر بکە", "spring": "ئاو", "bed": "بخەوە", "chest": "بیکەرەوە",
		"window": "سەیر بکە", "mirror": "ئاوێنە", "kitchen": "قسە بکە", "granny": "قسە بکە", "kilim": "سەیر بکە",
		"hook": "نامەکان", "hearth": "نانی ئێوارە", "table": "نانی ئێوارە", "satchel": "پشکنین", "rest": "پشوو", "flag": "سەیر بکە",
	}.get(o.type, "سەیر بکە")
	action_btn.text = "%s — %s" % [verb, o.get("label", "")]
	action_btn.visible = true

func _act() -> void:
	if near != null and main.world:
		main.world.go_to_obj(near)

func _process(delta: float) -> void:
	t += delta
	if G.s.is_empty():
		return
	clock_lbl.text = "%s  •  ڕۆژی %s" % [G.clock_text(), D.kn(G.day())]
	var z: Dictionary = G.s.zone
	if z.kind == "trail":
		place_lbl.text = "ڕێگا: %s ← %s" % [D.V[z.from].name, D.V[z.to].name]
	elif z.kind == "interior":
		place_lbl.text = {"home": "ماڵەکەت", "wayhouse": "ماڵی دوو دەرگا"}.get(z.sub, "ماڵێک لە " + D.V[z.id].name)
	else:
		place_lbl.text = "%s — %s" % [D.V[z.id].name, D.regions[D.V[z.id].region]]
	top.queue_redraw()
	if banner_box.modulate.a > 0.01:
		banner_box.queue_redraw()

func _refresh() -> void:
	if G.s.is_empty():
		return
	coin_lbl.text = "%s پارە" % D.kn(G.s.coins)

func _draw_top() -> void:
	top.draw_style_box(UI.box(Color(0.97, 0.96, 0.93, 0.92), D.C_WALNUT, 2, 22), Rect2(Vector2.ZERO, top.size))
	# sun / moon (sun always 21 rays)
	var c = Vector2(640, 40)
	if G.is_night():
		top.draw_circle(c, 18, Color("#f4efd0"))
		top.draw_circle(c + Vector2(8, -5), 15, Color(0.97, 0.96, 0.93))
	else:
		UI.draw_sun(top, c, 24, D.K_SUN, t * 0.15)
		var w = G.weather()
		if w != "clear":
			top.draw_circle(c + Vector2(-8, 10), 14, Color("#cfd6d9"))
			top.draw_circle(c + Vector2(8, 12), 12, Color("#cfd6d9"))
	# coin
	top.draw_circle(Vector2(40, 36), 16, D.K_SUN)
	top.draw_arc(Vector2(40, 36), 16, 0, TAU, 20, D.C_WALNUT, 2)
	# small flag in the corner of the HUD
	UI.draw_flag(top, Rect2(Vector2(250, 18), Vector2(46, 30)), t * 2.0)
	# needs
	var names = [["food", "خواردن"], ["water", "ئاو"], ["rest", "پشوو"], ["warmth", "گەرمی"]]
	for i in 4:
		var k: String = names[i][0]
		var v: float = G.s.needs[k]
		var x = 520.0 - i * 165.0
		var r = Rect2(x, 72, 140, 14)
		top.draw_rect(r, Color("#e3d8c4"))
		var col = D.C_SAGE if v > 50 else (D.C_THREAD if v > 25 else D.C_POME)
		top.draw_rect(Rect2(r.position, Vector2(r.size.x * v / 100.0, r.size.y)), col)
		top.draw_rect(r, D.C_WALNUT, false, 1)
		var txt: String = names[i][1] + ("  !" if v < 25 else "")
		top.draw_string(D.font_body, Vector2(x, 66), txt, HORIZONTAL_ALIGNMENT_RIGHT, 140, 20, D.C_INK)

func _draw_banner() -> void:
	banner_box.draw_style_box(UI.box(Color(0.97, 0.96, 0.93, 0.95), D.C_THREAD, 3, 26), Rect2(Vector2.ZERO, banner_box.size))
	UI.draw_flag(banner_box, Rect2(Vector2(24, 40), Vector2(120, 78)), t * 2.5)
	banner_box.draw_string(D.font_head, Vector2(160, 80), _banner_title, HORIZONTAL_ALIGNMENT_CENTER, 420, 44, D.C_POME)
	banner_box.draw_string(D.font_body, Vector2(160, 130), _banner_sub, HORIZONTAL_ALIGNMENT_CENTER, 420, 28, D.C_WALNUT)

func _status_sheet() -> void:
	var n: Dictionary = G.s.needs
	var body = "خواردن %s • ئاو %s • پشوو %s • گەرمی %s\nکەش: %s، %s\nئاو لە مەشکەدا: %s/%s\nدۆسیەی چارەسەرکراو: %s/١٢" % [
		D.kn(int(n.food)), D.kn(int(n.water)), D.kn(int(n.rest)), D.kn(int(n.warmth)), G.season(), G.weather_text(), D.kn(G.s.water), D.kn(G.water_cap()), D.kn(G.solved_count())]
	main.sheet("دۆخی تۆ", body, [["ئاو بخۆرەوە", func():
		if not G.drink():
			main.toast("مەشکەکەت بەتاڵە.")], ["داخستن", func(): pass]])
