extends Node
## Director: title, new game, the walkable world, HUD, interactions, menus, finale and credits.

const World := preload("res://scripts/world.gd")
const Dialogue := preload("res://scripts/dialogue.gd")
const Puzzle := preload("res://scripts/puzzle.gd")
const Atlas := preload("res://scripts/atlas.gd")
const Hud := preload("res://scripts/hud.gd")
const Title := preload("res://scripts/title.gd")
const Credits := preload("res://scripts/credits.gd")

var ui: CanvasLayer
var root: Control
var screen: Control
var world: Node2D
var tint: CanvasModulate
var hud: Control
var dlg: Control
var overlay_layer: Control
var toast_box: VBoxContainer
var weather_fx: Control
var _after_dialog: Array = []
var camp=preload("res://scripts/camp.gd").new()

func _ready() -> void:
	get_tree().root.theme = UI.build_theme()
	camp.main=self
	add_child(camp)
	ui = CanvasLayer.new()
	ui.layer = 10
	add_child(ui)
	root = Control.new()
	UI.full(root)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.theme = UI.theme
	ui.add_child(root)
	_center()
	get_viewport().size_changed.connect(_center)
	G.toast.connect(toast)
	G.note_added.connect(_on_note)
	show_title()
	if not OS.has_feature("editor"):
		return
	if "--film" in OS.get_cmdline_user_args():
		var clip=load("res://tools/film.gd").new()
		add_child(clip)
		clip.run(self)
	if "--journey-test" in OS.get_cmdline_user_args():
		var suite=load("res://tools/journey.gd").new()
		add_child(suite)
		suite.run(self)
	if "--shots" in OS.get_cmdline_user_args():
		var sh = load("res://tools/shots.gd").new()
		add_child(sh)
		sh.run(self)
	if "--dbg" in OS.get_cmdline_user_args():
		var dg = load("res://tools/dbg.gd").new()
		add_child(dg)
		dg.run(self)
	if "--smoke" in OS.get_cmdline_user_args():
		var sm = load("res://tools/smoke.gd").new()
		add_child(sm)
		sm.run(self)

# ================================================================ screens
func _center()->void:
	root.position=((get_viewport().get_visible_rect().size-Vector2(720,1280))/2.0).round()

func _clear_screen() -> void:
	if screen and is_instance_valid(screen):
		screen.queue_free()
	screen = null

func show_title() -> void:
	G.playing=false
	_after_dialog.clear()
	_teardown_world()
	_clear_screen()
	var tt = Title.new()
	tt.main = self
	screen = tt
	root.add_child(tt)

func _teardown_world() -> void:
	if is_instance_valid(toast_box):
		toast_box.queue_free()
		toast_box=null
	if world:
		world.queue_free()
		world = null
	if tint:
		tint.queue_free()
		tint = null
	if hud:
		hud.queue_free()
		hud = null
	if dlg:
		dlg.queue_free()
		dlg = null
	if overlay_layer:
		overlay_layer.queue_free()
		overlay_layer = null
	if weather_fx:
		weather_fx.queue_free()
		weather_fx = null

func continue_game() -> void:
	if G.load_game():
		start_world()

func start_new(name: String, gender: String) -> void:
	G.new_game(name, gender)
	start_world()

func start_world() -> void:
	_clear_screen()
	get_tree().root.theme = UI.build_theme()
	root.theme = UI.theme
	tint = CanvasModulate.new()
	add_child(tint)
	world = World.new()
	add_child(world)
	world.interacted.connect(_interact)
	world.near_changed.connect(func(o): if hud: hud.set_near(o))
	world.trail_progress.connect(func(f): if hud: hud.set_trail(f))
	weather_fx = preload("res://scripts/weather.gd").new()
	root.add_child(weather_fx)
	hud = Hud.new()
	hud.main = self
	root.add_child(hud)
	overlay_layer = Control.new()
	UI.full(overlay_layer)
	overlay_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(overlay_layer)
	dlg = Dialogue.new()
	root.add_child(dlg)
	dlg.finished.connect(_drain_after)
	toast_box = UI.vbox(8)
	toast_box.position = Vector2(40, 247)
	toast_box.size = Vector2(640, 10)
	toast_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(toast_box)
	world.reload_zone()
	_update_tint()
	Snd.ambience(true)
	if not G.fact("intro_seen"):
		G.set_fact("intro_seen")
		after(func(): say([N("هەموو بەیانییەک خۆر لە پەنجەرەکەوە دەکەوێتە سەر ئەستێرەی ناوەڕاستی بەڕەکە. ئەمڕۆ تیشکەکە کەوتووەتە سەر تەختەی ڕووت.")]))

func _process(_d: float) -> void:
	if world and tint:
		_update_tint()
		if toast_box:toast_box.visible=not dlg.active and (overlay_layer.get_child_count()==0 or overlay_layer.get_child(-1).has_meta("close"))

func _update_tint() -> void:
	var dl = G.daylight()
	var night = Color(0.42, 0.48, 0.7)
	var dusk = Color(1.0, 0.86, 0.72)
	var c = night.lerp(dusk, clampf(dl * 2.0, 0, 1)).lerp(Color.WHITE, clampf(dl * 2.0 - 1.0, 0, 1))
	if world.zone.get("kind", "") == "interior":
		c = c.lerp(Color(1, 0.93, 0.82), 0.6)
	if G.weather() == "rain":
		c = c.darkened(0.12)
	tint.color = c

# ================================================================ helpers
func after(cb: Callable) -> void:
	if dlg and dlg.active:
		_after_dialog.append(cb)
	else:
		cb.call_deferred()

func _drain_after() -> void:
	var cbs = _after_dialog.duplicate()
	_after_dialog.clear()
	for cb in cbs:
		cb.call()

func say(lines: Array, done := Callable()) -> void:
	if dlg.active:
		for l in lines:
			dlg.queue.append(l)
		if done.is_valid():
			_after_dialog.append(done)
		return
	dlg.run(lines, done)

func N(t: String) -> Dictionary:
	return {"s": "", "t": t}

func ME(t: String) -> Dictionary:
	return {"s": G.s.name, "p": G.player_portrait(), "t": t}

func R(rid: String, t: String) -> Dictionary:
	var r: Dictionary = D.RES[rid]
	var p = r.portrait
	return {"s": r.name, "p": p if p != null else "", "t": t, "emblem": p == null, "look": preload("res://scripts/people.gd").look_for(r)}

func SP(name: String, t: String) -> Dictionary:
	for r in D.residents:
		if r.name==name:return R(r.id,t)
	return {"s": name, "p": "", "t": t, "emblem": false}

func choice(prompt: String, opts: Array) -> Dictionary:
	return {"choices": opts, "prompt": prompt}

func toast(t: String) -> void:
	if not toast_box:
		return
	for old in toast_box.get_children():
		if old.get_meta("msg","")==t:return
	if toast_box.get_child_count()>=2:toast_box.get_child(0).queue_free()
	var p = PanelContainer.new()
	p.set_meta("msg",t)
	p.add_theme_stylebox_override("panel", UI.box(Color("#0c2229f9"), D.HONEY, 1, 14, 11))
	var l = UI.label(t, 26, D.C_PAPER)
	l.custom_minimum_size = Vector2(600, 0)
	p.add_child(l)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	toast_box.add_child(p)
	var tw = p.create_tween()
	tw.tween_interval(3.2)
	tw.tween_property(p, "modulate:a", 0.0, 0.6)
	tw.tween_callback(p.queue_free)

func _on_note(t: String) -> void:
	Snd.play("page")
	toast("نامەیەکت لە ماڵەوە بۆ هاتووە. دەفتەرەکەت بکەرەوە.")
	

## Generic modal sheet: buttons = [[label, callable], ...]
func sheet(title:String,body:String,buttons:Array,extra:Control=null)->Control:
	var m=Control.new()
	UI.full(m)
	m.mouse_filter=Control.MOUSE_FILTER_STOP
	var dim=ColorRect.new()
	dim.color=Color("#011214af")
	dim.position=Vector2(-600,-510)
	dim.size=Vector2(1920,2300)
	m.add_child(dim)
	var p=PanelContainer.new()
	p.position=Vector2(22,66)
	p.custom_minimum_size=Vector2(676,0)
	p.add_theme_stylebox_override("panel",UI.box(Color("#f6efdf"),Color("#debc86"),1,24,21))
	m.add_child(p)
	var scroll=ScrollContainer.new()
	scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	scroll.follow_focus=true
	p.add_child(scroll)
	var v=UI.vbox(13)
	v.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	scroll.add_child(v)
	v.add_child(UI.label(title,36,D.C_POME,true))
	if body!="":v.add_child(UI.label(body,27))
	if extra:v.add_child(extra)
	var close=func():
		if is_instance_valid(m) and not m.is_queued_for_deletion():
			G.unpause()
			m.queue_free()
	m.set_meta("close",close)
	for bt in buttons:
		var cb:Callable=bt[1]
		var btn=UI.button(bt[0],func():
			if m.is_queued_for_deletion():return
			close.call()
			cb.call(),bt.size()>2 and bt[2],28)
		btn.disabled=bt.size()>3 and bt[3]
		v.add_child(btn)
	if is_instance_valid(overlay_layer):overlay_layer.add_child(m)
	else:root.add_child(m)
	G.pause()
	var layout=func():
		if not is_instance_valid(v) or not is_instance_valid(scroll):return
		var h=clampf(v.get_combined_minimum_size().y+3,120,1116)
		scroll.custom_minimum_size.y=h
		p.position.y=maxf(48,1280-43-h-45)
	v.minimum_size_changed.connect(layout)
	layout.call()
	layout.call_deferred()
	if not G.settings.reduced_motion:
		m.modulate.a=0.3
		m.create_tween().tween_property(m,"modulate:a",1.0,0.17)
	return m

