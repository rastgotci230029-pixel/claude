class_name UI
extends RefCounted
## Shared widgets, theme and the hand-drawn motifs (Kurdistan flag, 21-ray sun, thread knot).

static var theme: Theme

static func build_theme() -> Theme:
	var t = Theme.new()
	t.default_font = D.font_body
	t.default_font_size = int(30 * G.settings.text_scale)
	t.set_color("font_color", "Label", D.C_INK)
	t.set_color("font_color", "Button", D.C_INK)
	t.set_color("font_hover_color", "Button", D.C_INK)
	t.set_color("font_pressed_color", "Button", D.C_INK)
	t.set_color("font_focus_color", "Button", D.C_INK)
	t.set_color("font_color", "LineEdit", D.C_INK)
	t.set_color("default_color", "RichTextLabel", D.C_INK)
	t.set_stylebox("normal", "Button", box(Color("#efe6d6"), D.C_WALNUT, 2, 18))
	t.set_stylebox("hover", "Button", box(Color("#f6eddc"), D.C_THREAD, 2, 18))
	t.set_stylebox("pressed", "Button", box(D.C_THREAD, D.C_INK, 2, 18))
	t.set_stylebox("focus", "Button", box(Color(0, 0, 0, 0), D.C_THREAD, 3, 18))
	t.set_stylebox("disabled", "Button", box(Color("#ddd5c6"), Color("#b0a796"), 2, 18))
	t.set_stylebox("normal", "LineEdit", box(Color.WHITE, D.C_WALNUT, 2, 14))
	t.set_stylebox("focus", "LineEdit", box(Color.WHITE, D.C_THREAD, 3, 14))
	t.set_stylebox("panel", "PanelContainer", box(D.C_PAPER, D.C_WALNUT, 2, 22))
	var sb = StyleBoxFlat.new()
	sb.bg_color = Color(0.35, 0.23, 0.15, 0.6)
	sb.content_margin_left = 6
	t.set_stylebox("scroll", "VScrollBar", StyleBoxEmpty.new())
	t.set_stylebox("grabber", "VScrollBar", sb)
	t.set_stylebox("grabber_highlight", "VScrollBar", sb)
	t.set_stylebox("grabber_pressed", "VScrollBar", sb)
	theme = t
	return t

## Full-screen rect in the fixed 720x1280 design space.
static func full(c: Control) -> void:
	c.position = Vector2.ZERO
	c.size = Vector2(720, 1280)

static func box(bg: Color, border: Color, bw := 2, radius := 16, pad := 14) -> StyleBoxFlat:
	var sb = StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = border
	sb.set_border_width_all(bw)
	sb.set_corner_radius_all(radius)
	sb.content_margin_left = pad + 6
	sb.content_margin_right = pad + 6
	sb.content_margin_top = pad
	sb.content_margin_bottom = pad
	return sb

static func label(text: String, size := 30, color := D.C_INK, head := false) -> Label:
	var l = Label.new()
	l.text = text
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_theme_constant_override("line_spacing", 3)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.text_direction = Control.TEXT_DIRECTION_RTL
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	l.add_theme_font_size_override("font_size", int(size * G.settings.text_scale))
	l.add_theme_color_override("font_color", color)
	if head:
		l.add_theme_font_override("font", D.font_head)
	return l

static func button(text: String, cb: Callable, primary := false, size := 30) -> Button:
	var b = Button.new()
	b.text = text
	b.text_direction = Control.TEXT_DIRECTION_RTL
	b.custom_minimum_size = Vector2(0, 84)
	b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	b.add_theme_font_size_override("font_size", int(size * G.settings.text_scale))
	skin(b,primary)
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	b.pressed.connect(func():
		Snd.play("tap")
		cb.call())
	return b

static func vbox(sep := 14) -> VBoxContainer:
	var v = VBoxContainer.new()
	v.add_theme_constant_override("separation", sep)
	return v

static func hbox(sep := 12) -> HBoxContainer:
	var h = HBoxContainer.new()
	h.add_theme_constant_override("separation", sep)
	h.layout_direction = Control.LAYOUT_DIRECTION_RTL
	return h

