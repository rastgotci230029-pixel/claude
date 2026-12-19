extends Control
## Illustrated story-atlas of Greater Kurdistan: original stylized relief, four cultural regions,
## invented villages and routes. Fast travel only along routes already walked.

signal travel(vid: String, hours: int)
signal closed

var map: Control
var info: Label
var go_btn: Button
var sel = ""
var track_btn:Button
var itinerary=[]
var hours=0
const Routes=preload("res://scripts/thread.gd")
var t = 0.0
var zoom = 1.0
var pan = Vector2.ZERO
var _drag_from = null

const OX := 30.0
const OY := 28.0
const SX := 6.6
const SY := 8.35

const REGION_LABEL := {"N": Vector2(40, 20), "S": Vector2(60, 76), "E": Vector2(80, 40), "W": Vector2(20, 47)}

func _ready() -> void:
	UI.full(self)
	mouse_filter = MOUSE_FILTER_STOP
	var bg = ColorRect.new()
	bg.color = D.NIGHT
	bg.position=Vector2(-720,-640)
	bg.size=Vector2(2160,2560)
	bg.mouse_filter=Control.MOUSE_FILTER_STOP
	add_child(bg)
	map = Control.new()
	map.position = Vector2(0, 110)
	map.size = Vector2(720, 900)
	map.clip_contents = true
	map.draw.connect(_draw_map)
	map.gui_input.connect(_map_input)
	add_child(map)
	var head = UI.label("نەخشەی کوردستانی گەورە", 35, D.HONEY, true)
	head.position = Vector2(150, 24)
	head.size = Vector2(540, 60)
	add_child(head)
	var flag = Control.new()
	flag.position = Vector2(30, 30)
	flag.size = Vector2(100, 64)
	flag.draw.connect(func(): UI.draw_flag(flag, Rect2(Vector2.ZERO, Vector2(96, 62)), t * 2.0))
	flag.set_meta("anim", true)
	add_child(flag)
	var cap = UI.label("نەخشەیەکی چیرۆکیی کوردستانی گەورە، گوند و ڕێگاکان خەیاڵین.", 21, D.SILVER)
	cap.position = Vector2(20, 1012)
	cap.size = Vector2(680, 40)
	cap.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	add_child(cap)
	info = UI.label("گوندێک هەڵبژێرە بۆ دیاریکردنی ڕێگاکە.", 24,D.C_PAPER)
	info.add_theme_font_size_override("font_size",25)
	info.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	info.position = Vector2(20, 1056)
	info.size = Vector2(680, 90)
	add_child(info)
	var row = UI.hbox(6)
	row.position = Vector2(20, 1160)
	row.size = Vector2(680, 90)
	add_child(row)
	var back = UI.button("داخستن", func():
		closed.emit()
		queue_free(), false, 28)
	go_btn = UI.button("گەشتی خێرا", _go, true, 28)
	go_btn.disabled = true
	var zin = UI.button("+", func(): _zoom(1.25), false, 34)
	var zout = UI.button("-", func(): _zoom(0.8), false, 34)
	track_btn=UI.button("ڕێنما",func():
		G.s.tracking="" if sel==here() else sel
		G.settings.guide=true
		G.save_settings()
		G.save_game()
		get_tree().call_group("world","refresh_goal")
		queue_free(),true,26)
	track_btn.disabled=true
	for b in [back,track_btn,go_btn,zin,zout]:
		UI.skin(b,b==track_btn,true)
		b.add_theme_font_size_override("font_size",24 if b not in [zin,zout] else 34)
		b.size_flags_stretch_ratio=0.70 if b in [zin,zout] else (1.55 if b==go_btn else 1.15)
		b.size_flags_horizontal = SIZE_EXPAND_FILL
		row.add_child(b)
	G.pause()

func _exit_tree() -> void:
	G.unpause()

func _zoom(f: float) -> void:
	zoom = clampf(zoom * f, 1.0, 2.6)
	_clamp_pan()

func _process(delta: float) -> void:
	if not G.settings.reduced_motion:t+=delta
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
		pan+=ev.relative
		_clamp_pan()
	elif ev is InputEventMagnifyGesture:
		_zoom(ev.factor)