func _notification(what:int)->void:
	if what==NOTIFICATION_WM_GO_BACK_REQUEST:_back()

func _unhandled_key_input(ev:InputEvent)->void:
	if ev is InputEventKey and ev.pressed and ev.keycode==KEY_ESCAPE:_back()

func _back()->void:
	var parent=overlay_layer if is_instance_valid(overlay_layer) else root
	if not parent:return
	if parent.get_child_count()>0:
		var last=parent.get_child(-1)
		if last.has_meta("close"):
			last.get_meta("close").call()
			return
		if parent==overlay_layer:
			if last.has_signal("done") and not last.has_method("_close"):return
			if last.has_method("_close"):
				last._close()
				return
			last.queue_free()
			return
	if world:
		if dlg.active:
			if dlg.next_btn.visible:dlg._advance()
			return
		open_menu()
	elif screen and screen.page=="new":screen.back()
	elif not OS.has_feature("web"):get_tree().quit()

func open_puzzle(kind: String, title: String, help: String, on_ok: Callable) -> void:
	var pz = Puzzle.new()
	pz.setup(kind, title, help)
	pz.solved.connect(on_ok)
	overlay_layer.add_child(pz)

func vid() -> String:
	return world.zone.get("id", "V01")

# ================================================================ zone travel
func go_zone(z: Dictionary, at := Vector2i(-1, -1), arrive_from := "") -> void:
	if dlg:
		dlg.cancel()
	world.load_zone(z, at, arrive_from)
	if z.kind == "village":
		var first: bool = not G.s.discovered.has(z.id)
		G.s.discovered[z.id] = true
		G.s.last_safe = {"v": z.id, "sub": "", "pos": G.s.pos}
		hud.banner(D.V[z.id].name, D.regions[D.V[z.id].region])
		if first:
			G.add_journal("place", "گەیشتیتە %s." % D.V[z.id].name, z.id)
			if G.fact("rose")=="table" and G.give("bread"):toast("نانێک لە سفرەی ڕۆژەوە بۆ تۆ.")
		_on_enter_village(z.id)
	hud.set_trail(-1.0 if z.kind != "trail" else 0.0)
	Snd.play("door")
	Snd.sync()
	G.save_game()

func _on_enter_village(v: String) -> void:
	for tale in D.stories:
		if tale.echo!=v or G.story_state(tale.id)!="done" or G.s.echoes.has(tale.id):continue
		var opt=int(G.s.stories[tale.id].get("c",0))
		var out=tale.opts[opt][1]
		if opt==0:
			if not G.give("bread"):G.earn(3)
		else:
			G.earn(4)
		G.s.echoes[tale.id]=opt
		G.add_journal("journey","لە "+D.V[v].name+" بیرت دەکەنەوە. "+out,v)
		toast("دەنگوباسی "+tale.title+" تا ئێرە هاتووە. "+("دیاریی ڕێگا وەرگیرا." if opt==0 else "٤ پارەت وەرگرت."))
	if v == "V01" and G.case_state("M01") == "solved" and not G.fact("seen_fountain_change"):
		G.set_fact("seen_fountain_change")
		toast("کانییەکە دەڕژێت. منداڵان بەلەمی تویکڵە گوێز دەخەنە سەر ئاو.")
	if G.fact("ending") != null and v == "V01" and not G.fact("guest_after_credits"):
		G.set_fact("guest_after_credits")
		toast("میوانێک لە بەردەم دەرگا شینەکە پرسیاری نەخشەکە دەکات.")

func _leave_interior(o: Dictionary) -> void:
	var v = vid()
	var sub: String = world.zone.sub
	if sub == "home" and not G.fact("left_home"):
		G.set_fact("left_home")
		call_deferred("_grant_start_gear")
	var z = {"kind": "village", "id": v, "sub": ""}
	# find the door for this sub in the village and spawn at its front cell
	world.load_zone(z)
	var at = Vector2i(-1, -1)
	for d in world.objs:
		if d.type == "door" and d.get("sub", "") == sub:
			at = d.icell
	go_zone(z, at)

func _grant_start_gear() -> void:
	var got = []
	if G.s.coins < 12:
		G.earn(12 - G.s.coins)
		got.append("١٢ پارە")
	var nb = 2 - G.count("bread")
	if nb > 0:
		G.give("bread", nb)
		got.append("دوو نان")
	if not G.has("waterskin"):
		G.give("waterskin")
		got.append("مەشکەی ئاو")
	G.s.water = G.water_cap()
	if not G.has("journal"):
		G.give("journal")
		got.append("دەفتەری گەشت")
	G.save_game()
	say([R("V01_2", "{player_name}، بێ نان و ئاو مەڕۆ. ئەمانە بۆ ڕێگا."), N("وەرتگرت: " + "، ".join(got) + ".")])

func _exit_gate(o: Dictionary) -> void:
	if world.zone.kind == "trail":
		var to: String = o.to
		if o.get("trail_end", "") == "to":
			G.s.walked[world.zone.route] = true
			G.add_journal("route", "ڕێگای %s بۆ %s ڕۆیشتیت." % [D.V[world.zone.from].name, D.V[to].name])
		go_zone({"kind": "village", "id": to, "sub": ""}, Vector2i(-1, -1), world.zone.from if o.get("trail_end", "") == "to" else world.zone.to)
		return
	var r: Dictionary = D.route_between(vid(), o.to)
	var desc = "نزیکەی %s کاتژمێر ڕێ." % D.kn(r.h)
	if r.cold:
		desc += " سەرما: پێویستت بە کەپەنەک دەبێت."
	if r.exposed:
		desc += " ڕێگایەکی کراوە و ماندووکەرە."
	if G.weather() != "clear":
		desc += " ئاگاداری: " + G.weather_text() + "."
	if G.is_night():
		desc += " شەوە؛ دەتوانیت لێرە بخەویت و بەیانی بڕۆیت."
	var walked: bool = G.s.walked.has(r.id)
	var btns = [["بە پێ بڕۆ", func():
		go_zone({"kind": "trail", "id": r.id, "route": r.id, "from": vid(), "to": o.to, "dir": 1})
		, true]]
	btns.append(["گەشتی خێرا (%s کاتژمێر)" % D.kn(r.h), func():
		_fast_travel(o.to, int(r.h), r.exposed, r.cold), false, not walked])
	btns.append(["لێرە بمێنەوە", func(): pass])
	sheet("ڕێگای " + D.V[o.to].name, desc + ("" if walked else "\nگەشتی خێرا دوای ئەوەی جارێک بە پێ ڕۆیشتیت دەکرێتەوە."), btns)

func _fast_travel(to: String, hours: int, exposed := false, cold := false) -> void:
	var from=vid()
	if from==to:return
	var n=G.rescues
	var seq=preload("res://scripts/thread.gd").route(from,to,true)
	if seq.is_empty():return
	var previous=from
	for next in seq:
		var road=D.route_between(previous,next)
		G.advance(int(road.h)*60,road.exposed,road.cold)
		if G.rescues!=n:return
		previous=next
	go_zone({"kind": "village", "id": to, "sub": ""}, Vector2i(-1, -1), from if D.route_between(from, to).size() > 0 else "")

func open_atlas() -> void:
	var a = Atlas.new()
	a.travel.connect(func(v, h): _fast_travel(v, h))
	overlay_layer.add_child(a)

# ================================================================ interaction dispatch
func _interact(o: Dictionary) -> void:
	if dlg.active:return
	if camp.match_letter(o):
		camp.read_letter(camp.discovered())
		return
	match o.type:
		"door": _door(o)
		"leave": _leave_interior(o)
		"exit": _exit_gate(o)
		"res": _talk(o)
		"pick": _pick(o)
		"hot":
			if o.has("case"):
				_case_hot(o)
			else:
				_story_hot(o)
		"mark": _mark(o)
		"spring": _spring(o)
		"flag": say([N("ئاڵای کوردستان: سوور، سپی، سەوز و خۆرێکی زێڕین بە بیست و یەک تیشک. با دەیجووڵێنێت.")])
		"bed": _sleep_sheet(o)
		"chest": _chest()
		"window": _window()
		"mirror": _mirror()
		"granny": _home_family()
		"kitchen": open_craft()
		"kilim": _kilim()
		"hook": _letters()
		"hearth": open_craft()
		"table": _supper(o)
		"satchel": _satchel()
		"rest": _rest(o)

