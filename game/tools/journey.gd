extends Node
# Drives the real input handlers. All puzzle state changes pass through the play controls.
var m
var errors=0
var taps=0
var coins=0
func check(cond,msg):
	if not cond:
		errors+=1
		print("FAIL ",msg)
func frames(n:=2):
	for _j in n:await get_tree().process_frame

func click(pos:Vector2):
	for state in [true,false]:
		var e=InputEventMouseButton.new()
		e.position=pos
		e.global_position=pos
		e.pressed=state
		e.button_index=MOUSE_BUTTON_LEFT
		e.button_mask=1 if state else 0
		get_viewport().push_input(e,true)
	taps+=1

func hit(btn):
	click(btn.get_global_rect().get_center())

func talk():
	for _i in 80:
		await frames(1)
		if not m.dlg.active:return
		var d=m.dlg
		if d.next_btn.visible:
			check(not d.portrait.visible or not d.name_lbl.text.is_empty(),"portrait during narration")
			if d.text_lbl.visible_ratio<1:d._advance()
			d._advance()
		else:
			check(not d.portrait.visible,"portrait on choice")
			for ch in d.choices_box.get_children():
				if not ch.is_queued_for_deletion():
					ch.emit_signal("pressed")
					break
	check(false,"dialogue failed to finish")

func walk():
	await frames(3)
	for _i in 720:
		if m.world.path.is_empty():break
		await frames(1)
	await frames(3)
	check(m.world.path.is_empty(),"destination did not arrive")

func follow():
	await frames(3)
	m.world.refresh_goal()
	if m.world.focus.get("o")==null:
		check(false,"no target in "+str(m.world.zone))
		return
	hit(m.hud.goal_btn)
	await walk()

func touch(p,pos):
	var e=InputEventMouseButton.new()
	e.button_index=MOUSE_BUTTON_LEFT
	e.position=pos
	e.pressed=true
	p._board_input(e)
	taps+=1

func solve(p):
	var key=p.kind
	match key:
		"spouts":
			for i in [1,2,0]:touch(p,Vector2(p._spout_x(i),245))
		"columns":
			for i in 5:
				if p.st.h[i]!=i+1:
					touch(p,p._col_rect(i).get_center())
					touch(p,p._col_rect(p.st.h.find(i+1)).get_center())
		"herd":
			for i in 3:
				touch(p,p._cell5(p.st.p).get_center()-Vector2(0,65))
				touch(p,p._cell5(p.st.p).get_center()-Vector2(64,0))
		"beams":
			for i in [0,4,5]:touch(p,p._beam_rect(i).get_center())
		"rhythm","echo":
			while p.st.has("play"):await frames(1)
			var notes=p.st.seq.duplicate()
			if key=="echo":notes.reverse()
			for n in notes:touch(p,p._drum_center(n,4 if key=="echo" else 2))
		"soles":touch(p,p._sole_rect(2).get_center())
		"balance":
			for i in 5:
				for j in [2,1,2,2,1][i]:
					touch(p,p._sack_rect(i).get_center())
		"seating":
			for i in [0,2,1,3]:touch(p,p._seat_pos(i))
		"reflect":
			for pos in [Vector2i(2,2),Vector2i(0,2),Vector2i(0,4)]:touch(p,p._rc(pos).get_center())
		"pegs":
			for pos in [Vector2i(1,3),Vector2i(2,0),Vector2i(3,2)]:touch(p,p._pc(pos).get_center())
		"knot":
			for pos in p.st.base:
				if p.done:break
				for _spin in 4:
					if p.st.rot[pos]==0 or p.done:break
					touch(p,p._kc(pos).get_center())
		"seam":
			for i in 12:
				var req=p._case_at(i+1).seam[2]
				var slot=["lift","under","turn"].find(req)
				touch(p,Vector2(530-210*slot,589))
		"oven":
			for _i in 300:
				if p.done:break
				if absf(p.st.x-0.70)<0.077:touch(p,Vector2(220,310))
				await frames(1)
		"apples":
			for i in 12:
				if p.st.a[i].good:touch(p,p._ac(i))
	check(p.done,"input solution for "+key)
	print("input ",key," ",p.done)
	await get_tree().create_timer(1.35).timeout

