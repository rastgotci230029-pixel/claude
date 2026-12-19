extends Node
## Family keepsakes, village work, home storage and the Rain Letters.
var main
const RECIPES=[
	["هێلکەوڕۆن","fried_eggs",{"eggs":1,"olive_oil":1},"",15,""],
	["نانی ساج","flatbread",{"bulgur":1,"salt":1},"saj",25,""],
	["شۆربای نیسک","lentil_soup",{"lentils":1,"onion":1},"stockpot",40,""],
	["چای پوونگە","tea_glass",{"tea_leaves":1,"mint":1},"kettle",12,""],
	["ماست","yogurt",{"milk":1},"",60,""],
	["دۆڵمە","dolma",{"onion":1,"bulgur":1,"olive_oil":1},"stockpot",55,""],
	["گیرفانی جانتا","pocket",{"wool":2},"sewing_kit",35,"wool_sash"],
	["گۆرەوی خوری","wool_socks",{"wool":1},"sewing_kit",25,""],
	["گۆچانی ڕێگازان","walking_staff",{"planks":1},"wood_saw",30,""],
	["تەڵەی ماسی","fishing_net",{"rope":1,"pegs":1},"",30,""],
	["پشتێنی خوری","wool_sash",{"wool":2},"",35,""],
	["چادری ڕێبوار","tent_roll",{"blanket":1,"pegs":2,"rope":1},"",60,""]]
const TALES=[
	["V01","chest","پشتەوەی سندووق","برینێک لە تەختەکە","لە پشت سندووقەکە ژمارەی شەش بە نووکی دەرزی هەڵکۆڵراوە. لە کەلێنەکە پەڕەیەکی تەڕ دەردەهێنیت.","«پیرۆزە گیان، ئەگەر من نەگەڕامەوە، ئەو شەش ناوە بپارێزە. پەڕەی دووەمم لە ژێر بەردی ئاشەکە دانا. لەو شەوەدا تەنها ئاو بێدەنگ نەبوو.»"],
	["V13","watermill","ئاشی ئاو","حەوتەمین دەنگ","بەردی ئاشەکە دەسووڕێت. لە هەر حەوت سووڕێکدا جارێک دەکەوێتە سەر ئاسن. پارچە مسێکی بچووک لەنێوان دوو تەختەدا گیر بووە.","«شەش کەس لەسەر پردەکە بووین. هەوڵم دا بە دەنگی مسەکە هەموومان پێکەوە بڕۆین. لە خوارەوە وەڵامێک هاتەوە. ئەو کەسە لە لیستەکەمدا نەبوو.»"],
	["V16","rope_bridge","پردی پەت","پەتی دوو گرێ","لە لای بنەپردەکە دوو گرێی پێچەوانە دەبینیت. یەکێکیان بۆ ڕاگرتنی پەتەکەیە. ئەوی تر بۆ ئەوەی بە یەک دەست بکرێتەوە.","«کچێک لە خوارەوە پەتەکەی گرتبوو. دەستی بە تەنیایی بەس نەبوو. ئەو پارچەیەی پیرۆزە بڕیبووی لە دەوری کەمەری بەست. نەمدەزانی ناوی چییە.»"],
	["V19","olive_press","عەساری زەیتوون","جووتێک کڵاش","ژنی عەسارەکە ئەو کڵاشە تەڕانەی لە بیرە. دەڵێت تا بەیانی لەبەر ئاگر وشکی کردنەوە و کەس نەهات بەدوایاندا.","«بەیانی کە هەستام، کچەکە بڕابوو. کڵاشەکانی خۆی بۆ من جێ هێشتبوو. لە ناو تاکەکەی چەپدا وێنەی دەرگایەکی شین هەبوو.»"],
	["V23","chest_room","ژووری سندووق","هەڵەی ناوێک","لە ناو پەڕاوەکەدا شەش ناو بە ڕەشەقاڵەم نووسراون. لە پشت پەڕەکە هێڵی حەوتەم هەیە، بە داوێکی سوور چنراوە.","«ئێمە هەموو ساڵێک لەوانە دەپرسین کە ڕزگار بوون. دەبوو لەوە بپرسین کە ئێمەی ڕزگار کرد. ناوی خۆی لەسەر بنەوانەی خورجییەکە چنیوە.»"],
	["V12","satchel","خورجیی ماڵی دوو دەرگا","مۆری پەنجە","بە نووکی پەنجەت شوێن داوە سوورەکە دەکەویت. سێ پیت لەژێر قایشەکەدا دەرئەکەون. دەنگی پیرۆزەت دێتەوە بیر.","«ناوی ڕۆژ بوو. کەسێک کە لە ڕووباردا دەستت دەگرێت، ڕەنگە هەرگیز ڕووی نەبینیت. سبەی کەسێک لە پردەکە دەگوزەرێت. ئەو کەسە چۆن ڕۆژ دەناسێت؟»"]]

