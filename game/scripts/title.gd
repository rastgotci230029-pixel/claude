extends Control
## Logo splash, title screen and the new-game page. No people are shown here.

var main
var t = 0.0
var page = "splash"
var ui_box: VBoxContainer
var gender = "girl"
var name_edit: LineEdit
var preview: Label
var go_btn: Button
var g_btns = []
var logo: Texture2D

static func clean_name(raw: String) -> String:
	var out = ""
	for ch in raw:
		var c = ch.unicode_at(0)
		if c < 32 or (c >= 0x7F and c < 0xA0) or c in [0x202A, 0x202B, 0x202C, 0x202D, 0x202E, 0x2066, 0x2067, 0x2068, 0x2069]:
			continue
		if ch in ["[", "]", "<", ">", "{", "}"]:
			continue
		out += ch
	out = out.strip_edges()
	while "  " in out:
		out = out.replace("  ", " ")
	if out.length() > 20:
		out = out.substr(0, 20).strip_edges()
	return out

func _ready() -> void:
	UI.full(self)
	mouse_filter = MOUSE_FILTER_STOP
	logo = D.tex("logo")
	gui_input.connect(func(ev):
		if page == "splash" and ev is InputEventMouseButton and ev.pressed:
			_to_title())
	get_tree().create_timer(2.6).timeout.connect(func():
		if page == "splash":
			_to_title())
	Snd.play("water", 0.7)

func _process(delta: float) -> void:
	t += delta
	queue_redraw()

func _draw() -> void:
	var w = 720.0
	var h = 1280.0
	draw_rect(Rect2(0, 0, w, h), D.C_PAPER)
	if page == "splash":
		var a = clampf(t / 0.8, 0, 1) * clampf((2.6 - t) / 0.5, 0, 1)
		if logo:
			var lw = 460.0
			var lh = lw * logo.get_height() / logo.get_width()
			draw_texture_rect(logo, Rect2(Vector2((w - lw) / 2, 480 - lh / 2), Vector2(lw, lh)), false, Color(1, 1, 1, a))
		draw_string(D.font_body, Vector2(0, 1180), "دەست لێ بدە بۆ تێپەڕاندن", HORIZONTAL_ALIGNMENT_CENTER, w, 24, Color(0.35, 0.23, 0.15, 0.5 * a))
		return
	# sky and mountains
	draw_rect(Rect2(0, 0, w, 760), Color("#f3e7cf"))
	UI.draw_sun(self, Vector2(360, 330), 210, Color(D.K_SUN, 0.35), t * 0.05)
	UI.draw_sun(self, Vector2(360, 330), 150, Color(D.K_SUN, 0.65), -t * 0.08)
	var m1 = PackedVector2Array([Vector2(0, 640), Vector2(120, 470), Vector2(230, 560), Vector2(360, 420), Vector2(500, 560), Vector2(610, 480), Vector2(720, 590), Vector2(720, 800), Vector2(0, 800)])
	draw_colored_polygon(m1, Color("#b9c4c9"))
	var m2 = PackedVector2Array([Vector2(0, 720), Vector2(160, 600), Vector2(300, 700), Vector2(450, 610), Vector2(600, 700), Vector2(720, 640), Vector2(720, 860), Vector2(0, 860)])
	draw_colored_polygon(m2, Color("#8fa77a"))
	# courtyard: wall, blue door, spring with copper bowl
	draw_rect(Rect2(0, 820, w, 460), Color("#d9c29a"))
	draw_rect(Rect2(60, 700, 300, 180), Color("#e6cfa8"))
	draw_rect(Rect2(170, 760, 80, 120), Color("#2f6fae"))
	draw_circle(Vector2(236, 822), 5, D.K_SUN)
	draw_rect(Rect2(450, 820, 200, 50), Color("#b9a68a"))
	var tremble = sin(t * 18.0) * 1.5
	draw_circle(Vector2(550 + tremble, 812), 26, Color("#c26a2e"))
	draw_rect(Rect2(524 + tremble, 790, 52, 22), Color("#d9822f"))
	for k in 5:
		var yy = 830.0 + fmod(t * 120 + k * 22, 60)
		draw_circle(Vector2(500, yy), 5, Color("#6fb6c9"))
	# flags on the wall and on a pole
	UI.draw_pole_flag(self, Vector2(90, 700), 190, t * 3.0)
	UI.draw_pole_flag(self, Vector2(660, 820), 150, t * 3.0 + 1.0)
	# stitched edge floating from the open door
	var pts = PackedVector2Array()
	for i in 40:
		var x = 210.0 + i * 12.0
		pts.append(Vector2(x, 740 - i * 6 + sin(t * 2 + i * 0.4) * 18))
	for i in pts.size() - 1:
		if i % 2 == 0:
			draw_line(pts[i], pts[i + 1], D.C_THREAD, 5)
	if logo:
		var lw2 = 420.0
		var lh2 = lw2 * logo.get_height() / logo.get_width()
		draw_texture_rect(logo, Rect2(Vector2((w - lw2) / 2, 210 - lh2 / 2 + 60), Vector2(lw2, lh2)), false)
	draw_string(D.font_head, Vector2(0, 530), "پارچە ونبووەکە", HORIZONTAL_ALIGNMENT_CENTER, w, 40, D.C_POME)

