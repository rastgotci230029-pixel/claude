extends Node
## Headless smoke test: drives the director through every zone, puzzle and major flow.

var main

func run(m) -> void:
	main = m
	var errs := 0
	print("SMOKE start")
	main.start_new("ڕاستگۆ", "girl")
	await get_tree().process_frame
	await get_tree().process_frame
	# home interactions
	for t in ["window", "chest", "granny", "mirror", "kilim", "hook", "bed"]:
		for o in main.world.objs:
			if o.type == t:
				main._interact(o)
				await get_tree().process_frame
				_close_all()
	# dialogue with choices: play the opening through
	_close_all()
	main._opening()
	var guard := 0
	while main.dlg.active and guard < 80:
		guard += 1
		await get_tree().process_frame
		var cb = main.dlg.choices_box.get_children()
		if cb.size() > 0 and not cb[0].is_queued_for_deletion():
			cb[0].emit_signal("pressed")
		else:
			main.dlg.text_lbl.visible_ratio = 1.0
			main.dlg._advance()
	print("opening_done=", G.fact("opening_done"), " clue_edge=", G.fact("clue_edge"), " M01=", G.case_state("M01"), " steps=", guard)
	if not G.fact("opening_done"):
		errs += 1
	# walking: tap a cell and let the knot travel
	_close_all()
	main.go_zone({"kind": "village", "id": "V01", "sub": ""})
	await get_tree().process_frame
	var w = main.world
	var target = Vector2i(-1, -1)
	for o in w.objs:
		if o.type == "door" and o.get("sub", "") == "home":
			target = o.icell
	w.tap_world(w.cell_center(target))
	var start_cell = w.player_cell
	for i in 120:
		await get_tree().create_timer(0.25).timeout
		if w.path.is_empty():
			break
	print("walk from ", start_cell, " to ", target, " now ", main.world.player_cell, " zone=", main.world.zone.kind, "/", main.world.zone.get("sub",""))
	# every village and trail
	for v in D.villages:
		main.go_zone({"kind": "village", "id": v.id, "sub": ""})
		await get_tree().process_frame
		var n := 0
		for o in main.world.objs.duplicate():
			if o.type in ["res", "hot", "mark", "spring", "pick", "door"]:
				main._interact(o)
				n += 1
				await get_tree().process_frame
				_close_all()
				if main.world.zone.kind != "village":
					main.go_zone({"kind": "village", "id": v.id, "sub": ""})
					await get_tree().process_frame
		print("village ", v.id, " objs=", main.world.objs.size(), " interacted=", n, " size=", main.world.W)
	for r in D.routes:
		main.go_zone({"kind": "trail", "id": r.id, "route": r.id, "from": r.a, "to": r.b, "dir": 1})
		await get_tree().process_frame
		var ex := 0
		for o in main.world.objs:
			if o.type == "exit":
				ex += 1
				var p = main.world.astar.get_id_path(main.world.player_cell, o.icell)
				if p.size() == 0 and o.icell != main.world.player_cell:
					print("  NO PATH trail ", r.id, " to ", o.to)
					errs += 1
		if ex != 2:
			print("  trail exits ", r.id, " = ", ex)
			errs += 1
	print("Trail checks ", D.routes.size())
	# reachability in villages
	for v in D.villages:
		main.go_zone({"kind": "village", "id": v.id, "sub": ""})
		await get_tree().process_frame
		for o in main.world.objs:
			if o.has("icell") and o.type != "spawn" and o.type != "decor":
				var ic: Vector2i = o.icell
				if main.world.is_solid(ic):
					print("  SOLID icell ", v.id, " ", o.type, " ", o.get("label",""))
					errs += 1
					continue
				var p2 = main.world.astar.get_id_path(main.world.player_cell, ic)
				if p2.size() == 0 and ic != main.world.player_cell:
					print("  UNREACHABLE ", v.id, " ", o.type, " ", o.get("label", ""))
					errs += 1
	# interiors
	for sub in ["home", "wayhouse", "house_A", "house_B"]:
		main.go_zone({"kind": "interior", "id": "V12" if sub == "wayhouse" else "V02", "sub": sub})
		await get_tree().process_frame
		for o in main.world.objs:
			if o.has("icell") and o.type != "spawn":
				var p3 = main.world.astar.get_id_path(main.world.player_cell, o.icell)
				if p3.size() == 0 and o.icell != main.world.player_cell:
					print("  UNREACHABLE interior ", sub, " ", o.type)
					errs += 1
	# puzzles: open each and auto-solve
	for k in ["spouts","columns","herd","beams","rhythm","soles","balance","seating","reflect","pegs","knot","echo","seam","oven","apples"]:
		var got := [false]
		main.open_puzzle(k, k, "", func(): got[0] = true)
		await get_tree().process_frame
		var pz = main.overlay_layer.get_child(main.overlay_layer.get_child_count() - 1)
		pz._guide()
		await get_tree().create_timer(1.3).timeout
		print("puzzle ", k, " solved=", got[0])
		if not got[0]:
			errs += 1
	# solve all cases and run finale
	_close_all()
	for c in D.cases:
		main._case_solved(c)
		_close_all()
	print("solved ", G.solved_count(), " notes=", G.s.notes.size())
	main._seam_done()
	_close_all()
	main.go_zone({"kind": "interior", "id": "V01", "sub": "home"})
	main._finale()
	_close_all()
	main._lanterns("home")
	_close_all()
	await get_tree().process_frame
	main.open_atlas(); await get_tree().process_frame
	main.open_journal(); await get_tree().process_frame
	main.open_bag(); await get_tree().process_frame
	main.open_menu(); await get_tree().process_frame
	G.save_game()
	print("load ok=", G.load_game())
	print("SMOKE done errs=", errs)
	get_tree().quit(0 if errs == 0 else 1)

func _close_all() -> void:
	if main.dlg and main.dlg.active:
		main.dlg.cancel()
	main._after_dialog.clear()
	for c in main.overlay_layer.get_children():
		c.queue_free()
	while G.paused_count > 0:
		G.unpause()
