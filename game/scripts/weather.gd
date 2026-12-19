extends Control
## Light rain / snow overlay. Purely visual; danger is explained in text.

var drops: Array = []

func _ready() -> void:
	UI.full(self)
	mouse_filter = MOUSE_FILTER_IGNORE
	for i in 70:
		drops.append(Vector2(randf() * 720, randf() * 1280))

func _process(delta: float) -> void:
	if G.s.is_empty():
		return
	var w = G.weather()
	visible = w != "clear" and G.s.zone.kind != "interior" and not G.settings.reduced_motion
	if not visible:
		return
	var sp = 900.0 if w == "rain" else 120.0
	for i in drops.size():
		var d: Vector2 = drops[i]
		d.y += sp * delta
		d.x += (sin(d.y * 0.01 + i) * 30.0 if w == "snow" else -80.0) * delta
		if d.y > 1280:
			d = Vector2(randf() * 720, -10)
		drops[i] = d
	queue_redraw()

func _draw() -> void:
	var w = G.weather()
	for d in drops:
		if w == "rain":
			draw_line(d, d + Vector2(-6, 22), Color(0.75, 0.85, 0.95, 0.55), 2)
		else:
			draw_circle(d, 4, Color(1, 1, 1, 0.85))
