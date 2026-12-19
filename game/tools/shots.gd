extends Node
## Renders key screens to PNG for review (run under xvfb with a real renderer).

var main
var out := "user://shots/"

func run(m) -> void:
	main = m
	out = OS.get_cmdline_user_args()[-1] if OS.get_cmdline_user_args().size() > 1 else "/tmp/shots/"
	DirAccess.make_dir_recursive_absolute(out)
	await _wait(0.4)
	await _snap("01_splash")
	await _wait(2.6)
	await _snap("02_title")
	main.screen.page = "new"
	main.screen._rebuild_new()
	main.screen.name_edit.text = "ڕاستگۆ"
	main.screen._update_preview()
	await _snap("03_newgame")
	main.start_new("ڕاستگۆ", "girl")
	G.s.seed=8
	G.s.minutes=540
	await _wait(0.6)
	main._close_dialog_for_test()
	await _wait(0.48)
	await _snap("04_home")
	main._opening()
	await _wait(0.6)
	main.dlg.text_lbl.visible_ratio = 1.0
	await _snap("05_dialogue_granny")
	main.dlg._advance(); main.dlg._advance()
	await _wait(0.3)
	main.dlg.text_lbl.visible_ratio = 1.0
	await _snap("06_dialogue_player")
	main._close_dialog_for_test()
	G.s.minutes = 10 * 60
	G.set_fact("opening_done")
	G.set_fact("left_home")
	G.give("brass_key")
	G.give("kilim")
	G.give("bread",2)
	G.give("waterskin")
	G.give("journal")
	G.s.coins=12
	G.refill()
	main.go_zone({"kind": "village", "id": "V01", "sub": ""})
	await _wait(3.2)
	await _snap("07_village_V01")
	for o in main.world.objs:
		if o.type == "res" and o.rid == "V01_6":
			main._talk(o)
	await _wait(0.6)
	main.dlg.text_lbl.visible_ratio = 1.0
	await _snap("08_talk_hama")
	main._close_dialog_for_test()
	main.go_zone({"kind": "village", "id": "V06", "sub": ""})
	await _wait(3.2)
	await _snap("09_village_V06")
	main.go_zone({"kind": "village", "id": "V12", "sub": ""})
	await _wait(3.2)
	await _snap("10_village_V12")
	main.go_zone({"kind": "trail", "id": "V01-V02", "route": "V01-V02", "from": "V01", "to": "V02", "dir": 1})
	await _wait(0.5)
	await _snap("11_trail")
	main.go_zone({"kind": "interior", "id": "V12", "sub": "wayhouse"})
	await _wait(0.5)
	await _snap("12_wayhouse")
	G.s.walked["V01-V02"] = true
	G.s.discovered["V02"] = true
	main.go_zone({"kind": "village", "id": "V01", "sub": ""})
	await _wait(3.3)
	main.open_atlas()
	await _wait(0.5)
	var a=main.overlay_layer.get_child(-1)
	a._tap(a.P(Vector2(D.V.V06.x,D.V.V06.y)))
	await _snap("13_atlas")
	main._close_overlays_for_test()
	for c in D.cases.slice(0, 7):
		G.set_case(c.id, "solved")
	main._close_dialog_for_test()
	main.open_journal()
	var j = main.overlay_layer.get_child(main.overlay_layer.get_child_count() - 1)
	j.tab = "back"; j._build()
	await _wait(0.4)
	await _snap("14_journal_back")
	main._close_overlays_for_test()
	var i := 15
	for k in ["spouts", "herd", "rhythm", "reflect", "knot", "seam"]:
		var name2="بنی خورجی"
		var hint2="بە ڕیزی گرێکانی دەفتەرەکەت دوورینەکان بکەرەوە."
		for test_case in D.cases:
			if test_case.puzzle==k:
				name2=test_case.title
				hint2=test_case.intro[0]
		main.open_puzzle(k,name2,hint2,func():pass)
		await _wait(0.5)
		await _snap("%d_puzzle_%s" % [i, k])
		main._close_overlays_for_test()
		i += 1
	G.s.minutes = 22 * 60
	main.go_zone({"kind": "village", "id": "V02", "sub": ""})
	await _wait(3.2)
	await _snap("21_night_V02")
	main.open_bag()
	await _wait(0.4)
	await _snap("22_bag")
	main._close_overlays_for_test()
	for nm in ["open_craft","open_menu","open_nearby","open_settings"]:
		main.call(nm)
		await _wait(0.61)
		await _snap("24_"+nm)
		main._close_overlays_for_test()
		await _wait(0.25)
	main.camp.letters()
	await _wait(0.6)
	await _snap("25_rain")
	main._close_overlays_for_test()
	await _wait(0.3)
	# villagers and animals up close
	G.s.minutes = 10 * 60 + 20
	main.go_zone({"kind": "village", "id": "V03", "sub": ""})
	await _wait(1.0)
	var w = main.world
	if not w.critters.is_empty():
		w.free_camera = w.critters[0].pos - w.player_pos
		w.zoom = 1.6
	await _wait(2.0)
	await _snap("26_animals")
	w.free_camera = Vector2.ZERO
	await _wait(0.8)
	await _snap("27_player_close")
	w.zoom = 1.04
	# Newroz evening in the home village
	G.s.minutes = 19 * 60 + 15
	main.go_zone({"kind": "village", "id": "V01", "sub": ""})
	await _wait(2.5)
	main.world.free_camera = main.world.fire_at - main.world.player_pos if main.world.fire_at != Vector2.INF else Vector2.ZERO
	await _wait(1.5)
	await _snap("28_newroz")
	for o in main.world.objs:
		if o.type == "res" and D.RES[o.rid].portrait == null:
			main._talk(o)
			break
	await _wait(0.7)
	main.dlg.text_lbl.visible_ratio = 1.0
	await _snap("31_talk_3d_portrait")
	main._close_dialog_for_test()
	main.world.free_camera = Vector2.ZERO
	G.s.minutes = 7 * 1440 + 11 * 60
	main.go_zone({"kind": "village", "id": "V02", "sub": ""})
	await _wait(3.0)
	await _snap("29_summer_day")
	G.s.minutes = 14 * 1440 + 11 * 60
	main.go_zone({"kind": "village", "id": "V02", "sub": ""})
	await _wait(3.0)
	await _snap("30_autumn_leaves")
	main._credits()
	await _wait(9.5)
	await _snap("23_credits")
	Snd.stop_all()
	await _wait(0.38)
	get_tree().quit()

func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout

func _snap(name: String) -> void:
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(out + name + ".png")
	print("shot ", name)
