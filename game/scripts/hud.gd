extends Control
var main
var action_btn:Button
var near=null
var t=0.0
var trail=-1.0
var banner_time=0.0
var place=""
var fade:ColorRect
var nav:Control
var goal_btn:Button
var upper=UI.fade_tex()
var lower=UI.fade_tex(true)
var glow=UI.glow_tex()
var panel=UI.box(Color("#0b2329ec"),Color("#8d938b76"),1,24,0)
var brass=UI.box(Color("#142a2eee"),Color("#dbac71da"),1,17,0)
var track=UI.box(Color("#ffffff34"),Color.TRANSPARENT,0,5,0)
var offset=0.0
var top_pad=0.0
var nav_y=1135.0
var tabs=["جانتا","دەفتەر","نەخشە","پیشە","مێنیو"]
var desc=["خواردن","ئاو","پشوو","گەرمی"]
var keys=["food","water","rest","warmth"]
var barcolors=[Color("#e4ab70"),Color("#77c8db"),Color("#a7cda6"),Color("#eb8254")]
func _hit(p:Vector2,sz:Vector2,cb:Callable)->Button:
	var b=Button.new()
	b.position=p
	b.size=sz
	b.flat=true
	b.focus_mode=FOCUS_NONE
	b.mouse_default_cursor_shape=Control.CURSOR_POINTING_HAND
	for state in ["normal","hover","pressed","focus"]:b.add_theme_stylebox_override(state,StyleBoxEmpty.new())
	b.pressed.connect(func():
		Snd.play("tap")
		cb.call())
	add_child(b)
	return b

func _ready()->void:
	UI.full(self)
	mouse_filter=MOUSE_FILTER_IGNORE
	_hit(Vector2(16,16),Vector2(688,143),_status_sheet)
	goal_btn=_hit(Vector2(86,163),Vector2(548,80),func():main.world.focus_walk())
	for i in 5:
		var ix=i
		_hit(Vector2(35+130*(4-i),1135),Vector2(130,116),func():_nav(ix))
	action_btn=UI.button("",_act,true,27)
	action_btn.position=Vector2(116,1026)
	action_btn.size=Vector2(488,85)
	action_btn.visible=false
	add_child(action_btn)
	_hit(Vector2(18,1024),Vector2(90,90),func():
		main.world.free_camera=Vector2.ZERO
		if main.world.zone.kind!="interior":main.world.zoom=0.78 if main.world.zoom>0.91 else 1.04)
	_hit(Vector2(612,1024),Vector2(90,90),func():main.open_nearby())
	fade=ColorRect.new()
	fade.color=Color(0.024,0.056,0.07,0)
	UI.full(fade)
	fade.mouse_filter=MOUSE_FILTER_IGNORE
	add_child(fade)
	_fit()
	get_viewport().size_changed.connect(_fit)

func _fit()->void:
	offset=maxf(0,(get_viewport_rect().size.y-1280)/2)
	top_pad=-minf(offset*0.78,138)
	nav_y=1135+minf(offset*0.78,148)
	get_child(0).position.y=16+top_pad
	goal_btn.position.y=161+top_pad
	for i in 5:get_child(i+2).position.y=nav_y
	for i in [7,8,9]:get_child(i).position.y=nav_y-109

func _nav(i:int)->void:
	match i:
		0:main.open_bag()
		1:main.open_journal()
		2:main.open_atlas()
		3:main.open_craft()
		4:main.open_menu()

func _act()->void:
	if near!=null and main.world:main.world.go_to_obj(near)

func banner(title:String,_sub:String)->void:
	place=title
	banner_time=1.9 if not G.settings.reduced_motion else 0.0

func fade_sleep()->void:
	fade.color.a=1.0
	create_tween().tween_property(fade,"color:a",0.0,1.1)

func set_trail(f:float)->void:trail=f