func _close()->void:
	var layer=main.overlay_layer
	if layer:
		for i in range(layer.get_child_count()-1,-1,-1):
			var m=layer.get_child(i)
			if not m.is_queued_for_deletion() and m.has_meta("close"):
				m.get_meta("close").call()
				return

func _list(h:int)->Array:
	var sc=ScrollContainer.new()
	sc.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	sc.custom_minimum_size=Vector2(600,h)
	var list=UI.vbox(10)
	list.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	sc.add_child(list)
	return [sc,list]

func _row(list:Control,art:String,title:String,sub:String,action:String,cb:Callable,off=false):
	var p=PanelContainer.new()
	p.add_theme_stylebox_override("panel",UI.box(Color("#fffcf3"),Color("#ddd3bf"),1,15,9))
	list.add_child(p)
	var h=UI.hbox(11)
	p.add_child(h)
	if art!="":
		var ic=UI.icon(art,80)
		ic.mouse_filter=Control.MOUSE_FILTER_IGNORE
		h.add_child(ic)
	var col=UI.vbox(3)
	col.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	col.size_flags_vertical=Control.SIZE_SHRINK_CENTER
	h.add_child(col)
	col.add_child(UI.label(title,26,D.NIGHT,true))
	if sub!="":col.add_child(UI.label(sub,22,D.C_WALNUT))
	if action!="":
		var b=UI.button(action,cb,false,23)
		b.custom_minimum_size=Vector2(140,80)
		b.disabled=off
		b.size_flags_vertical=Control.SIZE_SHRINK_CENTER
		h.add_child(b)
	return p

func bag()->void:
	var a=_list(597)
	var body="%s گرام لە %s   ·   %s شوێن لە %s\n%s پارە   ·   %s قوم ئاو لە %s"%[D.kn(G.carry_g()),D.kn(G.capacity()),D.kn(G.slots_used()),D.kn(G.max_slots()),D.kn(G.s.coins),D.kn(G.s.water),D.kn(G.water_cap())]
	if G.s.bag.is_empty():a[1].add_child(UI.label("کەلوپەلێک هەڵبگرە تا لێرە هەڵیبگریت.",26))
	for pack in G.s.bag:
		var k=pack.key
		var it=D.item(k)
		var tag={"story":"یادگاری","evidence":"بەڵگە","tool":"ئامراز","gear":"کەرەستە","food":"خواردن","money":"پارە","supply":"پێداویستی"}.get(it.group,"")
		var desc=tag+"   ·   "+D.kn(int(it.g)*pack.n)+" گرام"
		if it.eff!=null:desc=_effect(it.eff)
		_row(a[1],it.art,it.name+"   ×"+D.kn(pack.n),desc,"بینین",func():
			_close()
			_item(k))
	main.sheet("جانتاکەم",body,[["ئاو بخۆرەوە",func():
		if G.drink():
			Snd.play("pour")
			G.save_game()
		else:main.toast("مەشکەکەت بەتاڵە.")
		bag(),false,G.s.water<1],["داخستن",func():pass]],a[0])

