extends Node
func run(m):
	m.start_new("a","girl")
	await get_tree().create_timer(0.5).timeout
	for c in m.hud.get_children():
		print(c.get_class(), " ", c.get_global_rect(), " vis=", c.visible)
		if c is HBoxContainer:
			for b in c.get_children(): print("   ", b.get_global_rect(), b.text)
	get_tree().quit()
