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
	await _wait(0.6)
	main._close_dialog_for_test()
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
		main.open_puzzle(k, D.CASE.M01.title, "نموونە", func(): pass)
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
	main._credits()
	await _wait(9.5)
	await _snap("23_credits")
	get_tree().quit()

func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout

func _snap(name: String) -> void:
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(out + name + ".png")
	print("shot ", name)