func _effect(e:Dictionary)->String:
	var fields={"food":"خواردن","water":"ئاو","warmth":"گەرمی","rest":"پشوو"}
	var s=[]
	for k in e:s.append(fields.get(k,"")+" +"+D.kn(e[k]))
	return "   ·   ".join(s)

func _item(k:String)->void:
	var it=D.item(k)
	var text={"brass_key":"بۆ کردنەوەی سندووقی گوێزە لە ماڵەوە.","klash":"لە ڕێگادا ماندووبوون کەم دەکاتەوە.","walking_staff":"لە ڕێگای دەشت و شاخدا کەمتر ماندوو دەبیت.","clay_jug":"سێ قوم ئاو زیاتر هەڵدەگریت.","waterskin":"لە کانیی گوندەکان پڕی بکەرەوە.","lantern":"شەوانە ڕووبەرێکی فراوانتر ڕووناک دەکاتەوە.","cloak":"لە گەشتی ناو بەفردا گەرم دەتهێڵێتەوە.","wool_socks":"بەرگەی سەرمای زیاتر دەگریت.","blanket":"بەکەڵکی گەشت لە ناوچە ساردەکان دێت.","tent_roll":"لە هەر ڕێگایەک چادر هەڵبدە و پشوو بدە.","fishing_net":"لە پردی ڕێگاکان ماسی بگرە.","fishing_rod":"لە پردی ڕێگاکان ماسی بگرە."}.get(k,"")
	if it.eff!=null:text=_effect(it.eff)
	for c in D.cases:
		if c.key==k and G.s.picked.has("key_"+c.id):text=c.keyText
	if text=="":text="لە ڕۆژی "+D.kn(G.day())+" لە جانتاکەتدایە."
	var btns=[]
	if it.eff!=null:
		btns.append(["بیخۆ",func():
			G.eat(k)
			Snd.play("pick")
			G.save_game()
			bag(),true])
	if not G.guarded(k):
		if _home():
			btns.append(["بیخە ناو سندووق",func():
				if G.take(k):G.s.store[k]=int(G.s.store.get(k,0))+1
				G.save_game()
				bag()])
		btns.append(["یەک دانە دابنێ",func():
			G.take(k)
			G.save_game()
			bag()])
	btns.append(["گەڕانەوە",bag])
	main.sheet(it.name,text,btns,UI.icon(it.art,256))

func _home()->bool:return G.s.zone.kind=="interior" and G.s.zone.sub=="home"
func store()->void:
	var a=_list(598)
	if G.s.store.is_empty():a[1].add_child(UI.label("سندووقەکە بەتاڵە. لە جانتاکەتەوە دەتوانیت شت لێرە هەڵبگریت.",26))
	for k in G.s.store:
		_row(a[1],D.item(k).art,D.item(k).name+" ×"+D.kn(G.s.store[k]),"","وەریبگرە",func():
			if G.give(k):
				G.s.store[k]-=1
				if G.s.store[k]<1:G.s.store.erase(k)
				G.save_game()
				_close()
				store())
	main.sheet("سندووقی ماڵ","کەلوپەلەکانت تا گەڕانەوەت لێرە دەمێننەوە.",[["جانتا",bag],["داخستن",func():pass]],a[0])

func _where()->String:
	var z=G.s.zone
	if z.kind=="interior":return "ناوماڵ"
	if z.kind=="trail" and G.has("tent_roll"):return "چادر"
	return "گەشت"

