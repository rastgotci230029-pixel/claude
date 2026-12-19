extends Control
## «دەفتەری ڕەچەڵەک»: front = discoveries, back = thread routes forming a house with two doors.

var tab = "front"
var content: Control
var t = 0.0

# one thread segment per main case, anchored by case id so any order works
const SEG := {
	"M01": [Vector2(80, 500), Vector2(280, 500)], "M02": [Vector2(280, 500), Vector2(480, 500)],
	"M03": [Vector2(80, 500), Vector2(80, 260)], "M04": [Vector2(480, 500), Vector2(480, 260)],
	"M05": [Vector2(60, 270), Vector2(170, 170)], "M06": [Vector2(170, 170), Vector2(280, 80)],
	"M07": [Vector2(280, 80), Vector2(390, 170)], "M08": [Vector2(390, 170), Vector2(500, 270)],
	"M09": [Vector2(150, 500), Vector2(150, 360)], "M10": [Vector2(150, 360), Vector2(230, 360)],
	"M11": [Vector2(330, 500), Vector2(330, 360)], "M12": [Vector2(330, 360), Vector2(410, 360)],
}

func _ready() -> void:
	UI.full(self)
	mouse_filter = MOUSE_FILTER_STOP
	var bg = ColorRect.new()
	bg.color=D.NIGHT
	bg.position=Vector2(-720,-640)
	bg.size=Vector2(2160,2560)
	bg.mouse_filter=Control.MOUSE_FILTER_STOP
	add_child(bg)
	var head = UI.label("دەفتەری ڕەچەڵەک", 38, D.HONEY, true)
	head.position = Vector2(30, 30)
	head.size = Vector2(660, 60)
	add_child(head)
	var tabs = UI.hbox(6)
	tabs.position = Vector2(20, 100)
	tabs.size = Vector2(680, 80)
	add_child(tabs)
	for spec in [["front", "یادداشت"], ["back", "گرێکان"], ["cases", "دۆسیە"], ["stories", "چیرۆک"], ["people", "خەڵک"]]:
		var id: String = spec[0]
		var b = UI.button(spec[1], func():
			tab = id
			_build(), false, 22)
		b.set_meta("tab",id)
		b.add_theme_font_size_override("font_size",22)
		b.size_flags_horizontal = SIZE_EXPAND_FILL
		tabs.add_child(b)
	var close = UI.button("داخستن", func(): queue_free(), true, 28)
	close.position = Vector2(200, 1170)
	close.size = Vector2(320, 90)
	add_child(close)
	G.pause()
	_build()

func _exit_tree() -> void:
	G.unpause()

func _process(delta: float) -> void:
	t += delta
	if tab == "back" and content:
		content.queue_redraw()