func run(director):
	m=director
	await frames(4)
	check(D.font_head.has_char("ڕ".unicode_at(0)) and D.font_body.has_char("ێ".unicode_at(0)),"font")
	for k in D.items:check(D.tex(D.item(k).art)!=null,"missing art "+k)
	for vill in D.villages:
		for mark in vill.marks:check(D.tex(mark[0])!=null,"missing site "+mark[0])
	for r in D.residents:
		if r.portrait:check(D.tex(r.portrait)!=null,"missing portrait "+r.id)
	G.settings.reduced_motion=true
	G.settings.difficulty="story"
	hit(m.screen.ui_box.get_child(0))
	await frames(4)
	if not m.screen.name_edit:
		check(false,"new journey")
		get_tree().quit(1)
		return
	var name_pos=m.screen.name_edit.global_position
	hit(m.screen.name_edit)
	await frames(4)
	check(m.screen.page=="new" and m.screen.name_edit.has_focus(),"name input stays active")
	check(m.screen.name_edit.global_position==name_pos,"name field stable on touch")
	hit(m.screen.name_edit.get_parent().get_child(1))
	await frames(3)
	check(m.screen.name_edit.text=="ئاڤین","name suggestion")
	m.screen.name_edit.text="ڕاستگۆ"
	m.screen._update_preview()
	hit(m.screen.g_btns[1])
	await frames(3)
	hit(m.screen.go_btn)
	await frames(4)
	if not m.world:
		check(false,"play button")
		get_tree().quit(1)
		return
	await talk()
	check(G.s.gender=="boy","gender")
	check(G.s.name=="ڕاستگۆ","name")
	for tag in ["window","chest","granny","leave"]:
		await frames(3)
		m.world.refresh_goal()
		check(m.world.focus.o.type==tag,"goal "+tag)
		await follow()
		await talk()
		print("Tutorial ",tag," ",G.s.zone.kind," pause=",G.paused_count)
	check(G.s.zone.kind=="village" and G.has("kilim") and G.has("brass_key") and G.has("waterskin") and G.fact("opening_done"),"playing first room by button")
	check(G.paused_count==0,"tutorial pauses")
	if errors:
		get_tree().quit(errors)
		return
	# Check first route through its own on-screen gate, trail and endpoint.
	await frames(5)
	m.world.refresh_goal()
	check(m.world.focus.o.type=="pick","first object")
	for c in D.cases:
		if G.s.zone.id!=c.v:m.go_zone({"kind":"village","id":c.v,"sub":""})
		G.s.minutes=620
		await frames(4)
		await follow()
		await talk()
		check(G.has(c.key),"obtained "+c.key)
		await follow()
		if m.overlay_layer.get_child_count()==0:
			check(false,"missing puzzle "+c.id)
			get_tree().quit(1)
			return
		var p=m.overlay_layer.get_child(-1)
		await solve(p)
		await talk()
		check(G.case_state(c.id)=="solved","case progress "+c.id)
		if c.id=="M01":
			await follow()
			check(m.overlay_layer.get_child_count()>0,"gate dialogue")
			var sheet=m.overlay_layer.get_child(-1)
			hit(sheet.get_child(1).get_child(0).get_child(0).get_child(2))
			await frames(6)
			check(m.world.zone.kind=="trail","gate launch")
			await follow()
			check(G.s.walked.size()>0,"walked route")
			print("First trail walked -> ",G.s.zone.id)
	check(G.solved_count()==12,"all clues")
	await follow()
	check(m.world.zone.get("sub")=="wayhouse","last inn")
	await follow()
	await talk()
	await frames(3)
	if m.overlay_layer.get_child_count()>0:await solve(m.overlay_layer.get_child(-1))
	await talk()
	check(G.has("kilim_piece"),"kilim")
	for k in ["oven","apples"]:
		m.open_puzzle(k,k,"",func():pass)
		await frames(3)
		await solve(m.overlay_layer.get_child(-1))
	await frames(2)
	for i in 6:
		var title=m.camp.TALES[i]
		var room=i in [0,5]
		m.go_zone({"id":title[0],"kind":"interior" if room else "village","sub":"home" if i==0 else ("wayhouse" if i==5 else "")})
		await frames(2)
		m.camp._seek(i)
		await walk()
		check(m.camp.discovered()==i+1,"letter "+str(i))
		m._back()
		await frames()
	m.camp._remember("bridge")
	await talk()
	check(G.fact("rose")=="bridge","letters resolve")
	m.go_zone({"id":"V01","kind":"interior","sub":"home"})
	for k in ["eggs","olive_oil","wool","wool","sewing_kit"]:G.give(k)
	check(m.camp.make(0) and G.has("fried_eggs"),"recipe")
	check(m.camp.make(6) and G.max_slots()==24,"satchel")
	var before=G.count("fried_eggs")
	check(not m.camp.make(0) and G.count("fried_eggs")==before,"craft components")
	G.save_game()
	check(G.load_game(),"save roundtrip")
	check(m.camp.discovered()==6 and G.solved_count()==12 and G.has("kilim_piece"),"persist letters and case flags")
	for ending in ["home","wayhouse","journey"]:
		G.give("kilim_piece") if not G.has("kilim_piece") else null
		m._lanterns(ending)
		check(G.s.ending==ending,"ending "+ending)
		m._close_dialog_for_test()
	G.new_game("نەرمین","girl")
	check(G.has_save(1),"backup exists")
	check(G.switch_slot() and G.s.name=="ڕاستگۆ" and G.s.ending=="journey","restore prior save")
	check(G.switch_slot() and G.s.name=="نەرمین","restore second slot")
	print("JOURNEY ",taps," inputs / ",errors," errors")
	get_tree().quit(0 if errors==0 else 1)