func recipe_check(i:int)->String:
	var r=RECIPES[i]
	if r[1]=="pocket" and G.s.upgrades.has("pocket"):return "پێشتر دروستت کردووە."
	if i<6 and _where()=="گەشت":return "بچۆ بۆ ناو ماڵێک یان لەسەر ڕێگا چادر بەکاربهێنە."
	if r[3]!="" and not G.has(r[3]) and not (i<6 and _where()=="ناوماڵ"):return D.item(r[3]).name+" پێویستە."
	var saved_g=0
	var save_slots=0
	for k in r[2]:
		var n=r[2][k]
		if G.count(k)<n:return D.item(k).name+" کەمە."
		if G.guarded(k) and G.count(k)==n:return "ئەم پارچەیە بەڵگەی چیرۆکەکەیە."
		saved_g+=int(D.item(k).g)*n
		if n==G.count(k):save_slots+=1
	if r[1]!="pocket":
		if not G.has(r[1]) and G.slots_used()-save_slots>=G.max_slots():return "جانتاکەت پڕە."
		if G.carry_g()-saved_g+int(D.item(r[1]).g)>G.capacity():return "کێشی جانتاکەت زۆرە."
	return ""

func make(i:int)->bool:
	var err=recipe_check(i)
	if err!="":
		main.toast(err)
		return false
	var r=RECIPES[i]
	var before=G.s.bag.duplicate(true)
	for k in r[2]:G.take(k,r[2][k])
	if r[1]=="pocket":G.s.upgrades.pocket=true
	elif not G.give(r[1]):
		G.s.bag=before
		return false
	G.s.crafted[r[1]]=1+int(G.s.crafted.get(r[1],0))
	Snd.play("fire" if i<6 else "weave")
	G.advance(r[4])
	G.save_game()
	return true

func craft()->void:
	var a=_list(662)
	for i in RECIPES.size():
		var r=RECIPES[i]
		if i in [0,6]:a[1].add_child(UI.label("چێشتخانە" if i==0 else "دەستکاری",30,D.C_POME,true))
		var items=[]
		for k in r[2]:
			items.append(D.item(k).name+" "+D.kn(G.count(k))+"/"+D.kn(r[2][k]))
		var tool="" if r[3]=="" or (i<6 and _where()=="ناوماڵ") else "\nئامراز  "+D.item(r[3]).name
		var ic=r[5] if r[5]!="" else D.item(r[1]).art
		var err=recipe_check(i)
		var sub="  ·  ".join(items)+tool+"\n"+D.kn(r[4])+" خولەک"
		if i==6:sub+="   ·   ٢٤ شوێن و ١٨ کیلۆ"
		_row(a[1],ic,r[0],sub,"دروستی بکە" if err=="" else "مەرج",func():
			var msg=recipe_check(i)
			if msg!="":
				main.toast(msg)
				return
			if make(i):
				_close()
				main.toast(r[0]+" ئامادەیە.")
				craft())
	var opts=[]
	var z=G.s.zone
	if z.kind=="trail":
		if G.has("tent_roll"):
			opts.append(["چادر هەڵبدە",func():main._sleep_choice("چادری ڕێبوار",10.0,0)])
		if G.has("fishing_rod") or G.has("fishing_net"):opts.append(["ماسیگرتن",fish])
	elif z.kind=="village":
		opts.append(["باخچەی گوند",garden])
	opts.append(["داخستن",func():pass])
	main.sheet("پیشە و چێشت","شوێن   ·   "+_where()+"      /      "+D.kn(G.s.crafted.size())+" جۆر دروست کراوە.",opts,a[0])

func fish()->void:
	var z=G.s.zone
	var k="fish_"+z.route+"_"+str(G.day())
	if G.fact(k):
		main.toast("لەم ڕووبارە ئەمڕۆ ماسی‌ت گرتووە.")
		return
	if main.world.tile(main.world.player_cell)!=main.world.T.BRIDGE:
		for c in main.world.trail_cells:
			if main.world.tile(c)==main.world.T.BRIDGE:
				main.world.target_obj=null
				main.world._walk_to(c)
				main.toast("لەسەر پردەکە دیسان ماسیگرتن هەڵبژێرە.")
				return
	main.open_puzzle("oven","ماسیگرتن","کاتێک نیشانەکە لە زێڕییەکەیە قولاپەکە ڕابکێشە. سێ جار.",func():
		G.set_fact(k)
		G.advance(30)
		G.earn(10 if G.has("fishing_net") else 6)
		G.save_game()
		main.toast("ماسییەکانت بە کاروانەکە فرۆشت."))

