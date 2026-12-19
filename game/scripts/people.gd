extends RefCounted
## Draws the baked 3D villagers, the player and animals from their sprite
## sheets (made by tools/bake_people.gd). Five directions are baked; the
## west-facing ones are the east ones mirrored.

const DIR_ANGLES := [90.0, 26.565, 0.0, -26.565, -90.0]
const WOMEN := ["پیرۆزە","ڕووناک","ئامینە","هێڵین","گوڵاڵە","هەتاو","بەیان","گوڵبەهار","دڵنیا","گوڵێ","نەسرین","ڕۆژین","خەجێ","شیلان","کوێستان","بەفرین","شەوین","مەریم","سەروە","گەنم","نارین","لارا","ژین","شەمسە","دریا","بەهار","لەیلا","نەرمین","نازدار","شیرین","ژالە","تریفە","ئاڤان","زێبۆ","سپێدە","گوڵستان","هەنا","ڕۆژان","شەنگە","ئاڤین","ئەستێرە","گەشاوە","تارا","ڕەنگین","شنە","گۆنا","ژوان","ئارەزوو","سۆما"]
const W_YOUNG := ["w_red", "w_green", "w_saffron", "w_teal"]
const W_ADULT := ["w_saffron", "w_blue", "w_plum", "w_teal", "w_green"]
const W_OLD := ["w_elder", "w_elder2"]
const M_YOUNG := ["m_olive", "m_khaki", "m_grey"]
const M_ADULT := ["m_grey", "m_brown", "m_indigo", "m_khaki", "m_olive"]
const M_OLD := ["m_elder", "m_elder2"]

static var meta := {}
static var sheets := {}
static var looks_cache := {}

static func _load() -> void:
	if not meta.is_empty():
		return
	var f := FileAccess.open("res://assets/people/people.json", FileAccess.READ)
	if f:
		meta = JSON.parse_string(f.get_as_text())
	else:
		meta = {"fw": 120, "fh": 168, "ax": 60, "ay": 139, "looks": {}}

static func sheet(key: String) -> Texture2D:
	if not sheets.has(key):
		var path := "res://assets/people/%s.webp" % key
		sheets[key] = load(path) if ResourceLoader.exists(path) else null
	return sheets[key]

static func is_woman(r: Dictionary) -> bool:
	var role: String = r.get("role", "")
	if role.contains("داپیرە") or role.contains("دایک") or role.begins_with("کچ"):
		return true
	if role.contains("باپیر") or role.contains("برا") or role.begins_with("کوڕ"):
		return false
	return r.get("name", "") in WOMEN

## Picks a look that fits the resident's role, age and name.
static func look_for(r: Dictionary) -> String:
	var id: String = r.get("id", "")
	if looks_cache.has(id):
		return looks_cache[id]
	var role: String = r.get("role", "")
	var woman := is_woman(r)
	var h := absi(hash(id))
	var old := role.contains("خانەنشین") or role.contains("پێشوو") or role.contains("داپیرە") or role.contains("باپیر") or role.contains("چیرۆکبێژ")
	var young := role.contains("شاگرد") or role.contains("تازەکار") or role.contains("قوتابی") or role.contains("بچووک") or role.begins_with("کچی")
	var k := ""
	if id == "V01_1":
		k = "granny"
	elif role.contains("شوان") or role.contains("سەرکاروان") or role.contains("پاسەوان") or role.contains("ڕێنما"):
		k = "w_teal" if woman else ("m_shepherd" if not old else "m_elder")
	elif role.contains("برای بچووک"):
		k = "boy"
	elif role.begins_with("کچی"):
		k = "girl"
	elif woman:
		k = W_OLD[h % 2] if old else (W_YOUNG[h % W_YOUNG.size()] if young else W_ADULT[h % W_ADULT.size()])
	else:
		k = M_OLD[h % 2] if old else (M_YOUNG[h % M_YOUNG.size()] if young else M_ADULT[h % M_ADULT.size()])
	looks_cache[id] = k
	return k

static func player_look() -> String:
	return "player_boy" if G.s.get("gender", "girl") == "boy" else "player_girl"

## Draws one figure with its feet at p.
## facing: screen-space direction; walking: use the walk cycle; t: anim clock.
static func draw(ci: CanvasItem, key: String, p: Vector2, facing: Vector2, walking: bool, t: float, scale := 0.74, mod := Color.WHITE, shadow := true) -> void:
	_load()
	var tex := sheet(key)
	if tex == null:
		return
	var fw: float = meta.fw
	var fh: float = meta.fh
	var f := facing if facing.length() > 0.01 else Vector2(0, 1)
	var mirror := f.x < -0.01
	var ang := rad_to_deg(atan2(f.y, absf(f.x)))
	var row := 0
	var best := 999.0
	for i in DIR_ANGLES.size():
		var d := absf(ang - DIR_ANGLES[i])
		if d < best:
			best = d
			row = i
	var col := 4 + int(t * 10.0) % 8 if walking else int(t * 2.2) % 4
	var src := Rect2(col * fw, row * fh, fw, fh)
	if shadow:
		ci.draw_set_transform(p, 0.0, Vector2(1.0, 0.42))
		ci.draw_circle(Vector2.ZERO, 26.0 * scale, Color(0.03, 0.05, 0.03, 0.32))
		ci.draw_circle(Vector2.ZERO, 17.0 * scale, Color(0.03, 0.05, 0.03, 0.22))
	ci.draw_set_transform(p, 0.0, Vector2(-scale if mirror else scale, scale))
	ci.draw_texture_rect_region(tex, Rect2(-meta.ax, -meta.ay, fw, fh), src, mod)
	ci.draw_set_transform_matrix(Transform2D.IDENTITY)

static func portrait(key: String) -> Texture2D:
	var path := "res://assets/people/portrait_%s.webp" % key
	return load(path) if ResourceLoader.exists(path) else null

## Height of a standing adult on screen at a given scale (for placing marks above heads).
static func head_height(scale := 0.74) -> float:
	return 132.0 * scale
