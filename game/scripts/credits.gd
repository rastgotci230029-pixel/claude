extends Control
## Closing: a 21-ray sun rises behind the Kurdistan flag, the family line, then the logo.

signal done

var t = 0.0
var logo: Texture2D
var lines = [
	"داپیرەم دەیگوت، هەندێک بەڵێن... بۆنیان هەیە.",
	"چیرۆکەکانمان زیندوو دەکەینەوە",
]

func _ready() -> void:
	UI.full(self)
	mouse_filter = MOUSE_FILTER_STOP
	logo = D.tex("logo")
	G.pause()
	Snd.play("drum")
	var b = UI.button("بەردەوامبوون لە گەشت", func():
		G.unpause()
		done.emit()
		queue_free(), true, 30)
	b.position = Vector2(160, 1150)
	b.size = Vector2(400, 96)
	b.modulate.a = 0.0
	add_child(b)
	create_tween().tween_property(b, "modulate:a", 1.0, 1.0).set_delay(9.0)

func _process(delta: float) -> void:
	t += delta
	queue_redraw()

func _draw() -> void:
	draw_rect(Rect2(0, 0, 720, 1280), Color("#1b1712"))
	var rise = clampf(t / 6.0, 0, 1)
	var sc = Vector2(360, 760 - rise * 300)
	UI.draw_sun(self, sc, 260, Color(D.K_SUN, 0.25 * rise), t * 0.05)
	UI.draw_sun(self, sc, 170, Color(D.K_SUN, 0.8 * rise), -t * 0.07)
	UI.draw_flag(self, Rect2(Vector2(160, 120), Vector2(400, 250)), t * 2.0)
	# lantern line moving up the hill
	for i in 12:
		var x = 40.0 + i * 58.0
		var y = 1080.0 - i * 20.0 + sin(t * 2 + i) * 4
		var on = t > 1.0 + i * 0.35
		draw_circle(Vector2(x, y), 10, D.C_THREAD if on else Color(0.3, 0.25, 0.2))
	var a1 = clampf((t - 2.5) / 1.5, 0, 1)
	draw_string(D.font_head, Vector2(20, 560), lines[0], HORIZONTAL_ALIGNMENT_CENTER, 680, 26, Color(D.C_PAPER, a1))
	var a2 = clampf((t - 5.0) / 1.5, 0, 1)
	draw_string(D.font_head, Vector2(0, 640), lines[1], HORIZONTAL_ALIGNMENT_CENTER, 720, 32, Color(D.C_THREAD, a2))
	var a3 = clampf((t - 7.0) / 1.5, 0, 1)
	if logo:
		var lw = 320.0
		var lh = lw * logo.get_height() / logo.get_width()
		draw_rect(Rect2(Vector2(360 - lw / 2 - 20, 700), Vector2(lw + 40, lh + 40)), Color(D.C_PAPER, a3))
		draw_texture_rect(logo, Rect2(Vector2(360 - lw / 2, 720), Vector2(lw, lh)), false, Color(1, 1, 1, a3))