func _door(o: Dictionary) -> void:
	var sub: String = o.sub
	if sub == "wayhouse" or sub == "home":
		go_zone({"kind": "interior", "id": vid(), "sub": sub})
		return
	var h = G.hour()
	var owner = world._home_owner(vid(), o.home)
	if (h < 6.0 or h >= 22.0):
		var rid = _rid_by_name(vid(), owner)
		if rid != "" and G.trust(rid) >= 3:
			say([N("لە دەرگا دەدەیت. %s بە نیوەخەوی دەرگاکە دەکاتەوە: «وەرە ژوورەوە، جێگات بۆ ڕادەخەم.»" % owner)], func(): go_zone({"kind": "interior", "id": vid(), "sub": sub}))
		else:
			say([N("ماڵەکە تاریکە و هەموو نووستوون. نامەیەکی بچووک بە دەرگاکەوە دەنووسێنیت. دەتوانیت لە ماڵی ڕێبواران یان شوێنی حەوانەوە بخەویت، یان چاوەڕێی بەیانی بکەیت."),
				choice("چی دەکەیت؟", [["لە دەرگا بدە، بە ئارامی", func():
					dlg.push_front([N("%s دەرگاکە دەکاتەوە: «شەوە، بەڵام بێ جێگا نامێنیت. لەسەر دۆشەکی میوان بخەوە.»" % owner)])
					after(func(): go_zone({"kind": "interior", "id": vid(), "sub": sub})), false], ["بڕۆ", func(): pass, false]])])
		return
	go_zone({"kind": "interior", "id": vid(), "sub": sub})

func _rid_by_name(v: String, nm: String) -> String:
	var r = D.res_by_name(v, nm)
	return r.get("id", "")

func _pick(o: Dictionary) -> void:
	var k: String = o.item
	if not G.give(k, 1, o.uid):
		return
	world.remove_obj(o)
	Snd.play("pick")
	var it = D.item(k)
	if o.has("case"):
		var c: Dictionary = D.CASE[o.case]
		G.set_case(c.id, "investigating")
		G.add_journal("evidence", c.keyText, vid())
		say([N(c.keyText), N("هەڵتگرت: " + it.name + ".")])
	else:
		toast("هەڵتگرت: %s" % it.name)
	G.save_game()

func _spring(_o: Dictionary) -> void:
	if vid() == "V01" and G.case_state("M01") != "solved":
		G.s.needs.water = min(100.0, G.s.needs.water + 25.0)
		G.changed.emit()
		Snd.play("water")
		say([N("کانییەکە تەنها دڵۆپ دڵۆپ دێت. قومێکت خواردەوە، بەڵام بەس نییە بۆ پڕکردنی مەشکەکە و نانەواخانەکەش وشکە.")])
		return
	G.refill()
	Snd.play("water")
	toast("ئاوت خواردەوە و مەشکەکەت پڕ کرد.")

func _mark(o: Dictionary) -> void:
	var v = vid()
	var nm: String = o.label
	var extra = []
	if D.inns.has(v) and o.get("idx", -1) == 1:
		_inn(v)
		return
	if D.camps.has(v) and o.get("idx", -1) == 1:
		_rest({"label": D.camps[v], "camp": true})
		return
	if o.sprite in ["oak_spring", "watermill", "frozen_pool", "waterfall"]:
		extra.append(["ئاو بخۆرەوە", func(): _spring(o), false])
	var obs = _landmark_observation(o.sprite)
	var key = "obs_%s_%s" % [v, o.sprite]
	var lines = [N("%s — %s" % [nm, obs])]
	if not G.fact(key):
		G.set_fact(key)
		G.add_journal("sketch", "%s لە %s: %s" % [nm, D.V[v].name, obs], v)
	if extra.size() > 0:
		lines.append(choice("", extra + [["تەنها سەیر بکە", func(): pass, false]]))
	say(lines)

func _landmark_observation(sp: String) -> String:
	var t = {
		"oak_spring": "ئاوی سارد لە ژێر بەڕووە کۆنەکەوە دێت. بەردەکانی دەورووبەری بە دەستی خەڵک لووس بوون.",
		"bread_cellar": "بۆنی نانی گەرم. لەسەر دیوارەکە نیشانەی مانگێکی بچووک بە خەڵووز کێشراوە.",
		"pomegranate_terrace": "هەنارەکان لە ڕیزی پلەپلەدا. دەزوویەکی سوور بە لقێکەوە بەستراوە.",
		"dye_court": "مەنجەڵی ڕەنگ: سوور، زەرد و شین. دەزووی تەڕ ڕەنگی تۆختر دەردەخات تا وشک دەبێتەوە.",
		"sheepfold": "مەڕەکان لە ناو پەرژینەکەدان. زەنگۆڵەیەکی بێدەنگ بە دارێکەوە هەڵواسراوە.",
		"dairy": "ماست لە گۆزەی گڵیندا دەمەیێت. سەر هەر گۆزەیەک نیشانەیەکی خێزانی هەیە.",
		"roof_court": "سەربانەکان وەک پلەکانە بە یەکەوە لکاون. دەتوانیت لە سەربانێکەوە بچیتە سەر سەربانێکی تر.",
		"arch_bridge": "پردی کەوانەیی بەرد. ناوی کۆنی دروستکەرەکانی لە ژێرەوە هەڵکۆڵراوە.",
		"drum_circle": "بازنەی دەفژەنان. دەفێکی کۆن کە یەک لێدانی کەمە، هێشتا لێرە هەڵواسراوە.",
		"caravan_court": "حەوشەی کاروان. ئەڵقەی ئاسن بۆ بەستنی وڵاخ لە دیوارەکەدا.",
		"snow_hut": "کوخێکی بەفرین. ئاگرێکی بچووک لە ناوەوە دەسووتێت.",
		"klash_shop": "کڵاش لە ڕیزدا. هەر جووتێک بە دەزوویەکی جیاواز دوورراوە.",
		"windmill": "پەڕەکانی ئاش بە با دەسووڕێنەوە و سێبەرەکەیان بەسەر ڕێگاکەدا ڕادەکات.",
		"seed_granary": "کەندووی تۆو. هەر کیسەیەک بە ناوی خێزانێک نیشانە کراوە.",
		"pottery_kiln": "کوورەی گۆزە. گۆزەیەکی شکاو لە لاوە دانراوە؛ قوڕەکەی هێشتا گەرمە.",
		"boat_landing": "بەلەمە دارینەکان. یەکێکیان دوو ناوی لەسەر نووسراوە.",
		"reed_marsh": "قامیشەڵان. با لە ناو قامیشەکاندا وەک شمشاڵ دەژەنێت.",
		"apple_grove": "باخی سێو. بۆنی مێخەک لە دارێکی کۆنەوە دێت.",
		"spice_stall": "دووکانی بەهارات: مێخەک، دارچین، سماق.",
		"archive": "ئەرشیفی چنراو. پارچە بەڕەی کۆن بە ژمارە نیشانە کراون.",
		"echo_gorge": "دەربەندی دەنگدانەوە. هەر دەنگێک دوو جار دەگەڕێتەوە.",
		"watermill": "ئاشی ئاو. چەرخەکەی بە هێواشی دەسووڕێتەوە.",
		"walnut_tree": "دار گوێزێکی پیر. منداڵان تویکڵی گوێز بۆ بەلەم کۆ دەکەنەوە.",
		"apiary": "کەندووی هەنگ. دەنگی هەنگ وەک ئاوازێکی نزم.",
		"wildflowers": "گوڵی کێوی. ڕەنگی سوور و زەرد وەک ئاڵایەکی سروشتی.",
		"cave": "ئەشکەوت. بایەکی سارد لە قووڵاییەوە دێت.",
		"oak_camp": "شوێنی حەوانەوە لە ژێر بەڕوودا. خەڵووزی ئاگری دوێنێ هێشتا گەرمە.",
		"rope_bridge": "پردی گوریس بەسەر دەربەندێکی قووڵدا. گرێیەکی تازە لە ناوەڕاستیدایە.",
		"waterfall": "تاڤگە. تەمی ئاوەکە لەژێر خۆردا کەوانەی ڕەنگاوڕەنگ دروست دەکات.",
		"star_ruin": "کەلاوەی ئەستێرە. بەردەکان بە شێوەی ئەستێرەیەکی کۆن ڕیز کراون.",
		"watchtower": "بورجی چاودێری. لە سەرەوە هەموو دۆڵەکە دیارە.",
		"frozen_pool": "گۆمێکی بەستوو. لە ژێر سەهۆڵەکەدا ئاو هێشتا دەجووڵێت.",
		"pass_inn": "میوانخانەی دەربەند. چرایەکی هەمیشە داگیرساو لە پەنجەرەکەدایە.",
		"olive_press": "گوشەری زەیتوون. بۆنی زەیتی تازە.",
		"grape_terrace": "ڕەزی ترێ. هێشووەکان لە ژێر گەڵادا شاردراونەتەوە.",
		"copper_bazaar": "بازاڕی مسگەران. دەنگی چەکوش وەک دەف.",
		"crossroads": "چوارڕێیان. نیشانەکان بە کوردی ناوی چوار گوند دەڵێن.",
		"lake_islet": "دوورگەیەکی بچووک لە ناو گۆمەکەدا.",
		"secret_garden": "باخچەیەکی نهێنی لە پشت دیوارێکی کۆن.",
		"herb_dryer": "گیای وشککراوە: پونگ، ڕێحان، بەیبوون.",
		"chest_room": "ژووری سندووق. سندووقێک دوو بنی هەیە.",
		"black_tent": "ڕەشماڵ. چای لەسەر ئاگرە و فەرشێکی ڕەنگاوڕەنگ ڕاخراوە.",
		"crossroads_small": "نیشانەی ڕێگا.",
	}
	return t.get(sp, "شوێنێکی ئارام.")