func set_near(o)->void:
	near=o
	if o==null:
		action_btn.hide()
		return
	var verb={"door":"بچۆ ژوورەوە","leave":"بچۆ دەرەوە","exit":"ڕێگا","res":"قسە بکە","pick":"هەڵیبگرە","hot":"بپشکنە","mark":"سەیری بکە","spring":"ئاو","bed":"بخەوە","chest":"بیکەرەوە","window":"سەیر بکە","mirror":"ناو","kitchen":"چێشت","granny":"قسە بکە","kilim":"سەیر بکە","hook":"نامەکان","hearth":"چێشت","table":"نانی ئێوارە","satchel":"بپشکنە","rest":"پشوو"}.get(o.type,"سەیری بکە")
	action_btn.text=verb+"   ·   "+o.get("label","")
	if action_btn.text.length()>31:action_btn.text=o.get("label","")
	action_btn.show()

func _process(delta:float)->void:
	if not G.settings.reduced_motion:t+=delta
	banner_time=maxf(0,banner_time-delta)
	if not main.world:return
	var live=G.paused_count==0
	visible=live or fade.color.a>0.02
	if live:
		var w=main.world
		goal_btn.visible=G.settings.guide and w.focus.get("o")!=null
		action_btn.visible=near!=null and w.path.is_empty() and w.free_camera.length()<80
		get_child(8).visible=w.zone.kind!="interior"
		queue_redraw()

func _word(txt:String,x:float,y:float,width:float,size1:int,col:Color,bold:bool=false,align=HORIZONTAL_ALIGNMENT_CENTER)->void:
	var font=D.font_head if bold else D.font_body
	while font.get_string_size(txt,align,-1,size1).x>width and size1>18:size1-=1
	draw_string(font,Vector2(x,y),txt,align,width,size1,col)

func _draw()->void:
	if G.s.is_empty() or not main.world:return
	var w=main.world
	var z=G.s.zone
	var y=top_pad
	draw_texture_rect(upper,Rect2(-140,-offset,1000,292+offset+y),false,Color(1,1,1,0.92))
	draw_texture_rect(lower,Rect2(-144,nav_y-201,1010,1280+offset-nav_y+204),false)
	draw_style_box(panel,Rect2(22,22+y,676,130))
	var place_text=D.V[z.id].name if z.kind!="trail" else D.V[z.from].name+" تا "+D.V[z.to].name
	if z.kind=="interior":
		place_text={"home":"ماڵی خێزان","wayhouse":"ماڵی دوو دەرگا"}.get(z.sub,"میوانی لە "+D.V[z.id].name)
	_word(place_text,345,70+y,317,32,D.C_PAPER,true,HORIZONTAL_ALIGNMENT_RIGHT)
	_word("ڕۆژی "+D.kn(G.day())+"   ·   "+G.clock_text(),87,68+y,184,24,D.SILVER)
	if G.is_night():
		draw_circle(Vector2(61,55+y),15,D.HONEY)
		draw_circle(Vector2(68,50+y),13,D.NIGHT)
	else:UI.draw_sun(self,Vector2(61,55+y),18,D.HONEY,t*0.035)
	draw_line(Vector2(45,83+y),Vector2(675,83+y),Color("#53707085"),1)
	for i in 4:
		var x=528-i*158
		var v=G.s.needs[keys[i]]
		var col=barcolors[i] if v>24 else Color("#ff705d")
		_word(desc[i]+" "+D.kn(v),x,115+y,142,21,D.SILVER if v>24 else col)
		draw_style_box(track,Rect2(x,126+y,139,6))
		var width=139.0*v/100.0
		draw_style_box(UI.box(col,col,0,4,0),Rect2(x+139-width,126+y,width,6))
	if trail>=0.0:
		draw_line(Vector2(41,150+y),Vector2(41+638*trail,150+y),D.HONEY,4)
	if goal_btn.visible:
		draw_style_box(brass,Rect2(85,168+y,550,64))
		UI.gem(self,Vector2(600,200+y),11,D.C_THREAD)
		var line=w.focus.get("label","")
		_word(line,141,210+y,426,26,Color("#ffe1b2"),true)
		var end=Vector2(115,200+y)
		draw_polyline(PackedVector2Array([end+Vector2(7,-9),end-Vector2(2,0),end+Vector2(7,9)]),D.HONEY,2.6,true)
	draw_style_box(panel,Rect2(26,nav_y,668,117))
	for i in 5:
		var center=Vector2(100+(4-i)*130,nav_y+38)
		_nav_icon(i,center,D.HONEY)
		_word(tabs[i],center.x-61,nav_y+93,122,25,D.C_PAPER)
	if w.zone.kind!="interior":
		var c=Vector2(65,nav_y-66)
		draw_circle(c,41,Color("#0b2329eb"))
		draw_arc(c,40,0,TAU,42,D.HAIR,1.7,true)
		draw_arc(c-Vector2(4,4),13,0,TAU,28,D.HONEY,3,true)
		draw_line(c+Vector2(6,6),c+Vector2(18,18),D.HONEY,4,true)
		draw_line(c-Vector2(11,4),c+Vector2(3,-4),D.HONEY,2)
		if w.zoom<0.91:draw_line(c-Vector2(4,11),c+Vector2(-4,3),D.HONEY,2)
	var pin=Vector2(655,nav_y-66)
	draw_circle(pin,41,Color("#0b2329f2"))
	draw_arc(pin,40,0,TAU,42,D.HAIR,1.7,true)
	draw_arc(pin,18,0,TAU,36,D.HONEY,2.2,true)
	UI.gem(self,pin,9,D.C_THREAD)
	for i in 4:
		var d=Vector2.from_angle(i*PI*0.5)
		draw_line(pin+12*d,pin+24*d,D.HONEY,2.5)
	if banner_time>0:
		var a=clampf(banner_time*2,0,1)
		draw_texture_rect(glow,Rect2(60,273+y,600,142),false,Color(0.03,0.09,0.09,0.85*a))
		_word(place,110,358+y,500,42,Color(D.C_PAPER,a),true)