func garden()->void:
	var z=G.s.zone.id
	var field=G.s.garden.get(z,{})
	var opts=[]
	var text="بۆ چاندن تۆو و یەک قوم ئاو پێویستە. بە ئاودێر یان بێڵچە، ڕۆژێک زووتر بەرهەم دەدات."
	if field.is_empty():
		opts.append(["تۆو بچێنە",func():
			if G.s.water<1 or not G.take("seed_pouch"):
				main.toast("پێویستت بە تۆو و ئاوە.")
				return
			G.s.water-=1
			G.s.garden[z]={"day":G.day()+(1 if G.has("watering_can") or G.has("trowel") else 2)}
			G.advance(25)
			G.save_game()
			Snd.play("pour")
			main.toast("تۆوەکان چێنران."),true])
	elif G.day()<field.day:
		text="لە ڕۆژی "+D.kn(field.day)+" بۆ دروێنە بگەڕێوە."
	else:
		text="کێڵگەکەت بۆ دروێنە ئامادەیە."
		opts.append(["دروێنە بکە",func():
			if G.give("bulgur",5 if G.has("sickle") else 3):
				G.s.garden.erase(z)
				G.earn(4)
				G.save_game()
				main.toast("ساوەر و چوار پارەت بەدەستهێنا."),true])
	opts.append(["داخستن",func():pass])
	main.sheet("باخچەی "+D.V[z].name,text,opts,UI.icon("seed_pouch",200))

func discovered()->int:
	for i in TALES.size():
		if not G.s.memories.has(i) and not G.s.memories.has(float(i)):return i
	return 6

func match_letter(o)->bool:
	var i=discovered()
	if i==6:return false
	var r=TALES[i]
	if G.s.zone.id!=r[0] or o==null:return false
	if i==0:return o.type=="chest" and G.has("kilim")
	return o.type==r[1] or o.get("sprite","")==r[1]

func read_letter(i:int)->void:
	var tale=TALES[i]
	if i==discovered():
		G.s.memories.append(i)
		G.add_journal("story",tale[3]+"\n"+tale[5],tale[0])
		G.earn(3)
		G.save_game()
	Snd.play("page")
	var opts=[]
	if i==5 and not G.fact("rose"):
		opts=[["ناوی ڕۆژ لەسەر پردەکە هەڵبکۆڵە",func():_remember("bridge"),true],["بە ناوی ڕۆژ سفرەیەک بۆ ڕێبواران ڕابخە",func():_remember("table")]]
	else:
		opts=[["نامەکان",letters],["داخستن",func():pass]]
	main.sheet(tale[3],tale[4]+"\n\n"+tale[5],opts,UI.icon("letter",158))

func _remember(which:String)->void:
	G.set_fact("rose",which)
	var note="کەسێک لەو دیوی پردەوە بە دەنگی بەرز ناوەکە دەخوێنێتەوە. لەمەودوا لە ڕێگا کراوەکاندا ڕێبواران یارمەتیت دەدەن و کەمتر ماندوو دەبیت." if which=="bridge" else "ئێوارەی یەکەم دوو کەس هاتن. شەوی دواتر هەشت کەس. لەمەودوا لە هەر گوندێکی تازە نانێکت بۆ لادەنێن."
	G.add_journal("story",note,"V12")
	G.save_game()
	main.say([main.N(note)])

