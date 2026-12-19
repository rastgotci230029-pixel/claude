extends RefCounted
## A route consists of real, traversable gates. Hours are the distance metric.
static func route(first:String,last:String,walked_only:bool=false)->Array:
	if first==last or not D.V.has(first) or not D.V.has(last):return []
	var dist={first:0}
	var prev={}
	var todo=[first]
	while not todo.is_empty():
		var a=todo.pop_front()
		for road in D.routes_of(a):
			if walked_only and not G.s.walked.has(road.id):continue
			var b=D.other_end(road,a)
			var n=int(dist[a])+int(road.h)
			if n<dist.get(b,100000):
				dist[b]=n
				prev[b]=a
				todo.append(b)
	if not prev.has(last):return []
	var path=[]
	var v=last
	while v!=first:
		path.push_front(v)
		v=prev[v]
	return path

static func locate(w,typ:String,key:String="",val:String=""):
	for o in w.objs:
		if o.type==typ and (key=="" or o.get(key,"")==val):return o
	return null

static func goal(w)->Dictionary:
	var z:Dictionary=w.zone
	if z.kind=="trail":
		return {"o":locate(w,"exit","trail_end","to"),"label":"بەرەو "+D.V[z.to].name,"to":z.to}
	var need=""
	var o=null
	var label=""
	var track:String=G.s.tracking
	if track==z.id or not D.V.has(track):track=""
	if z.kind=="interior":
		if z.sub=="home":
			if not G.has("brass_key"):
				label="کلیلەکە لە پەنجەرە بدۆزەوە"
				o=locate(w,"window")
			elif not G.has("kilim"):
				label="سندووقی گوێز بکەرەوە"
				o=locate(w,"chest")
			elif not G.fact("opening_done") or (G.has("kilim_piece") and G.s.ending==""):
				label="لەگەڵ پیرۆزە قسە بکە"
				o=locate(w,"granny")
		elif z.sub=="wayhouse" and G.can_open_satchel() and G.s.ending=="" and not G.has("kilim_piece"):
			label="بنی خورجییەکە بپشکنە"
			o=locate(w,"satchel")
		if o==null:
			o=locate(w,"leave")
			label="بڕۆ بۆ "+D.V[z.id].name
	elif track!="":
		need=track
	elif G.s.ending=="" and (not G.fact("opening_done") or G.has("kilim_piece")):
		if z.id=="V01":
			o=locate(w,"door","sub","home")
			label="بگەڕێوە لای پیرۆزە"
		else:need="V01"
	elif G.s.ending=="" and G.can_open_satchel():
		if z.id=="V12":
			o=locate(w,"door","sub","wayhouse")
			label="ماڵی دوو دەرگا"
		else:need="V12"
	else:
		var c=D.case_of(z.id)
		if not c.is_empty() and G.case_state(c.id)!="solved":
			if not G.has(c.key):
				o=locate(w,"pick","case",c.id)
				label=D.item(c.key).name+" بدۆزەوە"
			else:
				o=locate(w,"hot","case",c.id)
				label=c.hot+" بپشکنە"
		else:
			var fav=G.fact("waypoint","")
			if fav=="V03" and G.case_state("M03")!="solved":need=fav
			if need=="":
				for c2 in D.cases:
					if G.case_state(c2.id)!="solved":
						need=c2.v
						break
			if need=="":
				for s in D.stories_of(z.id):
					if G.story_state(s.id)!="done":
						o=locate(w,"hot","story",s.id)
						label=s.title
						break
			if need=="" and not o:
				for v in D.villages:
					if not G.s.discovered.has(v.id):
						need=v.id
						break
	if need!="":
		var steps=route(z.id,need)
		if not steps.is_empty():
			o=locate(w,"exit","to",steps[0])
			label="بەرەو "+D.V[need].name
			if steps.size()>1:label+=" لە ڕێی "+D.V[steps[0]].name
	return {"o":o,"to":need,"label":label if label!="" else "گەڕان لە "+D.V[z.id].name}

