extends Node
## Immutable game definitions loaded from data/world.json (built by tools/build_data.js).

const NIGHT := Color("#0b2024")
const SURFACE := Color("#163339")
const HONEY := Color("#f2c68a")
const SILVER := Color("#c5d6cf")
const HAIR := Color("#466163")
const C_THREAD := Color("#F37205")
const C_INK := Color("#14262a")
const C_PAPER := Color("#F7F4ED")
const C_WALNUT := Color("#544431")
const C_POME := Color("#90411e")
const C_SAGE := Color("#568371")
const K_RED := Color("#ED2939")
const K_GREEN := Color("#278A48")
const K_SUN := Color("#FEBD11")

var regions = {}
var villages: Array = []
var V = {}
var routes: Array = []
var residents: Array = []
var RES = {}
var items = {}
var motif = {}
var move = {}
var move_help = {}
var cases: Array = []
var CASE = {}
var stories: Array = []
var STORY = {}
var journeys: Array = []
var shops = {}
var inns = {}
var camps = {}
var family_notes = {}
var _tex_cache = {}
var font_body: FontFile
var font_head: FontFile

func _ready() -> void:
	var f = FileAccess.open("res://data/world.json", FileAccess.READ)
	var d: Dictionary = JSON.parse_string(f.get_as_text())
	regions = d.REGIONS
	villages = d.VILLAGES
	for v in villages:
		V[v.id] = v
	routes = d.ROUTES
	residents = d.RESIDENTS
	for r in residents:
		RES[r.id] = r
		var portraits = {"V01_1":"grandmother_piroze","V01_4":"baker_amina","V02_1":"weaver_gulala","V03_1":"shepherd_azad"}
		if portraits.has(r.id):
			r.portrait = portraits[r.id]
	items = d.ITEMS
	motif = d.MOTIF
	move = d.MOVE
	move_help = d.MOVE_HELP
	cases = d.CASES
	for c in cases:
		CASE[c.id] = c
	stories = d.STORIES
	for s in stories:
		STORY[s.id] = s
	journeys = d.JOURNEYS
	shops = d.SHOPS
	var stores={"V01":["olive_oil","seed_pouch","salt","onion","lentils"],"V02":["saj","bulgur","sickle","watering_can"],"V03":["sewing_kit","rope"],"V04":["planks","wood_saw","pegs","hammer"],"V05":["tea_leaves","mint","kettle"],"V06":["wool_socks","blanket"],"V08":["stockpot","milk","onion","olive_oil"],"V09":["fishing_rod","fishing_net","oar"],"V11":["wool","rope","pegs","shears"],"V13":["hoe","watering_can","trowel","basket"],"V20":["stockpot","mortar","rolling_pin","wax"],"V24":["tent_roll","compass","tinder_box"]}
	for village in stores:
		for k in stores[village]:
			if k not in shops[village][1]:shops[village][1].append(k)
	inns = d.INNS
	camps = d.CAMPS
	family_notes = d.FAMILY_NOTES
	_load_fonts()

func _load_fonts() -> void:
	font_body = load("res://assets/fonts/Rabar_043.ttf") as FontFile
	font_head = load("res://assets/fonts/Rabar_038.ttf") as FontFile
	font_body.allow_system_fallback = false
	font_head.allow_system_fallback = false

func tex(key: String) -> Texture2D:
	if key == "" or key == null:
		return null
	if _tex_cache.has(key):
		return _tex_cache[key]
	var p = "res://assets/img/%s.webp" % key
	var t: Texture2D = null
	if ResourceLoader.exists(p):
		t = load(p)
	_tex_cache[key] = t
	return t

func item(k: String) -> Dictionary:
	var a: Array = items.get(k, ["؟", "supply", 0, 0])
	var eff = a[4] if a.size() > 4 else null
	var art = {"kilim":"kilim_piece", "flatbread":"bread", "parcel":"letter", "fried_eggs":"eggs", "lentil_soup":"stockpot"}.get(k,k)
	if a.size() > 5 and a[5] != null:
		art = a[5]
	return {"key": k, "name": a[0], "group": a[1], "g": a[2], "price": a[3], "eff": eff, "art": art}

func is_protected(k: String) -> bool:
	return item(k).group in ["story", "evidence", "money"]

func routes_of(vid: String) -> Array:
	var out = []
	for r in routes:
		if r.a == vid or r.b == vid:
			out.append(r)
	return out

func other_end(r: Dictionary, vid: String) -> String:
	return r.b if r.a == vid else r.a

func route_between(a: String, b: String) -> Dictionary:
	for r in routes:
		if (r.a == a and r.b == b) or (r.a == b and r.b == a):
			return r
	return {}

func residents_of(vid: String) -> Array:
	var out = []
	for r in residents:
		if r.v == vid:
			out.append(r)
	return out

func res_by_name(vid: String, nm: String) -> Dictionary:
	for r in residents:
		if r.v == vid and r.name == nm:
			return r
	return {}

func stories_of(vid: String) -> Array:
	var out = []
	for s in stories:
		if s.v == vid:
			out.append(s)
	return out

func case_of(vid: String) -> Dictionary:
	for c in cases:
		if c.v == vid:
			return c
	return {}

## Arabic-Indic digits for display.
func kn(n) -> String:
	var s = str(int(n)) if typeof(n) != TYPE_STRING else n
	var digits = "٠١٢٣٤٥٦٧٨٩"
	var out = ""
	for ch in s:
		if ch >= "0" and ch <= "9":
			out += digits[int(ch)]
		else:
			out += ch
	return out