func _build() -> void:
	for b in get_child(2).get_children():UI.skin(b,b.get_meta("tab")==tab,true)
	if content:
		content.queue_free()
	Snd.play("page")
	if tab == "back":
		content = Control.new()
		content.position = Vector2(80, 200)
		content.size = Vector2(560, 940)
		content.draw.connect(_draw_back)
		add_child(content)
		var ref = UI.vbox(4)
		var scr=ScrollContainer.new()
		scr.position=Vector2(0,596)
		scr.size=Vector2(560,340)
		scr.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
		content.add_child(scr)
		ref.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		scr.add_child(ref)
		var solved = 0
		var lines = []
		for c in D.cases:
			if G.case_state(c.id) == "solved":
				solved += 1
				lines.append("گرێی %s: %s • %s" % [D.kn(c.seam[0]), D.motif[c.seam[1]], D.move[c.seam[2]]])
		ref.add_child(UI.label("ڕێنمای دوورینەوە (%s/١٢)" % D.kn(solved), 26, D.HONEY, true))
		var l = UI.label("\n".join(lines) if lines.size() > 0 else "هێشتا هیچ گرێیەک نەدۆزراوەتەوە.", 22,D.C_PAPER)
		l.custom_minimum_size = Vector2(530, 0)
		ref.add_child(l)
		return
	var sc = ScrollContainer.new()
	sc.position = Vector2(30, 200)
	sc.size = Vector2(660, 950)
	sc.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	add_child(sc)
	content = sc
	var list = UI.vbox(12)
	list.custom_minimum_size = Vector2(640, 0)
	sc.add_child(list)
	match tab:
		"front":
			var kinds = {"evidence": "بەڵگە", "case": "دۆسیە", "seam": "گرێ", "story": "چیرۆک", "sketch": "وێنە", "place": "شوێن", "route": "ڕێگا", "contact": "ناسیاو", "journey": "گەشت"}
			if G.s.notes.is_empty() and G.s.journal.is_empty():list.add_child(_entry("یەکەم پەڕە","گرێیەک بکەرەوە یان شوێنێک بدۆزەوە. یادداشتەکانت لێرە کۆدەبنەوە.",D.C_POME))
			for n in G.s.notes:
				list.add_child(_entry("یادداشتی ماڵ", n.t, D.C_SAGE))
			for j in G.s.journal:
				list.add_child(_entry(kinds.get(j.k, "") + (" • " + D.V[j.v].name if j.v != "" and D.V.has(j.v) else ""), j.t, D.C_THREAD if j.k in ["seam", "evidence"] else D.C_WALNUT))
			if G.s.journal.is_empty() and G.s.notes.is_empty():
				list.add_child(UI.label("دەفتەرەکەت هێشتا بەتاڵە.",26,D.C_PAPER))
		"cases":
			var stn = {"unseen": "نەبینراو", "heard": "بیستراو", "investigating": "لە لێکۆڵینەوەدا", "solved": "چارەسەرکراو"}
			for c in D.cases:
				var st = G.case_state(c.id)
				var known: bool = st != "unseen" or G.s.discovered.has(c.v)
				list.add_child(_entry("%s — %s" % [D.V[c.v].name if known else "؟", stn[st]], c.title if known else "دۆسیەیەکی نەناسراو", D.C_SAGE if st == "solved" else D.C_WALNUT))
		"stories":
			for stv in D.stories:
				var ss = G.story_state(stv.id)
				if ss == "unseen":
					continue
				var body: String = stv.hook
				if ss == "done":
					body = stv.opts[int(G.s.stories[stv.id].get("c", 0))][1]
				list.add_child(_entry("%s — %s" % [stv.title, D.V[stv.v].name], body, D.C_SAGE if ss == "done" else D.C_WALNUT))
			for j in D.journeys:
				if G.s.journeys.has(j.id):
					list.add_child(_entry("گەشت: " + j.title, j.quote, D.C_POME))
			if list.get_child_count() == 0:
				list.add_child(UI.label("هێشتا هیچ چیرۆکێکت نەبیستووە.",26,D.C_PAPER))
		"people":
			for r in D.residents:
				if G.fact("met_" + r.id):
					list.add_child(_entry("%s — %s" % [r.name, D.V[r.v].name], "%s • متمانە %s/٥" % [r.role, D.kn(G.trust(r.id))], D.C_WALNUT))
			if list.get_child_count() == 0:
				list.add_child(UI.label("هێشتا کەست نەناسیوە.",26,D.C_PAPER))

func _entry(head: String, body: String, col: Color) -> Control:
	var p = PanelContainer.new()
	p.add_theme_stylebox_override("panel", UI.box(D.C_PAPER, col, 2, 14, 12))
	var v = UI.vbox(4)
	p.add_child(v)
	v.add_child(UI.label(head, 22, col, true))
	var b = UI.label(body, 24)
	b.custom_minimum_size = Vector2(590, 0)
	v.add_child(b)
	return p

func _draw_back() -> void:
	var c = content
	c.draw_rect(Rect2(0, 0, 560, 580), Color("#f7f1e3"))
	c.draw_rect(Rect2(0, 0, 560, 580), D.C_WALNUT, false, 2)
	for k in SEG:
		var s: Array = SEG[k]
		var lit = G.case_state(k) == "solved"
		var a: Vector2 = s[0]
		var b: Vector2 = s[1]
		var n = int(a.distance_to(b) / 12.0)
		for i in n:
			if i % 2 == 0:
				c.draw_line(a.lerp(b, float(i) / n), a.lerp(b, float(i + 1) / n), D.C_THREAD if lit else Color(0.35, 0.23, 0.15, 0.18), 6 if lit else 2)
		if lit:
			c.draw_circle(a, 6, D.C_POME)
			c.draw_circle(b, 6, D.C_POME)
	if G.solved_count() >= 12:
		UI.draw_sun(c, Vector2(280, 250), 40, D.K_SUN, t * 0.2)
	c.draw_string(D.font_body, Vector2(0, 560), "هەر گوندێکی چارەسەرکراو هێڵێک زیاد دەکات.", HORIZONTAL_ALIGNMENT_CENTER, 560, 20, D.C_WALNUT)