func _clamp_pan()->void:
	var lim=Vector2(352,440)*(zoom-1.0)
	pan=pan.clamp(-lim,lim)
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
	var start=here()
	var now=G.s.zone.to if start=="" else start
	itinerary=Routes.route(now,sel)
	hours=0
	var cursor=now
	for k in itinerary:
		hours+=int(D.route_between(cursor,k).h)
		cursor=k
	var txt=v.name+"   ·   "+D.regions[v.region]
	if hours>0:txt+="   ·   "+D.kn(hours)+" کاتژمێر"
	var rr=reachable()
	go_btn.disabled=not rr.has(sel) or sel==start
	track_btn.disabled=false
	if sel==start:
		txt+="\nتۆ لێرەیت. بۆ لابردنی ئامانج دەست لە ڕێنما بدە."
	elif not go_btn.disabled:
		txt+="\nگەشتی خێرا لە ڕێگاکانی پێشوو   ·   "+D.kn(rr[sel])+" کاتژمێر"
	elif not itinerary.is_empty():
		txt+="\nیەکەم وێستگە   ·   "+D.V[itinerary[0]].name
	else:txt+="\nسەرەتا گەشتەکەت تەواو بکە."
	info.text=txt

func _go()->void:
	var rr=reachable()
	if sel!="" and rr.has(sel) and sel!=here():
		travel.emit(sel,rr[sel])
		queue_free()

func _draw_map()->void:
	var m=map
	m.draw_texture_rect(D.tex("parchment"),Rect2(Vector2(360,450)*(1-zoom)+pan,Vector2(720,900)*zoom),false)
	for k in REGION_LABEL:
		var lp = P(REGION_LABEL[k])
		m.draw_string(D.font_head,lp-Vector2(90,0),D.regions[k],HORIZONTAL_ALIGNMENT_CENTER,180,28,Color("#4a281e91"))
	for r in D.routes:
		var a = P(Vector2(D.V[r.a].x, D.V[r.a].y))
		var b = P(Vector2(D.V[r.b].x, D.V[r.b].y))
		var walked = G.s.walked.has(r.id)
		if walked:m.draw_line(a,b,Color("#164348d9"),4,true)
		else:m.draw_dashed_line(a,b,Color("#4e3a268b"),2.0,7.0,true,true)
	var cursor=G.s.zone.to if here()=="" else here()
	for k in itinerary:
		var a=P(Vector2(D.V[cursor].x,D.V[cursor].y))
		var b=P(Vector2(D.V[k].x,D.V[k].y))
		m.draw_line(a,b,Color("#a3421d"),6,true)
		m.draw_dashed_line(a,b,Color("#ffe4a5"),2,6,true,true)
		cursor=k
	for v in D.villages:
		var p=P(Vector2(v.x,v.y))
		var visited=G.s.discovered.has(v.id)
		var c=D.case_of(v.id)
		var solved=not c.is_empty() and G.case_state(c.id)=="solved"
		var rad=13.0 if v.core else 9.0
		UI.gem(m,p,rad+3,D.NIGHT,Color("#ffebbd"))
		UI.gem(m,p,rad-3,D.C_THREAD if visited else Color("#f4e8c9"),D.NIGHT)
		if solved:UI.draw_pole_flag(m,p-Vector2(0,5),48,t*2+v.x)
		if sel==v.id or G.s.tracking==v.id:m.draw_arc(p,22.0+sin(t*3)*2,0,TAU,42,D.C_POME,3,true)
		if visited or sel==v.id or zoom>1.46:
			var wid=clampf(D.font_head.get_string_size(v.name,HORIZONTAL_ALIGNMENT_CENTER,-1,20).x+18,60,155)
			var off=Vector2(-wid*0.5,19)
			m.draw_style_box(UI.box(Color("#0e2a2de9"),D.HONEY,1,8,0),Rect2(p+off,Vector2(wid,35)))
			m.draw_string(D.font_head,p+off+Vector2(0,24),v.name,HORIZONTAL_ALIGNMENT_CENTER,wid,20,D.C_PAPER)
	var h=here()
	if h!="":UI.draw_knot(m,P(Vector2(D.V[h].x,D.V[h].y)),Vector2(0,-1),1.0,0.82)
