extends Control
## Live dialogue overlay. Obeys the portrait rule:
## portrait visible only while a spoken line by a speaker with a matching portrait is active.
## Choices are shown with no portrait. A chosen spoken answer shows the player's art for that line only.

signal finished

var queue: Array = []
var on_done: Callable
var portrait: TextureRect
var panel: PanelContainer
var name_lbl: Label
var text_lbl: Label
var box: VBoxContainer
var next_btn: Button
var choices_box: VBoxContainer
var emblem: Control
var active = false
var _typing = 0.0
var _full = ""

func _ready() -> void:
	UI.full(self)
	mouse_filter = MOUSE_FILTER_STOP
	visible = false
	var dim = ColorRect.new()
	dim.color = Color(0.07, 0.06, 0.05, 0.35)
	UI.full(dim)
	dim.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(dim)
	portrait = TextureRect.new()
	portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	portrait.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	portrait.anchor_left = 0.12
	portrait.anchor_right = 0.88
	portrait.anchor_top = 0.08
	portrait.anchor_bottom = 0.58
	portrait.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(portrait)
	emblem = Control.new()
	emblem.anchor_left = 0.5
	emblem.anchor_right = 0.5
	emblem.anchor_top = 0.42
	emblem.anchor_bottom = 0.42
	emblem.mouse_filter = MOUSE_FILTER_IGNORE
	emblem.draw.connect(_draw_emblem)
	add_child(emblem)
	panel = PanelContainer.new()
	panel.anchor_left = 0.0
	panel.anchor_right = 1.0
	panel.anchor_top = 1.0
	panel.anchor_bottom = 1.0
	panel.offset_left = 18
	panel.offset_right = -18
	panel.offset_bottom = -24
	panel.grow_vertical = GROW_DIRECTION_BEGIN
	panel.add_theme_stylebox_override("panel", UI.box(D.C_PAPER, D.C_WALNUT, 3, 26, 22))
	add_child(panel)
	box = UI.vbox(12)
	panel.add_child(box)
	name_lbl = UI.label("", 30, D.C_POME, true)
	box.add_child(name_lbl)
	text_lbl = UI.label("", 32)
	text_lbl.custom_minimum_size = Vector2(620, 0)
	box.add_child(text_lbl)
	choices_box = UI.vbox(10)
	box.add_child(choices_box)
	next_btn = UI.button("بەردەوام ‹", _advance, true)
	box.add_child(next_btn)

## lines: Array of {s: speaker, p: portrait key or "", t: text} or {choices: [[label, Callable, spoken?]]}
func run(lines: Array, done := Callable()) -> void:
	queue = lines.duplicate()
	on_done = done
	if not active:
		active = true
		visible = true
		G.pause()
	_show_next()

func push_front(lines: Array) -> void:
	for i in range(lines.size() - 1, -1, -1):
		queue.push_front(lines[i])

func _clear_portrait() -> void:
	portrait.texture = null
	portrait.visible = false
	emblem.visible = false

func _show_next() -> void:
	for c in choices_box.get_children():
		c.queue_free()
	_clear_portrait()
	if queue.is_empty():
		_close()
		return
	var ln: Dictionary = queue.pop_front()
	if ln.has("choices"):
		_show_choices(ln)
		return
	if ln.has("call"):
		ln.call.call()
		_show_next()
		return
	var sp: String = ln.get("s", "")
	name_lbl.text = sp
	name_lbl.visible = sp != ""
	_full = G.say_name(ln.get("t", ""))
	text_lbl.text = _full
	text_lbl.visible_ratio = 0.0 if not G.settings.reduced_motion else 1.0
	_typing = 0.0
	next_btn.visible = true
	var pk: String = ln.get("p", "")
	if pk != "" and D.tex(pk) != null:
		portrait.texture = D.tex(pk)
		portrait.visible = true
	elif sp != "" and ln.get("emblem", false):
		emblem.visible = true
		emblem.queue_redraw()
	Snd.play("page", 1.2)

func _show_choices(ln: Dictionary) -> void:
	name_lbl.text = ln.get("prompt_name", "")
	name_lbl.visible = name_lbl.text != ""
	text_lbl.text = G.say_name(ln.get("prompt", "چی دەڵێیت؟"))
	text_lbl.visible_ratio = 1.0
	next_btn.visible = false
	for c in ln.choices:
		var lbl: String = c[0]
		var cb: Callable = c[1]
		var spoken: bool = c[2] if c.size() > 2 else true
		var b = UI.button(G.say_name(lbl), func():
			for x in choices_box.get_children():
				x.queue_free()
			if spoken:
				queue.push_front({"s": G.s.name, "p": G.player_portrait(), "t": lbl, "after": cb})
				_show_next_with_cb()
			else:
				cb.call()
				_show_next(), false, 28)
		choices_box.add_child(b)

var _pending_cb: Callable
func _show_next_with_cb() -> void:
	var ln: Dictionary = queue[0]
	_pending_cb = ln.get("after", Callable())
	_show_next()

func _advance() -> void:
	if text_lbl.visible_ratio < 1.0:
		text_lbl.visible_ratio = 1.0
		return
	if _pending_cb.is_valid():
		var cb = _pending_cb
		_pending_cb = Callable()
		_clear_portrait()
		cb.call()
	_show_next()

func _process(delta: float) -> void:
	if active and text_lbl.visible_ratio < 1.0:
		_typing += delta * 60.0
		var n: int = max(1, _full.length())
		text_lbl.visible_ratio = min(1.0, _typing / n)

func _close() -> void:
	_clear_portrait()
	if active:
		active = false
		visible = false
		G.unpause()
	var cb = on_done
	on_done = Callable()
	if cb.is_valid():
		cb.call()
	finished.emit()

## Cancel immediately (scene change, app hidden): clears portrait synchronously.
func cancel() -> void:
	queue.clear()
	_pending_cb = Callable()
	_clear_portrait()
	if active:
		active = false
		visible = false
		G.unpause()

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT or what == NOTIFICATION_APPLICATION_PAUSED:
		_clear_portrait()
	elif what == NOTIFICATION_APPLICATION_FOCUS_IN and active and next_btn.visible and name_lbl.text != "":
		pass

## Text-only speakers (no illustration exists) get a woven emblem, never a fake face.
func _draw_emblem() -> void:
	var c = Vector2.ZERO
	emblem.draw_circle(c, 92, D.C_PAPER)
	emblem.draw_arc(c, 92, 0, TAU, 64, D.C_WALNUT, 4)
	UI.draw_sun(emblem, c, 60, D.C_THREAD)
	emblem.draw_circle(c, 22, D.C_POME)
