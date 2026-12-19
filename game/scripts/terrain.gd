extends Node2D
## The route mask is built from the actual A* surface. Its edges blend in the ground shader.
var w
var mat:ShaderMaterial
var ground:Polygon2D
var glow=UI.glow_tex()
var top=UI.fade_tex()
var bottom=UI.fade_tex(true)
var fringe:Array=[]
var indoor=false
var atlas:Texture2D
const CUTS=[
	Rect2(0,2,447,419),Rect2(472,0,307,425),Rect2(796,0,458,425),
	Rect2(0,440,422,362),Rect2(427,439,387,364),Rect2(816,439,438,355),
	Rect2(0,824,440,430),Rect2(447,824,412,430),Rect2(865,824,386,430)]
func _ready()->void:
	atlas=D.tex("wild")
	ground=Polygon2D.new()
	ground.z_index=-1
	mat=ShaderMaterial.new()
	mat.shader=preload("res://scripts/ground.gdshader")
	ground.material=mat
	add_child(ground)

func layout()->void:
	indoor=w.zone.kind=="interior"
	ground.visible=not indoor
	fringe.clear()
	if indoor:
		queue_redraw()
		return
	var rnd=RandomNumberGenerator.new()
	rnd.seed=hash(w.zone.id)
	var img=Image.create(w.W,w.H,false,Image.FORMAT_RGB8)
	var ice=w.tiles.has(w.T.SNOW)
	var river=0.0
	for yy in w.H:
		for xx in w.W:
			var c=Vector2i(xx,yy)
			var i=w.tile(c)
			if i in [w.T.PATH,w.T.STONE,w.T.BRIDGE]:
				img.set_pixel(xx,yy,Color(1.0,1.0 if i==w.T.STONE else 0.0,0))
			if i==w.T.WATER:river=yy+0.5
	var tint={"N":Vector3(0.29,0.39,0.22),"S":Vector3(0.33,0.39,0.15),"W":Vector3(0.48,0.40,0.18),"E":Vector3(0.26,0.41,0.22)}[w.region]
	if G.season()=="پاییز":tint=Vector3(0.47,0.34,0.14)
	if G.season()=="هاوین":tint=tint.lerp(Vector3(0.51,0.42,0.20),0.48)
	ground.polygon=PackedVector2Array([w.iso(Vector2(-30,-30)),w.iso(Vector2(w.W+30,-30)),w.iso(Vector2(w.W+30,w.H+30)),w.iso(Vector2(-30,w.H+30))])
	mat.set_shader_parameter("grass",D.tex("pasture"))
	mat.set_shader_parameter("paths",ImageTexture.create_from_image(img))
	mat.set_shader_parameter("grid",Vector2(w.W,w.H))
	mat.set_shader_parameter("river",river)
	mat.set_shader_parameter("tint",tint)
	mat.set_shader_parameter("still",1.0 if G.settings.reduced_motion else 0.0)
	mat.set_shader_parameter("snow",1.0 if ice else 0.0)
	for i in 6*(w.H+w.W):
		var pos=Vector2(rnd.randf_range(-8,w.W+8),rnd.randf_range(-8,w.H+8))
		var border=minf(minf(pos.x,pos.y),minf(w.W-pos.x,w.H-pos.y))
		if border>0.2 or (river and absf(pos.y-river)<1): continue
		var variant=[7,7,7,3,0,0,5,1][rnd.randi()%8]
		if border> -1.6:variant=[3,4,5][rnd.randi()%3]
		var sz=rnd.randf_range(105,265) if border< -1.6 else rnd.randf_range(44,104)
		fringe.append([w.iso(pos),variant,sz,Color(0.88,0.89,0.93,clampf(1.1+border*0.077,0.35,1))])
	for i in w.W*w.H:
		var c=Vector2i(rnd.randi_range(0,w.W-1),rnd.randi_range(0,w.H-1))
		var kind=w.tile(c)
		if kind==w.T.GRASS and not w.is_solid(c) and rnd.randf()<0.44:
			fringe.append([w.cell_center(c)+Vector2(rnd.randf_range(-18,18),rnd.randf_range(-8,8)),4 if rnd.randf()<0.63 else 5,rnd.randf_range(24,56),Color(0.97,0.94,0.87,0.87)])
	fringe.sort_custom(func(a,b):return a[0].y<b[0].y)
	queue_redraw()

func plant(ci:CanvasItem,p:Vector2,i:int,height:float,color:Color=Color.WHITE)->void:
	var r:Rect2=CUTS[i]
	var width=height*r.size.x/r.size.y
	var scale2=atlas.get_width()/1254.0
	ci.draw_texture_rect(glow,Rect2(p-Vector2(width*0.55,height*0.15),Vector2(width*1.3,height*0.32)),false,Color(0.025,0.055,0.06,0.72*color.a))
	ci.draw_texture_rect_region(atlas,Rect2(p-Vector2(width*0.5,height*0.95),Vector2(width,height)),Rect2(r.position*scale2,r.size*scale2),color)

func _draw()->void:
	if indoor:
		var tex=D.tex("home_scene" if w.zone.sub=="home" else "guest")
		draw_rect(Rect2(-950,-750,2700,3000),Color("#091b1d"))
		draw_texture_rect(tex,Rect2(0,100,720,1080),false)
		draw_texture_rect(top,Rect2(0,99,720,168),false)
		draw_texture_rect(bottom,Rect2(0,905,720,278),false)
		return
	for e in fringe:plant(self,e[0],e[1],e[2],e[3])
	for yy in w.H:
		for xx in w.W:
			var c=Vector2i(xx,yy)
			if w.tile(c)==w.T.BRIDGE:
				for j in 8:
					var p=w.iso(Vector2(xx,yy-0.25+j*0.2))
					var q=p+Vector2(56,28)
					draw_line(p,q,Color("#3b2416"),12,true)
					draw_line(p,q,Color("#a47142") if j%2==0 else Color("#c39056"),8,true)
					for f in [0.08,0.92]:draw_circle(p.lerp(q,f),1.8,D.NIGHT)
			if w.tile(c)==w.T.STONE:
				var p=w.cell_center(c)
				draw_polyline(w._closed(w._diamond(Vector2(c))),Color(0.34,0.21,0.13,0.24),2,true)
				draw_line(p-Vector2(26,13),p+Vector2(26,13),Color(0.27,0.19,0.09,0.22),1.75,true)