static func icon(key: String, sz := 72) -> TextureRect:
	var r = TextureRect.new()
	r.texture = D.tex(key)
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	r.custom_minimum_size = Vector2(sz, sz)
	return r

# ------------------------------------------------------------------ motifs
## Kurdistan flag: red / white / green with a 21-ray golden sun.
static func draw_flag(ci: CanvasItem, r: Rect2, wave := 0.0) -> void:
	var h = r.size.y / 3.0
	if wave == 0.0:
		ci.draw_rect(Rect2(r.position, Vector2(r.size.x, h)), D.K_RED)
		ci.draw_rect(Rect2(r.position + Vector2(0, h), Vector2(r.size.x, h)), Color.WHITE)
		ci.draw_rect(Rect2(r.position + Vector2(0, 2 * h), Vector2(r.size.x, h)), D.K_GREEN)
	else:
		var cols = [D.K_RED, Color.WHITE, D.K_GREEN]
		var steps = 10
		for b in 3:
			for i in steps:
				var x0 = r.position.x + r.size.x * i / steps
				var x1 = r.position.x + r.size.x * (i + 1) / steps
				var o0 = sin(wave + i * 0.6) * r.size.y * 0.05 * (float(i) / steps)
				var o1 = sin(wave + (i + 1) * 0.6) * r.size.y * 0.05 * (float(i + 1) / steps)
				var y = r.position.y + b * h
				ci.draw_colored_polygon(PackedVector2Array([Vector2(x0, y + o0), Vector2(x1, y + o1), Vector2(x1, y + h + o1), Vector2(x0, y + h + o0)]), cols[b])
	draw_sun(ci, r.position + r.size / 2.0, h * 0.46, D.K_SUN)
	ci.draw_rect(r, Color(0, 0, 0, 0.25), false, 1.0)

## Sun with exactly 21 rays (always).
static func draw_sun(ci: CanvasItem, c: Vector2, rad: float, col: Color, rot := 0.0) -> void:
	var pts = PackedVector2Array()
	for i in 42:
		var a = -PI / 2.0 + rot + i * PI / 21.0
		var rr = rad if i % 2 == 0 else rad * 0.55
		pts.append(c + Vector2(cos(a), sin(a)) * rr)
	ci.draw_colored_polygon(pts, col)
	ci.draw_circle(c, rad * 0.5, col)

## Flag on a pole, for world decoration.
static func draw_pole_flag(ci: CanvasItem, base: Vector2, hgt: float, t: float) -> void:
	ci.draw_line(base, base - Vector2(0, hgt), D.C_WALNUT, 4.0)
	ci.draw_circle(base - Vector2(0, hgt), 4, D.K_SUN)
	var w = hgt * 0.55
	draw_flag(ci, Rect2(base - Vector2(-2, hgt - 4), Vector2(w, w * 0.62)), t)

## Player marker: raised orange knot with ivory edge and stitched tail.
static func draw_knot(ci: CanvasItem, p: Vector2, dir: Vector2, bob := 0.0, scale := 1.0) -> void:
	var y = p - Vector2(0,6 * scale+bob)
	var f = dir.normalized()
	var ss = scale
	for i in 3:
		ci.draw_circle(p, (25-i*4)*ss, Color(0.05,0.09,0.09,0.15))
	ci.draw_arc(y,22*ss,0,TAU,40,Color("#fce5ad"),1.75*ss,true)
	ci.draw_circle(y,17*ss,D.NIGHT)
	var poly = PackedVector2Array()
	for i in 5:
		poly.append(y+Vector2.from_angle(PI*i/2.0)*(15.0*ss))
	ci.draw_colored_polygon(poly,D.C_THREAD)
	ci.draw_polyline(poly,Color("#ffdd95"),2.2*ss,true)
	ci.draw_circle(y,4.5*ss,D.C_PAPER)
	ci.draw_colored_polygon(PackedVector2Array([y+f.rotated(-0.21)*25*ss,y+f*34*ss,y+f.rotated(0.21)*25*ss]),Color("#ffdb99"))