func letters()->void:
	var i=discovered()
	var opts=[]
	var a=_list(490)
	if i<6:
		var next=TALES[i]
		var village=D.V[next[0]].name
		opts.append(["شوێنی نامەکە بدۆزەوە",func():_seek(i),true])
		_row(a[1],"letter","نامەی "+D.kn(i+1)+"   ·   "+village,next[2],"",Callable())
	for j in range(i-1,-1,-1):
		var tale=TALES[j]
		_row(a[1],"letter",tale[3],D.V[tale[0]].name,"بیخوێنەوە",func():
			_close()
			read_letter(j))
	opts.append(["داخستن",func():pass])
	main.sheet("نامەکانی باران   ·   "+D.kn(i)+" لە ٦","شەش کەس لەسەر پردەکە بوون. کێ دەستی لەو دیوی ئاوەوە درێژ کرد؟",opts,a[0])

func _seek(i:int)->void:
	var k=TALES[i][0]
	var z=G.s.zone
	if z.kind=="trail" or z.id!=k:
		G.s.tracking=k
		main.world.refresh_goal()
		main.toast("ڕێگای "+D.V[k].name+" دیاری کرا.")
		return
	for o in main.world.objs:
		if match_letter(o):
			main.world.go_to_obj(o)
			return
	if i in [0,5]:
		for o in main.world.objs:
			if o.get("sub","")==("home" if i==0 else "wayhouse"):
				main.world.go_to_obj(o)
				return
	if i==0 and _home():main.world.focus_walk()
	else:main.toast("بچۆ دەرەوە و دیسان شوێنی نامەکە هەڵبژێرە.")

func nearby()->void:
	var a=_list(680)
	var w=main.world
	var all=w.objs.filter(func(o):return o.has("icell") and o.type!="spawn")
	all.sort_custom(func(x,y):return (x.icell-w.player_cell).length_squared()<(y.icell-w.player_cell).length_squared())
	for o in all:
		var art={"exit":"compass","door":"family_home","pick":D.item(o.get("item","bread")).art,"hot":"letter","res":"tea_glass","spring":"spring","bed":"blanket","kitchen":"kettle","granny":"spindle","chest":"clove_apple","leave":"family_home","window":"brass_key","kilim":"kilim_piece","mirror":"old_photo","satchel":"satchel","hook":"letter"}.get(o.type,o.get("sprite","journal"))
		var line=o.get("role","")
		if o.type=="exit":line="ڕێگای گەشت"
		if o.type=="hot":line="گرێی سەرەکی" if o.has("case") else "چیرۆک"
		if match_letter(o):line="نامەکانی باران"
		if o.type=="res" and int(D.shops.get(G.s.zone.id,[0])[0])==int(D.RES[o.rid].n):line+="   ·   دووکان"
		_row(a[1],art,o.label,line,"بڕۆ",func():
			_close()
			w.go_to_obj(o))
	main.sheet("دەوروبەر","شوێنێک هەڵبژێرە تا ڕێگاکەی بگرم.",[["داخستن",func():pass]],a[0])

func help_page()->void:
	main.sheet("یەکەم هەنگاو","دەست لە پەنجەرە بدە، کلیلی سندووقەکە بدۆزەوە و لای پیرۆزە دابنیشە.\n\nلە دەرەوە دەست لە زەوی بدە بۆ ڕۆیشتن. بە ڕاکێشانی پەنجەت دەوروبەر ببینە. نیشانەی خوارەوە لە ڕاست، لیستی شوێن و کەس و کەلوپەلەکان دەکاتەوە.\n\nدەست لە دەزووی زێڕین لە سەرەوە بدە تا بەرەو ئامانجەکەت بڕۆیت. لە نەخشە گوندێک هەڵبژێرە بۆ دیاریکردنی ڕێگا. گەشتی خێرا دوای ڕۆیشتن بە پێ دەکرێتەوە.\n\nبۆ ئاو و پشکنینی پارە و دۆخت دەست لە سەرەوە بدە. لە جانتا کەلوپەلەکانت ببینە. لە پیشە چێشت لێ بنێ و جانتاکەت گەورە بکە.",[["تەواو",func():pass,true]])