# ================================================================ residents
func _talk(o: Dictionary) -> void:
	var rid: String = o.rid
	var r: Dictionary = D.RES[rid]
	if o.get("sleep", false):
		say([N("%s نووستووە. نامەیەکی بچووک لە لای دادەنێیت: «بەیانی دێمەوە.»" % r.name)])
		return
	var first = not G.fact("met_" + rid)
	var lines = []
	if first:
		G.set_fact("met_" + rid)
		G.add_journal("contact", "%s — %s، %s." % [r.name, r.role, D.V[r.v].name], r.v)
		lines.append(R(rid, "سڵاو {player_name}. من %sم، %s. بە خێر بێیت بۆ %s." % [r.name, r.role, D.V[r.v].name]))
	else:
		lines.append(R(rid, _greeting(r)))
	lines.append(_talk_menu(rid))
	say(lines)

func _greeting(r: Dictionary) -> String:
	var h = G.hour()
	var w = G.weather()
	if w == "rain":
		return "باران دەبارێت، {player_name}. وەرە ژێر سێبەرەکە."
	if w == "snow":
		return "بەفرە! کڵاشەکانت وشک بهێڵەرەوە."
	if h < 10:
		return "بەیانیت باش، {player_name}."
	if h < 17:
		return "ڕۆژت باش. چی تازە هەیە؟"
	return "ئێوارەت باش. شەو نزیکە."

func _talk_menu(rid: String) -> Dictionary:
	var r: Dictionary = D.RES[rid]
	var v: String = r.v
	var opts = []
	var c = D.case_of(v)
	if not c.is_empty() and c.who == rid:
		opts.append(["دەربارەی " + c.title, func(): _case_talk(c, rid)])
	for stv in D.stories_of(v):
		if stv.who == r.name and G.story_state(stv.id) == "unseen":
			opts.append(["چی ڕوویداوە؟", func():
				G.set_story(stv.id, "heard")
				G.add_journal("story", stv.hook, v)
				dlg.push_front([R(rid, stv.hook), N("سەیری «%s» بکە لە نزیک ئێرە." % stv.hot)])])
	# echoes of stories from elsewhere
	for stv in D.stories:
		if stv.echo == v and G.story_state(stv.id) == "done" and not G.fact("echo_" + stv.id) and r.n <= 2:
			var outc: String = stv.opts[int(G.s.stories[stv.id].get("c", 0))][1]
			opts.append(["دەنگوباس", func():
				G.set_fact("echo_" + stv.id)
				dlg.push_front([R(rid, "بیستمان چی کرد لە %s. %s" % [D.V[stv.v].name, outc])])])
	if G.fact("delivery") != null and G.fact("delivery").to == v:
		opts.append(["پاکەتێکم بۆ هێنایت", func(): _deliver(rid)])
	opts.append(["ژیانت چۆنە؟", func(): _personal(rid)])
	var sh: Array = D.shops.get(v, [])
	if sh.size() > 0 and int(sh[0]) == int(r.n):
		opts.append(["چی دەفرۆشیت؟", func(): after(func(): _shop(v, rid))])
	opts.append(["کارێکت هەیە بۆم؟", func(): _job(rid)])
	if G.trust(rid) >= 3 and r.v != "V01":
		opts.append(["دەتوانم ئەمشەو لێرە بمێنمەوە؟", func():
			dlg.push_front([R(rid, "بێگومان. دۆشەکی میوان لە ماڵەکەمانە؛ هەر کات ویستت وەرە.")])
			G.set_fact("guest_" + v, true)])
	opts.append(["خوات لەگەڵ", func(): pass, false])
	return choice("", opts)

func _personal(rid: String) -> void:
	var r: Dictionary = D.RES[rid]
	var tr = G.trust(rid)
	var lines = []
	var details = [
		"هەموو ڕۆژێک پێش خۆرهەڵاتن کار دەست پێ دەکەم. ئەمە کاری %s ـە." % r.role,
		"شتێکی خۆشەویستم هەیە کە لە دایکمەوە بۆم ماوەتەوە؛ هەرگیز نایفرۆشم.",
		"جاران لەگەڵ کاروانەکان دەڕۆیشتم. ڕێگاکان ئێستاش لە خەومدا دەبینم.",
		"ئەگەر ڕۆژێک یارمەتیت ویست، دەزانیت لە کوێ دەمدۆزیتەوە.",
		"دەتوانین پێکەوە کارێکی گەورە بکەین. ئێستا متمانەم پێتە.",
	]
	lines.append(R(rid, details[clampi(tr, 0, 4)]))
	if G.add_trust(rid, "listened"):
		lines.append(N("%s دڵخۆشە کە گوێت لێ گرت. (متمانە: %s/٥)" % [r.name, D.kn(G.trust(rid))]))
	dlg.push_front(lines)

# ================================================================ cases
func _case_talk(c: Dictionary, rid: String) -> void:
	var st = G.case_state(c.id)
	if st == "unseen":
		G.set_case(c.id, "heard")
		G.add_journal("case", "%s: %s" % [c.title, c.intro[1]], c.v)
		dlg.push_front([R(rid, c.intro[0]), N(c.intro[1])])
	elif st == "solved":
		dlg.push_front([R(rid, "سوپاس {player_name}. " + c.change)])
	else:
		var hint = "هێشتا %s نەدۆزیوەتەوە." % D.item(c.key).name if not G.has(c.key) else "ئێستا بڕۆ بۆ «%s»." % c.hot
		dlg.push_front([R(rid, c.intro[0]), N(hint)])

func _case_hot(o: Dictionary) -> void:
	var c: Dictionary = D.CASE[o.case]
	if G.case_state(c.id) == "solved":
		say([N(c.change)])
		return
	if not G.has(c.key):
		if G.case_state(c.id) == "unseen":
			G.set_case(c.id, "heard")
		say([N("«%s». شتێک کەمە: پێش ئەوەی دەستی لێ بدەیت، %s لەم دەوروبەرە بدۆزەوە." % [c.hot, D.item(c.key).name])])
		return
	var helps = {
		"spouts": "سێ لوولە، هەر یەکێک ئەڵقەی جیاوازی هەیە. بە ڕیز بیانکەرەوە بۆ ئەوەی ئاو بگاتە نانەواخانە.",
		"columns": "دەزووە سوورەکان لە ستوونەکاندا تێکچوون. دوو ستوون هەڵبژێرە بۆ گۆڕینەوەیان تا لە کورتەوە بۆ درێژ ڕیز دەبن.",
		"herd": "بەرخەکە بگەڕێنەوە بۆ پەرژین. ئاراستەیەک هەڵبژێرە؛ نیشانەی زەنگۆڵەکە تا بەردێک دەخلیسکێت.",
		"beams": "دارەکانی سەربان ڕێک بکە. هەر دارێک دراوسێکانیشی دەجووڵێنێت.",
		"rhythm": "گوێ لە ئاوازی دەفەکە بگرە، پاشان دووبارەی بکەرەوە بێ لێدانی کەم.",
		"soles": "کام کڵاش ئەو شوێنپێیەی سێیەمی لە بەفردا جێهێشتووە؟",
		"balance": "دەست لە ژمارەکان بدە بۆ گواستنەوە بۆ ڕاست، چەپ یان خوارەوە. هەردوو لا یەکسان بکە.",
		"seating": "قاپە زیادەکە بۆ کێ بوو؟ میوانەکان بە پێی مەرجەکان دابنێ. دوو کورسی هەڵبژێرە بۆ گۆڕینەوە.",
		"reflect": "ئاوێنەکان بسووڕێنە تا تیشکی فانۆس بگاتە مانگی ناو ئاو.",
		"pegs": "چوار سنگ بچەقێنە بۆ نەمامی سێو، بێ ئەوەی هیچ دووانێک سێبەر بخەنە سەر یەکتر.",
		"knot": "پارچەکان بسووڕێنە تا دەزووەکە لە لایەکەوە بۆ لایەکەی تر بڕوات.",
		"echo": "بەردەکان دەنگ دەدەنەوە. گوێ بگرە، پاشان دەنگدانەوەکە بە پێچەوانە لێ بدە.",
	}
	open_puzzle(c.puzzle, c.title, helps.get(c.puzzle, ""), func(): _case_solved(c))