static func skin(b:Button,primary:bool=false,dark:bool=false) -> void:
	var bg = Color("#f9f4e9") if not dark else Color("#112d32ec")
	var border = Color("#d5c7ad") if not dark else Color("#547373")
	var ink = D.NIGHT if not dark else D.C_PAPER
	if primary:
		bg = Color("#f69a44")
		border = Color("#ffb965")
		ink = Color("#1e1e16")
		b.add_theme_font_override("font",D.font_head)
	else:
		b.add_theme_font_override("font",D.font_body)
	for state in ["font_color","font_pressed_color","font_hover_color","font_focus_color","font_hover_pressed_color"]:
		b.add_theme_color_override(state,ink)
	b.add_theme_color_override("font_disabled_color",Color("#839491") if dark else Color("#726958"))
	b.add_theme_stylebox_override("normal",box(bg,border,1,17,10))
	b.add_theme_stylebox_override("hover",box(bg.lightened(0.055),D.HONEY,2,17,10))
	b.add_theme_stylebox_override("pressed",box(bg.darkened(0.11),D.HONEY,2,17,10))
	b.add_theme_stylebox_override("disabled",box(Color("#142d32") if dark else Color("#e5ddcf"),border,1,17,10))
	b.add_theme_stylebox_override("focus",StyleBoxEmpty.new())

static func fade_tex(up:bool=false) -> GradientTexture2D:
	var gr=Gradient.new()
	gr.colors=PackedColorArray([Color(0.015,0.065,0.083,0.99),Color(0.01,0.05,0.075,0.0)])
	var tx=GradientTexture2D.new()
	tx.width=8
	tx.height=180
	tx.gradient=gr
	tx.fill_from=Vector2(0,1 if up else 0)
	tx.fill_to=Vector2(0,0 if up else 1)
	return tx

static func glow_tex() -> GradientTexture2D:
	var gr=Gradient.new()
	gr.offsets=PackedFloat32Array([0.0,0.44,1.0])
	gr.colors=PackedColorArray([Color.WHITE,Color(1,1,1,0.30),Color(1,1,1,0)])
	var tx=GradientTexture2D.new()
	tx.width=128
	tx.height=128
	tx.gradient=gr
	tx.fill=GradientTexture2D.FILL_RADIAL
	tx.fill_from=Vector2(0.5,0.5)
	tx.fill_to=Vector2(1,0.5)
	return tx

static func gem(ci:CanvasItem,p:Vector2,r:float,col:Color,edge:Color=D.HONEY) -> void:
	var q=PackedVector2Array([p+Vector2(0,-r),p+Vector2(r,0),p+Vector2(0,r),p-Vector2(r,0),p+Vector2(0,-r)])
	ci.draw_colored_polygon(q,col)
	ci.draw_polyline(q,edge,1.65,true)

static func linework(ci:CanvasItem,p:Vector2,half:float) -> void:
	for side in [-1,1]:
		ci.draw_line(p+Vector2(16*side,0),p+Vector2(half*side,0),Color(D.HONEY,0.7),1.25,true)
		gem(ci,p+Vector2(half*side,0),3,D.HONEY)
	gem(ci,p,8,Color("#df7126"))

static func draw_klash_print(ci: CanvasItem, p: Vector2, a: float, alpha: float) -> void:
	var col = Color(0.35, 0.23, 0.15, 0.35 * alpha)
	var d = Vector2(cos(a), sin(a))
	var n = Vector2(-d.y, d.x)
	for off in [-6.0, 6.0]:
		var c = p + n * off
		ci.draw_circle(c + d * 4, 4, col)
		ci.draw_circle(c - d * 4, 3, col)

## Speech mark used near residents (a woven speech bubble).
static func draw_speech_mark(ci: CanvasItem, p: Vector2, t: float) -> void:
	var c = p - Vector2(0, sin(t * 2.0) * 2.0)
	ci.draw_circle(c,23,Color("#092628da"))
	ci.draw_arc(c,23,0,TAU,32,Color("#ddb986"),1.6,true)
	for i in 3:
		ci.draw_circle(c + Vector2(-9+i*9,0),2.7,D.HONEY)
