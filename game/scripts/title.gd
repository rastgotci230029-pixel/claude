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
var next_name=0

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

var low=UI.fade_tex(true)
var sky=UI.fade_tex()
var light=UI.glow_tex()
var dusk:Texture2D
var form:PanelContainer
var extra=0.0

func _ready() -> void:
	UI.full(self)
	mouse_filter = MOUSE_FILTER_STOP
	logo = D.tex("logo")
	dusk = D.tex("dusk")
	Snd.scene("title")
	_to_title()
	if not G.settings.reduced_motion:
		modulate.a=0.14
		create_tween().tween_property(self,"modulate:a",1.0,0.68)

func _process(delta:float)->void:
	if not G.settings.reduced_motion:
		t+=delta
	queue_redraw()

func _draw() -> void:
	var ex = maxf(0,(get_viewport_rect().size.y-1280)/2)
	var ar = maxf(1.0,get_viewport_rect().size.x/720.0)
	var sc = maxf(ar,1.0+ex/640.0) + (0.008+sin(t*0.22)*0.008)
	var size2 = Vector2(720,1280)*sc
	draw_texture_rect(dusk,Rect2(Vector2(360,640)-size2*0.5,size2),false)
	draw_texture_rect(sky,Rect2(-400,-ex,1520,365+ex),false,Color(1,1,1,0.44))
	draw_texture_rect(low,Rect2(-400,785,1520,495+ex),false)
	for i in 26:
		var p=Vector2(fposmod(94*i+sin(t*0.52+i)*26,720),fposmod(i*257-t*(6+i%5),900)+90)
		var a=0.27+0.2*sin(t*1.24+i*0.72)
		draw_texture_rect(light,Rect2(p-Vector2(8,8),Vector2(16,16)),false,Color(1,0.68,0.18,a))
		draw_circle(p,1.7,Color(1,0.93,0.7,a+0.12))
	if page=="new":
		draw_rect(Rect2(-400,-ex,1520,1280+2*ex),Color(0,0.045,0.055,0.54))
		draw_texture_rect(logo,Rect2(233,58-ex*0.24,254,120),false)
		UI.linework(self,Vector2(360,221),93)
		return
	if logo:
		var w=350.0
		draw_set_transform(Vector2(0,-ex*0.57))
		draw_texture_rect(logo,Rect2((720-w)*0.5,94,w,w*logo.get_height()/logo.get_width()),false)
	draw_string(D.font_head,Vector2(0,321),"پارچە ونبووەکە",HORIZONTAL_ALIGNMENT_CENTER,720,38,Color("#ffdfb3"))
	for side in [-1,1]:
		draw_line(Vector2(360+side*133,307),Vector2(360+side*191,307),D.HONEY,1.5)
		UI.gem(self,Vector2(360+side*193,307),4,D.HONEY)
	draw_set_transform(Vector2.ZERO)
	UI.linework(self,Vector2(360,1210),88)

func _to_title() -> void:
	page="title"
	_rebuild()

func _rebuild() -> void:
	if ui_box:
		ui_box.queue_free()
	ui_box = UI.vbox(14)
	ui_box.position = Vector2(108,906 if G.has_save() else 972)
	ui_box.size = Vector2(504,0)
	add_child(ui_box)
	var fresh=func():
		page="new"
		_rebuild_new()
	var resume=G.has_save()
	if resume:
		var c = UI.button("بەردەوامبوون",func(): main.continue_game(),true,33)
		ui_box.add_child(c)
	var b=UI.button("گەشتێکی نوێ" if resume else "دەستپێکردنی گەشت",fresh,not resume,31)
	UI.skin(b,not resume,true)
	ui_box.add_child(b)
	var o=UI.button("ڕێکخستنەکان",func():main.open_settings(),false,27)
	o.flat=true
	for kind in ["normal","hover","pressed","focus"]:
		o.add_theme_stylebox_override(kind,StyleBoxEmpty.new())
	for state in ["font_color","font_focus_color","font_hover_color","font_pressed_color"]:
		o.add_theme_color_override(state,D.C_PAPER)
	ui_box.add_child(o)

func back()->void:
	if form and is_instance_valid(form):
		form.queue_free()
		form=null
	ui_box=null
	_to_title()