func _case_solved(c: Dictionary) -> void:
	G.set_case(c.id, "solved")
	var pos: int = int(c.seam[0])
	var mot: String = D.motif[c.seam[1]]
	var mv: String = D.move[c.seam[2]]
	G.add_journal("seam", "گرێی %s: %s • %s. %s" % [D.kn(pos), mot, mv, c.obs], c.v)
	G.add_trust(c.who, "case")
	G.save_game()
	world.reload_zone()
	say([N(c.solved), N(c.obs), N("لە پشتی دەفتەرەکەت هێڵێکی تازە زیاد بوو: گرێی %s — %s، جووڵە: %s." % [D.kn(pos), mot, mv])])
	if G.solved_count() == 12:
		after(func(): toast("هەر دوازدە گرێکە ئامادەن. ڕێگا بۆ ماڵی دوو دەرگا کراوەیە."))

# ================================================================ stories & journeys
func _story_hot(o: Dictionary) -> void:
	var stv: Dictionary = D.STORY[o.story]
	var stt = G.story_state(stv.id)
	if stt == "done":
		var ch = int(G.s.stories[stv.id].get("c", 0))
		say([N("«%s» — %s" % [stv.title, stv.opts[ch][1]])])
		return
	var rid = _rid_by_name(vid(), stv.who)
	var lines = [N("%s — %s" % [stv.title, stv.hook])]
	lines.append(choice("", [
		["نزیک ببەرەوە و سەیر بکە", func():
			dlg.push_front([N(stv.find), choice("چی دەکەیت؟", [
				[stv.opts[0][0], func(): _story_choose(stv, 0, rid)],
				[stv.opts[1][0], func(): _story_choose(stv, 1, rid)],
			])]), false],
		["دواتر دەگەڕێمەوە", func(): pass, false]]))
	if G.story_state(stv.id) == "unseen":
		G.set_story(stv.id, "heard")
	say(lines)

func _story_choose(stv: Dictionary, ch: int, rid: String) -> void:
	G.set_story(stv.id, "done", ch)
	G.add_journal("story", "%s: %s" % [stv.title, stv.opts[ch][1]], stv.v)
	if rid != "":
		G.add_trust(rid, "story")
		dlg.push_front([R(rid, "سوپاس. " + stv.opts[ch][1])])
	else:
		dlg.push_front([N(stv.opts[ch][1])])
	G.save_game()
	_check_journeys()

func _check_journeys() -> void:
	for j in D.journeys:
		if G.s.journeys.has(j.id):
			continue
		var ok = true
		for sid in j.need:
			if G.story_state(sid) != "done":
				ok = false
		if ok:
			G.s.journeys[j.id] = -1
			after(func(): _journey(j))

func _journey(j: Dictionary) -> void:
	say([N("گەشتی درێژ: «%s»" % j.title), N(j.quote), N(j.reveal), choice("ڕێگاکە چۆن بێت؟", [
		[j.opts[0][0], func():
			G.s.journeys[j.id] = 0
			G.add_journal("journey", "%s: %s" % [j.title, j.opts[0][1]])
			dlg.push_front([N(j.opts[0][1])])],
		[j.opts[1][0], func():
			G.s.journeys[j.id] = 1
			G.add_journal("journey", "%s: %s" % [j.title, j.opts[1][1]])
			dlg.push_front([N(j.opts[1][1])])],
	])])

# ================================================================ jobs, deliveries, shops
func _job(rid: String) -> void:
	var r: Dictionary = D.RES[rid]
	var key = "%s_%s_%d" % [r.v, r.home, G.day()]
	if G.s.shifts.has(key):
		dlg.push_front([R(rid, "ئەمڕۆ بەشی خۆتت کرد. سبەی وەرەوە.")])
		return
	var role: String = r.role
	var kind = "delivery"
	var pay = 10
	var ttl = ""
	if "نانەوا" in role or "چێشت" in role or "نان" in role:
		kind = "oven"; pay = 6; ttl = "یارمەتیی تەنوور"
	elif "باخ" in role or "سێو" in role or "میوە" in role:
		kind = "apples"; pay = 8; ttl = "جیاکردنەوەی سێو"
	elif "چن" in role or "تەون" in role or "دروو" in role:
		kind = "oven"; pay = 12; ttl = "چاککردنەوەی تەون"
	elif "شوان" in role or "تەویلە" in role or "ڕێنما" in role:
		kind = "oven"; pay = 15; ttl = "بانگکردنی مێگەل"
	if kind == "delivery":
		if G.fact("delivery")!=null:
			dlg.push_front([R(rid,"یەکەم جار ئەو پاکەتە بگەیەنە "+D.V[G.fact("delivery").to].name+".")])
			return
		var others = []
		for rr in D.routes_of(r.v):
			others.append(D.other_end(rr, r.v))
		var to: String = others[G.day() % others.size()]
		if not G.can_take("parcel"):
			dlg.push_front([R(rid, "جانتاکەت پڕە. شوێنێک چۆڵ بکە و وەرەوە.")])
			return
		G.s.shifts[key] = true
		G.give("parcel")
		G.set_fact("delivery", {"to": to, "pay": pay, "from": r.v})
		dlg.push_front([R(rid, "ئەم پاکەتە بگەیەنە %s. هەر کەسێک لەوێ وەریدەگرێت. %s پارەت پێ دەدرێت." % [D.V[to].name, D.kn(pay)])])
		return
	dlg.push_front([R(rid, "دەتوانیت یارمەتیم بدەیت؟ %s پارەت دەدەمێ." % D.kn(pay))])
	after(func():
		G.s.shifts[key] = true
		var help = "کاتێک نیشانەکە دەگاتە ناوچە زێڕینەکە، دەست لە تەختەکە بدە. سێ جار." if kind == "oven" else "تەنها سێوە ساغ و سوورەکان هەڵبژێرە."
		open_puzzle(kind, ttl, help, func():
			G.earn(pay)
			G.advance(60)
			if kind == "oven" and pay == 6:
				G.give("bread")
			G.add_trust(rid, "work")
			Snd.play("coin")
			say([R(rid, "دەستت خۆش بێت! ئەمە %s پارە%s." % [D.kn(pay), " و نانێکی گەرم" if pay == 6 else ""])])))

func _deliver(rid: String) -> void:
	var d: Dictionary = G.fact("delivery")
	G.take("parcel")
	G.earn(int(d.pay))
	G.s.facts.erase("delivery")
	G.add_trust(rid, "delivery")
	Snd.play("coin")
	dlg.push_front([R(rid, "ئای، چاوەڕێی ئەمە بووین! ئەمە %s پارە بۆ ماندووبوونت." % D.kn(d.pay))])

func _shop(v: String, rid: String) -> void:
	var sh: Array = D.shops[v]
	var box = UI.vbox(8)
	var coins_lbl = UI.label("", 28, D.C_WALNUT)
	box.add_child(coins_lbl)
	var refresh = func(): coins_lbl.text = "پارەکەت: %s" % D.kn(G.s.coins)
	refresh.call()
	var sc = ScrollContainer.new()
	sc.custom_minimum_size = Vector2(600, 560)
	box.add_child(sc)
	var list = UI.vbox(8)
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(list)
	list.add_child(UI.label("کڕین", 30, D.C_POME, true))
	for k in sh[1]:
		var it = D.item(k)
		var row = UI.hbox(10)
		row.add_child(UI.icon(it.art, 64))
		var l = UI.label("%s — %s پارە" % [it.name, D.kn(it.price)], 26)
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(l)
		row.add_child(UI.button("بیکڕە", func():
			if G.s.coins < int(it.price):
				toast("پارەت بەس نییە.")
			elif G.can_take(k):
				G.pay(int(it.price))
				G.give(k)
				Snd.play("coin")
				refresh.call()
			else:
				toast("جانتاکەت پڕە."), false, 24))
		list.add_child(row)
	list.add_child(UI.label("فرۆشتن (نیوەی نرخ)", 30, D.C_POME, true))
	for b in G.s.bag:
		var it2 = D.item(b.key)
		if G.guarded(b.key) or it2.price <= 1 or b.key in ["journal", "waterskin", "parcel"]:
			continue
		var k2: String = b.key
		var row2 = UI.hbox(10)
		var l2 = UI.label("%s ×%s — %s پارە" % [it2.name, D.kn(b.n), D.kn(int(it2.price) / 2)], 24)
		l2.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row2.add_child(l2)
		row2.add_child(UI.button("بیفرۆشە", func():
			if G.take(k2):
				G.earn(int(it2.price) / 2)
				Snd.play("coin")
				refresh.call()
				if G.count(k2)<1:row2.queue_free()
				else:l2.text=it2.name+" ×"+D.kn(G.count(k2)), false, 24))
		list.add_child(row2)
	sheet("دووکانی " + D.RES[rid].name, "", [["تەواو", func(): pass]], box)