func _nav_icon(i:int,p:Vector2,col:Color)->void:
	draw_set_transform(p)
	match i:
		0:
			draw_arc(Vector2(0,-8),9,PI,TAU,18,col,2.6,true)
			draw_style_box(UI.box(Color.TRANSPARENT,col,3,7,0),Rect2(-16,-10,32,27))
			draw_line(Vector2(-15,1),Vector2(15,1),col,2.5)
			draw_line(Vector2(0,-1),Vector2(0,7),col,3)
		1:
			for s in [-1,1]:
				draw_polyline(PackedVector2Array([Vector2(0,-10),Vector2(8*s,-14),Vector2(18*s,-14),Vector2(18*s,12),Vector2(8*s,12),Vector2(0,16),Vector2(0,-10)]),col,2.5,true)
		2:
			draw_polyline(PackedVector2Array([Vector2(-18,-12),Vector2(-6,-17),Vector2(6,-12),Vector2(18,-17),Vector2(18,12),Vector2(6,17),Vector2(-6,12),Vector2(-18,17),Vector2(-18,-12)]),col,2.5,true)
			for s in [1,-1]:draw_line(Vector2(s*6,-14),Vector2(s*6,14),col,2.5)
		3:
			for s in [-1,1]:
				draw_line(Vector2(14*s,-15),Vector2(-14*s,15),col,3.1,true)
				draw_line(Vector2(6*s,-20),Vector2(19*s,-8),col,4.3,true)
		4:
			for k in [-10,0,10]:
				draw_line(Vector2(-15,k),Vector2(15,k),col,2.6,true)
				draw_circle(Vector2(7 if k==0 else -6,k),4.3,col)
	draw_set_transform(Vector2.ZERO)

func _status_sheet()->void:
	var body="%s   •   %s   •   %s پارە\nمەشکەی ئاو   %s / %s\nگرێی کراوە   %s / ١٢\nگوندەکان   %s / ٢٤"%[G.season(),G.weather_text(),D.kn(G.s.coins),D.kn(G.s.water),D.kn(G.water_cap()),D.kn(G.solved_count()),D.kn(G.s.discovered.size())]
	main.sheet(G.s.name,body,[["ئاو بخۆرەوە",func():
		if not G.drink():main.toast("مەشکەکەت بەتاڵە.")],["داخستن",func():pass]])