func _to_title() -> void:
	page = "title"
	_rebuild()

func _rebuild() -> void:
	if ui_box:
		ui_box.queue_free()
	ui_box = UI.vbox(16)
	ui_box.position = Vector2(110, 900)
	ui_box.size = Vector2(500, 340)
	add_child(ui_box)
	if page == "title":
		ui_box.add_child(UI.button("یاریی نوێ", func():
			page = "new"
			_rebuild_new(), true, 34))
		var c = UI.button("بەردەوامبوون", func(): main.continue_game(), false, 32)
		c.disabled = not G.has_save()
		ui_box.add_child(c)
		ui_box.add_child(UI.button("ڕێکخستنەکان", func(): main.open_settings(), false, 30))

func _rebuild_new() -> void:
	if ui_box:
		ui_box.queue_free()
	var panel = PanelContainer.new()
	panel.position = Vector2(40, 560)
	panel.size = Vector2(640, 660)
	panel.add_theme_stylebox_override("panel", UI.box(D.C_PAPER, D.C_WALNUT, 3, 26, 24))
	add_child(panel)
	ui_box = UI.vbox(16)
	panel.add_child(ui_box)
	ui_box.add_child(UI.label("گەشتیار کێیە؟", 36, D.C_POME, true))
	var row = UI.hbox(12)
	g_btns = []
	for spec in [["girl", "کچ"], ["boy", "کوڕ"]]:
		var gid: String = spec[0]
		var b = UI.button(spec[1], func():
			gender = gid
			_mark_gender(), gid == gender, 32)
		b.size_flags_horizontal = SIZE_EXPAND_FILL
		b.set_meta("g", gid)
		g_btns.append(b)
		row.add_child(b)
	ui_box.add_child(row)
	ui_box.add_child(UI.label("ناوت چییە؟", 30))
	name_edit = LineEdit.new()
	name_edit.custom_minimum_size = Vector2(580, 84)
	name_edit.alignment = HORIZONTAL_ALIGNMENT_RIGHT
	name_edit.max_length = 40
	name_edit.placeholder_text = "ناو"
	name_edit.add_theme_font_size_override("font_size", 32)
	name_edit.text_changed.connect(func(_x): _update_preview())
	name_edit.virtual_keyboard_type = LineEdit.KEYBOARD_TYPE_DEFAULT
	ui_box.add_child(name_edit)
	preview = UI.label("", 26, D.C_WALNUT)
	ui_box.add_child(preview)
	go_btn = UI.button("با بڕۆین", func():
		var nm = clean_name(name_edit.text)
		if nm != "":
			main.start_new(nm, gender), true, 34)
	ui_box.add_child(go_btn)
	ui_box.add_child(UI.button("گەڕانەوە", func():
		panel.queue_free()
		ui_box = null
		_to_title(), false, 26))
	_update_preview()
	panel.set_meta("panel", true)
	# keep the go button above a virtual keyboard
	name_edit.focus_entered.connect(func(): panel.position.y = 140)
	name_edit.focus_exited.connect(func(): panel.position.y = 560)

func _mark_gender() -> void:
	for b in g_btns:
		var on: bool = b.get_meta("g") == gender
		b.add_theme_stylebox_override("normal", UI.box(D.C_THREAD if on else Color("#efe6d6"), D.C_INK if on else D.C_WALNUT, 2, 18))

func _update_preview() -> void:
	var nm = clean_name(name_edit.text)
	go_btn.disabled = nm == ""
	preview.text = ("پیرۆزە دەڵێت: «%s گیان...»" % nm) if nm != "" else "ناوێک بنووسە (١ تا ٢٠ پیت)."