# ================================================================ sleeping, food, shelter
func _sleep_sheet(o: Dictionary) -> void:
	var rate = 12.0 if o.get("own", false) else 8.0
	var kind = "جێگاکەی خۆت" if o.get("own", false) else o.label
	_sleep_choice(kind, rate, 0, func(): G.s.last_safe = {"v": vid(), "sub": world.zone.sub, "pos": G.s.pos})

func _sleep_choice(kind: String, rate: float, cost: int, on_sleep := Callable()) -> void:
	var h = G.hour()
	var to_morning = (30.0 - h) if h > 6.0 else (6.0 - h)
	var hrs = int(clampf(round(to_morning), 1, 12))
	var when="تا بەیانی بخەوە" if to_morning<=12 else "پشووی درێژ بدە"
	var body = "%s. هەر کاتژمێرێک %s پشوو. خواردن و ئاو هەر کاتژمێرێک ١ کەم دەبنەوە." % [kind, D.kn(int(rate))]
	if cost > 0:
		body += " نرخ: %s پارە." % D.kn(cost)
	var n: Dictionary = G.s.needs
	body += "\nپشوو ئێستا: %s • دوای خەوتن: %s." % [D.kn(int(n.rest)), D.kn(int(min(100.0, n.rest + rate * hrs)))]
	sheet("خەوتن", body, [
		[when+" (%s کاتژمێر)" % D.kn(hrs), func(): _do_sleep(hrs, rate, cost, on_sleep), true, cost > G.s.coins],
		["دوو کاتژمێر پشوو بدە", func(): _do_sleep(2, rate, cost, on_sleep), false, cost > G.s.coins],
		["نەخێر", func(): pass]])

func _do_sleep(hrs: int, rate: float, cost: int, on_sleep: Callable) -> void:
	if cost > 0 and not G.pay(cost):
		return
	G.advance(hrs * 60, false, false, true)
	G.s.needs.rest = min(100.0, G.s.needs.rest + rate * hrs)
	if world.zone.kind == "interior":
		G.s.needs.warmth = min(100.0, G.s.needs.warmth + 30)
		if G.s.needs.food < 30:
			G.s.needs.food = 40.0
		if G.s.needs.water < 30:
			G.s.needs.water = 45.0
	G.changed.emit()
	if on_sleep.is_valid():
		on_sleep.call()
	Snd.play("chime", 0.7)
	G.save_game()
	world.reload_zone()
	hud.fade_sleep()
	var msg = "بەیانی باش." if G.hour() < 11 else "پشوویەکی باشت دا."
	if world.zone.get("sub", "") == "home" and G.solved_count() > 0 and not G.fact("morning_seen_%d" % G.solved_count()):
		G.set_fact("morning_seen_%d" % G.solved_count())
		msg += " ئارام لە سەر دیوارەکە هێڵێکی تازەی نەخشەکەت کێشاوەتەوە."
	toast(msg)

func _inn(v: String) -> void:
	_sleep_choice(D.inns[v], 12.0, 5, func(): G.s.last_safe = {"v": v, "sub": "", "pos": G.s.pos})

func _rest(o: Dictionary) -> void:
	var wood = G.has("firewood")
	sheet(o.get("label", "شوێنی پشوو"), "شوێنێکی پەناگیر بۆ پشوو. %s" % ("دار ئاگرت پێیە؛ ئاگر گەرمت دەکاتەوە." if wood else "بێ دار ئاگر، سەرما دەتگرێت."), [
		["پشوو بدە", func():
			if wood:
				G.take("firewood")
				G.s.needs.warmth = min(100.0, G.s.needs.warmth + 35)
			_sleep_choice("شوێنی حەوانەوە", 7.0, 0)],
		["ئاو بخۆرەوە", func():
			if not G.drink():
				toast("مەشکەکەت بەتاڵە.")],
		["بەردەوام بە", func(): pass]])

func _supper(o: Dictionary) -> void:
	var v = vid()
	var key = "%s_%d" % [v, G.day()]
	if G.s.suppers.has(key):
		say([N("ئەمڕۆ لێرە نانت خوارد. خانەخوێکەت دەڵێت: «سبەی دیسان وەرەوە.»")])
		return
	G.s.suppers[key] = true
	G.s.needs.food = min(100.0, G.s.needs.food + 35)
	G.s.needs.warmth = min(100.0, G.s.needs.warmth + 15)
	G.s.needs.water = min(100.0, G.s.needs.water + 15)
	G.changed.emit()
	G.advance(40)
	var host = world._home_owner(v, o.get("home", "A"))
	var hid = _rid_by_name(v, host)
	if hid != "":
		G.add_trust(hid, "supper")
		say([R(hid, "دانیشە {player_name}. شۆربای نیسکە و نانی گەرم. لە ماڵی ئێمە کەس بە برسیەتی ناڕوات.")])
	else:
		say([N("شۆربای گەرم و نان. سوپاس بۆ خانەخوێکان.")])

# ================================================================ home
func _window() -> void:
	if G.has("brass_key") or G.fact("got_key"):
		say([N("لە پەنجەرەکەوە دەرگا شینی حەوشە و کانییەکە دیارن.")])
		return
	G.set_fact("got_key")
	G.give("brass_key")
	Snd.play("pick")
	G.save_game()
	say([N("خۆر لە پەنجەرەکەوە دەدات. لە سەر لێوارەکەی، کلیلێکی کۆنی زەرد دەدرەوشێتەوە. هەڵتگرت.")])

func _chest() -> void:
	if not G.has("brass_key"):
		say([N("سندووقی گوێز داخراوە. کلیلەکەی لە کوێیە؟ ڕەنگە ڕووناکی پەنجەرەکە شتێک پیشان بدات.")])
		return
	if G.has("kilim"):
		camp.store()
		return
	G.give("clove_apple")
	G.give("kilim")
	G.save_game()
	Snd.play("door", 1.3)
	G.add_journal("evidence", "لە ناوەڕاستی بەڕەکەدا چوارگۆشەیەک بڕاوە. لێوارەکەی پاک دوورراوەتەوە و دەزوویەکی پرتەقاڵیی درێژتر ماوەتەوە. یەکێک لە تیشکەکانی ئەستێرەکە قولاپییە.", "V01")
	say([N("کلیلەکە دوو جار دەسووڕێت. بۆنی مێخەک دێت. لە تەنیشت سێوە وشکەکە، نەخشەی کۆنی بەڕەکەی تێدایە."),
		N("لەسەر نەخشەکە ئەستێرەیەک هەیە. لەسەر بەڕەکە جێگاکەی بەتاڵە. چوارگۆشەیەک بڕاوە و لێوارەکەی بە وردی دوورراوەتەوە. دەزوویەکی پرتەقاڵیی درێژ ماوەتەوە."),
		N("لای ئاگردان، پیرۆزە دوو پیاڵە چای دادەنێت.")])

func _mirror() -> void:
	var le = LineEdit.new()
	le.text = G.s.name
	le.max_length = 40
	le.custom_minimum_size = Vector2(600, 80)
	le.alignment = HORIZONTAL_ALIGNMENT_RIGHT
	sheet("ئاوێنەی خێزان", "خۆت لە ئاوێنەکەدا دەبینیت. دەتەوێت ناوت بگۆڕیت؟", [
		["بیگۆڕە", func():
			var nm = Title.clean_name(le.text)
			if nm != "":
				G.s.name = nm
				toast("ناوت بوو بە %s." % nm)],
		["وەک خۆی بێت", func(): pass]], le)

func _kilim() -> void:
	if G.s.ending == "home":
		say([N("ئەستێرەکە گەڕاوەتەوە ناوەڕاستی بەڕەکە. دەزووە پرتەقاڵییەکە ڕێک لەگەڵ لێوارە کۆنەکە یەکدەگرێتەوە.")])
	else:
		say([N("بەڕەی خێزان. ناوەڕاستەکەی بەتاڵە و خۆر چوارگۆشەیەکی ڕووناک لەو شوێنەدا دروست دەکات.")])

func _letters() -> void:
	if G.s.notes.is_empty():
		say([N("قولاپی نامەکان بەتاڵە. هێڵین هەموو بەیانییەک سەیری دەکات.")])
		return
	var lines = []
	for i in min(4, G.s.notes.size()):
		lines.append(N(G.s.notes[i].t))
	say(lines)