func _rebuild_new() -> void:
	page="new"
	if ui_box:
		ui_box.queue_free()
	form=PanelContainer.new()
	# Keep the field above the keyboard and all tap targets fixed during focus changes.
	form.position=Vector2(46,276)
	form.custom_minimum_size=Vector2(628,0)
	form.add_theme_stylebox_override("panel",UI.box(Color("#092429f3"),D.HAIR,2,30,34))
	add_child(form)
	ui_box=UI.vbox(18)
	form.add_child(ui_box)
	ui_box.add_child(UI.label("ناوی گەشتیار",38,D.HONEY,true))
	var field=UI.hbox(12)
	ui_box.add_child(field)
	name_edit=LineEdit.new()
	name_edit.custom_minimum_size=Vector2(360,90)
	name_edit.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	name_edit.text_direction=Control.TEXT_DIRECTION_AUTO
	name_edit.alignment=HORIZONTAL_ALIGNMENT_RIGHT
	name_edit.max_length=30
	name_edit.placeholder_text="ناوەکەت بنووسە"
	name_edit.add_theme_font_size_override("font_size",32)
	name_edit.add_theme_color_override("font_placeholder_color",Color("#747471"))
	name_edit.add_theme_color_override("caret_color",D.NIGHT)
	name_edit.text_changed.connect(func(_x):_update_preview())
	name_edit.text_submitted.connect(func(_x):name_edit.release_focus())
	field.add_child(name_edit)
	var suggest=UI.button("پێشنیار",_suggest_name,false,24)
	suggest.custom_minimum_size=Vector2(144,90)
	field.add_child(suggest)
	var row=UI.hbox(16)
	g_btns=[]
	for spec in [["girl","کچ"],["boy","کوڕ"]]:
		var gid:String=spec[0]
		var b=UI.button(spec[1],func():
			gender=gid
			_mark_gender(),gid==gender,31)
		b.size_flags_horizontal=SIZE_EXPAND_FILL
		b.set_meta("g",gid)
		g_btns.append(b)
		row.add_child(b)
	ui_box.add_child(row)
	_mark_gender()
	preview=UI.label("",26,D.SILVER)
	ui_box.add_child(preview)
	go_btn=UI.button("چوونە ناو چیرۆکەکە",func():
		var nm=clean_name(name_edit.text)
		if nm!="":
			if G.has_save():
				var note="گەشتی ئێستات لە شوێنی دووەم پاشەکەوت دەکرێت. لە مێنیوەوە دەتوانیت بگەڕێیتەوە بۆی."
				if G.has_save(1):note="تەنها دوو گەشت پاشەکەوت دەبن. ئەگەر دەست پێ بکەیت، گەشتی شوێنی دووەم دەسڕدرێتەوە و گەشتی ئێستات دەچێتە شوێنی دووەم."
				main.sheet("گەشتێکی نوێ",note,[["دەست پێ بکە",func():main.start_new(nm,gender),true],["گەڕانەوە",func():pass]])
			else:
				main.start_new(nm,gender),true,30)
	UI.skin(go_btn,true,true)
	ui_box.add_child(go_btn)
	var prev=UI.button("گەڕانەوە",back,false,26)
	UI.skin(prev,false,true)
	ui_box.add_child(prev)
	_update_preview()

func _suggest_name()->void:
	var names=["ئاڤین","گوڵان","هێلین","ڕۆژین","نەرمین"] if gender=="girl" else ["ئارام","ڕاستگۆ","دڵشاد","ئاراس","هەژار"]
	name_edit.text=names[next_name%names.size()]
	next_name+=1
	name_edit.caret_column=name_edit.text.length()
	_update_preview()

func _mark_gender()->void:
	for b in g_btns:
		var on:bool=b.get_meta("g")==gender
		UI.skin(b,false,true)
		if on:
			for st in ["normal","hover","focus"]:
				b.add_theme_stylebox_override(st,UI.box(Color("#314644"),D.HONEY,2,16,12))
			b.add_theme_color_override("font_color",D.HONEY)

func _update_preview()->void:
	var nm=clean_name(name_edit.text)
	go_btn.disabled=nm==""
	preview.text=("«%s گیان، ئەو سندووقە بکەرەوە.»"%nm) if nm!="" else "دواتر لە ئاوێنەی ماڵەوە دەتوانیت ناوت بگۆڕیت."
