extends Control
signal done
var t=0.0
var ending=""
var logo=D.tex("logo")
var light=UI.glow_tex()
var shadow=UI.fade_tex(true)
var sky=UI.fade_tex()
var bg=D.tex("dusk")
var close:Button
func _ready()->void:
	UI.full(self)
	mouse_filter=MOUSE_FILTER_STOP
	ending={"home":"ئەستێرەکە گەڕایەوە ماڵەوە","journey":"داوەکە لە ڕێگادایە","wayhouse":"دوو دەرگا و یەک ئەستێرە"}.get(G.s.ending,"پارچە ونبووەکە")
	G.pause()
	Snd.play("drum")
	close=UI.button("بەردەوامبوون لە گەشت",func():
		G.unpause()
		done.emit()
		queue_free(),true,31)
	close.position=Vector2(118,1114)
	close.size=Vector2(484,94)
	close.visible=false
	add_child(close)
	if G.settings.reduced_motion:t=11
func _process(delta:float)->void:
	if not G.settings.reduced_motion:t+=delta
	close.visible=t>2.5
	queue_redraw()
func _draw()->void:
	var ext=maxf(0.0,(get_viewport_rect().size.y-1280)*0.5)
	var w=maxf(get_viewport_rect().size.x,720*(1280.0+ext*2)/1280)
	draw_texture_rect(bg,Rect2(Vector2(360,640)-Vector2(w,w*16/9.0)*0.5,Vector2(w,w*16/9.0)),false,Color("#a9bfc5"))
	draw_texture_rect(shadow,Rect2(-540,522,1800,770+ext),false)
	draw_texture_rect(sky,Rect2(-540,-ext,1800,489+ext),false)
	draw_texture_rect(logo,Rect2(208,89,304,144),false)
	draw_string(D.font_head,Vector2(0,304),ending,HORIZONTAL_ALIGNMENT_CENTER,720,40,D.HONEY)
	for i in 12:
		var p=Vector2(58.0+i*53.0,773.0-i*21.0+sin(i*1.3)*17)
		var a=clampf(t*1.9-i*0.61,0.0,1.0)
		draw_texture_rect(light,Rect2(p-Vector2.ONE*54,Vector2.ONE*108),false,Color(1,0.52,0.12,a*0.93))
		draw_circle(p,3.2+sin(i+t*3.0),Color(1,0.91,0.55,a))
	UI.linework(self,Vector2(360,870),98)
	draw_string(D.font_body,Vector2(0,946),"«هەندێک بەڵێن بۆنیان هەیە.»",HORIZONTAL_ALIGNMENT_CENTER,720,36,D.C_PAPER)
	draw_string(D.font_head,Vector2(14,1015),"%s گوند    ·    %s گرێ    ·    %s نامە"%[D.kn(G.s.discovered.size()),D.kn(G.solved_count()),D.kn(G.s.memories.size())],HORIZONTAL_ALIGNMENT_CENTER,692,26,D.HONEY)