func _home_family() -> void:
	if G.has("kilim_piece") and G.s.ending == "":
		_finale()
		return
	if not G.fact("opening_done"):
		_opening()
		return
	var lines = []
	var n = G.solved_count()
	var key = "family_%d_%d" % [G.day(), n]
	if G.fact(key):
		lines.append(SP("پیرۆزە", "{player_name} گیان، چای گەرمە. هەر کات ماندوو بوویت، ماڵ لێرەیە."))
	else:
		G.set_fact(key)
		if n == 0:
			lines.append(SP("پیرۆزە", "لە کانییەکەوە دەست پێ بکە. سەیری ژێر تاسەکە بکە."))
		elif n < 4:
			lines.append(R("V01_3", "{player_name}! هێڵێکی تازەم لە نەخشەکەتدا کێشا. باسی %s بکە!" % D.V[D.CASE[G.s.case_order[-1]].v].name))
		elif n < 8:
			lines.append(R("V01_2", "ماندوو دیاریت. دانیشە، شۆربا ئامادەیە. پیرۆزە هەموو ئێوارە باسی تۆ دەکات."))
		elif n < 12:
			lines.append(SP("پیرۆزە", "هێڵەکانی پشتی دەفتەرەکەت بوونەتە سەقفێک. ماڵی دوو دەرگا... ئەو ناوەم لە بیر بوو."))
		else:
			lines.append(SP("پیرۆزە", "هەموو گرێکان ئامادەن. بڕۆ بۆ ماڵی دوو دەرگا، لە بەردی دوو دەنگ."))
	lines.append(choice("", [
		["نانی ئێوارە بخۆین", func(): _family_supper(), false],
		["دەربارەی بەڕەکە", func(): dlg.push_front([SP("پیرۆزە", "ئەو شەوە باران باری و پردەکەی برد. پێکەوە بیدوورینەوە، ئەوە بەڵێنی من بوو.")]), false],
		["دواتر", func(): pass, false]]))
	say(lines)

func _family_supper() -> void:
	var key = "V01_%d" % G.day()
	if G.s.suppers.has(key):
		dlg.push_front([R("V01_2", "ئەمڕۆ نانت خوارد، {player_name}. سبەی خواردنێکی تازە دروست دەکەم.")])
		return
	G.s.suppers[key] = true
	G.s.cat_suppers = int(G.s.get("cat_suppers", 0)) + 1
	G.s.needs.food = min(100.0, G.s.needs.food + 40)
	G.s.needs.warmth = min(100.0, G.s.needs.warmth + 20)
	G.s.needs.water = min(100.0, G.s.needs.water + 20)
	G.changed.emit()
	var lines = [R("V01_2", "شۆربای نیسک و نانی ساج. ئارام، دەستت بشۆ!"), R("V01_3", "{player_name}، کاتێک گەورە بووم منیش وەک تۆ گەشت دەکەم.")]
	if G.s.cat_suppers == 3:
		lines.append(N("پشیلەیەکی خۆڵەمێشی لە بەردەم دەرگا شینەکە دادەنیشێت. وا دیارە ماڵی نوێی خۆی دۆزیوەتەوە."))
	dlg.push_front(lines)

func _opening() -> void:
	var lines = [
		SP("پیرۆزە", "{player_name} گیان، سەرێکی ئەو بەڕەیە بگرە با بیکەینەوە."),
		ME("دایە گیان، ئەوە بۆچی ناوەڕاستی بەڕەکە بەتاڵە؟"),
		SP("پیرۆزە", "دەستت بەسەر لێوارەکەیدا بهێنە. هەست بەو گرێ بچووکە دەکەیت؟"),
		choice("", [
			["بەڵێ. کەسێک پاش بڕینەکە دیسان دووریویەتییەوە.", func():
				G.set_fact("clue_edge")
				G.add_journal("sketch", "وێنەیەکی نزیک لە لێواری بەڕەکە: بڕینێکی پاک و دەزوویەکی پرتەقاڵیی درێژتر.", "V01")],
			["دوا جار لە دەستی کێدا بینیت؟", func():
				G.set_fact("clue_bell")
				G.add_journal("case", "پیرۆزە: پرسیاری زەنگۆڵەکە لە ئازادی شوان بکە، لە دۆڵی زەنگۆڵە.", "V03")],
		]),
		SP("پیرۆزە", "ئەو شەوە باران باری و پردەکەی برد. من خۆم ئەو پارچەیەم بڕی."),
		ME("ئەی بۆچی هەموو ئەو ساڵانە گەڕایت بەدوایدا؟"),
		SP("پیرۆزە", "چونکە بەڵێنم بە کچێک دا، هەر کاتێک گەڕایەوە، پێکەوە بیدوورینەوە."),
		SP("پیرۆزە", "لە کانییەکەوە دەست پێ بکە. ئەگەر ئازادت بینی، پرسیاری ئەو زەنگۆڵەیەی لێ بکە."),
		choice("", [
			["دەچمە سەر کانی", func(): G.set_fact("waypoint", "V01")],
			["سەرەتا لای ئازاد دەچم", func(): G.set_fact("waypoint", "V03")],
		]),
		{"call": func():
			G.set_fact("opening_done")
			G.set_case("M01", "heard")
			G.add_journal("case", "%s: %s" % [D.CASE.M01.title, D.CASE.M01.intro[1]], "V01")
			if not G.fact("clue_edge"):
				G.add_journal("sketch", "لێواری بەڕەکە: بڕینێکی پاک و دەزوویەکی پرتەقاڵیی درێژتر.", "V01")
			if not G.fact("clue_bell"):
				G.add_journal("case", "پیرۆزە: پرسیاری زەنگۆڵەکە لە ئازادی شوان بکە.", "V03")},
		SP("پیرۆزە", D.CASE.M01.intro[0]),
	]
	say(lines, func(): G.save_game())

# ================================================================ finale
func _satchel() -> void:
	if G.has("kilim_piece") or G.s.ending != "":
		say([N("خورجییە چاککراوەکە بە پارچەیەکی تازە بەهێز کراوە. ڕێباز ئامادەیە بۆ گەشتی داهاتوو.")])
		return
	var n = G.solved_count()
	if not G.can_open_satchel():
		G.set_fact("saw_satchel")
		say([N("لە پشت کورسییەکە خورجییەکی کۆن پێچراوەتەوە. قایشەکەی سواوە و بنەکەی ئەستوور و دوو چینە."),
			N("ئەگەر ئێستا ڕایبکێشیت، ڕیشاڵی کۆنی ناوەوەی هەڵدەوەشێت. پێویستە ڕێگای سەلامەتی کردنەوەی هەر دوازدە گرێکە بزانیت. (%s لە ١٢)" % D.kn(n)),
			N("وێنەی دوو دەرگاکە لە دەفتەرەکەتدا دەکێشیت.")])
		G.add_journal("sketch", "خورجییەکی کۆن لە ماڵی دوو دەرگا. بنێکی دوو چین. نابێت بە زۆر بکرێتەوە.", "V12")
		return
	say([R("V12_1", "ئەوە خورجییە کۆنەکەیە. دەزانیت چۆن بیکەیتەوە؟ هەر گرێیەک بە نۆرە."),
		N("لە دەزووە پرتەقاڵییە شلەکەوە دەست پێ بکە و بە ئاراستەی کاتژمێر بڕۆ: سێ گرێ لە هەر لایەک.")], func():
		open_puzzle("seam", "دوورینەوەی بنی خورجی", "هەر گرێیەک نیشانەیەکی هەیە. جووڵەی گونجاو هەڵبژێرە: بەرزکردنەوە، لە ژێرەوە، سووڕاندن. هەڵە تەنها هەمان هەنگاو دەگەڕێنێتەوە.", _seam_done))

func _seam_done() -> void:
	if not G.fact("piece_taken"):
		G.set_fact("piece_taken")
		G.give("kilim_piece")
	G.save_game()
	var lines = [N("بنە دووچینەکە بە درێژایی دوورینە کۆنەکەی دەکرێتەوە. لە ناوەوە، ئەستێرەی ناوەڕاستی بەڕەکە پارێزراو ماوەتەوە."),
		N("دەزووە پرتەقاڵییەکە ڕێک لەگەڵ لێوارە بڕاوەکە یەک دەگرێتەوە. پارچە ونبووەکەت وەرگرت — تەنها یەک پارچە."),
		R("V12_1", "ئەمە پارچەیەکی ئامادەکراوە بۆ بەهێزکردنی خورجییەکە. با بۆ گەشتی داهاتوو ئامادە بێت.")]
	if G.fact("saw_satchel"):
		lines.append(N("پێشتر خورجییەکەت ناسیبووەوە؛ گومانەکەت ڕاست بوو."))
	lines.append(SP("گوڵستان", "ئەو دوو دەرگایەی لە پشتی دەفتەرەکەت... ئەوە وێنەی منە. من ئەو کچە بووم. با بێمە ماڵەکەتان."))
	lines.append(N("بگەڕێوە بۆ ماڵەوە و لای پیرۆزە دانیشە."))
	say(lines)

func _finale() -> void:
	var lines = [
		N("ماڵەکە پڕە لە چرا و بۆنی شۆربا. سێ ژن لە دەوری بەڕەکە دادەنیشن."),
		SP("گوڵستان", "من ئەو دەرگایەم چنی. تەنها یەک دەرگام بۆ کردبوو."),
		SP("پیرۆزە", "ئەی ئەو دووەمە؟"),
		SP("گوڵستان", "تۆ پێت وتم، ئەگەر مێوانێک هات و یەکێکی تر ویستی بڕوات، با لەبەر دەرگا چاوەڕێی یەکدی نەکەن."),
		R("V02_6", "ئەمجارە دەرزییەکە بدەنە دەستی خۆی."),
		N("گوڵستان یەکەم دوورینی کاتی بە بەڕەکەدا دەکات، لەگەڵ هەردوو چنەرە کۆنەکە. بەڵێنەکە بەجێ هات."),
		SP("پیرۆزە", "{player_name} گیان، ئێستا تۆ بڵێ. لە کوێی دابنێین؟"),
		choice("ئەستێرەکە لە کوێ دابنرێت؟", [
			["لە ماڵەوە", func(): _confirm_ending("home"), false],
			["لە ماڵی دوو دەرگا", func(): _confirm_ending("wayhouse"), false],
			["با گەشتەکە بەردەوام بێت", func(): _confirm_ending("journey"), false],
		])]
	if G.fact("rose")!=null:
		lines.insert(1,SP("پیرۆزە","ئێستا کە لە پرد دەگەڕێمەوە، هەر جارێک ناوی ڕۆژ دەخوێنمەوە." if G.fact("rose")=="bridge" else "دەمێکە لەم ماڵە قاپێکی زیادە دادەنێم. ئەمشەو دەزانین ناوی خاوەنەکەی ڕۆژە."))
	say(lines)

func _confirm_ending(e: String) -> void:
	var prev = {
		"home": "ئەستێرەکە دەگەڕێتەوە ناو بەڕەکە و لە بەردەم دەرگا شینەکە ڕادەخرێت. خورجییەکە ئەستێرەیەکی تازە وەردەگرێت.",
		"wayhouse": "پارچە مێژووییەکە لە چوارچێوەیەکی چنراودا لە ماڵی دوو دەرگا هەڵدەواسرێت. خێزان چوارگۆشەیەکی هاوشێوە بۆ بەڕەی ماڵ دروست دەکات.",
		"journey": "ئەستێرەکە لە گیرفانێکی لابراودا لە ناو خورجییەکە دادەنرێت و نامەبەرێکی متمانەپێکراو دەیبات. بەڕەی ماڵ چوارگۆشەیەکی تازە وەردەگرێت.",
	}
	after(func():
		G.save_game()
		var bak = JSON.stringify(G.s)
		FileAccess.open("user://before_ending.json", FileAccess.WRITE).store_string(bak)
		sheet("دڵنیایت؟", prev[e], [
			["بەڵێ، ئەمە هەڵبژاردنی منە", func(): _lanterns(e), true],
			["با بیر بکەمەوە", func(): _finale()]]))

func _lanterns(e: String) -> void:
	G.s.ending = e
	G.set_fact("ending", e)
	if e != "journey":
		G.take("kilim_piece")
	G.save_game()
	var lines = [N("سێوێکی تازە و دوازدە مێخەک لەسەر سفرەکە دادەنرێن. هەر مێخەکێک چرایەک لە پشتی دەفتەرەکەدا دادەگیرسێنێت، بە هەمان ڕیزی گوندەکان کە چارەسەرت کردن.")]
	var i = 0
	for cid in G.s.case_order:
		i += 1
		var c: Dictionary = D.CASE[cid]
		if i % 3 == 0:
			lines.append(N("%s. %s، %s — %s" % [D.kn(i), D.V[c.v].name, c.title, c.change]))
	lines.append(N({"home": "بەیانی، لە سەر نانی بەیانی، پیرۆزە دەڵێت: «بەڵێنی یەکەم هەمیشە بەڵێنی ماڵە.»", "wayhouse": "ڕۆژی بازاڕ، نامەیەکی تازە لە ماڵی دوو دەرگا چاوەڕێتە.", "journey": "لە نەخشەکەدا، نیشانەیەکی پرتەقاڵی شوێنی ئێستای خورجییەکە پیشان دەدات."}[e]))
	lines.append(N("شەوی نەورۆز: شوێنپێ لەسەر ڕێگاکە، لەچکی بەیەکەوە بەستراو، دەنگی دەف و هێڵێکی چرا کە بەرەو گرد دەجووڵێت. ئاڵای کوردستان لەسەر هەموو سەربانەکان."))
	say(lines, func(): _credits())

func _credits() -> void:
	Snd.scene("festival")
	var c = Credits.new()
	c.done.connect(func():
		Snd.scene("game")
		toast("یاری بەردەوامە: ماڵەکەت، چیرۆکە ناتەواوەکان و نەخشەکەت هەر لێرەن."))
	overlay_layer.add_child(c)

# ================================================================ menus (called from HUD)
func open_bag()->void:camp.bag()
func open_craft()->void:camp.craft()
func open_nearby()->void:camp.nearby()

func open_journal() -> void:
	var j = preload("res://scripts/journal.gd").new()
	overlay_layer.add_child(j)

func open_menu()->void:
	var opts=[
		["نامەکانی باران   ·   %s لە ٦"%D.kn(G.s.memories.size()),func():camp.letters(),true],
		["ڕێنمایی یاری",func():camp.help_page()],
		["پاشەکەوتکردن",func():
			G.save_game()
			toast("گەشتەکەت پاشەکەوت کرا.")],
		["ڕێکخستنەکان",func():open_settings()],
		["یەک کاتژمێر چاوەڕێ بکە",func():
			G.advance(60)
			world.reload_zone()]]
	if G.has_save(1):
		opts.append(["گۆڕین بۆ گەشتی پێشوو",func():
			if G.switch_slot():
				_teardown_world()
				_after_dialog.clear()
				start_world()])
	opts.append(["گەڕانەوە بۆ سەرەتا",func():
		G.save_game()
		Snd.ambience(false)
		show_title()])
	opts.append(["داخستن",func():pass])
	sheet(G.s.name,"ڕۆژی %s   ·   %s   ·   %s پارە"%[D.kn(G.day()),G.season(),D.kn(G.s.coins)],opts)

func open_settings(_parent:Control=null)->void:
	var box=UI.vbox(12)
	box.add_child(UI.label("ئاستی سەختی",26,D.C_POME,true))
	var row=UI.hbox(9)
	box.add_child(row)
	var levels={"story":"چیرۆک","journey":"گەشت","hard":"سەخت"}
	var desc=UI.label("",24,D.C_WALNUT)
	box.add_child(desc)
	var set_level=func(level):
		G.settings.difficulty=level
		G.save_settings()
		desc.text={"story":"پێداویستییەکان بە نیوەی خێرایی کەم دەبنەوە.","journey":"هاوسەنگی لە نێوان گەڕان و مانەوە.","hard":"برسێتی، تینوێتی و ماندووبوون خێراتر دەبن."}[level]
		for child in row.get_children():UI.skin(child,child.get_meta("level")==level)
	for key in levels:
		var btn=UI.button(levels[key],func():set_level.call(key),false,26)
		btn.set_meta("level",key)
		btn.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		row.add_child(btn)
	set_level.call(G.settings.difficulty)
	box.add_child(UI.label("قەبارەی نووسین",26,D.C_POME,true))
	var scale_row=UI.hbox(9)
	box.add_child(scale_row)
	for sc in [0.9,1.0,1.15,1.3]:
		var sb=UI.button(D.kn(round(sc*100))+"٪",func():
			G.settings.text_scale=sc
			G.save_settings()
			for child in scale_row.get_children():UI.skin(child,is_equal_approx(sc,child.get_meta("factor"))),is_equal_approx(sc,G.settings.text_scale),25)
		sb.set_meta("factor",sc)
		sb.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		scale_row.add_child(sb)
	var toggles={"sound":"دەنگ","music":"مۆسیقا","guide":"دەزووی ڕێنما","reduced_motion":"کەمکردنەوەی جووڵە","vibrate":"لەرزین"}
	for key in toggles:
		var b=UI.button("",func():pass,false,26)
		var change=func():
			b.text=toggles[key]+("   ·   چالاک" if G.settings[key] else "   ·   ناچالاک")
			UI.skin(b,G.settings[key])
		change.call()
		b.pressed.connect(func():
			G.settings[key]=not G.settings[key]
			G.save_settings()
			AudioServer.set_bus_mute(0,not G.settings.sound)
			Snd.sync()
			change.call())
		box.add_child(b)
	sheet("ڕێکخستنەکان","",[["تەواو",func():
		if world:
			world.cam.position_smoothing_enabled=not G.settings.reduced_motion and world.zone.kind!="interior"
			world.tiles_node.mat.set_shader_parameter("still",1.0 if G.settings.reduced_motion else 0.0)]],box)

# ---------------------------------------------------------------- test helpers
func _close_dialog_for_test() -> void:
	if dlg and dlg.active:
		dlg.cancel()
	_after_dialog.clear()
	for c in overlay_layer.get_children():
		c.queue_free()
	while G.paused_count > 0:
		G.unpause()

func _close_overlays_for_test() -> void:
	_close_dialog_for_test()
